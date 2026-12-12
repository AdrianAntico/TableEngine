# Independent qualification of TableEngine 1.2.0

This document is the procedure for an acceptor who did not implement TableEngine 1.2.0. It defines the measurements and the acceptance bands. It does not assign a score. A Product-Ready 8, 9, or 10 is valid only when the acceptor records it from the acceptor's own installed runs, numerical checks, usability exercises, visual inspection, and performance measurements.

The candidate under test is commit `8eb5cbe92f224c263875b43a1fcc1995ccf026f9`, tree `92b5c22876c65ae2ecff87e1711661ce92349cc2`. Its parents are `ae77383c17ef22ede9bf1bd91da69d2f8f625406` (the merge of pull request 4) and `981c135f8b068ad1c65ab0384a884509332c0b3f` (the evidence head). The product tree inside that merge is `f3d8e9a962c4e2db070f427366ed5776cf5778d1`, commit `602116625884fb8522710d40149f99bac483768e`. Later commits may add this handoff. Install the packages from `8eb5cbe` or from a descendant whose only added path is this file. Record the commit you installed.

Package version is 1.2.0 for the candidate named above. Issue 3 stays open until the acceptance requirements in that issue are satisfied. Studio and ReportIntelligence integration waits for that acceptance. Do not modify PlotEngine, TextEngine, SupervisedLearningIntelligence, ForecastIntelligence, ReportIntelligence, or Studio while you qualify TableEngine.

The design pin on descendants of this handoff is no longer the 1.2.0 CRLF image. Qualify those descendants with the canonical LF contract in the checkout section below. The scoring bands in this file are the 1.2.0 bands. A later handoff is what raises what a 9 and a 10 require. Do not award a score from this file.

## Scoring rules

Score each dimension below. Also score ordinary presentation and sophisticated authoring as separate capabilities inside every dimension they both touch. Ordinary presentation is `Table()` on a data.table or a Polars frame, with typed styles, `Update`, `Inspect`, `Render`, `Save`, `Open`, and `Export`. Sophisticated authoring is `authoring=` / `Authoring()`, the governed document, proposals, `style_table`, revisions, suppression, uncertainty text, authorized aggregation, and `save_document` / `load_document`.

A high score on one capability does not raise the other. A dimension meets a band only when every capability that dimension covers meets that band. Report the two capability scores beside the dimension score.

Bands:

- Below 8. The installed contract fails, a required behavior is absent, or a limitation contradicts the claim under review. That is a blocking gap.
- 8. The installed contract holds on the machine you used, and every limitation you accept at this band is named in your report.
- 9. The dimension is an 8, and you add one of these: the same installed check repeated on a second operating system, or closure of one named gap in that dimension, with your own record of the repeat or the closure.
- 10. The dimension is a 9, and you judge that the requirement set for that dimension is complete. Completeness is your judgment. Do not inherit it from this document or from the retired implementer history.

the retired implementer history keeps the historical implementer notes, including earlier candidate language and the single `SCHEMA: sources` failure recorded before source proofs were pinned to the live document. Those paragraphs are evidence history. They are not your scores. Write new timings to new files. Do not overwrite `dev/checks/evidence/performance/` or `dev/checks/evidence/presentation/`.

## Two checkouts

The design pin hashes a specific byte image of the catalog.

| Bytes | Size | SHA-256 |
| --- | ---: | --- |
| Git blob of `inst/designs/plotengine-curated-1.0.json` and `python/tableengine/plotengine-curated-1.0.json` at this commit | 517,857 | `bc6244635defa88eea3d2211d92e3f1ed13251b6f1ffef61999c389b2d8a45a6` |
| Those same bytes with CR restored before each LF | 538,465 | `ad9a548ea4a24b66cc23744bd55e389e2c4220e6557d0915c7b648992063eabe` |

TableEngine 1.2.0 at `8eb5cbe` recorded the second row in `PLOTENGINE-PIN.json` and hashed the installed file with no newline normalization. That pin is historical. It is the portability failure this contract removes.

