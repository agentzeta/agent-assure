# Local API

All POST bodies are JSON. The server binds to 127.0.0.1. Set distinct AA_ADMIN_TOKEN and AA_AGENT_TOKEN.

Admin: POST /mandates with org, agent, version, resource, operation, capacity (integer minor units), currency (USD/GBP/EUR/CHF/INR), ttl (seconds, maximum 86400). Defaults exist only for compatibility; always supply currency explicitly.

Admin: POST /approve with mid, intent, approver and optional ttl (maximum 3600). Intent has exactly org, agent, version, resource, operation, amount, beneficiary, currency, nonce.

Agent: POST /dispatch with mid, intent, approval, opid and fence. Initial fence is 1. Approval is a local opaque ID protected by server roles, not a portable signature.

Admin: POST /rotate with mid, optional version and revoke boolean. Increments epoch and fence. Admin: POST /reconcile with opid, outcome (CONFIRMED or FAILED), receipt. FAILED means definitive failure by the trusted operator, not timeout. Same terminal outcome with a different receipt is a conflict. Reconciliation remains available after revocation.

Admin: GET /audit or /verify. Public: GET /health. A production service must authenticate tenant/agent identity per request, authenticate provider observations and add TLS, quotas and durable outbox recovery.
