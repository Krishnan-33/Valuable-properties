# Design System — Valuable Properties

## Approved Palette
- **Warm Ivory**: `#F5F1ED` (`--bg-ivory`) — Primary editorial canvas
- **Copper**: `#813B2E` (`--accent-copper`) — Primary CTAs, active tabs, and price/action highlights
- **Bronze**: `#BB8056` (`--accent-bronze`) — Eyebrows, icon frames, and cursor trailing ring
- **Charcoal**: `#242321` (`--bg-charcoal`) — Top bar, Why Choose Us band, Sell CTA, and Footer
- **White**: `#FFFFFF` (`--bg-white`) — Cards, sticky header, search bar, and forms
- **Warm Borders**: `#E5DDD5` (`--border-warm`)

## Typography
- **Display / Headings**: `Playfair Display`, Georgia, serif
- **Body / Controls**: `DM Sans`, sans-serif

## Logo Integrity
- Uses the exact original Valuable Properties artwork at `static/images/logo.png` (cropped only for empty surrounding canvas).
- Never redesign, recolor, distort proportions, or replace with text.

## Custom Desktop Cursor
- Implemented in `static/js/cursor.js` with `requestAnimationFrame()` + `lerp()`.
- Native OS cursor remains visible (`cursor: auto`).
- Hidden on touch/coarse-pointer devices and `prefers-reduced-motion: reduce`.

## Animations & Accessibility
- Subtle scroll reveals, image zoom on hover, and WhatsApp attention pulse.
- Respects `prefers-reduced-motion: reduce`.
- All buttons and form controls meet `44px` minimum touch target height.
