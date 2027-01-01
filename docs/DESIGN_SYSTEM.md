# GKD Subscription Hub · UI Design System

## Product direction

The interface uses a clean workspace visual language: neutral surfaces, a clear information hierarchy and compact but touch-friendly controls. Every view lives in the single-page app (`index.html` + `assets/hub.css` + `assets/hub.js`) and is switched through the top navigation tabs.

## Core tokens

All tokens are defined in `assets/hub.css` under `:root` and `[data-theme="dark"]`; there are no other stylesheets.

- Canvas (`--bg`): page background, light gray in light theme and deep slate in dark theme.
- Surface (`--surface`) and muted surface (`--surface-2`): cards, navigation, inputs and selected states.
- Ink (`--text`, `--text-muted`): primary and secondary text.
- Accent (`--accent`, `--accent-soft`, `--accent-hover`): primary buttons, selected tabs/filters and focus.
- Meaningful colour only: `--ok` / `--ok-soft` (available, healthy) and `--warn` / `--warn-soft` (caution, archived, needs review).
- Line (`--border`), radii (`--radius-sm/md/lg`), shadows (`--shadow-sm/md`) and font stacks (`--font-sans`, `--font-mono`).

Use the existing CSS variables before adding page-specific colours. New components must inherit these tokens instead of defining a second palette.

## Layout and spacing

- The persistent top bar (`.topbar`) holds the brand, `aria-label="主导航"` tab list (发现订阅 / 防冲突组合 / GKD 下载 / 对比 / 收藏 / 健康巡检 / 上手指南) and the actions on the right (mirror selector, theme toggle).
- On narrow screens the tab list scrolls horizontally; do not add a second floating bottom dock.
- The main container uses a consistent max width and responsive gutters.
- Cards group related information; do not wrap every text fragment in its own card.
- Prefer two-column layouts only while both columns stay readable; collapse to one column on narrow screens.
- Long repository URLs, hashes, release notes and table cells wrap or scroll inside `.table-wrap` rather than creating page-level horizontal overflow.

## Iconography

- Use inline SVG with a 24 × 24 viewBox, `currentColor`, no filled background and a consistent rounded stroke.
- Do not use emoji or Unicode symbols as primary navigation icons.
- Decorative arrows may stay as text where they are not the only affordance.

## Interaction and accessibility

- Every interactive control must have a visible label or accessible name (`aria-label` on selects/inputs, text on buttons).
- Preserve visible `:focus-visible` indicators and respect `prefers-reduced-motion`.
- Touch targets should generally be at least 40px high.
- The detail dialog (`#detail-modal`) uses `role="dialog"` / `aria-modal` and restores focus to its trigger when closed.
- Empty, unavailable and error states must be distinct: sources without an import entry show「无导入入口」, restricted archives show「仅档案记录」, unknown freshness shows「更新时间未知」.
- Disabled controls must look disabled and expose the native disabled state.

## Shared browser services

- Favorites and comparison state persist in `localStorage` through helpers in `assets/hub.js` (`STORAGE_FAVS`, `localStorage.setItem`); export lists only sources that have importable URLs.
- Copy actions and import links are handled by shared helpers in `assets/hub.js`; do not duplicate clipboard logic in another file.
- Data is loaded from `data/*.json` and `status/*.json`; the UI must tolerate missing fields (for example string/array `notes`).

## Acceptance checklist

- No horizontal page overflow at 360, 390, 430, 768, 1280 or 1440 CSS pixels.
- Navigation and primary actions remain reachable by keyboard and touch.
- No missing local assets or broken internal links.
- Loading, empty, unavailable and error states are distinct.
- Favorite restore filters unknown IDs and storage failures are surfaced.
- Copy actions have a fallback when clipboard permission is denied.
- Download links are HTTPS official release assets and draft releases are excluded.
- Manual Android Chrome and desktop browser review is still required before claiming final visual acceptance.
