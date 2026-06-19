# /wallet-error-review

Diagnose wallet, browser, and frontend transaction errors without assuming the program failed.

## Procedure

1. Separate user rejection, wallet compatibility, RPC/preflight, blockhash expiry, and on-chain program failure.
2. Ask for browser console text and simulation logs if the wallet summary is vague.
3. Check versioned transaction support, address lookup tables, blockhash freshness, and message mutation after signing.
4. Do not recommend disabling preflight as a first fix.
5. Return a developer fix plus a user-facing UX improvement when relevant.

