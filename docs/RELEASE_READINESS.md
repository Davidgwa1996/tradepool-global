# TradePool Network — honest release readiness

## Implemented in this increment
- Public landing page and reviewed-pool directory; human-centred original AI-generated concept photo.
- Signup/signin-gated participation from public pool detail pages and safe return to the chosen pool after authentication.
- Application-place counts based on recorded pending applications, including full checks, withdrawal and race protection on PostgreSQL pool row locks. This is not stock availability or bank approval.
- No personal contact lists or member chat; only the account holder can view private records.
- New silent 16:9 MP4 picture track, nine scenes, captions, a full transcript and native browser voice selection instead of low-quality embedded voice.
- Response security headers, keyboard menu Escape handling, mobile reflow CSS, and tests for pool capacity and anonymous application rejection.

## Must be validated in the user's environment
- `npm install`, `npm run typecheck`, `npm run build`, Docker Compose rebuild and functional browser tests with real traffic.
- Windows/browser installed voice quality and audio playback volume.
- Human WCAG 2.2 AA review across mobile devices and assistive technologies.

## Not implemented; must not be advertised as production-ready
- partner bank banking or affiliation, real finance, payments, legal fund handling, manufacturer fulfilment, live logistics or customs data.
- Verified supplier stock, confirmed purchase orders, allocation of funded capacity.
- Email confirmation, password reset, enterprise MFA, proven shared rate limiting and verified KYB.
- Operational admin organisation, partner contracts and independent security audit.

## Why application slots are not goods availability
Application-limit counts protect pool intake. It does not measure how many units a manufacturer has, whether a participant's payment is secured, or whether a trade has executable contractual commitments. Display this distinction on all public pages.
