# Testing and release limitations

Use Docker Compose locally to test sign up, sign in, logout, private profile, trade request submissions, pending pool creation, privacy of member details, withdrawal and navigation.

## Commands

```powershell
docker compose up --build -d
docker compose ps
docker compose logs --tail=80 backend
python scripts/check_navigation.py
cd backend
python -m pytest -q tests
cd ..
cd frontend
npm.cmd install
npm.cmd run typecheck
npm.cmd run build
```

## Acceptance tests

- [ ] All three Docker services start and frontend homepage loads at localhost:3000.
- [ ] Public catalogue shows original product photography across sectors and nested products.
- [ ] Mobile navigation operates at widths 360, 390, 768, 1280.
- [ ] No old `/demo` simulator route is available.
- [ ] Embedded `/how-it-works/video` MP4 plays with controls and captions in the page.
- [ ] Register an account, log out, log in again and inspect the owner-only dashboard.
- [ ] Submit a trade request with valid funding preference; it remains awaiting eligibility review.
- [ ] Propose a pool; it is PENDING_REVIEW and cannot be seen by another account.
- [ ] Public pool list is empty until a vetted operator intentionally opens an approved opportunity.
- [ ] Account owner can cancel a pending proposal and withdraw a pending membership without an invented charge.
- [ ] Backend tests, Alembic migrations, frontend typecheck, production build and navigation checks pass.

## Not yet covered

Email verification, KYB, credit approval, payment integration, contractual supplier orders, real tracking, rate limiting, vulnerability review, formal data privacy consent and account recovery. The current application is a controlled evaluation release, **not** banking-grade live production.