On this branch the identity is the first row. CRLF and lone CR normalize to LF before SHA-256. The digest and the length are then required to equal `bc6244635defa88eea3d2211d92e3f1ed13251b6f1ffef61999c389b2d8a45a6` and 517,857. Those constants live in the R and Python theme loaders. Editing only `PLOTENGINE-PIN.json` cannot authorize a different catalog. `theme_tokens()` and `table_defaults()` report that canonical digest as `design_sha256`. A missing, truncated, BOM-prefixed, NUL-containing, or otherwise changed catalog raises `DESIGN_PIN` before a theme loads. A CRLF copy is accepted only because it canonicalizes to the same bytes.

`.gitattributes` checks the two catalogs and the two pin files out as LF. A source distribution, a wheel, an installed R resource, and a Python package resource must canonicalize to the same identity. The raw CRLF hash `ad9a548e…` is transport, not identity.

Perform both installs of the commit you are qualifying:

1. Byte-exact checkout. Materialize the git blobs with conversion disabled and install. The catalog is already the LF image. `design_sha256` is `bc624463…`.
2. Checkout with line-ending conversion. A normal Windows checkout, and a separate install whose catalog bytes are the CRLF image, must report the same `design_sha256` and must load all 32 themes.

`DESIGN_PIN` on either install is a failure. Confirm the two catalog copies inside one install canonicalize to the same bytes. Pin commit `a44d2988333ed5a86762453b75086a9eb6221be2`, tree `3f63dfcdfa7078475b5881ed7ae11bba84d45aea`, contract `plotengine.designs` version 1.0, 32 themes, default `nocturne`. PlotEngine itself stays unmodified. Change one payload byte and confirm `DESIGN_PIN`. Acceptance of every hash is not integrity.

## Install and the functional suites

Use a clean library created for this acceptance. R 4.5.2 and Python 3.12.6 are the versions already exercised; name the versions you actually run. Create the R library directory before `R CMD INSTALL`. Install the Python package with its declared dependencies available (`polars`, `jsonschema`) and with `tableengine` imported from the install target, not from the source tree.

From that install, in a new process each time:

- Five processes of `Rscript dev/checks/test-installed.R <repo> <r-library>`. The runner prepends the library, checks that the loaded package lives in that library, sets `TI_CORPUS` and `TI_TEST_OUTPUT`, and runs testthat with `stop_on_failure` and `stop_on_warning`.
- Five processes of `python dev/checks/test-installed.py <python-target> <fresh-temp-dir>`. The temporary directory must not already exist. Each process must report the same pass count. Any `SCHEMA: sources` failure fails the run, including a failure that a later process does not repeat.
- `Rscript tests/bounded.R <repo> <r-library> <new-output>`.
- `Rscript tests/scientific.R <repo> <r-library> <new-output>`.
- `Rscript tests/view-order.R <r-library>`.
- `python dev/checks/presentation-parity.py <r-library> <new-output-dir> <Rscript>`, with `PYTHONPATH` pointing at the Python install. The output directory must not already exist. Require byte-equal, CR-free tokens, archive, HTML, and gallery. Record file count, token bytes, archive bytes, HTML bytes, gallery page count, `values_digest`, design commit, and package version.
- `Rscript dev/checks/coexistence.R <tableengine-lib> <plotengine-lib> <receipt.json>` against an installed PlotEngine 0.3.0 that TableEngine does not import. The eight shared names are `Export`, `Open`, `Render`, `Save`, `TextStyle`, `Theme`, `TitleStyle`, and `Update`. The functions are distinct. Attachment order selects the unqualified name. Qualified calls save and reopen a table and a chart. The chart class stays `vi_visualization`. The table keeps its digits.
- `python dev/checks/documentation-examples.py <repo> <new-output-dir> --rscript <Rscript>`. Set `PYTHONPATH` to the Python install. Set `R_LIBS` to the TableEngine library plus the libraries that provide TableEngine's dependencies. The script executes the Python and R fences in `README.md`, `docs/GALLERY.md`, `docs/COLLABORATION.md`, `docs/API-LAYERS.md`, and `docs/TABLE.md`, plus the first R fence of `docs/REPRODUCE.md`. Record the counts it prints.

