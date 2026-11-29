# AgentGuard comparison and roadmap

Reviewed 29 November 2026 from the public NEAR Builders catalogue and `zaxcoraider/AgentGuard`. AgentGuard describes a NEAR testnet vault with no unrestricted agent key: the agent can request a payment, while the contract checks caps, an allowlist and a shared scam registry. It is MIT licensed and unaudited.

## What AgentAssure should learn

| Mechanism | AgentGuard | AgentAssure v0.3 | Decision |
|---|---|---|---|
| Key confinement | Function-call-only request path | Local gateway; direct provider bypass remains possible | P0: adapter credential isolation |
| Per-payment and period caps | Contract-enforced | Lifetime mandate capacity | P0: per-action and rolling-window policies |
| Payee controls | Allowlist and shared scam registry | Exact beneficiary binding after approval | P1: scoped allow/deny registry with provenance and appeal |
| Policy immutability | Rules may be locked | Epoch/fence rotation | Preserve revocability; add optional change delay, never irreversible lock by default |
| Evidence | On-chain events | Local hash chain and evidence packet | P0: independent checkpoints and provider receipts |
| Unknown outcomes | Not the catalogue's main emphasis | Reservation and reconciliation are core | Retain as AgentAssure differentiation |

A shared blacklist is not a fact oracle. Every entry needs source, scope, reason code, effective time, expiry, reviewer, dispute state and false-positive handling. Never auto-block solely from an unauthenticated community report.

Sources: https://nearbuilders.org/projects/project/agentguard and https://github.com/zaxcoraider/AgentGuard. No code was copied.
