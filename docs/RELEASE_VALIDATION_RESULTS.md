# TradePool Global — Motion and QA release evidence

**Release:** 11 October 2026 — `tradepool-motion-qa-20261011`

## Verified in this build workspace

| Check | Result | Evidence |
|---|---|---|
| Backend automated tests | **20 passed** | `PYTHONPATH=backend python -m pytest -q backend/tests/test_marketplace.py` |
| Frontend syntax scan | **60 TS/TSX files, zero parsing errors** | Global TypeScript parser over `frontend/src`; **not** Next.js build/typecheck |
| Internal static links | **63 links, no unresolved static page targets** | `python scripts/check_navigation.py` |
| SQLAlchemy/Alembic schema drift | **No outstanding upgrade operations** | Fresh SQLite migrations to `cb20261011c` followed by `alembic check` |
| Local API ↔ database integration | **Passed** | Temporary local FastAPI with SQLite: signup, token auth, private pool, new trade interest, matching, logout |
| Local bounded read-only concurrency test | **90 requests, 6 workers, zero failures** | Temporary local SQLite FastAPI; measured median 9.2ms, p95 72.2ms. **Not representative of Railway/Postgres** |
| Patch ZIP & SHA-256 | **Verified** | Every patched file rehashed against `patch-manifest.json` |
| Full-source ZIP | **Integrity verified** | ZIP contents extracted and tested; no malformed archive entry |

## NOT run or NOT proved here

- `npm install` could not reach the npm registry (DNS `EAI_AGAIN`); therefore **Next.js production build and full typecheck are NOT verified**.
- Actual Chromium/Firefox/WebKit browser UI tests are NOT completed. The new test runner must be executed against your running site; inspect its screenshots.
- Real PostgreSQL Docker-based dump/restore, recovery time, high concurrency, and data-recovery drill are NOT completed here. PowerShell scripts are provided for your Windows environment.
- Installer PowerShell execution and rollback were not performed here because Windows PowerShell and your running Docker installation were unavailable.
- Railway staging deployment, failover, actual mobile devices, penetration testing, WCAG conformity, finance and trade integrations were NOT validated.

**Never publish a successful release/production claim based solely on this report.** Keep logs, test screenshots and measured restore timings for a senior engineer to sign off.
