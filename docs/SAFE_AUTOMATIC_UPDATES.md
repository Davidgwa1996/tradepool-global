# Safe automatic updates and maintenance

**TradePool Global does not modify its own production code from a customer webpage.**
That would create a severe supply-chain and account security risk.

## What is automated now
- GitHub Dependabot checks Next.js, React, Python and GitHub Actions dependencies weekly and opens reviewed update pull requests.
- The existing `.github/workflows/ci.yml` runs backend tests, migration checks, frontend TypeScript checks and a Next.js production build on pushes and pull requests.
- Once linked to Railway, Railway can automatically deploy approved changes from the protected `main` branch; use a separate staging environment first.

## Required one-time GitHub configuration after pushing code
1. Keep the repository private during pilot development.
2. Under **Settings → Branches / Rules**, require CI checks and a pull-request review before merging into `main`.
3. Enable Dependabot security/dependency alerts and automated pull requests.
4. Enable Railway staging/PR previews when ready and link production only to the protected branch.
5. Configure deployment healthchecks and database backup monitoring.
6. For high-risk changes (authentication, payments, finances, eligibility, customs, data security), require additional engineering approval. Never auto-merge these changes.

## Business data refresh vs source deployments
Source-code updates and marketplace business data are different. Live stock, gateway availability, shipping rates, licences, supplier identities and trade regulations cannot be invented or automatically changed from a language model. They require authoritative integrations, provenance, human review gates and auditable update history. Presently these are *planned*, not active.

## References
- https://docs.railway.com/guides/preview-deployments-with-pr-environments
- https://docs.railway.com/deployments
- https://docs.github.com/en/code-security/dependabot
