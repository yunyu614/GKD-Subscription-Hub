# Project audit v9 — page asset modularization

## Scope

This iteration follows the v8 audit's explicit technical-debt items. It does not remove legacy CSS layers without visual regression evidence.

## Changes

- Extracted inline page JavaScript into dedicated assets for all 12 HTML pages:
  - index, source, candidates, compare, favorites, download, status, history, export, lineage, ecosystem, guide.
- Extracted all page-level `<style>` blocks into dedicated page CSS assets for source, favorites, download and history.
- Kept each page-specific script at the same position in document order so existing dependencies (favorites store, clipboard, release data and workspace shell) retain their initialization order.
- Added structural regression tests that reject non-empty inline scripts and inline style blocks, and verify local script / stylesheet references resolve to files in the repository.
- All page assets now live under `assets/`, where the existing CI JavaScript syntax check can inspect them.

## Verification boundaries

- The new tests run in the existing quality workflow; this report does not claim Android Chrome, iOS Safari or physical-device touch testing.
- CSS generations remain layered: hub-v2, mobile-v3, visual-v4, rebuild-v5 and workspace-v6 are still loaded on some legacy pages. They were intentionally retained because several pages still depend on legacy component selectors and there has not yet been a complete screenshot-based visual comparison.
- Inline `style=` attributes remain in a few content templates; this iteration removes document-level style blocks, not every presentational attribute.
- Page scripts are separated, but this is not a conversion to ES modules; they remain classic scripts to preserve current static-host compatibility.

## Next audit targets

1. Build a per-page CSS dependency map before retiring legacy stylesheets.
2. Add viewport-based browser checks for horizontal overflow and interactive control reachability across all pages.
3. Consolidate repeated page navigation and content rendering patterns only after behavioral tests cover them.
4. Complete real Android Chrome and iOS Safari visual/touch review.
