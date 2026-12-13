# CSS dependency audit v10

## Page stylesheet inventory

| Page | Page-specific styles | Shared shell |
|---|---|---|
| index | dashboard refinements | rebuild-v5 + workspace-v6 |
| source | source-page | legacy compatibility bundle + workspace-v6 |
| candidates | none | rebuild-v5 + workspace-v6 |
| compare | none | legacy compatibility bundle + workspace-v6 |
| favorites | favorites-page | rebuild-v5 + workspace-v6 |
| download | download-page | rebuild-v5 + workspace-v6 |
| status | none | rebuild-v5 + workspace-v6 |
| history | history-page | legacy compatibility bundle + workspace-v6 |
| export | none | legacy compatibility bundle + workspace-v6 |
| lineage | none | legacy compatibility bundle + workspace-v6 |
| ecosystem | none | rebuild-v5 + workspace-v6 |
| guide | none | rebuild-v5 + workspace-v6 |

## Changes

Five legacy pages previously loaded the same four CSS generations independently. They now load `assets/legacy-compat-v10.css`, a byte-for-byte content concatenation of the four original stylesheets in their original cascade order:

1. `hub-v2.css`
2. `mobile-v3.css`
3. `visual-v4.css`
4. `rebuild-v5.css`

The page-specific stylesheets on source and history remain before the compatibility bundle, and `workspace-v6.css` remains last. This preserves the effective cascade ordering while reducing four stylesheet requests to one on those pages.

## Safety and regression coverage

- Original generation files are retained as source references; they are not deleted.
- A test reconstructs the bundle from the four source files and asserts exact equality, preventing accidental drift or reordering.
- A second test verifies all five pages load the bundle exactly once and no longer load the four source files separately.
- Local asset resolution checks continue to cover every page.
- The next step is selector-level dependency analysis and screenshot comparison before removing any legacy rules. This PR does not claim that unused CSS has been safely deleted.
