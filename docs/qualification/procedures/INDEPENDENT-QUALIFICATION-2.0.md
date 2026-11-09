# Independent qualification of TableEngine 2.0.0

This document is the procedure for an acceptor who did not implement TableEngine 2.0.0. It defines the measurements and the gates. It does not assign a score. The implementer does not award an 8, a 9, or a 10. A score is valid only when the acceptor records it from the acceptor's own installed runs.

`docs/qualification/procedures/INDEPENDENT-QUALIFICATION-1.2.0.md` remains the historical procedure for package 1.2.0. Its bands are too loose for this package. Do not use them to score 2.0.0. Do not rewrite that file, and do not rewrite historical paragraphs in `docs/qualification/ENGINEERING-HISTORY.md`. Write new timings to new files. Do not overwrite `checks/evidence/performance/` or `checks/evidence/presentation/`.

## Candidate

The product commit is `7ef3f554afbfd09f35990dc022460f507a6ea0ef`, tree `8663eeafa2c45d15ccb79495bfca75e34ca8118c`, parent `dd7bb91f4d92f6b2eaf9ea0720cc24c9f14ada24`. Package version is 2.0.0. Document schema versions stay `0.1` and `0.2`. Proposal version stays `1`. `changes=` stays the replay key.

The ancestors on this branch, after authoritative main `9ab8786f305d608bc3fa53fd2b8889d9fccb79eb` (tree `43bee97fa8306880e95871f822e2f4410a835d8d`, package 1.2.0), are:

| Commit | Tree | What it changed |
| --- | --- | --- |
| `39f57ceebbbad693458d55942105098545c3e8d4` | `f2aae26899a2ac5de6677a5b41c9eaa0a7064a0f` | Canonical LF theme identity |
| `1ca050533e9f24b90574fc6b0df2e30d9ea4a715` | `41229a21efa519bd61c5ed417c8fc760d1e21536` | Validation receipts instead of live documents |
| `dd7bb91f4d92f6b2eaf9ea0720cc24c9f14ada24` | `9f0d966db7586cd58cf23a57fd4a6f73d0cc765f` | Columnar sources above 4,000 rows |
| `7ef3f554afbfd09f35990dc022460f507a6ea0ef` | `8663eeafa2c45d15ccb79495bfca75e34ca8118c` | `layout.supplied` records omitted-versus-passed layout keys |

A descendant whose only added paths are this file and an appended `docs/qualification/ENGINEERING-HISTORY.md` section is the same product. Record the commit you installed. If that commit changes `R/`, `src/`, `python/tableengine/`, `inst/`, `tests/`, or `fixtures/`, it is a different candidate. Re-run the suites.

Issue 3 stays open. Do not modify PlotEngine, TextEngine, SupervisedLearningIntelligence, ForecastIntelligence, ReportIntelligence, or Studio while you qualify TableEngine. Do not merge this branch as part of the qualification.

## Candidate after 7ba3342

The candidate section above is the 2.0.0 product measured by `7ba3342`. The engineering after that record changes `src/`, `python/tableengine/`, and `tests/`, so it is a different candidate. Install `6be6862370f47feba506dd8c4264dfbbe386cf20`, tree `75802d31f853a6c03a6d171264be4554c3f76bdb`, or a descendant whose only added paths are this file and an appended `docs/qualification/ENGINEERING-HISTORY.md` section. Record the commit you installed.

The gates in this document are unchanged. Five fresh processes of `checks/test-installed.R` and five fresh processes of `checks/test-installed.py` are still required, on an LF checkout and on a CRLF checkout. One process per line ending does not meet that repetition. Score ordinary presentation and sophisticated authoring separately, from the acceptor's own installed runs. The implementer does not award an 8, a 9, or a 10.

Use the same theme identity: catalog 517,857 bytes, SHA-256 `bc6244635defa88eea3d2211d92e3f1ed13251b6f1ffef61999c389b2d8a45a6`, no CR, and pin 557 bytes, SHA-256 `398cb2ab18e4d23b1b032a3c2758170f4ceeb67f6d4ac4b15b16a41df97104f9`. The integer archive digest remains `afc86eb084903fecfca25b02b7c8783e43f0341d17641ada160658df769bc72a`. `te_native_balance` must report 0 blocks and 0 bytes after the native-balance tests. The columnar boundary tests are part of the installed suite. Closure still reports edit, proposal, commit, preview, save, and reopen separately. Python save is part of that measurement. A screen-reader result has to come from a supported screen reader. WSL with Python older than 3.11 is not a second operating system. If that system is unavailable, say so and leave the portability capability at most 9. Leave Issue 3 open. Do not merge this branch as part of the qualification.

