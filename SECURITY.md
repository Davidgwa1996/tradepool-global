# Security and deployment limitations

TradePool 0.2 is an independently developed marketplace preview—not an official partner bank product or payment system.

**Already implemented:** password hashing with Argon2id, hashed server sessions, account-scoped trade records, no public owner identities in pools, Next.js BFF with HttpOnly cookie, basic same-origin mutation filtering, no live bank-payment endpoints, public-pool publication off by default.

**Still required before unrestricted customer onboarding:** formal threat model, penetration testing, email verification, MFA/password reset, abuse and login-rate protection, KYB, privacy and retention policy, consent and data subject tooling, operator maker/checker, independent supplier onboarding, domain and anti-phishing controls, API exposure hardening, audited admin roles, customer support and incident response.

Never enable bank payments or treat a pool proposal as a bank-approved trade. The local project uses HTTP for localhost; any HTTPS preview must set `TP_COOKIE_SECURE=true` and protect the FastAPI service behind private networking.
