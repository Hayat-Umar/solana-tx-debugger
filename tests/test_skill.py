#!/usr/bin/env python3
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def assert_exists(path: str) -> None:
    target = ROOT / path
    assert target.exists(), f"missing {path}"


def test_required_files() -> None:
    for path in [
        "README.md",
        "LICENSE",
        "install.sh",
        "skill/SKILL.md",
        "skill/references/diagnosis-playbook.md",
        "skill/references/error-patterns.md",
        "skill/references/output-format.md",
        "skill/references/safe-debugging.md",
        "skill/scripts/classify_solana_error.py",
        "commands/debug-tx.md",
        "commands/explain-logs.md",
        "commands/wallet-error-review.md",
        "agents/tx-debugger.md",
        "rules/read-only-debugging.md",
    ]:
        assert_exists(path)


def test_frontmatter() -> None:
    text = (ROOT / "skill/SKILL.md").read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---", text, re.S)
    assert match, "missing frontmatter"
    frontmatter = match.group(1)
    assert "name: solana-tx-debugger" in frontmatter
    assert "description:" in frontmatter
    assert "license: MIT" in frontmatter


def test_internal_links_exist() -> None:
    for md in ROOT.rglob("*.md"):
        text = md.read_text(encoding="utf-8")
        for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", text):
            if "://" in target or target.startswith("#"):
                continue
            clean = target.split("#", 1)[0]
            if not clean:
                continue
            resolved = (md.parent / clean).resolve()
            assert resolved.exists(), f"{md.relative_to(ROOT)} links missing {target}"


def run_classifier(fixture: str) -> dict[str, object]:
    script = ROOT / "skill/scripts/classify_solana_error.py"
    proc = subprocess.run(
        [sys.executable, str(script), str(ROOT / fixture), "--json"],
        check=True,
        text=True,
        capture_output=True,
    )
    return json.loads(proc.stdout)


def test_classifier_anchor_constraint() -> None:
    data = run_classifier("tests/fixtures/anchor_constraint.log")
    top = data["top_match"]
    assert top
    assert top["id"] == "constraint-seeds"
    assert data["custom_errors"][0]["decimal"] == 2006


def test_classifier_compute_budget() -> None:
    data = run_classifier("tests/fixtures/compute_budget.log")
    top = data["top_match"]
    assert top
    assert top["id"] == "compute-budget"


def test_classifier_expired_blockhash() -> None:
    data = run_classifier("tests/fixtures/wallet_expiry.log")
    top = data["top_match"]
    assert top
    assert top["id"] == "expired-blockhash"


def main() -> int:
    tests = [
        test_required_files,
        test_frontmatter,
        test_internal_links_exist,
        test_classifier_anchor_constraint,
        test_classifier_compute_budget,
        test_classifier_expired_blockhash,
    ]
    for test in tests:
        test()
        print(f"ok - {test.__name__}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

