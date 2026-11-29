# AgentAssure

Reference controls and portable evidence for reviewing consequential agent actions.

**Local prototype. Synthetic payments only. No insurer endorsement, production certification or premium prediction.**

AgentAssure connects an approved intent to a durable obligation record. It checks current authority, reserves exposure before simulated dispatch and retains unknown outcomes across restarts. A redacted review pack separates locally checked records from unverified identity and provider assertions.

## Run (Python 3.11+; no third-party runtime dependencies)

```sh
python3 -m unittest discover -s tests -v
python3 demo.py
python3 multi_agent_demo.py
python3 -m http.server 8000
```
Open http://localhost:8000 for the static demonstration, or use the GitHub Pages deployment when enabled: https://agentzeta.github.io/agent-assure/. The trace uses synthetic data; it does not call the engine from the browser.

56 tests cover currency binding, expiry, changed intent, exact fencing, duplicate intent, concurrent capacity, restart, reconciliation after revocation, repeated/contradictory receipts and redacted evidence.

## Service
Set distinct AA_ADMIN_TOKEN and AA_AGENT_TOKEN environment variables and run `python3 -m agentassure.server`. It binds to loopback only. Admin creates mandates/approvals and supplies reconciliation observations. Agent dispatch requires its separate token. These shared local roles are not per-tenant production identities. See docs/API.md.

## Evidence for whom?
The initial research customer is a broker or enterprise risk team preparing an agent-control review. Insurer adoption and willingness to pay remain unvalidated. Export via `agentassure.evidence.export_pack(engine)`. No coverage, actuarial rating or independent certification is produced.

## Limits
SQLite provides local serialized reservations, not distributed exactly-once delivery. The adapter is simulated. Runtime version is declared, not remotely attested. Local hash consistency does not prove completeness, origin, non-bypass or resistance to a full privileged rewrite. Receipts are assertions by a trusted local operator. A failed observation must mean definitive failure, not a temporary missing response. Direct access to payment tools bypasses this prototype. The HTTP server is for localhost demonstrations, not deployment.

Fresh database required for version 0.3. No automatic migration from previous prototypes. Do not reuse production data. Public documentation intentionally excludes internal grant and patent research.

## Evidence packet
Run `python3 packet_demo.py` for the v0.3 packet separating authorization from loss, causation, liability and policy response. See docs/EVIDENCE_PACKET.md.


## Live walkthrough and presentation

- `docs/index.html` is a dependency-free browser simulation of the engine rules. It is not the Python engine and moves no money.
- `DEMO_SCRIPT.md` gives the 11-step talk track and honest Q&A.
- `presentation/AgentAssure_INSEAD_2027.pptx` is an editable application deck.
- `docs/AGENTGUARD_REVIEW.md` compares the public NEAR AgentGuard project and separates implemented controls from roadmap ideas.

## Current implementation boundary

The stack is Python 3.11+, SQLite, the Python standard library and `unittest`; the live walkthrough is static HTML/JavaScript. There are 56 passing local tests as of 29 November 2026. Two customer hypotheses remain unvalidated: finance/payment operators piloting agents, and broker or enterprise-risk teams preparing agent-control reviews. Insurer adoption remains unvalidated.

## Governed runtime controls

`agentassure.controls.GovernedEngine` adds credential-handle isolation, per-action and rolling limits, independent checkpoints, expiring deny entries with appeal, delayed limit relaxation, immediate tightening and aggregate manager/worker capacity. See `docs/RUNTIME_CONTROLS.md`. These are local reference controls, not proof of non-bypass or production security.


## Architecture and trust boundary

```text
proposal → canonical intent → authority checks → capacity reservation → adapter dispatch
                                      ↓                         ↓
                               evidence event          UNKNOWN remains reserved
                                                                ↓
                                                    verified reconciliation
```

The proposing agent does not decide whether it is authorised. The gateway evaluates the mandate, exact approval binding, declared runtime version, policy epoch, fence, limits and deny entries before simulated dispatch. The record distinguishes:

- **authorisation evidence** — what action was permitted under which mandate;
- **operation evidence** — what was dispatched and which provider operation identifier was returned;
- **outcome evidence** — whether a trusted observation resolved the operation;
- **review gaps** — identity assurance, provider authenticity, loss, causation, liability and policy response that this prototype does not determine.

## Repository map

| Path | Purpose |
|---|---|
| `agentassure/` | mandate, approval, reservation, dispatch, reconciliation and evidence logic |
| `adapters/` | simulated external-effect adapter boundary |
| `tests/` | 56 automated tests covering state and failure cases |
| `docs/API.md` | localhost demonstration API |
| `docs/EVIDENCE_PACKET.md` | review-packet schema and claim boundaries |
| `docs/RUNTIME_CONTROLS.md` | caps, deny entries, checkpoints and manager/worker controls |
| `docs/AGENTGUARD_REVIEW.md` | public comparison and design rationale |
| `docs/index.html` | static guided walkthrough; no engine connection |
| `presentation/` | editable public venture presentation |

## State and failure semantics

An external response is never interpreted as success merely because dispatch was attempted. A dispatched operation begins as `UNKNOWN`; its exposure remains reserved until an accepted observation establishes a terminal state. Retries with the same logical operation identifier return the existing operation. A materially identical intent under a new operation identifier is blocked after dispatch. Rotation advances the dispatch fence while preserving the ability to reconcile an already-created obligation.

## Evaluation contract

A contribution that changes authority or outcome handling should include a test showing the permitted path and the corresponding denied or unresolved path. Evidence exports must label the source of every observation and must not upgrade declared identity, local hash consistency or operator assertions into independent attestation.

## Intended integrations

The reference boundary can sit in front of payment, procurement, messaging or record-changing tools. A real integration must supply its own identity system, credential isolation, provider-specific idempotency semantics, signed or independently verifiable observations, distributed concurrency control, retention policy and security review.

## Contact

Arifa Khan · frontierstack@proton.me


## Public repository boundary

This repository is the stable public application and evaluation surface used for external review. It contains a static demonstration, disclosed reference behaviour, black-box scenarios, limitations and reproducible tests. Production adapters, attestation experiments, unpublished protocol mechanisms, patent-support material and internal strategy are maintained separately.

The public demo distinguishes authorization evidence from insurance or incident conclusions. It can record whether an action matched a mandate and what outcome was observed; it does not determine loss, causation, liability or coverage.

- **Live demonstration:** https://agentzeta.github.io/agent-assure/
- **Contact:** frontierstack@proton.me
