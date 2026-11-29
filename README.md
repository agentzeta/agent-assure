# AgentAssure

Reference controls and portable evidence for reviewing consequential agent actions.

**Local prototype. Synthetic payments only. No insurer endorsement, production certification or premium prediction.**

AgentAssure connects an approved intent to a durable obligation record. It checks current authority, reserves exposure before simulated dispatch and retains unknown outcomes across restarts. A redacted review pack separates locally checked records from unverified identity and provider assertions.

## Run (Python 3.11+; no third-party runtime dependencies)

```sh
python3 -m unittest discover -s tests -v
python3 demo.py
python3 -m http.server 8000
```
Open http://localhost:8000 for the static demonstration. The trace uses synthetic data; it does not call the engine from the browser.

44 tests cover currency binding, expiry, changed intent, exact fencing, duplicate intent, concurrent capacity, restart, reconciliation after revocation, repeated/contradictory receipts and redacted evidence.

## Service
Set distinct AA_ADMIN_TOKEN and AA_AGENT_TOKEN environment variables and run `python3 -m agentassure.server`. It binds to loopback only. Admin creates mandates/approvals and supplies reconciliation observations. Agent dispatch requires its separate token. These shared local roles are not per-tenant production identities. See docs/API.md.

## Evidence for whom?
The initial research customer is a broker or enterprise risk team preparing an agent-control review. Insurer adoption and willingness to pay remain unvalidated. Export via `agentassure.evidence.export_pack(engine)`. No coverage, actuarial rating or independent certification is produced.

## Limits
SQLite provides local serialized reservations, not distributed exactly-once delivery. The adapter is simulated. Runtime version is declared, not remotely attested. Local hash consistency does not prove completeness, origin, non-bypass or resistance to a full privileged rewrite. Receipts are assertions by a trusted local operator. A failed observation must mean definitive failure, not a temporary missing response. Direct access to payment tools bypasses this prototype. The HTTP server is for localhost demonstrations, not deployment.

Fresh database required for version 0.3. No automatic migration from previous prototypes. Do not reuse production data. Public documentation intentionally excludes internal grant and patent research.

## Evidence packet
Run `python3 packet_demo.py` for the v0.3 packet separating authorization from loss, causation, liability and policy response. See docs/EVIDENCE_PACKET.md.
