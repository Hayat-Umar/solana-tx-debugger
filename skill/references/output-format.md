# Output Format

Use this compact format for every diagnosis.

## Template

```markdown
## Verdict
One-sentence diagnosis.

## Evidence
- Signal: quote the exact log or error line.
- Failing instruction: outer instruction and inner CPI program, if known.
- Cluster/source: localnet, devnet, mainnet, simulation, test, wallet, or unknown.

## Likely Cause
Confidence: HIGH | MEDIUM | LOW

Explain the cause in plain language. Include the custom error number, Anchor error code, account name, token mint, or program id when available.

## Minimal Fix
1. First change to try.
2. Second change only if needed.

## Verify
1. Read-only or local verification command.
2. Expected success signal.

## Risk Notes
- Anything that could affect funds, authority, user balances, or production behavior.
- Anything that requires counsel/security review, if applicable.

## Missing Evidence
- List only evidence that would materially change the diagnosis.
```

## Confidence Labels

- `HIGH`: exact error pattern plus source, IDL, or account context confirms it.
- `MEDIUM`: exact error pattern is present but source/account context is incomplete.
- `LOW`: symptoms suggest a category but the logs do not expose the failing instruction.

## Style

- Be terse.
- Quote only the decisive log lines.
- Do not bury the verdict.
- Do not include private-key or signing instructions.
- When there are multiple hypotheses, rank them and name the evidence needed to decide.