The integer archive digest locked by the tests is `afc86eb084903fecfca25b02b7c8783e43f0341d17641ada160658df769bc72a`. One-row `id="a1", amount=0L` is `b0e31b9d85f524ecd1a827c5d1ade1fc17677ce232d1893e68fe308afb5c997f`. Zero-row character/integer columns are `52328ef25f75b478dbaf53f84dcf5304233c361bc770ab55adc59ce1c588e091`. The plain doubles `c(0, 1.2, 1e-7, 1e-4, 1e12, -1000000.25, NA)` are `08054bbea0875bbc86c1c36e7dd2ded455d6d048074d01fb342254a82a65650b`. Recompute them in both languages from the installed packages. A style-only `Update` keeps `values_digest`. Replacing `data=` recomputes it. A theme change keeps it, and it keeps the authoring document's `portable_digest`.

## Ordinary presentation and sophisticated authoring

Run these as two sequences in R and again in Python.

Ordinary. Build `Table()` from a native frame with a missing numeric cell. `Inspect` the default. Customize with `TitleStyle`, `ColumnStyle`, and one `ConditionalStyle` using `gt`, `gte`, `lt`, `lte`, `eq`, `neq`, or `between`. `Update` a style and confirm the digest is unchanged. `Save`, `Open`, and `Export` HTML. The reopened table matches the saved table. Rendered HTML has no `te-swatch` and no `te-palette`. A missing cell is empty, carries `data-missing="true"`, and has `aria-label="missing"`. A suppressed authoring cell is a separate case: it shows the word `suppressed` and does not take a conditional fill. Currency is USD, EUR, or GBP. Percent multiplies a supplied proportion by 100. Names such as `significant` and `favorable` raise `CONDITIONAL_AUTHORITY`.

Authoring. Build a second table with `authoring=` set. Confirm `Update` refuses `data=` while authoring is set. Confirm `Update` of table styles leaves `layout.presentation`, the revision, and `portable_digest` unchanged. The document record's administrative default theme remains `light` and is a style enum, not a PlotEngine theme name. `replace_authoring` and `project_authoring` keep the table styles and adopt the supplied document. `Save` / `Open` restore both records. `save_document` writes the document and does not carry the table theme. An explicit presentation value equal to the default remains recorded as supplied. Layout fields outside `presentation` still have no omission record; that gap is part of the UXC score.

`Table`, `Update`, and the style constructors take explicit arguments. There is no `...` and no `**kwargs`. Public exports do not add `save`, `load`, `capabilities`, `filter`, or a `ti_` name. `portable_digest` stays exported. `field` remains visible in `engine_capabilities()["discoverability"]`.

## Themes, keyboard, and first use

Resolve all 32 themes, in catalog order: studio, nocturne, editorial, aurora, copper, ink, laboratory, fieldnotes, blueprint, observatory, clinical, journal, gazette, folio, atlas, letterpress, contrast-light, contrast-dark, signal, vellum, swiss, graphite, silence, porcelain, linen, arctic, slate, velvet, ember, circuit, bauhaus, orchid.

Nocturne is dark, background `#100C2A`, foreground `#DEEAFC`, font `Segoe UI, system-ui, sans-serif`, title size 28 and weight 700, palette `#4992FF #7CFFB2 #FDDD60 #FF6E76 #58D9F9 #DD79FF`, grid `#363448`, radius 10. Body and muted contrast against each theme background are at least 4.5. `dark` is true only for nocturne. `chart_grid` is false only for vellum and silence, and those tables still draw a 1px separator. Title weight is 700, or 500 for editorial, journal, gazette, folio, atlas, and letterpress. Tables do not copy decal, 3D, toolbox, dataZoom, or visualMap.

Theme gallery pages insert one labeled series-color list before the first `</main>`. The label is `Series colors for` the theme name. Family pages and ordinary `Render` / `Export` omit that list. There is no public palette display function.

Open the generated gallery in a browser at 1280×800 and at 390×844 with device scale 1. On the financial example, `$1,250.50` remains inside the 390 viewport and the blank fee amount stays blank. On the scientific example, the body contains `1.20 (1.00, 1.40)` and the missing cell's accessible name is `missing`. From the scroll region, ArrowDown, ArrowRight, ArrowDown, ArrowUp, and End reach the header and body cells, and a 720px column scrolls until the focused header's right edge is inside the 390 viewport. Wait for the smooth scroll, about 1,200 ms, unless `prefers-reduced-motion` is set. Record `scrollLeft`, `scrollWidth`, `clientWidth`, and the focused cell's right edge from your own session.

