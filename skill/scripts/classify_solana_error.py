#!/usr/bin/env python3
"""Offline first-pass classifier for Solana transaction logs."""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class Pattern:
    id: str
    category: str
    confidence: float
    regexes: tuple[str, ...]
    likely_cause: str
    next_steps: tuple[str, ...]


PATTERNS: tuple[Pattern, ...] = (
    Pattern(
        id="anchor-constraint",
        category="Anchor account constraint",
        confidence=0.9,
        regexes=(r"AnchorError caused by account", r"Error Code: Constraint[A-Za-z]+"),
        likely_cause="Anchor rejected one of the accounts before business logic ran.",
        next_steps=(
            "Identify the account named in the AnchorError line.",
            "Check account order, PDA seeds, bump, owner, signer, mutability, and token authority.",
            "Compare client derivation against the program account constraints.",
        ),
    ),
    Pattern(
        id="constraint-seeds",
        category="PDA seed mismatch",
        confidence=0.95,
        regexes=(r"ConstraintSeeds", r"seeds constraint was violated"),
        likely_cause="The provided account is not the PDA derived by the program constraints.",
        next_steps=(
            "Compare seed bytes and seed order byte-for-byte.",
            "Confirm the bump and program id used for derivation.",
            "Check for utf8/string vs raw public key byte mismatches.",
        ),
    ),
    Pattern(
        id="custom-program-error",
        category="Custom program error",
        confidence=0.72,
        regexes=(r"custom program error:\s*(0x[0-9a-fA-F]+|\d+)",),
        likely_cause="A program-specific error was returned. The number must be mapped through source, IDL, or official docs.",
        next_steps=(
            "Identify the failing program id from the nearest failed program log line.",
            "Convert hex custom errors to decimal.",
            "Map the number through the IDL error table or source enum before naming it.",
        ),
    ),
    Pattern(
        id="compute-budget",
        category="Compute budget",
        confidence=0.92,
        regexes=(r"Computational budget exceeded", r"consumed\s+(\d+)\s+of\s+\1\s+compute units", r"Program failed to complete"),
        likely_cause="The instruction or one of its CPIs exceeded the available compute units.",
        next_steps=(
            "Locate the expensive instruction or CPI from the logs.",
            "Profile loops, CPIs, reallocations, serialization, and logging.",
            "Raise the CU limit only after confirming account inputs are correct.",
        ),
    ),
    Pattern(
        id="expired-blockhash",
        category="Expired blockhash",
        confidence=0.94,
        regexes=(r"Blockhash not found", r"TransactionExpiredBlockheightExceededError", r"block height exceeded"),
        likely_cause="The transaction used a blockhash that expired before confirmation.",
        next_steps=(
            "Fetch a fresh blockhash immediately before signing.",
            "Rebuild and resign the transaction instead of reusing serialized bytes.",
            "Avoid long user approval delays after compiling the message.",
        ),
    ),
    Pattern(
        id="insufficient-funds",
        category="Insufficient SOL or rent",
        confidence=0.9,
        regexes=(r"insufficient funds", r"Attempt to debit an account but found no record", r"found no record of a prior credit"),
        likely_cause="The fee payer or funding account does not have enough SOL, or the account does not exist on this cluster.",
        next_steps=(
            "Check fee payer balance on the same cluster.",
            "Include rent for account creation.",
            "Verify devnet/localnet accounts were funded before the transaction.",
        ),
    ),
    Pattern(
        id="token-account",
        category="Token account or ATA",
        confidence=0.86,
        regexes=(r"TokenAccountNotFoundError", r"Associated address does not match seed derivation", r"invalid account owner", r"InvalidAccountData"),
        likely_cause="A token account, owner, mint, authority, or Token vs Token-2022 program id does not match expectations.",
        next_steps=(
            "Verify mint, owner, token account, and authority.",
            "Check Token vs Token-2022 program id.",
            "Recompute ATA using the same mint, owner, and token program.",
        ),
    ),
    Pattern(
        id="slippage",
        category="Slippage or stale quote",
        confidence=0.78,
        regexes=(r"slippage", r"SlippageToleranceExceeded", r"ExceededSlippage", r"price movement"),
        likely_cause="The route or pool price moved beyond the transaction's tolerance, or the quote is stale.",
        next_steps=(
            "Refresh the quote immediately before signing.",
            "Check token decimals and amount units.",
            "Increase slippage only after explaining execution risk to the user.",
        ),
    ),
    Pattern(
        id="address-lookup-table",
        category="Address lookup table",
        confidence=0.9,
        regexes=(r"AddressLookupTableNotFound", r"address table account", r"lookup table"),
        likely_cause="The transaction references an ALT that is missing, stale, deactivated, or on a different cluster.",
        next_steps=(
            "Verify the ALT address on the same cluster.",
            "Recompile the versioned transaction with current lookup table data.",
            "Check wallet and RPC support for versioned transactions.",
        ),
    ),
    Pattern(
        id="signature-verification",
        category="Signer or message mismatch",
        confidence=0.88,
        regexes=(r"Signature verification failed", r"missing required signature", r"unknown signer"),
        likely_cause="The transaction message changed after signing, or a required signer did not sign.",
        next_steps=(
            "Confirm fee payer and signer account metas.",
            "Do not mutate instructions, accounts, blockhash, or lookup tables after signing.",
            "Check partial signing order and PDA signer seeds.",
        ),
    ),
    Pattern(
        id="wallet-rejection",
        category="Wallet rejection",
        confidence=0.84,
        regexes=(r"User rejected", r"User denied", r"rejected the request"),
        likely_cause="The wallet request was declined by the user, not necessarily by the program.",
        next_steps=(
            "Do not treat this as an on-chain failure unless logs exist.",
            "Improve UX copy and retry flow.",
            "Ask for simulation logs if the wallet showed a program error before rejection.",
        ),
    ),
    Pattern(
        id="rpc-rate-limit",
        category="RPC rate limit or freshness",
        confidence=0.82,
        regexes=(r"429", r"Too Many Requests", r"Node is behind", r"rate limit"),
        likely_cause="The RPC endpoint is rate limited or stale.",
        next_steps=(
            "Retry read-only calls with backoff.",
            "Use a healthier RPC endpoint.",
            "Avoid building transactions from stale blockhash or account data.",
        ),
    ),
)


