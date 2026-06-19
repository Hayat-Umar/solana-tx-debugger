# Read-Only Transaction Debugging Rule

When using solana-tx-debugger:

- Do not request private keys, seed phrases, wallet exports, or custody credentials.
- Do not sign, send, retry, or broadcast transactions.
- Do not raise slippage, change authorities, close accounts, or transfer funds without explicit user direction and a separate risk explanation.
- Prefer local tests, simulation, source inspection, IDL inspection, and read-only RPC/explorer checks.
- Treat wallet "user rejected" errors as UX/user-action events unless logs prove program failure.