Measurements for this candidate are in the Foundational Excellence 3.0 appendix of `docs/qualification/ENGINEERING-HISTORY.md`.

## Defined domain

A 10 is reference quality inside this domain:

- Ordinary presentation: `Table()` on a data.table or a Polars frame, typed styles, `Update`, `Inspect`, `Render`, `Save`, `Open`, `Export`, and the 32 pinned themes.
- Sophisticated authoring: `authoring=` / `Authoring()`, the governed document, `command`, proposals, `style_table`, revisions, suppression, uncertainty text, authorized aggregation, windows, and `save_document` / `load_document`.
- The shared contract those two capabilities must keep: typed cells, missingness, source identity, canonical JSON, cross-language bytes, and the theme pin.

A 10 does not require Studio, ReportIntelligence, ShinyCapabilities, or a change to PlotEngine. Those owners are outside this domain. Leaving them undone neither grants nor withholds a 10. A language-private proposal fingerprint is inside the domain only as a stated limit: the saved document is the cross-language identity. A kill during `MoveFileExW` is outside the domain unless you run it. Do not treat an unrun crash test as a failed 10, and do not treat it as proof of crash atomicity.

## How to score

Score ordinary presentation and sophisticated authoring separately on every dimension both touch. The dimension score is the lower of those two scores. Do not average them. A high score on one capability does not raise the other, and it does not raise the dimension.

Apply the gates below. A gate is met only by a measurement you ran, on the commit you named.

- Below 8. Any 8-gate for that capability fails, a required behavior is absent, or a limitation contradicts the claim and is not named.
- 8. Every 8-gate for that capability holds on the machine you used. Every limit you accept is named in the report. An unnamed limit is below 8.
- 9. Every 8-gate and every 9-gate holds. A 9 is exceptional quality you can show: the behavior a careful reader would copy. Repeating the same operating system is not a 9. Disabling a check, widening a hash, or dropping a test is not a 9.
- 10. Every 9-gate and every 10-gate holds. A 10 is reference quality inside the defined domain: another implementation can be checked against these gates. Your judgment does not add a gate, and it does not waive one.

`docs/qualification/ENGINEERING-HISTORY.md` is the implementer's history. It is not your score.

## Theme identity

The identity is the LF byte image of the PlotEngine catalog. CRLF is transport.

| Bytes | Size | SHA-256 |
| --- | ---: | --- |
| Git blob of both `plotengine-curated-1.0.json` copies | 517,857 | `bc6244635defa88eea3d2211d92e3f1ed13251b6f1ffef61999c389b2d8a45a6` |
| Those bytes with CR restored before each LF | 538,465 | `ad9a548ea4a24b66cc23744bd55e389e2c4220e6557d0915c7b648992063eabe` |

The second row is the historical 1.2.0 pin. It is not an identity. Loaders canonicalize CR and CRLF to LF, then require `bc624463…` and 517,857 bytes. Editing only `PLOTENGINE-PIN.json` cannot authorize another catalog. `theme_tokens()` and `table_defaults()` report that digest as `design_sha256`. A missing, truncated, BOM-prefixed, NUL-containing, or changed catalog raises `DESIGN_PIN` before a theme loads.

Pin commit `a44d2988333ed5a86762453b75086a9eb6221be2`, tree `3f63dfcdfa7078475b5881ed7ae11bba84d45aea`, contract `plotengine.designs` 1.0, 32 themes, default `nocturne`. PlotEngine stays unmodified.

Install both of these from the commit you are qualifying:

1. Byte-exact checkout. Materialize the git blobs with conversion disabled. The catalog is already the LF image.
2. Checkout with line-ending conversion, including a normal Windows checkout. The installed catalog bytes may be the CRLF image. `design_sha256` is still `bc624463…`, and all 32 themes load.

`DESIGN_PIN` on either install fails PKG and portability. Confirm the two catalog copies inside one install canonicalize to the same bytes. Change one payload byte and confirm `DESIGN_PIN`. `python checks/theme-canonical.py <repo> --rlib <r-library> --python-target <python-target>` is the scripted form. Run it against both installs.

