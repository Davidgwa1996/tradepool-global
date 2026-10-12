# Figma-to-Code design handoff

The actual production UI is implemented in React/Tailwind with Motion for React. `design/tokens.json` and `design/BRAND_GUIDE.md` document transferable colours, spacing, radii and layouts. This project does not contain an editable proprietary `.fig` file.

Design frames to reproduce in Figma: Landing Desktop 1440, Landing Mobile 390, Catalogue Desktop/Mobile, Signup, Login, Dashboard, Create Pool, Trade Wizard, Pool Detail, Video, Admin.

Use an 8-pt grid, tap targets >=44px, clear error states, accessible colour contrast, keyboard navigation, reduced-motion fallback, dynamic layouts and stable responsive image crops. Source photos are locally generated assets in `frontend/public/images`.

Motion primitives: scroll entrance (`whileInView`), small hover lifts, subtle hero float transforms, respecting `useReducedMotion`. Never animate financial confirmations before genuine bank confirmation.
