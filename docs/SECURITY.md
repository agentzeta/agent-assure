# Trust boundary

Trusted: local OS, SQLite database and administrator. Agent callers possess only the agent API credential. This is an integration reference, not a sandbox or audited service. A process with database/admin access can rewrite records. The local chain lacks an external checkpoint. Runtime identity is declared. No funds move.

Approvals expire, currency is mandate-bound, fencing values must match exactly, unresolved outcomes remain reserved, and reconciliation may continue after revocation. A terminal observation cannot change silently. Confirmed spending continues consuming the lifetime mandate cap.

An approval nonce represents an economic obligation only if the trusted application defines it consistently. Changing that nonce can authorize a different obligation. Production integrations must assign invoice/obligation identity independently of the proposing agent.

Before production: authenticate provider status; define terminal and reversal semantics; isolate credentials and network egress; use per-tenant role identities; test crash points; add outbox recovery, independent checkpoints, rate limits, backup/restore and a security review. The built-in HTTP server is localhost-only and unsuitable for Internet exposure.
