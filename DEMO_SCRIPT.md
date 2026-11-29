# Agent-Assure live demo: setup, script and Q&A

## Setup (5 minutes before)
1. Open `index.html` in a browser (double-click works; no server needed). Click **Start over**.
2. In a terminal, in the repo: `python3 -m unittest discover -s tests` (expect `Ran 44 tests ... OK`), then `python3 demo.py`. Keep the output visible.
3. Have github.com/agentzeta/agent-assure open in a tab.
Fallback if anything fails: the page works offline; narrate the steps and show TEST_RESULTS.txt from the repo.

## Framing line (say this first, 15 seconds)
"This page is a browser simulation of the rules in my Python engine. It moves no money. The real engine and its 44 tests are in the repository, and I will run those too."

## Three-minute script (press **Run this step** at each point)
| Step | Say | What the audience sees |
|---|---|---|
| 1 Set the limits | "An agent has permission to pay up to 10,000 dollars, as version v1 of its code." | Mandate table: capacity 10,000, reserved 0 |
| 2 Approve | "A person approves one exact payment: vendor-acme, 6,000. The agent cannot approve itself." | ALLOWED, approval recorded |
| 3 Attack | "Now the agent tries a different payee. The approval covers the exact action, so it is refused." | BLOCKED: invalid approval |
| 4 Send | "The approved payment goes out. Capacity is reserved first, and the outcome is unknown until a verified receipt exists." | Reserved 6,000, available 4,000 |
| 5 Retry | "The response is lost, the agent restarts and retries. The same operation comes back. No second payment, no second reservation." | Reserved still 6,000 |
| 6 Duplicate | "Same invoice under a new operation id is refused." | BLOCKED: intent already dispatched |
| 7 Code change | "The agent's code changes. Version, epoch and fence advance, and a payment from the old version is refused." | BLOCKED: binding mismatch: version |
| 8 Revoke | "Authority is withdrawn. New payments are refused." | BLOCKED: inactive mandate |
| 9 Resolve | "An operator supplies a verified receipt. The unknown becomes confirmed, even after revocation, because it already happened." | Spent 6,000, reserved 0 |
| 10 Verify | "Every event is hash-chained. The record verifies." | VERIFIED badge |
| 11 Tamper | "Edit one past entry and verification fails." | BROKEN badge |

Close (20 seconds): "That is the prototype. What I do not know is whether anyone will pay for it, which is why I am applying: I want to test it against real payment workflows."

## Then show the real engine (60 seconds)
Terminal: the 44 passing tests and `python3 demo.py` output: "Changed beneficiary: BLOCKED", "Unknown outcome: reservation retained", "Restart retry: same operation". Say: "Same behaviour, with persistence in SQLite, so the unknown outcome survives a restart."

## Honest limits to say out loud
Simulated payment provider. Real money is never moved. The running version is declared, not remotely attested. SQLite gives local serialised reservations, not distributed exactly-once delivery. Hash chaining detects edits, not a full rewrite by a privileged user. No customer, no production use.

## Likely questions
- **"Why not just use idempotency keys and approval workflows?"** "They solve parts. My hypothesis is that agents add a case they do not cover: the code that acts can change after approval, and authority can change mid-flight. I need to learn from operators whether existing controls already suffice."
- **"Who pays?"** "Unknown. Two hypotheses: finance and payments teams piloting agents, and risk teams who need evidence for agent-control reviews. The Sprint is how I test that."
- **"Is the version check real?"** "The version is declared in this prototype. Real attestation is the hard part and is not built."
- **"Is it secure?"** "It is not a security product. 44 tests are not an audit."
- **"What would make you stop?"** "If fewer than three of ten operators describe a recent costly failure, or their existing controls already catch these cases."

## Do not say
"Production ready", "secure", "insurer approved", "prevents fraud", "customers", or anything about revenue. Do not claim the browser page is the product.

## Hosting the page
Upload `index.html` alone to any static host (Namecheap `public_html/demo/`, GitHub Pages, Netlify). It has no external dependencies.
