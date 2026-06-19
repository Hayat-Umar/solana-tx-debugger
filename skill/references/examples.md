# Examples

## Anchor ConstraintSeeds

Input:

```text
Program log: AnchorError caused by account: vault.
Program log: Error Code: ConstraintSeeds. Error Number: 2006.
Program log: Error Message: A seeds constraint was violated.
Program 9xQeWvG816bUx9EP... failed: custom program error: 0x7d6
```

Good diagnosis:

```markdown
## Verdict
The `vault` account is not the PDA Anchor expected for this instruction.

## Evidence
- `AnchorError caused by account: vault`
- `Error Code: ConstraintSeeds`
- `custom program error: 0x7d6` equals decimal `2006`, which matches the Anchor constraint error number shown in the logs.

## Likely Cause
Confidence: HIGH

The client and program are deriving `vault` with different seeds, bump, or program id.

## Minimal Fix
1. Compare the program's `seeds = [...]` expression with the client `findProgramAddressSync` call byte-for-byte.
2. Ensure the bump passed to the instruction comes from the same derivation.

## Verify
Run the failing Anchor test again and expect the instruction to pass the account validation phase.
```

## Compute Budget

Input:

```text
Program log: Instruction: Rebalance
Program 4Nd1m... consumed 200000 of 200000 compute units
Program 4Nd1m... failed: Computational budget exceeded
```

Good diagnosis:

```markdown
## Verdict
The transaction reached the compute-unit limit inside `Rebalance`.

## Likely Cause
Confidence: HIGH

The instruction is too expensive for the current CU limit, likely because it performs multiple CPIs or loops over position/account data.

## Minimal Fix
1. Profile which branch consumes the CUs.
2. Remove avoidable work or split the flow.
3. Add a compute budget instruction only after profiling confirms the instruction is otherwise correct.
```

## Wallet Blockhash Expiry

Input:

```text
TransactionExpiredBlockheightExceededError: Signature expired: block height exceeded.
```

Good diagnosis:

```markdown
## Verdict
The transaction was signed or submitted after its recent blockhash expired.

## Minimal Fix
Rebuild the transaction with a fresh blockhash immediately before requesting the wallet signature. Do not reuse serialized transactions after user approval delays.
```

