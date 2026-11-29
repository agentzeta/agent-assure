# AgentGuard comparison and design rationale

Reviewed 29 November 2026 from the public NEAR Builders catalogue and `zaxcoraider/AgentGuard`. AgentGuard describes a NEAR testnet vault with no unrestricted agent key: the agent can request a payment, while the contract checks caps, an allowlist and a shared scam registry. It is MIT licensed and unaudited.

This document explains how the two public prototypes differ. It is not a security assessment, endorsement or claim of feature equivalence.

## Comparative control surface

| Mechanism | AgentGuard | AgentAssure v0.3 | AgentAssure design rationale |
|---|---|---|---|
| Key confinement | Function-call-only request path | Local gateway; direct provider bypass remains possible | Credentials should remain outside the proposing agent; production non-bypass is not implemented |
| Per-payment and period caps | Contract-enforced | Per-action, rolling and aggregate manager/worker limits | Limits supplement exact-intent approval and capacity reservation |
| Payee controls | Allowlist and shared scam registry | Exact beneficiary binding after approval; scoped deny entries | Registry entries require provenance, scope, expiry and appeal |
| Policy change | Rules may be locked | Epoch/fence rotation; immediate tightening; delayed relaxation | Preserve revocation and make risk-increasing changes observable |
| Evidence | On-chain events | Local hash chain, checkpoints and evidence packet | Separate local consistency from identity, provider and completeness claims |
| Unknown outcomes | Not the catalogue's main emphasis | Reservation and reconciliation are core | Do not turn a lost response into a fresh economic action |
| Multi-agent scope | Single requesting path described | Manager/worker aggregate capacity | Delegation must not multiply the parent's authority |

## Registry safety requirements

A shared blacklist is not a fact oracle. An interoperable registry entry should carry at least:

- source and authentication status;
- subject and scope;
- reason code and supporting reference;
- effective time and expiry;
- reviewer and review status;
- dispute or appeal state;
- supersession history; and
- the policy decision that consumed the entry.

AgentAssure's reference control treats deny entries as bounded policy inputs. It does not infer guilt, publish a public accusation or auto-block solely from an unauthenticated community report.

## What remains unproven

Neither public prototype should be treated as production assurance merely because a rule executes in code or on-chain. Relevant unanswered questions include credential bypass, administrator compromise, completeness of the event record, provider receipt authenticity, upgrade governance, false-positive handling and operational recovery.

Sources: https://nearbuilders.org/projects/project/agentguard and https://github.com/zaxcoraider/AgentGuard. No code was copied.
