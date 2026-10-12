# TradePool — browser, mobile and accessibility QA

## Automated source checks versus browser checks

Python backend tests and TypeScript parsing do **not** establish that the Next.js production build works, or that the UI passes accessibility tests. The browser checks below must be run with the site actually running at `http://localhost:3000`.

## Run in VS Code PowerShell

```powershell
Set-Location "$env:USERPROFILE\KCB_TradePool_Investor_Complete"
docker compose up -d --build
docker compose ps
Invoke-RestMethod http://localhost:8000/health
Set-Location .\frontend
npm.cmd install
npm.cmd run typecheck
npm.cmd run build
```

## Manual browser acceptance matrix

Test **Chrome, Edge and at least one mobile browser**. At widths **320, 375, 390, 768, 1024, 1440 CSS pixels**, test:

- Public `/` loads first, including a prominent **Browse pools / Get started** action, the business-team photo and responsive hero.
- `/pools` works without an account, showing anonymised reviewed pools (may be empty if publication is disabled).
- `/pools/{reference}` displays application places and status only for an **approved** pool. No participant details are visible.
- Anonymous visitor clicking **Apply** sees **Create account** and **Sign in** links. Signup redirects to the original selected pool.
- After signup, applicant can submit a request only while there are application places; no funds are collected.
- A full pool disables further applications and shows **Full**. Withdrawals release a **pending application** place.
- `/pools/new` creates an **unpublished** review request; it does not open a verified pool by itself.
- `/dashboard` shows only the current customer’s saved records; another account cannot see them.
- `/how-it-works/video` plays visual video with captions. After a click, select an available voice and test narration; browser voices vary.
- Responsive menu opens and closes; `Escape` closes it. Keyboard tab order, Enter and Space work for every button.
- All images have meaningful alt text or are decorative, text reflows at 320px without horizontal scrolling, buttons are at least 44x44 CSS pixels where practical.
- Focus outlines remain visible. Verify colour contrast, non-colour status information and screen reader announcements.
- Reduced-motion device setting disables nonessential motion.
- Zoom browser to 200% and 400% and check reflow and that no form fields become unreachable.
- Confirm error states show meaningful messages when the backend is temporarily unavailable.
- Test signup/login origin checks in Docker and review `Set-Cookie` attributes in devtools.

For formal WCAG 2.2 AA claims, run a separate accessibility audit with automated tools **and** keyboard/screen-reader testing by qualified testers. Use https://www.w3.org/WAI/WCAG22/quickref/ .

## Media transparency

This package uses a browser/system TTS voice over the silent illustrated video because the former embedded offline voice was not intelligible. An optional future studio-recorded voiceover can replace it. The recording has no real banking or physical shipment footage. No automatically narrated audio plays before a user click.

## Production security signoff

Do not allow public paid trade until email confirmation/password reset, authenticated role permissions and KYB, abuse and login rate limits in shared storage, secure cookie and CSRF review, CSP risk evaluation, MFA for administrators, request/response logging and monitoring, supplier verification, pool-capacity verification, payment/legal contracts, approved banking integrations, and an independent penetration test are complete. Production environments must set `TP_COOKIE_SECURE=true`, define HTTPS `APP_ALLOWED_ORIGINS`, disable demo credentials and use secret management.