Run one pass with a screen reader, or record that you did not. Keyboard focus and contrast measurements do not substitute for that pass. UIV does not reach 9 without a screen-reader record or an explicit written limit at 8.

For first use, follow the README from a fresh session without reading the implementation. Record whether `Table`, `Inspect`, a theme name, `Save`, and `Open` are discoverable from the help index, `docs/api/SIGNATURES.md`, and `engine_capabilities()`. That exercise is part of UXC.

## Fresh-process memory

The identity cache retains live documents so a recycled object id cannot reuse another document's source proof.

Python `core._remember` stores the validation key, the source fingerprints, and the document object. When the fingerprint map grows past 64, it drops the oldest entry. After that eviction the cache holds 64 documents. Those objects stay reachable from the cache after the caller drops its own list. One armed trust object can also be held until the next take. `clear_runtime_cache()` calls `_forget_identity()`.

R `.ti_remember_bound` stores the same triple. When `.ti_bound` already holds more than 64 documents, the next remember deletes every bound key, source fingerprint, and live document, then stores the new one. Until that wipe, the live environment keeps the documents reachable.

In a fresh process for each language, build 70 two-source documents, validate each, and record the working set while the list is held. Drop the list, collect garbage, and record the working set again. Call `clear_runtime_cache()`, collect garbage, and record it a third time. The middle value may stay near the held value because of the cache. The third value has to fall. Then validate one new document and confirm a non-list `sources` value still raises `SCHEMA: sources`. Repeat the fresh-process check five times. A single `SCHEMA: sources` failure on a well-formed document fails REL.

This garbage collection is part of the retention measurement. It is not part of the timing protocol below.

## 100,000-row cost

Run `python dev/checks/run-presentation-memory.py <r-library> <python-target> <new-output-dir> <Rscript>`. The default modes are `presentation`, `authoring`, and `closure`. The script uses a new process per trial, runs R before Python, does not call `gc()` between trials, and takes the middle of three ordered trials (`ordered[len//2]` in Python; the R median used by the published files is the same middle rank). Write the output only to the new directory.

Score ordinary presentation and authoring from those medians separately. Closure reopen is part of authoring cost. Published comparison points, which you must remeasure rather than adopt, are:

- In-process cold reopen previously published: R 4.58 s and 1,709,338,624 bytes; Python 1.855 s and 978,075,648 bytes.
- Fresh-process closure, document kept alive at the sample: R median 4.79 s and 2,035,929,088 bytes; Python median 1.985 s and 968,867,840 bytes. That working set is not the in-process figure.
- Fresh-process atomic-digest presentation: R median 0.40 s; Python median 0.094 s.
- Fresh-process atomic-digest authoring construction: R median 6.37 s; Python median 2.44 s.

PRF may sit below 8 on the governed 100,000-row document even when ordinary presentation is fast. State that split. Do not repair the benchmark by restoring a row-binding helper, by inserting `gc()`, or by changing `dev/checks/performance.R`.

## File replacement

On the loaded Windows path, `te_replace_file` is `MoveFileExW` with `MOVEFILE_REPLACE_EXISTING | MOVEFILE_WRITE_THROUGH`. A failed replacement raises `SAVE_REPLACE`, leaves the destination bytes, and creates no `.te-backup-` file. `list.files` needs `all.files=TRUE` to see a backup if one exists. The same helper serves `save_document`, `Save`, `Export`, and gallery index writes.

When that routine is not loaded, R renames the destination to `.te-backup-` and then renames the temporary file onto the destination. After the first rename the destination path is absent, the backup holds the old bytes, and the temporary file holds the new bytes. The installed tests call `.ti_replace_two_rename` directly so the full helper's `on.exit` does not delete the temporary file. `tableengine.replace_pause` stops in that interval for the test and is unset in ordinary use. Python `os.replace` is one same-volume replacement and creates no backup.