## Install and the functional suites

Use a clean library created for this acceptance. Name the R and Python versions you actually run. Create the R library directory before `R CMD INSTALL`. Import `tableengine` from the install target, not from the source tree. The Python target must satisfy `polars` and `jsonschema`.

From that install, in a new process each time:

- Five processes of `Rscript checks/test-installed.R <repo> <r-library>`. The runner prepends the library, checks that the loaded package lives in that library, sets `TI_CORPUS` and `TI_TEST_OUTPUT`, and runs testthat with `stop_on_failure` and `stop_on_warning`. Run them one at a time when they share a `TI_TEST_OUTPUT` directory.
- Five processes of `python checks/test-installed.py <python-target> <fresh-temp-dir>`. The temporary directory must not already exist. Each process must report the same pass count. Any `SCHEMA: sources` failure fails the run, including one failure that a later process does not repeat.
- `Rscript tests/bounded.R <repo> <r-library> <new-output>`.
- `Rscript tests/scientific.R <repo> <r-library> <new-output>`.
- `Rscript tests/view-order.R <r-library>`.
- `python checks/presentation-parity.py <r-library> <new-output-dir> <Rscript>`, with `PYTHONPATH` pointing at the Python install. The output directory must not already exist. Require byte-equal, CR-free tokens, archive, HTML, and gallery. Record file count, token bytes, archive bytes, HTML bytes, gallery page count, `values_digest`, design commit, and package version.
- `Rscript checks/coexistence.R <tableengine-lib> <plotengine-lib> <receipt.json>` against an installed PlotEngine 0.3.0 that TableEngine does not import. The eight shared names are `Export`, `Open`, `Render`, `Save`, `TextStyle`, `Theme`, `TitleStyle`, and `Update`. The functions are distinct. Attachment order selects the unqualified name. Qualified calls save and reopen a table and a chart. The chart class stays `vi_visualization`. The table keeps its digits.
- `python checks/documentation-examples.py <repo> <new-output-dir> --rscript <Rscript>`. Set `PYTHONPATH` to the Python install and `R_LIBS` to the TableEngine library plus the libraries that provide its dependencies. Record the counts it prints.

The integer archive digest locked by the tests is `afc86eb084903fecfca25b02b7c8783e43f0341d17641ada160658df769bc72a`. One-row `id="a1", amount=0L` is `b0e31b9d85f524ecd1a827c5d1ade1fc17677ce232d1893e68fe308afb5c997f`. Zero-row character/integer columns are `52328ef25f75b478dbaf53f84dcf5304233c361bc770ab55adc59ce1c588e091`. The plain doubles `c(0, 1.2, 1e-7, 1e-4, 1e12, -1000000.25, NA)` are `08054bbea0875bbc86c1c36e7dd2ded455d6d048074d01fb342254a82a65650b`. Recompute them in both languages. A style-only `Update` keeps `values_digest`. Replacing `data=` recomputes it. A theme change keeps it, and it keeps the authoring document's `portable_digest`.

## Ordinary presentation and sophisticated authoring

Run both sequences in R and again in Python.

Ordinary. Build `Table()` from a native frame with a missing numeric cell. `Inspect` the default. Customize with `TitleStyle`, `ColumnStyle`, and one `ConditionalStyle` using `gt`, `gte`, `lt`, `lte`, `eq`, `neq`, or `between`. `Update` a style and confirm the digest is unchanged. `Save`, `Open`, and `Export` HTML. The reopened table matches the saved table. Rendered HTML has no `te-swatch` and no `te-palette`. A missing cell is empty, carries `data-missing="true"`, and has `aria-label="missing"`. A suppressed authoring cell shows the word `suppressed` and does not take a conditional fill. Currency is USD, EUR, or GBP. Percent multiplies a supplied proportion by 100. Names such as `significant` and `favorable` raise `CONDITIONAL_AUTHORITY`. A `Table()` theme is not written into `layout.supplied`. The standalone default theme is `nocturne`.

Authoring. Build a second table with `authoring=` set. `Update` refuses `data=` while authoring is set. `Update` of table styles leaves `layout.presentation`, the revision, and `portable_digest` unchanged. The document record's administrative theme remains `light`, a style enum, not a PlotEngine theme name. `replace_authoring` and `project_authoring` keep the table styles and adopt the supplied document. `Save` / `Open` restore both records. `save_document` writes the document and does not carry the table theme.

