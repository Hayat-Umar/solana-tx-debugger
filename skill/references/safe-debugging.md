# Safe Debugging

Solana transaction debugging can drift into dangerous territory quickly. Keep the workflow read-only unless the user explicitly asks to implement code changes in a local project.

## Never Ask For

- private keys
- seed phrases
- wallet export files
- raw signing authority
- production RPC credentials
- custody dashboard credentials
- user PII unless it is strictly necessary and already redacted

## Never Do By Default

- sign a transaction
- broadcast or retry a transaction
- transfer funds
- close accounts
- change authorities
- rotate keys
- raise slippage for a user without explaining risk
- disable preflight as a first fix

## Safe Actions

- parse pasted logs
- inspect local source files
- inspect IDL files
- run local tests
- run local simulations
- read transaction metadata through an explorer or read-only RPC when approved
- explain wallet/browser console errors
- suggest code or account fixes

## Production Escalation

Tell the user to pause and get a second review when:

- mainnet funds are at risk
- authority, mint, freeze, upgrade, or multisig settings are involved
- a failed transaction is part of an exploit, liquidation, oracle issue, or incident response
- the proposed fix changes slippage, route selection, token custody, or signer authority