A kill during `MoveFileExW` has not been run. REL does not treat native crash-atomicity as demonstrated unless you run that test. You can still score the tested failure and fallback behavior. A 9 on the loaded path's atomicity requires your own crash test or your written decision that the flags are sufficient without one.

## Dimension criteria

**BRD.** Both capabilities complete their installed path: ordinary Default, Inspect, Customize, Update, Save, Open, Export; authoring command, proposal, commit, undo, save, and reopen. Authorized aggregation, suppression, supplied subtotals, windows, stale revision, and the gallery views hold. Missingness stays distinct from zero. A theme update does not change analytical values.

**UXC.** A new reader finds the ordinary constructor and the authoring opt-in from the README, the help index, and `docs/api/SIGNATURES.md`. Explicit values equal to defaults remain visible as supplied on the table presentation record. The missing omission record for layout fields outside `presentation` is scored here. Unqualified R names follow attachment order; qualified calls are the supported mixed-session form. IDE discoverability is part of this score.

**UIV.** You inspect the 32 theme pages and the family pages at desktop and mobile widths. You check keyboard order, the in-viewport wide column, contrast, missing and suppressed text, and visual coherence with the five PlotEngine comparison themes (nocturne, studio, editorial, journal, clinical). Chart chrome on the PlotEngine side is expected. Table pages do not copy it. Screen-reader behavior is required for a 9.

**PKG.** Both language installs load from the clean library. The five-process suites pass. The byte-exact checkout and the line-ending-converted checkout both resolve canonical identity `bc624463…` / 517,857 bytes. `DESIGN_PIN` on either install fails this dimension. Version, exports, and the absence of the forbidden names hold. A 9 requires another operating system in addition to that pin.

**ARC.** One ordinary table contract and one governed document. The document schema versions stay 0.1 and 0.2. Proposal version stays 1. `changes=` stays the replay key. The five API categories stay. Native frames stay data.table and Polars. PlotEngine's API philosophy stays the standard. TableEngine does not import PlotEngine and does not assign into its namespace. The two presentation records stay separate.

**SCI.** Integer zero, signed zero, missing, and suppressed stay distinct. Uncertainty text is composed from supplied columns and does not change stored values. The ratio-of-sums oracle stays distinct from the mean of ratios. Count with `missing='propagate'` refuses a partial group. The second digest still refuses a source that changes during validation. R and Python agree on the digests in this document and on `portable_digest` of a saved document. Conditional fills do not invent significance.

**REL.** Save over an existing file, a locked-file `SAVE_REPLACE`, the two-rename window, `SAVE_DIRECTORY`, a tampered checksum, a stale revision, corrupt text, a missing file, and an extra document key behave as the installed tests specify. The identity cache retains at most one capped set of live documents plus one armed trust document, and `clear_runtime_cache()` releases it. Five fresh processes show no `SCHEMA: sources` failure on a well-formed document. Crash-atomicity of `MoveFileExW` is unscored unless you test it.

**PRF.** Report your own medians and working sets for ordinary presentation, authoring construction, and closure reopen at 100,000 rows. Ordinary speed does not lift the authoring score. You may place the governed document below 8. Say which one you did.

**MNT.** The public names and schema versions above stay stable. `clear_runtime_cache()` remains the supported reset. New evidence is appended or written to new files. Historical the retired implementer history paragraphs stay in place. The handoff you were given is this file.

**R/Python portability.** Tokens, one integer archive, its HTML, and the 37-page gallery are byte-equal and free of CR. The digests above match. Proposal fingerprints may stay language-private; cross-language identity is the saved document. The design identity is the LF byte image `bc624463…`. The CRLF transport hash `ad9a548e…` is not an identity. Both installs must accept their catalog bytes and refuse a modified catalog. Qualified coexistence with PlotEngine holds in R. Python calls are already module-qualified.

## What you return

Return the commit and tree you installed, both checkout results, the suite counts, the parity receipt, the coexistence receipt, the documentation-example counts, the theme and keyboard notes, the screen-reader note, the three-point memory profile, the 100,000-row medians, and one score per dimension with the ordinary and authoring scores beside it. Name every limitation you accepted at band 8. Leave Issue 3 open until those requirements are met. Do not start Studio or ReportIntelligence integration in the same breath as the score.
