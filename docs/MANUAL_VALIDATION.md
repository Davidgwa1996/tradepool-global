# Manual UI/browser acceptance tests

Run all locally before GitHub/Railway:

1. Open `http://localhost:3000` in a new, unsigned-in browser window: landing page must show; it must **not** redirect to signup.
2. Resize browser to 375px, 768px and 1440px widths. Mobile menu, cards, images and all form controls must be visible and keyboard accessible.
3. Open `/how-it-works/video`; play with sound; enable English CC; skip to chapter 5; confirm subtitles and audio and no autoplay audio.
4. Create test account at `/signup`; login/logout and dashboard work. No personal or bank credential data visible to other users.
5. Open `/pools`: only approved pools listed. Newly-created private pool not public until approved.
6. Open `/trade/new`: choose Import, electronics/phone accessories, Nairobi, self-funded KSh200,000; submit and verify navigation to `/pools?request=REQ-...`.
7. With zero matching approved pools, the page clearly explains no match, allows **Create a pool**, and preselects original product, route, destination and budget.
8. Save that pool: dashboard lists `PENDING_REVIEW`; no payments occur. Sign out and sign in again to confirm persistence.
9. If an admin has reviewed and approved a suitable test pool in a properly isolated test environment, exact match returns it; opening its detail allows requesting eligibility review (not booking stock).
10. Use a second signed-in account to open the first account's `/pools?request=...` URL. It must return 404/not found and reveal no match or private information.
11. Check backend health and `/api/catalogue`. PostgreSQL table counts should reflect your test signup and request.
12. Run `npm.cmd run typecheck` and `npm.cmd run build` under `frontend`, plus backend `python -m pytest -q tests`.

**Caution:** The account security is beta-only and should not be exposed for uncontrolled public production signups without review.


## October 11 public-pool intake acceptance

1. Open `/pools` without login: only reviewed pools appear; private pending pools never show.
2. Open an approved pool detail anonymously: the page shows application places or full, not members' identities.
3. Choose **Create account and continue**: after registration, return to the exact same pool.
4. Sign out, then choose **Sign in** from that pool; return after login.
5. Apply with a valid amount; the API stores a private `PENDING_ELIGIBILITY` application.
6. When configured application-limit count is reached, the public page displays **Full**; additional applications receive a `409` response.
7. Withdraw a pending application from the dashboard and verify that one application place reopens.
8. Check browser media voice/captions, small-screen wrapping, keyboard tab order, Escape menu close, and reduced-motion behaviour.
