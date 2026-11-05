# Core gaps before the finish-line edits

Recorded at `f5e02bcc0484e4ac61a7cfd13c485659fd3755c1` (tree `560e4fc8dbdd93880e92b95cd69cbedd81a5340d`) before the behavior changes for issue 1. Studio and ReportIntelligence stay deferred. This list is the priority order, not a readiness score. Item 7 is the omission record as it stood then. The 2.0.0 branch stores that record in `layout.supplied`. The item below stays the original list.

## Must fix

1. Attaching the R package masks `base::save`, `base::load`, `base::capabilities`, and `stats::filter`. `NAMESPACE` exports those four names. `tests/testthat/test-signatures.R` expects the attached `filter` to be TableEngine's constructor. No callers exist outside this repository, so the public names can change. The replacement names are `save_document`, `load_document`, `engine_capabilities`, and `filter_spec` in R and Python. There is no compatibility alias. The stored layout key remains `filters`.

2. `python/tableengine/__init__.py` imports 54 names and lists 44 in `__all__`. R already exports the omitted callables: `window_document`, `window_fetch`, `window_studio`, `annotate_source`, `suppressed`, `pivot_measure`, `pivot_contract`, `pivot_discover`, `propose_pivot`, and `propose_pivot_view`. `__all__` will match that public inventory. Python classes `TableError`, `WindowSource`, `WindowSession`, and `EditSession` stay beside the R factories `window_source`, `window_session`, and `edit_session`.

3. A length-1 recommendation shelf is a JSON string from R and a one-element array from Python. Installed gallery output `recommendations.json` differs at `recommendations[1].field_usage.rows` and `.values`. `jsonlite::toJSON(..., auto_unbox=TRUE)` unboxes character vectors. Shelves will be stored as lists so the portable JSON type is an array. Scalar recommendation fields stay scalars.

4. Proposal `base_fingerprint` and `checksum` differ across languages (`7930cc4f…` versus `47b8207f…` on the installed gallery proposal) even though the rest of the parsed proposal matches. Each language returns its validation-cache digest. Replacing that cache with a second full-document serialization on every proposal would change the measured propose path. The binding will carry `fingerprint_scope` = `language`. Those hex strings are replay guards inside one language. They are not a cross-language identity. The saved document is the portable object.

5. Installed gallery `base.json` parses to the same document and differs by one trailing newline (7,193 bytes versus 7,194). Python `save` will write the canonical JSON and one `\n`, which is what R `writeLines` already writes.

6. The README opens on a Studio screenshot and a style fragment that calls `style_table` on an undefined document. The first-read path will be a self-contained Default, Inspect, Customize workflow. Screenshots stay later and are labeled as external Studio examples.

7. A caller cannot ask the package which administrative defaults it applied. `construction_defaults()` will return the omitted-argument defaults and the decisions that are never inferred. `layout_default_status(document)` will compare one layout with a fresh document. Equality with a default does not prove the caller omitted the argument.

## Measured costs, left on the existing hot path

Official three-trial medians on behavior commit `a8776d8` remain the reopen and build evidence: R 100k cold document 2.25 s after the source-valid cache, R 100k cold reopen 9.19 s, R 100k cold build 3.58 s, Python 100k cold reopen 1.967 s against the 1.0.0 same-script median 1.308 s. Warm R 100k reopen was 1.64 s. The cold reopen pays JSON parse, the resident row contract, and two content digests so a mutation during validation still fails. The build increase is the digest `dataset` now records so the following `document` can reuse it. This pass does not remove those checks and does not start another cell-walk rewrite.

## Already in place

Thirteen gallery documents reopened equal across languages. Pivot tests already check an authorized sum, a ratio of sums, a weighted mean, distinct count, missing propagation, suppression, and negative weights. Installed Python was 89 passed. Installed R testthat plus `tests/scientific.R`, `tests/bounded.R`, and `tests/view-order.R` passed. `command`, `propose`, and `commit_proposal` stay the layout verbs. `style_table` and `propose_pivot` stay the typed commit helpers. No new wrapper layer.

## Out of scope

ShinyCapabilities, Studio adapters, ReportIntelligence, PlotEngine, and other repositories. No readiness score is assigned from this list.
