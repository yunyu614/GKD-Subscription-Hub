# GKD Subscription Hub · UI Design System

## Product direction

The interface uses a restrained editorial-workspace visual language: warm accent color, neutral surfaces, clear information hierarchy, and compact but touch-friendly controls. Avoid decorative gradients on every card, emoji-based iconography, and dense floating controls.

## Core tokens

The current shared workspace stylesheet defines the live tokens. These are the intended semantic roles:

- Canvas: cool neutral gray, used behind page content.
- Surface: white, used for cards, navigation and input surfaces.
- Surface muted: pale gray, used for secondary grouping.
- Brand: burnt orange, reserved for primary actions, active navigation and focus.
- Brand soft: pale orange, used for selected and highlighted states.
- Line: low-contrast neutral border.
- Shadow: subtle elevation, not a substitute for spacing or hierarchy.

Use existing --w-* variables before adding page-specific colors. New components should inherit the workspace tokens rather than define a second palette.

## Layout and spacing

- Keep the persistent sidebar as the primary navigation on desktop.
- On mobile, use the labeled navigation drawer; do not add a second floating bottom dock.
- Main content should use a consistent maximum width and responsive gutters.
- Cards should group related information, not wrap every individual text fragment.
- Prefer a two-column layout only when both columns remain readable; collapse to one column on narrow screens.
- Long repository URLs, hashes, release notes and table cells must wrap or scroll within their own region rather than create page-level horizontal overflow.

## Iconography

- Use inline SVG with a 24 × 24 viewBox, currentColor, no filled background, and a consistent rounded stroke.
- Navigation icons occupy a 24 × 24 slot; content icons should align to an 18–20px visual size.
- Do not use Unicode symbols or emoji as primary navigation icons because glyph shape and baseline vary by operating system and font.
- Decorative arrows may remain text where they are not the only affordance.

## Interaction and accessibility

- Every interactive control must have a visible label or accessible name.
- Mobile navigation must expose aria-expanded and aria-controls, become inert while closed, trap keyboard focus while open, close on Escape, and return focus to its trigger.
- Preserve visible :focus-visible indicators.
- Disabled controls must look disabled and expose the native disabled state.
- Touch targets should generally be at least 40px high.
- Respect prefers-reduced-motion; avoid motion that is necessary to understand state.

## Shared browser services

- Use assets/favorites-store.js for all favorite persistence and restore operations.
- Use assets/clipboard.js for copy actions and fallback handling.
- Keep page-specific rendering in page scripts or external assets; do not duplicate storage and clipboard logic.
- External JavaScript assets must be covered by node --check in CI and by browser smoke tests when they control critical flows.

## Acceptance checklist

- No horizontal page overflow at 360, 390, 430, 768, 1280 or 1440 CSS pixels.
- Navigation and primary actions remain reachable by keyboard and touch.
- No missing local assets or broken internal links.
- Loading, empty, unavailable and error states are distinct.
- Favorite restore filters unknown IDs and storage failures are surfaced.
- Copy actions have a fallback when clipboard permission is denied.
- Download links are HTTPS official release assets and draft releases are excluded.
- Manual Android Chrome and desktop browser review is still required before claiming final visual acceptance.
