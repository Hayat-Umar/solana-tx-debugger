# Error Patterns

Use this as a first-pass map. Always confirm against full logs and local source when possible.

| Signal | Likely category | First checks |
|---|---|---|
| `AnchorError caused by account` | Anchor account constraint | Account order, PDA seeds, bump, owner, signer, mutability, token authority |
| `Error Code: ConstraintSeeds` | PDA seed mismatch | Seed bytes, seed order, bump source, program id used for derivation |
| `Error Code: ConstraintOwner` | Wrong account owner | Program-owned vs system-owned vs token-program-owned account |
| `Error Code: ConstraintSigner` | Missing signer | Wallet adapter signer list, PDA signer seeds, multisig signer threshold |
| `Error Code: ConstraintMut` | Account not writable | Account metas, Anchor account attribute, frontend transaction builder |
| `custom program error: 0x...` | Program-specific error | Convert hex to decimal, then map through IDL or source `#[error_code]` |
| `Program failed to complete` plus high CU usage | Compute budget | CU logs, loops, account size, CPI count, compute budget instruction |
| `Computational budget exceeded` | Compute budget exceeded | Add profiling, reduce CPI/serialization, request higher CU only after profiling |
| `Blockhash not found` | Expired blockhash | Fetch fresh blockhash close to signing, avoid stale serialized transactions |
| `TransactionExpiredBlockheightExceededError` | Expired transaction | Rebuild transaction with fresh blockhash and resign |
| `insufficient funds for fee` | Fee payer lacks SOL | Fee payer balance, rent for new accounts, wrapped SOL handling |
| `Attempt to debit an account but found no record` | Missing or unfunded account | Fee payer/account existence, airdrop on devnet/localnet |
| `AccountNotFound` | Missing account | Cluster mismatch, PDA derivation, account creation race |
| `InvalidAccountData` | Wrong account layout | Token vs Token-2022, uninitialized account, wrong discriminator |
| `account discriminator mismatch` | Wrong Anchor account type | Account address, IDL/source drift, wrong program deployment |
| `DeclaredProgramIdMismatch` | Program id mismatch | Anchor.toml, lib.rs `declare_id!`, deployed program id |
| `invalid account owner` | Owner mismatch | Token program id, ATA derivation, system account passed as program account |
| `Associated address does not match seed derivation` | ATA derivation mismatch | Mint, owner, token program id, Token vs Token-2022 ATA program inputs |
| `TokenAccountNotFoundError` | Missing token account | Create ATA, use correct owner/mint/cluster, handle Token-2022 |
| `Slippage tolerance exceeded` | Price moved or route changed | Quote freshness, slippage, route, token decimals, pool liquidity |
| `0x1771` in a swap route | Possible protocol slippage/custom error | Do not name it without protocol error table; verify route/program ID |
| `AddressLookupTableNotFound` | Missing ALT | Cluster mismatch, deactivated/closed ALT, stale compiled transaction |
| `Transaction loads an address table account that doesn't exist` | ALT issue | Lookup table address, cluster, latest slot, transaction version |
| `unsupported transaction version` | Wallet/RPC compatibility | Versioned tx support, RPC max supported version, wallet adapter version |
| `Signature verification failed` | Signer mismatch | Message changed after signing, missing signer, wrong fee payer, partial signing order |
| `User rejected the request` | Wallet UX/user action | User declined; do not diagnose as program failure unless logs exist |
| HTTP `429` or `Too Many Requests` | RPC rate limit | RPC provider limits, retry policy, batching, paid endpoint |
| `Node is behind` | RPC freshness | Use healthier RPC, retry read-only confirmation, avoid stale blockhash |

## Custom Program Errors

When a log contains `custom program error: 0xNNN`:

1. Convert hex to decimal.
2. Identify the failing program id from the previous `Program ... failed` line.
3. If it is an Anchor program, compare against the IDL errors or source enum.
4. If it is a protocol CPI, use the protocol's official error table or source.
5. If no source table is available, report the number and category only.