`document()` stores `layout.supplied` as an empty JSON array. `layout_default_status()` reports `explicit_layout` as that array and `layout_provenance` as `recorded`. Passing `mode="records"`, which equals the administrative default, leaves `differs_from_fresh_document` empty and sets `explicit_layout` to `["mode"]`. The canonical text contains `"supplied":["mode"]`, not `"supplied":"mode"`. `unset` removes that key and restores the default. `undo` and `redo` restore the array with the layout. A loaded document with no `layout.supplied` field reports `layout_provenance` `absent`, and saving it does not invent the field. The next layout command starts the record. `command(..., changes={"supplied": ["mode"]})` raises `LAYOUT_ONLY`. A forged array containing `supplied`, a duplicate, or a non-array raises `SCHEMA`. `layout.supplied` is not a command argument. `explicit_presentation` remains the names stored inside `layout.presentation`.

`Table`, `Update`, and the style constructors take explicit arguments. There is no `...` and no `**kwargs`. Public exports do not add `save`, `load`, `capabilities`, `filter`, or a `ti_` name. `portable_digest` stays exported. `field` remains visible in `engine_capabilities()["discoverability"]`.

## Themes, keyboard, and first use

Resolve all 32 themes, in catalog order: studio, nocturne, editorial, aurora, copper, ink, laboratory, fieldnotes, blueprint, observatory, clinical, journal, gazette, folio, atlas, letterpress, contrast-light, contrast-dark, signal, vellum, swiss, graphite, silence, porcelain, linen, arctic, slate, velvet, ember, circuit, bauhaus, orchid.

Nocturne is dark, background `#100C2A`, foreground `#DEEAFC`, font `Segoe UI, system-ui, sans-serif`, title size 28 and weight 700, palette `#4992FF #7CFFB2 #FDDD60 #FF6E76 #58D9F9 #DD79FF`, grid `#363448`, radius 10. Body and muted contrast against each theme background are at least 4.5. `dark` is true only for nocturne. `chart_grid` is false only for vellum and silence, and those tables still draw a 1px separator. Title weight is 700, or 500 for editorial, journal, gazette, folio, atlas, and letterpress. Tables do not copy decal, 3D, toolbox, dataZoom, or visualMap.

Theme gallery pages insert one labeled series-color list before the first `</main>`. The label is `Series colors for` the theme name. Family pages and ordinary `Render` / `Export` omit that list. There is no public palette display function.

Open the generated gallery in a browser at 1280×800 and at 390×844 with device scale 1. On the financial example, `$1,250.50` remains inside the 390 viewport and the blank fee amount stays blank. On the scientific example, the body contains `1.20 (1.00, 1.40)` and the missing cell's accessible name is `missing`. From the scroll region, ArrowDown, ArrowRight, ArrowDown, ArrowUp, and End reach the header and body cells, and a 720px column scrolls until the focused header's right edge is inside the 390 viewport. Wait for the smooth scroll, about 1,200 ms, unless `prefers-reduced-motion` is set. Record `scrollLeft`, `scrollWidth`, `clientWidth`, and the focused cell's right edge from your own session.

For first use, follow the README from a fresh session without reading the implementation. `Table`, `Inspect`, a theme name, `Save`, `Open`, `construction_defaults`, and `layout_default_status` are discoverable from the help index, `docs/api/SIGNATURES.md`, and `engine_capabilities()`.

## Memory

Validation does not retain the governed document. It retains a content-addressed receipt: a validation key and source fingerprints, bounded by 64 entries and 256 KiB. Python stores a weak reference. R stores the receipt under the object's address and does not store the document. `clear_runtime_cache()` drops those receipts. The second source digest and `INPUT_CHANGED_DURING_VALIDATION` still run when trust is absent. A mutation during validation must not reuse the proof. A JSON clone does not inherit the pre-image validation key.

`Rscript checks/identity-memory.R <r-library>` and `python checks/identity-memory.py`, with `PYTHONPATH` on the install, are the fresh-process checks. The R script's receipt `object.size` is the retention measurement. The Python script's traced allocation is the retention measurement. The operating-system working set is reported beside them and is not required to fall after garbage collection. A receipt at or above 200,000 bytes after the payload is dropped fails the check. `gc()` inside those two scripts is part of the retention measurement. It is not part of the timing protocol. Do not insert `gc()` into `checks/performance.R`, and do not call `gc(reset=TRUE)` between timing trials.

