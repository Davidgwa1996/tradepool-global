# TradePool Global — Audio & system readiness

## Critical media fix

The previously shipped soundtrack had audible voice overlap. The default new video is deliberately the original **silent** 130-second visual tour, with English caption track. To get a clean female neural narration:

```powershell
winget install --id Gyan.FFmpeg -e
py -3.12 -m pip install edge-tts
py -3.12 .\scripts\build_female_narration.py --voice en-KE-AsiliaNeural
docker compose up -d --build frontend
```

Restart VS Code PowerShell after installing FFmpeg so `ffmpeg -version` works. The script uses an online TTS service and needs internet. If the Kenyan voice is unavailable, use `--voice en-GB-SoniaNeural`. **Do not claim a studio-quality voice before listening to the resulting MP4.** For a public commercial deployment, obtain suitable voice rights, or replace with licensed professional narration.

The script uses a **video-only** visual source and outputs precisely **one** mixed/scheduled female audio stream, so the previous bad track cannot overlap with the replacement. A failed generation leaves the earlier published file intact (initially silent and captioned).

## Functional readiness (verified source, not a production certification)

| Component | Actual status |
|---|---|
| Marketing pages and 23-category presentation | Implemented; desktop/mobile review needed on user's computer |
| Registration, login and session persistence | Implemented in controlled beta; email verification, reset and rate limiting missing |
| Trade request creation | Backend persistence in PostgreSQL, frontend connected via Next.js backend proxy |
| Pool discovery, pending proposals and request-to-join | Working in demo/beta subject to review statuses; supplier capacity not confirmed |
| Delete my pool | Owner-only DELETE of a PENDING_REVIEW pool; soft deletion preserves a private audit trail |
| Supplier KYB / actual quotation confirmation | Not fully integrated |
| Genuine availability and financed commitments | Not implemented; application places are just an intake limit |
| Bank/PSP payment execution | Not integrated, no customer funds held |
| Freight/customs/delivery tracking | Planned, not live |
| AI semantic matching | Not connected; deterministic exact-product rules implemented |
| External email / notifications | Not connected to a production mail provider |
| Production access controls / privacy | Basic ownership checks exist; independent pen-test and security review outstanding |
| Hosting | Docker local designed; Railway production verification pending |

The Next.js frontend uses a same-origin server proxy (`frontend/src/app/api/backend/[...path]/route.ts`) to forward authenticated requests to FastAPI, whose SQLAlchemy models write to PostgreSQL. The end-to-end operating path is present for account, request and pool *records*, but **not** for real commercial trade execution.

## Safety checks

```powershell
# Project root
 docker compose config --quiet
 docker compose up -d --build frontend backend
 docker compose ps
 Invoke-RestMethod http://localhost:8000/health
 docker compose exec -T backend python -m pytest -q tests
 # When Node.js is installed locally
 Set-Location .\frontend
 npm.cmd install
 npm.cmd run typecheck
 npm.cmd run build
```

The back end ownership/delete tests must pass, and a browser walkthrough should include desktop, 320px mobile, 390px mobile, 768px tablet, keyboard navigation, reduced motion, login, pool creation and deletion, protected records, and video sound/timeline controls.