def read_input(path: str | None) -> str:
    if path:
        return Path(path).read_text(encoding="utf-8", errors="replace")
    return sys.stdin.read()


def custom_errors(text: str) -> list[dict[str, str | int]]:
    out: list[dict[str, str | int]] = []
    for raw in re.findall(r"custom program error:\s*(0x[0-9a-fA-F]+|\d+)", text):
        value = int(raw, 16) if raw.lower().startswith("0x") else int(raw)
        out.append({"raw": raw, "decimal": value})
    return out


def decisive_lines(lines: Iterable[str]) -> list[str]:
    signals = []
    needles = ("failed", "error", "Error Code", "AnchorError", "exceeded", "rejected", "not found")
    for line in lines:
        if any(needle.lower() in line.lower() for needle in needles):
            signals.append(line.strip())
    return signals[-8:]


def classify(text: str) -> dict[str, object]:
    matches = []
    for pattern in PATTERNS:
        found = []
        for regex in pattern.regexes:
            if re.search(regex, text, re.IGNORECASE):
                found.append(regex)
        if found:
            score = min(1.0, pattern.confidence + 0.03 * (len(found) - 1))
            matches.append(
                {
                    "id": pattern.id,
                    "category": pattern.category,
                    "confidence": round(score, 2),
                    "matched_signals": found,
                    "likely_cause": pattern.likely_cause,
                    "next_steps": list(pattern.next_steps),
                }
            )

    matches.sort(key=lambda item: item["confidence"], reverse=True)
    return {
        "top_match": matches[0] if matches else None,
        "matches": matches[:4],
        "custom_errors": custom_errors(text),
        "decisive_lines": decisive_lines(text.splitlines()),
    }


def render_markdown(result: dict[str, object]) -> str:
    top = result["top_match"]
    lines = ["# Solana Transaction Error Triage", ""]
    if not top:
        lines.extend(
            [
                "No strong pattern matched.",
                "",
                "Next steps:",
                "1. Provide full simulation logs, not only the wallet summary.",
                "2. Identify the failing program id and instruction index.",
                "3. Check local source or IDL if a custom program error appears.",
            ]
        )
        return "\n".join(lines)

    assert isinstance(top, dict)
    lines.extend(
        [
            f"Verdict: {top['category']}",
            f"Confidence: {top['confidence']}",
            "",
            f"Likely cause: {top['likely_cause']}",
            "",
        ]
    )

    custom = result["custom_errors"]
    if custom:
        lines.append("Custom errors:")
        for item in custom:  # type: ignore[assignment]
            lines.append(f"- {item['raw']} = decimal {item['decimal']}")
        lines.append("")

    decisive = result["decisive_lines"]
    if decisive:
        lines.append("Decisive lines:")
        for item in decisive:  # type: ignore[assignment]
            lines.append(f"- {item}")
        lines.append("")

    lines.append("Next steps:")
    for i, step in enumerate(top["next_steps"], 1):  # type: ignore[index]
        lines.append(f"{i}. {step}")

    other = [m for m in result["matches"] if m is not top]  # type: ignore[index]
    if other:
        lines.extend(["", "Other matched categories:"])
        for item in other:
            lines.append(f"- {item['category']} ({item['confidence']})")

    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Classify Solana transaction logs.")
    parser.add_argument("path", nargs="?", help="Log file path. Reads stdin when omitted.")
    parser.add_argument("--json", action="store_true", help="Emit JSON instead of Markdown.")
    args = parser.parse_args()

    text = read_input(args.path)
    result = classify(text)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(render_markdown(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
