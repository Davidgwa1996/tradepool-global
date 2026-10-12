# TradePool motion direction — KGBA comparison

KGBA public site reviewed: https://kgba.co.uk/ (11 October 2026).

## What is observable, and what is not
- The retrieved page has large successive content blocks, prominent imagery, strong typographic sections, text/image alternation and clear actions.
- The retrieved HTML text does **not verify** whether KGBA actually uses GSAP, ScrollTrigger, Elementor, a custom JavaScript bundle, CSS-only transitions or some combination. Do not claim an exact KGBA implementation without inspecting live delivered scripts.
- The user-provided GSAP example shows a feasible implementation, not independently established evidence of KGBA's actual technology.

## Implemented in TradePool
- Big image-plus-content trade routes: two columns on desktop, one on mobile.
- `TradeRouteGallery`: Motion `useScroll` and `useTransform` for subtle opposing photo drift, scroll-entry reveal and no forced scroll hijacking.
- `ProductShowcase`: 5.1-second interval with overlapping 1.2-second photographic magnification and fade.
- `JourneyCarousel`: six enlarged sequential images with manual next/back, pause/resume, autoplay only in viewport, and reduced-motion support.
- Category cards: three per desktop row (nine visible on the landing page).
- Reduced-motion and keyboard controls are included; real-device review is still required.

References: https://motion.dev/docs/react-use-scroll and https://motion.dev/docs/react-animate-presence and https://gsap.com/docs/v3/Plugins/ScrollTrigger/
