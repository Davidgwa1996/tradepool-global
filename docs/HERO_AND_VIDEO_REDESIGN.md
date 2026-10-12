# TradePool Global: visual refinement and continuous-video playback

## What changed

- Original TradePool Global TP-arrow logo asset (`frontend/public/images/tradepool-global-logo.webp`), header, footer, app icon.
- Hero always has a navy background; it uses continuous **overlapping scale-and-fade** animations (current image shrinks/fades while next grows), without image numbers or category-progress controls.
- All 23 categories remain in the auto-rotating sequence. Image URLs are preloaded ahead of time.
- Six realistic illustrations map the entire planned transaction journey, with **working now** vs **planned integration** labels.
- Video page is one **native HTML5 video**, without chapters, synthetic device voices or narration option panels. The normal browser player supports clicking anywhere on the timeline and resuming from the exact position.
- The existing audio was normalised and filtered for intelligibility, but **it remains synthetic**. Replace it with a studio-quality recording if required before public launch.

## Acceptance checks

1. View `/` and confirm animated imagery never disappears into a white blank card.
2. Wait for three or more transitions; imagery fades/grows/shrinks automatically and has no count or manual prev/next widget.
3. Navigate to `/how-it-works/video` and play, seek, pause and resume from the same position.
4. Confirm the six illustrated stages on the homepage are readable on desktop and at 375px mobile width.
5. Open `/signup`, `/login`, `/pools` and `/trade/new` to ensure preserved flows.
6. Run `npm.cmd run typecheck`, `npm.cmd run build`, and backend tests before deployment.

## Media source

Photographic concept images and logo are AI-generated illustrations, not actual customers, suppliers or authorised financial service providers.
