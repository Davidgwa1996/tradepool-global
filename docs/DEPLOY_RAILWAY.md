# Railway controlled-preview deployment

**Not authorised for unrestricted live trade or any partner bank banking operations.** Deploy as a controlled beta once the frontend npm build, security review, account policies and privacy documentation have been completed.

1. Open the project in VS Code, run `docker compose up -d --build` and test registration, login, saved trade requests, proposed pools and the embedded video.
2. Push the source to a **private** GitHub repository without `.env`, payment credentials, exported databases or user data.
3. In Railway, create one project and add **PostgreSQL**. Configure a backup policy and use a private connection.
4. Add backend from the monorepo and set root directory `/backend`; Dockerfile is included. Environment variable `DATABASE_URL` must reference Railway Postgres; don't add `ALLOW_BETA_SIGNUPS=true` for unrestricted public access. Set `CORS_ORIGINS` to the frontend origin as required. Default `ALLOW_POOL_PUBLICATION=false`.
5. Add frontend from the same monorepo with root `/frontend` and Dockerfile. Set `API_BASE_URL` to the internal FastAPI address (for a service named `backend`, this may be `http://backend.railway.internal:8000`) and `TP_COOKIE_SECURE=true` on HTTPS.
6. Enable the frontend's HTTPS domain. Keep the backend on private networking unless an explicitly approved reason requires a public address.
7. Verify `/health`, `/catalogue`, `/signup` (disabled if beta not enabled), `/login`, `/pools`, `/pools/new` and the video. Require the GitHub CI test and build workflow to pass.
8. Before any real user data collection, implement email verification, password reset/MFA, KYB, data subject access/deletion/retention controls, privacy notices, rate limits, abuse monitoring, backups, auditing, security review and incident response.
9. Never enable real money processing or claim bank-backed guarantees without a contracted bank integration, compliance clearance and independent testing.

The app's database migrations run automatically in the backend Docker image. The upgrade migration removes old demonstration tables; take a PostgreSQL backup before updating the existing installation. See `README.md`.

References: https://docs.railway.com/guides/deploying-a-monorepo , https://docs.railway.com/databases/postgresql .
