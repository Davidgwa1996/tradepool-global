# Optional engineering review agent — bounded scope

This is a copy-ready brief for a VS Code coding assistant (e.g., an approved GitHub Copilot configuration). It does **not** install or grant an autonomous agent access to partner bank systems.

> Review this TradePool concept repository in a NEW GIT BRANCH. Run the backend tests, Alembic migration check, frontend `npm run typecheck`, `npm run build`, and the route checker. First report reproducible errors with file paths and test output. Propose the smallest safe corrections. You MAY automatically apply mechanical formatting and fixes to static UI/type errors within the review branch. Add a regression test before fixing any backend state transition. You MUST NOT write real partner bank credentials, real account data, simulate real loan approvals, change banking/refund logic without explicit human signoff, disable privacy gates, remove demo disclaimers, delete migrations or merge into main. If a dependency or network is unavailable, report the blocked verification honestly. After changes re-run the entire suite, compare the git diff, and produce a concise verification report, listing tests executed and limitations remaining. Ask the engineering owner to review before merge.

## Safe tool mode

- `python scripts/doctor.py` — read-only tests, syntax checks, Docker config where present.
- `python scripts/doctor.py --full` — also run frontend production build after dependencies installed.
- `python scripts/doctor.py --fix-safe` — invoke installed formatter tools only, and review resulting git diff.
- `python scripts/check_navigation.py` — static link review.
- `git diff --check` — whitespace/conflict check.

## Prohibited unattended modifications

Real banking adapter activation, real customer-data collection, payment beneficiary changes, legal counterparty assignments, contract pricing/fees, `DEMO_MODE` safety gate, public staff authentication, transfer/refund state machines and production dependency upgrades need independent code and security review.
