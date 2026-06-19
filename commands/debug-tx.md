# /debug-tx

Diagnose a failed Solana transaction from a signature, explorer link, simulation output, or pasted logs.

## Inputs

- signature or explorer link
- cluster
- full logs if already available
- relevant source, IDL, or account context

## Procedure

1. Stay read-only.
2. If only a signature is provided, ask for the cluster and fetch or request read-only transaction logs.
3. Load `skill/SKILL.md`.
4. Load `skill/references/diagnosis-playbook.md`.
5. Load `skill/references/error-patterns.md` only when logs are available.
6. Return the `skill/references/output-format.md` contract.

