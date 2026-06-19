# Diagnosis Playbook

## When The User Provides Only A Signature

1. Ask for cluster if it is not obvious.
2. Stay read-only. If tools are available, fetch transaction details or ask for pasted explorer logs.
3. Identify:
   - transaction status
   - failing instruction index
   - failing program id
   - full log messages
   - account keys and signer/writable flags if relevant
4. If logs are missing, ask for simulation output or a reproduced local test.

## When The User Provides Logs

1. Read from the bottom upward to find the first `failed` line.
2. Walk upward through nested `invoke` lines to identify CPI depth.
3. Quote only decisive lines.
4. Classify using `error-patterns.md`.
5. If a custom error appears, map it through source or IDL before naming it.

## Anchor Test Failures

Check in this order:

1. `declare_id!` matches deployed/local program id.
2. Anchor account order matches instruction context.
3. PDA seeds use the same bytes, order, bump, and program id on client and program.
4. Signer and writable flags are present in the transaction builder.
5. Token accounts use the expected token program, mint, owner, and authority.
6. The test resets local validator state or uses unique seeds where needed.

## CPI Failures

1. Identify the inner program that emitted the error.
2. Separate outer-program account constraints from inner-program account expectations.
3. Verify CPI account metas and signer seeds.
4. For token CPIs, verify mint, source, destination, authority, decimals, Token vs Token-2022, and ATA derivation.
5. For swap/DeFi CPIs, verify quote freshness, slippage, route accounts, tick arrays/bin arrays, oracle accounts, and remaining accounts.

## Wallet And Frontend Failures

1. Separate wallet rejection from simulation failure.
2. Check transaction version support and `maxSupportedTransactionVersion`.
3. Check blockhash freshness. If signing is delayed, rebuild before signing.
4. Check that message bytes are not mutated after the wallet signs.
5. If a transaction uses ALTs, ensure the wallet and RPC both support versioned transactions and the ALT exists on the same cluster.

## Compute Failures

1. Do not jump straight to a higher compute budget.
2. Locate the expensive instruction or CPI.
3. Check loops over accounts, vector reallocations, repeated serialization, logging, and account deserialization.
4. Profile with local tests or simulation logs.
5. Raise CU limit only after confirming the transaction is otherwise correct.

## Delivering The Fix

Prefer this shape:

- one likely cause
- one minimal code/account/config change
- one verification command or simulation
- one risk note

If multiple causes remain plausible, list a ranked differential diagnosis.