Above 4,000 rows, a governed source keeps typed values in column vectors and builds a row when an operation addresses it. `object.size` of the R ALTREP wrapper walks every row and is not the retention number. Measure the column vectors. A preview head of 100 rows is not the document.

## 100,000-row cost

Run `python checks/run-presentation-memory.py <r-library> <python-target> <new-output-dir> <Rscript>`. The default modes are `presentation`, `authoring`, and `closure`. The script uses a new process per trial, runs R before Python, does not call `gc()` between trials, and takes the middle of three ordered trials. Write the output only to the new directory. The closure `seconds` field is the reopen time. Construction, edit, pivot proposal, pivot commit, preview, and save are the other fields. Report them separately.

Published comparison points, which you remeasure rather than adopt:

- In-process cold reopen previously published: R 4.58 s and 1,709,338,624 bytes; Python 1.855 s and 978,075,648 bytes.
- Fresh-process closure reopen previously published: R median 4.79 s and 2,035,929,088 bytes; Python median 1.985 s and 968,867,840 bytes. That working set is not a retained-object claim.
- Fresh-process presentation previously published: R median 0.40 s; Python median 0.094 s.
- Fresh-process authoring construction previously published: R median 6.37 s; Python median 2.44 s.

The closure script counts missing cells by walking rows after the timed reopen. On a columnar source that walk materializes rows. The working set sampled after it is not the column-store size. Say so if you cite that working set.

## File replacement

On the loaded Windows path, `te_replace_file` is `MoveFileExW` with `MOVEFILE_REPLACE_EXISTING | MOVEFILE_WRITE_THROUGH`. A failed replacement raises `SAVE_REPLACE`, leaves the destination bytes, and creates no `.te-backup-` file. `list.files` needs `all.files=TRUE` to see a backup if one exists. The same helper serves `save_document`, `Save`, `Export`, and gallery index writes.

When that routine is not loaded, R renames the destination to `.te-backup-` and then renames the temporary file onto the destination. After the first rename the destination path is absent, the backup holds the old bytes, and the temporary file holds the new bytes. The installed tests call `.ti_replace_two_rename` directly so the full helper's `on.exit` does not delete the temporary file. `tableengine.replace_pause` stops in that interval for the test and is unset in ordinary use. Python `os.replace` is one same-volume replacement and creates no backup.

## Gates

Each gate applies to the capability named. Where a gate says "both", it applies to ordinary presentation and to sophisticated authoring, and the lower result is the dimension score.

**Scientific correctness.**

- 8, both. Integer zero, signed zero, missing, and suppressed stay distinct in the installed tests. A theme or style update does not change analytical values. Conditional names `significant` and `favorable` are refused. The ratio-of-sums oracle stays distinct from the mean of ratios. Count with `missing='propagate'` refuses a partial group. The closure run still reports 5 pivot cells and 5,883 missing source cells.
- 9, authoring. You recompute the four locked digests in both languages from the install, and `portable_digest` of one saved document matches across languages. The second digest refuses a source that changes during validation.
- 9, presentation. A missing cell and a suppressed cell render as specified above, and `values_digest` is unchanged by style and theme and changed by `data=`.
- 10, both. The 9-gates hold, and a hand-edited cell that breaks the integer, number, missing, or suppression contract is refused before preview. No gate is satisfied by turning validation off.

**First-use usability.**

- 8, both. The README fences for Default, Inspect, and Customize run from the install via `checks/documentation-examples.py`. You can complete the ordinary sequence and the authoring sequence in the section above without reading `R/` or `python/tableengine/`.
- 9, both. From a fresh session you find `Table`, `Inspect`, one theme name, `Save`, `Open`, `construction_defaults`, and `layout_default_status` using only the README, the help index, and `docs/api/SIGNATURES.md`.
- 10, both. The 9-gate holds, and the same session distinguishes the table theme `nocturne` from the governed style theme `light` without being told which file implements them. `layout.supplied` is explained where `explicit_presentation` is explained.

**IDE discoverability.**

