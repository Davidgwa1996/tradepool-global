# Current application routes — TradePool marketplace 0.2

## Public

- `/` — Responsive landing page with original product photography
- `/catalogue` — Searchable nested product catalogue
- `/pools` — Only approved, openly visible pools; no fictional pools
- `/pools/[reference]` — Published pool information and private join request
- `/how-it-works` — Structured trade operating model
- `/how-it-works/video` — Original animated concept walkthrough MP4
- `/faq` — Searchable help centre
- `/about`, `/sectors`, `/roles`, `/financing`, `/security`, `/contact`, `/legal/privacy`, `/legal/terms`, `/execution`, `/supplier`, `/tracking`, `/technology`, `/investors`, `/pricing`, `/partners`, `/eligibility` — informational pages

## Customer

- `/signup` — Create an account (local beta gated)
- `/login` — Sign in
- `/profile` — Account-only business data
- `/dashboard` — Owner-only trade interests, pool proposals and participation requests
- `/trade/new` — Structured financing-first private trade request
- `/pools/new` — Pool proposal held private in pending review

## Operator

- `/admin` — Restricted to accounts with role `admin`, and public pool publication additionally requires explicit environment flag. NOT a completed KYB/commercial-check product.

## Removed permanently

All old `/demo` simulator UI and API routes are absent. Previous simulator database tables are removed by migration `cb20261010_marketplace_accounts.py`.
