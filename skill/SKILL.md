---
name: solana-tx-debugger
description: Diagnose failed Solana transactions and confusing wallet, RPC, Anchor, custom program, compute-unit, account constraint, token-account, blockhash, priority-fee, versioned transaction, and address lookup table errors. Use when a user asks why a Solana transaction failed, pastes logs or simulation output, asks to explain a custom program error, debugs an Anchor test failure, reviews wallet error text, or wants a safe read-only fix plan without signing or broadcasting transactions.
license: MIT
---

# Solana Tx Debugger

Use this skill to turn failed Solana transaction evidence into a concise diagnosis and fix plan.

## Core Workflow

1. Stay read-only. Do not sign, send, retry, or broadcast transactions.
2. Capture evidence: cluster, transaction signature or explorer link, full logs, wallet error, program id, instruction name, relevant source or IDL, and whether this is localnet/devnet/mainnet.
3. Identify the failing instruction by reading logs from bottom to top until the first program failure and its parent CPI context are clear.
4. Classify the failure: Anchor constraint, custom program error, account or PDA mismatch, token account issue, compute budget, slippage/price movement, blockhash/expiry, priority fee, address lookup table, RPC/preflight, wallet compatibility, or unknown.
5. Map the error to source of truth. Prefer local source, IDL error tables, protocol official docs, or read-only transaction metadata over memory.
6. Produce the output contract from `references/output-format.md`.
7. Give the smallest safe verification path: unit test, simulation, local validator, devnet retry, or read-only explorer/RPC check.

## Evidence Checklist

Ask for only what is missing:

- transaction signature and cluster
- complete `simulateTransaction` or test logs
- wallet/browser console error text
- program id and instruction name
- Anchor IDL or `#[error_code]` enum when custom errors appear
- relevant account addresses, PDA seed code, token mint, ATA, lookup table address, or quote route
- whether the user changed blockhash, compute budget, priority fee, slippage, or accounts manually

Never request private keys, seed phrases, wallet exports, or signing authority.

## Progressive References

Load only what is needed:

- `references/error-patterns.md` - compact map of common Solana log patterns to likely causes.
- `references/diagnosis-playbook.md` - step-by-step procedures for logs, signatures, Anchor tests, CPI failures, and wallet errors.
- `references/output-format.md` - exact diagnosis template and confidence labels.
- `references/safe-debugging.md` - read-only boundaries, sensitive data handling, and escalation rules.
- `references/examples.md` - realistic examples of good diagnoses.

## Bundled Classifier

For pasted logs or saved log files, run the dependency-free helper:

```bash
python skill/scripts/classify_solana_error.py path/to/log.txt
```

It returns a quick category, matched signals, custom error numbers, likely cause, and next steps. Treat it as a first-pass triage, not a substitute for reading the full logs and source.

## Diagnosis Rules

- Preserve uncertainty. If evidence is weak, say what would confirm or falsify the hypothesis.
- Do not guess custom program error names without an IDL, source enum, or official error table.
- When an error comes from a CPI, identify both the outer instruction and the inner program that failed.
- When account constraints fail, inspect account order, PDA seeds, bump handling, owner, signer, mutability, and token authority.
- When the transaction is user-facing, include a wallet UX fix if the developer fix is not enough.
- Prefer one minimal fix over a pile of possible changes.