- 8, both. `Table`, `Update`, and the style constructors have real formals. There is no `...` and no `**kwargs`. The forbidden export names are absent. `engine_capabilities()["discoverability"]` lists `field`, `construction_defaults`, `layout_default_status`, and `portable_digest`.
- 9, both. `command` and `propose` complete the layout keys as their own arguments in both languages. `layout_options()` returns the modes and the command actions from the schema.
- 10, both. The 9-gate holds, and `layout_options()$keys` does not offer `supplied` as a command argument while the schema still documents the stored field.

**Theme quality.**

- 8, presentation. All 32 themes resolve. Nocturne's background, foreground, font, title size, title weight, palette, grid, and radius match the values above. Body and muted contrast against each background are at least 4.5. Ordinary HTML has no unlabeled swatch list.
- 9, presentation. `dark`, `chart_grid`, the 1px separator on vellum and silence, and the title weights match the rules above. Gallery pages label series colors. Family pages do not.
- 10, presentation. The 9-gate holds on both the LF install and the CRLF install, and `design_sha256` is `bc624463…` on both. One changed payload byte raises `DESIGN_PIN`.
- Authoring. Themes are not a second design system. The 8-gate is that `style_table` does not rewrite the table theme, and a `Table()` theme does not write `layout.supplied`. The 9-gate and the 10-gate are the same rule, plus the governed theme `light` remaining a style enum. There is no extra authoring theme catalog to score.

**Visual consistency.**

- 8, presentation. You inspect the financial and scientific pages at 1280×800 and at 390×844. `$1,250.50` stays inside the 390 viewport. The blank fee stays blank. The scientific body contains `1.20 (1.00, 1.40)`.
- 9, presentation. The keyboard sequence and the wide-column scroll behave as specified, and you record the scroll numbers from your session. The five comparison themes (nocturne, studio, editorial, journal, clinical) share color with the PlotEngine pages and do not copy chart chrome.
- 10, presentation. The 9-gate holds, and a screen-reader pass confirms the missing cell's accessible name is `missing` and the region exposes its caption. Keyboard focus and contrast do not substitute for that pass.
- Authoring. The preview and the saved document do not have to look like the themed HTML. The 8-gate is that preview reports the governed mode and does not silently restyle the table. The 9-gate and the 10-gate add that a suppressed cell is readable as suppressed in the authoring render and is not given a conditional fill.

**Architecture.**

- 8, both. One ordinary table contract and one governed document. Schema versions stay `0.1` and `0.2`. Proposal version stays `1`. Native frames stay data.table and Polars. TableEngine does not import PlotEngine and does not assign into its namespace. The two presentation records stay separate.
- 9, authoring. Documents above 4,000 rows keep columns and still pass the canonical row oracle, the proposal identity test, and the pivot sum oracle. Copying a document does not advance the shared validation generation. A proposal with no live receipt recomputes the validation key rather than the canonical-text hash.
- 9, presentation. `Table()` does not build a governed document unless `authoring=` is set.
- 10, both. The 9-gates hold, and you can point to one code path for canonical JSON in each language. Empty-object repairs do not scan a spliced row payload. `layout.supplied` round-trips as an array in both languages on one saved file, byte for byte.

**Computational efficiency.**

- 8, presentation. The fresh-process median at 100,000 rows is under 5 seconds in each language.
- 8, authoring. The fresh-process construction median is under 15 seconds and the reopen median is under 15 seconds, with 5 pivot cells and 5,883 missing cells.
- 9, presentation. The median is under 1 second in R and under 0.5 seconds in Python.
- 9, authoring. Construction is under 3 seconds in R and under 2 seconds in Python. Reopen is under 5 seconds in R and under 4 seconds in Python. You report edit, proposal, commit, preview, and save separately, each under 5 seconds.
- 10, both. The 9-gates hold on three fresh-process trials, and the slowest trial is at most twice the median. The three presentation trials and the three authoring trials are separate. A fast presentation median does not satisfy an authoring gate.

**Memory behavior.**

- 8, both. `checks/identity-memory.R` and `checks/identity-memory.py` pass: after the caller drops the document, the receipt store stays under 200,000 bytes and does not contain the payload. You report the working set and do not call it retention.
- 9, authoring. A 100,000-row source of four columns retains under 64 MiB in the column store (R column-vector `object.size`, Python traced bytes of that store). The ALTREP wrapper's `object.size` is not accepted as this number.
- 9, presentation. The presentation trial's working set is recorded, and `Inspect` does not require a governed copy of the frame.
- 10, both. The 9-gates hold. After `clear_runtime_cache()` and a collection, identity entries are 0. Evicting past 64 receipts or past 256 KiB drops the oldest receipt and does not leave the dropped document reachable from the cache. A recycled object identity does not reuse another document's proof.

