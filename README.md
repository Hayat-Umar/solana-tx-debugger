# Solana Tx Debugger Skill

A lean agent skill for diagnosing failed Solana transactions from logs, simulation output, wallet errors, Anchor errors, and custom program errors.

The goal is simple: help a builder move from "transaction failed" to a clear root-cause hypothesis, a minimal fix plan, and a safe verification path without signing or broadcasting anything.

## Why this stands out

Solana builders repeatedly lose time on the same failure loop:

- a wallet says "simulation failed"
- Anchor returns a custom error
- a CPI fails inside another program
- a swap fails because of slippage, token accounts, compute budget, blockhash, or address lookup tables
- local tests fail with logs that hide the real failing instruction

This skill gives the coding agent a structured diagnostic workflow, a compact error-pattern map, and a deterministic offline classifier for pasted logs. It is small enough to merge as a submodule, but useful enough to reach for during normal Solana development.

## What is included

```text
solana-tx-debugger/
+-- README.md
+-- LICENSE
+-- install.sh
+-- agents/
|   +-- tx-debugger.md
+-- commands/
|   +-- debug-tx.md
|   +-- explain-logs.md
|   +-- wallet-error-review.md
+-- rules/
|   +-- read-only-debugging.md
+-- skill/
|   +-- SKILL.md
|   +-- references/
|   |   +-- diagnosis-playbook.md
|   |   +-- error-patterns.md
|   |   +-- examples.md
|   |   +-- output-format.md
|   |   +-- safe-debugging.md
|   +-- scripts/
|       +-- classify_solana_error.py
+-- tests/
    +-- fixtures/
    +-- test_skill.py
```

## Install

From this directory:

```bash
./install.sh
```

By default this installs the skill into `~/.claude/skills/solana-tx-debugger` and copies the optional commands, agent, and rule into `~/.claude/`. You can target another agent config directory:

```bash
./install.sh ~/.codex
./install.sh ./.agents
```

The installer uses only `mkdir` and `cp`. No network calls, no dependencies, no postinstall scripts.

## Usage

Ask the agent things like:

```text
Use solana-tx-debugger to explain why this Anchor test transaction failed.
```

```text
/explain-logs
Program log: AnchorError caused by account: vault. Error Code: ConstraintSeeds...
```

```text
/debug-tx 5Pj5fCupXLUePYn18Jk... on devnet. Stay read-only.
```

The bundled classifier can be run directly:

```bash
python skill/scripts/classify_solana_error.py tests/fixtures/anchor_constraint.log
```

## Output contract

Every diagnosis should return:

- Verdict
- Evidence
- Likely cause with confidence
- Minimal fix plan
- Verification steps
- Risk notes
- Missing evidence, if any

## Safety model

This skill is read-only by default. It must not request private keys, seed phrases, wallet exports, or signing authority. It must not sign, send, retry, or broadcast transactions. It may recommend read-only RPC, explorer, CLI, or local-test inspection when the user has approved that context.

## Tests

```bash
python tests/test_skill.py
python skill/scripts/classify_solana_error.py tests/fixtures/compute_budget.log
```

## Fit with Solana AI Kit

The package follows the Solana AI Kit add-on shape:

- `skill/SKILL.md` is the progressive entry point.
- Deeper material lives in focused `skill/references/*.md` files.
- Optional `commands/`, `agents/`, and `rules/` are included but not required.
- The package is MIT licensed and safe to submodule.

Closest competing surface: the AI Kit has a `/debug-user-tx` workflow and broad Solana/security skills. This skill is narrower: it specializes in transaction failure diagnosis, pasted logs, wallet errors, and actionable fix plans.
