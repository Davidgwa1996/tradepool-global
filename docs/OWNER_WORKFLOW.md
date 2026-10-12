# TradePool Owner Control Centre

**Owner/admin entry:** `/login` for normal login and `/owner` after authenticating. Admins keep `/dashboard` and `/profile` as their *own* customer workspace; role-aware header navigation links to owner tools.

- `/owner` — links to customer view, pool operations, account overview, website content and system activity.
- `/admin/pools` — operator lists all pools, edits on behalf of a customer, closes before execution, reviews or soft-deletes subject to safeguards.
- `/admin/accounts` — business status list (no sensitive private trade details); **only `owner`** grants/revokes staff `admin` role; sessions revoked.
- `/admin` — public-content editor with operator gate. Publishing still needs moderation and media object storage in production.
- `/admin/activity` — last 100 non-sensitive audit events, site health and production checklist.
- `/pools/<reference>/edit` — creator edit on PENDING_REVIEW only, admin edits pending or reviewed. API server checks ownership, revision and policy.

A member can submit/cancel and delete their own PENDING_REVIEW pool; an administrator can modify others. A reviewed pool **cannot** be edited by its creator. Operator edits to approved pools move them back to PENDING_REVIEW and notify pending applicants, setting RECONFIRM_REQUIRED. After reopening via commercial approval, each applicant must reconfirm updated requirements; nothing is silently accepted.

Destructive changes are soft deletes retaining audit evidence. Administrators cannot impersonate other accounts, view passwords or override private trade-request ownership. No real bank or supplier payments are connected.