**Persistence.**

- 8, both. Save over an existing file replaces it. A locked destination raises `SAVE_REPLACE`, leaves the original bytes, and creates no `.te-backup-` file on the loaded Windows path. Corrupt text, a missing file, and `SAVE_DIRECTORY` are refused. `Save` / `Open` restore a table. `save_document` / `load_document` restore a document.
- 9, authoring. The two-rename fallback's interval is the one the installed test stops in, and Python `os.replace` creates no backup. A tampered proposal checksum and a stale revision are refused.
- 9, presentation. The reopened archive matches the saved archive, including digits, and the HTML export has no CR.
- 10, both. The 9-gates hold, and one document saved by R and one saved by Python are byte-identical, including `layout.supplied`. You do not claim crash atomicity of `MoveFileExW` unless you killed the process during the call.

**Accessibility.**

- 8, presentation. The missing cell carries `data-missing="true"` and `aria-label="missing"`. Contrast of body and muted text is at least 4.5 against each theme background. The financial figure is inside the 390 viewport.
- 9, presentation. The keyboard order and the wide-column scroll succeed, with the numbers recorded.
- 10, presentation. A screen-reader pass confirms the missing name and the caption. Without that pass the capability stays at most 9.
- Authoring. The 8-gate is that suppressed text is the word `suppressed` and is not a blank missing cell. The 9-gate and the 10-gate are that the same cell is exposed as suppressed in the HTML the authoring render produces. Authoring does not get a 10 from the presentation screen-reader pass alone.

**Portability.**

- 8, both. The five-process suites pass on one operating system. Tokens, one integer archive, its HTML, and the gallery are byte-equal and free of CR. The LF install and the CRLF install both report `design_sha256` `bc624463…`.
- 9, both. The four locked digests match across languages. `portable_digest` matches the SHA-256 of the canonical text without the trailing newline. Proposal fingerprints may differ across languages. The saved document does not.
- 10, both. The 9-gates hold on a second operating system, with the same canonical theme identity, or you record that the second system was unavailable and the capability stays at most 9. Qualified coexistence with PlotEngine holds in R. Python calls are module-qualified. WSL with a Python older than 3.11 is not that second system.

**Maintainability.**

- 8, both. Public names and schema versions above stay stable. New evidence is appended or written to new files. Historical `docs/qualification/ENGINEERING-HISTORY.md` paragraphs stay in place. `clear_runtime_cache()` remains the supported reset.
- 9, both. The R and Python schema files are byte-identical. A test, not a comment, refuses a forged `layout.supplied` and refuses `LAYOUT_ONLY` when a caller tries to set it.
- 10, both. The 9-gate holds, and the installed suite is the suite in this document, with `stop_on_warning` for R. A skipped corpus test is not a pass. The acceptor can rebuild the candidate from the recorded commit without a private patch.

## What you return

Return the commit and tree you installed, the R and Python versions, both checkout results, the theme identity hashes, the five-process counts, the parity receipt, the coexistence receipt, the documentation-example counts, the theme and keyboard notes, the screen-reader note or the explicit statement that you did not run one, the identity-receipt bytes, the column-store bytes, the working sets labeled as working sets, and the 100,000-row medians for presentation, construction, edit, proposal, commit, preview, save, and reopen. Give one score per capability per dimension, then the dimension score as the lower of the two. Name every limit you accepted. Leave Issue 3 open. Do not start Studio or ReportIntelligence integration in the same breath as the score.

## Implementer record

Measurements for commit `7ef3f554afbfd09f35990dc022460f507a6ea0ef` are in the Foundational 2.0.0 appendix of `docs/qualification/ENGINEERING-HISTORY.md`. That appendix does not assign a score. An acceptor remeasures against the gates above and scores ordinary presentation and sophisticated authoring separately. A later commit that only adds this handoff and that appendix installs the same product.

Measurements for the engineering after `7ba3342` are in the Foundational Excellence 3.0 appendix of `docs/qualification/ENGINEERING-HISTORY.md`. The installed commit is `6be6862370f47feba506dd8c4264dfbbe386cf20`, tree `75802d31f853a6c03a6d171264be4554c3f76bdb`. That appendix does not assign a score. The gates above are unchanged.
