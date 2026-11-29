# Runtime controls extension

This reference extension adds conventional controls around the original exact-intent and UNKNOWN-outcome engine.

## Implemented

- **Credential reference isolation:** mandates refer to an enabled gateway credential handle; no bearer secret is stored in the mandate or supplied to the agent.
- **Single governed dispatch API:** `GovernedEngine.dispatch` applies checkpoint, deny, rolling-limit and shared-capacity checks before the base exact-intent gate.
- **Per-action and rolling-window limits:** a mandate can constrain both a single action and aggregate recent exposure.
- **Independent checkpoint:** a requester cannot approve its own action; the checkpoint has an explicit role and principal.
- **Governed deny entries:** entries have scope, reason, source, expiry, status, appeal and independent resolution.
- **Delayed relaxation:** limit increases need a separate approver and a 60-second to seven-day delay. Tightening is immediate.
- **Multi-agent authority group:** manager and worker mandates share one reserved/spent capacity, including concurrent attempts.
- **Reconciliation:** group exposure follows the original UNKNOWN/CONFIRMED/FAILED lifecycle.

Run `python3 multi_agent_demo.py` to see a manager reserve USD 6,000 and a worker's USD 5,000 request blocked by their shared USD 10,000 group limit.

## Boundaries

This is local SQLite reference code. A credential *handle* illustrates separation but does not prove that another integration path cannot reach a provider. Software identity remains declared. The deny registry is local, not a trusted common registry. A checkpoint is a role record, not proof that the named party is independent. Delayed changes use local time. None of these controls has been audited.
