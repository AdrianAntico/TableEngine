# Independent qualification of the current TableEngine 2.0.0 candidate

This is the procedure for the candidate you install. It is not a score, and it is not a renamed copy of `docs/qualification/procedures/INDEPENDENT-QUALIFICATION-1.2.0.md` or `docs/qualification/procedures/INDEPENDENT-QUALIFICATION-2.0.md`. Those files remain the historical procedures for the commits they name. Do not apply their commit names, their published timings, or their appendices to this candidate.

The implementer does not award Product-Ready 10. A score is valid only when you record it from runs you performed on the commit you name.

## Identify the candidate

From a clean checkout of the commit you were given:

- `git status --short` is empty.
- Record `git rev-parse HEAD`, `git rev-parse HEAD^{tree}`, and `git rev-parse HEAD^`.
- `DESCRIPTION` and `pyproject.toml` both say version `2.0.0`.
- Document schema versions stay `0.1` and `0.2`. Proposal version stays `1`. `changes=` stays the replay key.

If your checkout changes `R/`, `src/`, `python/tableengine/`, `inst/`, `tests/`, or `dev/fixtures/` after that commit, it is a different candidate. Re-run the suites.

Do not modify PlotEngine, SupervisedLearningIntelligence, ShinyCapabilities, or ReportIntelligence while you qualify TableEngine. Leave Issue 3 open.

## What this candidate is

Two modes share one renderer.

Ordinary presentation is `Table()` on a data.table or a Polars frame, typed styles, `Update`, `Inspect`, `Render`, `Save`, `Open`, and `Export`, and the 32 pinned themes.

Governed authoring is `dataset` / `document`, `command`, proposals, `style_table`, revisions, suppression, uncertainty text, authorized aggregation, windows, and `save_document` / `load_document`.

The shared contract is typed cells, missingness, source identity, canonical JSON, and the theme pin.

A language-private proposal fingerprint is a limit: the saved document is the cross-language identity. Studio, ReportIntelligence, ShinyCapabilities, and PlotEngine are outside this qualification. Leaving them unchanged neither grants nor withholds a score.

## Install

Use a clean library. Name the R and Python versions you actually run. Create the R library directory before `R CMD INSTALL`. Import `tableengine` from the install target, not from the source tree.

Published install, from `docs/guides/TESTING.md`:

```text
python -m pip install --no-cache-dir --no-deps --no-build-isolation --target <fresh-python-target> <checkout>
python <checkout>/dev/checks/test-installed.py <fresh-python-target> <fresh-pytest-temp>
R CMD INSTALL --no-multiarch --library=<fresh-R-library> <checkout>
Rscript <checkout>/dev/checks/test-installed.R <checkout> <fresh-R-library>
```

The Python target must satisfy the declared dependencies: Polars, jsonschema, and PyArrow >=14. `Table()` and `WindowSource` import PyArrow when they copy the admitted frame. PyArrow is not a new public argument. A fresh install that includes the declared dependencies must be able to construct `Table()`.

`dev/checks/test-installed.R` prepends the library, checks that the loaded package lives there, sets `TI_CORPUS` to `<checkout>/fixtures`, and runs testthat with `stop_on_failure` and `stop_on_warning`.

`dev/checks/test-installed.py` inserts only the install target on `sys.path`, checks `tableengine.__file__` is inside that target, and runs pytest. The temporary directory must not already exist.

Also run, with fresh output paths:

- `Rscript tests/bounded.R <checkout> <r-library> <new-output>`
- `Rscript tests/scientific.R <checkout> <r-library> <new-output>`
- `Rscript tests/view-order.R <r-library>`
- `python dev/checks/documentation-examples.py <checkout> <new-output> --rscript <Rscript>`, with `PYTHONPATH` on the Python install and `R_LIBS` on the TableEngine library plus its dependency libraries. Record the counts it prints.
- `python dev/checks/theme-canonical.py <checkout> --rlib <r-library> --python-target <python-target>`
- `Rscript dev/checks/identity-memory.R <r-library>` and `python dev/checks/identity-memory.py` with `PYTHONPATH` on the install.

A wheel built with `pip wheel --no-deps` and installed with `pip install --target` is the same package if `tableengine.__file__` resolves inside that target. Record the wheel path and its SHA-256 if you use one.

Run the installed suite once for the functional result. For stability, run it in five fresh processes and require the same pass count. One process is not a stability study. Do not reuse a pytest temporary directory.

## Public surface

Inspect the installed signatures. `Table`, `Update`, and the style constructors take explicit arguments. There is no `...` and no `**kwargs`. Public exports do not add `save`, `load`, `capabilities`, `filter`, or a `ti_` name. `portable_digest` stays exported.

These calls are the ordinary contract. Confirm them from the install, without reading private helpers:

- A length-one atomic broadcasts. A list or an unnamed vector with one entry per target assigns positionally. A named vector or dict assigns only the names it carries.
- `NULL` / `None` clears. Omitting an argument leaves the previous value.
- Two `Update` calls equal one `Update` that supplies the same final properties.
- `HeaderPath` of a string, or of a flat list of strings, is one shared path. A dict or named list is selective. A list of paths assigns one path per column. Depth 1 stores the group only. A deeper path stores the group and the path. There is no rowspan.
- `FootnoteStyle` on `Update` replaces footnotes. `AnnotationStyle` on `Update` appends. A marker does not broadcast.
- `Authoring=` builds a governed document beside the table. `Update(data=)` raises `AUTHORING_DATA` while authoring is set.
- R input is a data.table or a named list of atomics. Python input is a Polars frame or a column dict.

`docs/api/SIGNATURES.md`, `help(package="TableEngine")`, and `engine_capabilities()` are the discoverable index. The README examples are executed by `dev/checks/documentation-examples.py`. An example that needs an unpublished environment variable or a private object is a failure of this section.

## Snapshot ownership

Admission keeps a native frame so plain rendering can run on columns. Canonical JSON does not include it. `Save` / `Open` and `project_authoring` have no native frame. A style-only `Update` keeps the admitted frame. `Update(data=)` replaces it.

The native frame must not follow later writes to the caller's object.

Python. `DataFrame.clone()` and `from_arrow(frame.to_arrow())` share Arrow buffers. A numpy array used to build the frame stays writable and can alias those buffers. Admission copies each Arrow buffer once. After `Table()` or `WindowSource()`, writing that numpy array, replacing a column, extending the frame, reordering columns, or deleting the caller must leave `Render`, `values_digest`, `Save`/`Open`, and `Export` on the admitted values. A second table built from the same frame stays on those values too. The installed tests `test_admitted_table_ignores_caller_mutation`, `test_native_snapshot_and_portable_body_render_the_same_text`, and `test_window_source_keeps_admitted_values_after_caller_writes` are that check.

R. `data.table::copy` duplicates column vectors. `setcolorder` and `setnames` rewrite the caller's names vector in place, so the admitted names are separate copies. After `Table()` or `window_source()`, `set`, `:=`, `setcolorder`, and `setnames` on the caller must leave the rendered table, the digest, `Save`/`Open`, and `Export` on the admitted columns. The installed tests `an admitted table keeps its values when the caller mutates` and the window test cover that.

Do not replace this with a per-cell Python copy. The buffer copy is the isolation. Measure it before deciding it is too expensive. On the plain shape below, the copy is part of admission, not of render.

## Columnar rendering

Plain integer and string columns render from the native snapshot. Numbers, dates, logicals, rules, cell notes, hierarchy, uncertainty, and suppression use the portable columns. `Open()` and a table whose native frame was removed must produce the same HTML as the table that still has the snapshot. The installed path test locks script text, `&`, quotes, `café`, a snowman, a long repeated token, a missing cell, a grouped header, a cell note, and a conditional mark.

Recompute these digests in both languages from the install:

| Case | SHA-256 |
| --- | --- |
| Integer archive locked by the tests | `afc86eb084903fecfca25b02b7c8783e43f0341d17641ada160658df769bc72a` |
| One row `id="a1"`, `amount=0L` | `b0e31b9d85f524ecd1a827c5d1ade1fc17677ce232d1893e68fe308afb5c997f` |
| Zero-row character and integer columns | `52328ef25f75b478dbaf53f84dcf5304233c361bc770ab55adc59ce1c588e091` |
| Doubles `0, 1.2, 1e-7, 1e-4, 1e12, -1000000.25, NA` | `08054bbea0875bbc86c1c36e7dd2ded455d6d048074d01fb342254a82a65650b` |

A style-only `Update` keeps `values_digest`. `Update(data=)` recomputes it. A theme change keeps it and keeps the authoring document's `portable_digest`.

Supported binary64 values survive `Save` / `Open` in both languages, including negative zero as the JSON token `-0.0`. Values that differ, including `1` and `1 + 2^-52`, keep different digests. The locked double digest above stays on the historical short tokens when those tokens already round-trip. An integer that fits in binary64 and is at most `2^53` in absolute value is a JSON number. A larger integer, including `2^53 + 1` and signed 64-bit extremes, is an exact decimal string. Opening that string restores an R character decimal or a Python `int`. It is not converted to a double. Percent and scientific formats on an integer that is not an exact binary64 at most `2^53` raise `INTEGER_RANGE`.

Datetimes keep fractional seconds. An R POSIXct value keeps the column timezone. A Python datetime is formatted with `isoformat()` and is not converted to the local zone. Two values a millisecond apart stay distinct through admission, `values_digest`, `Save` / `Open`, and render.

`header=` is the constructor name on `command` and `propose`. `headers=` remains accepted and is still the stored layout key. Passing both raises `HEADER_ARGUMENT`.

On Windows, replacing a destination that another handle has open raises `SAVE_REPLACE`, leaves the original bytes, and creates no `.te-backup-` file. On other systems, `rename` replaces the directory entry while an open descriptor still reads the old inode: the replacement succeeds, the path has the new bytes, and there is still no backup. The native Windows call remains `MoveFileExW` with `MOVEFILE_REPLACE_EXISTING | MOVEFILE_WRITE_THROUGH`.

Known cross-language HTML differences, which the suites already allow: R does not escape an apostrophe, and Python's HTML escape does. An R equality comparison uses `identical`, so `1L` and `1.0` are not equal. Do not "fix" either by making the languages look the same.

Theme identity is the LF byte image of the PlotEngine catalog. Catalog size 517,857. SHA-256 `bc6244635defa88eea3d2211d92e3f1ed13251b6f1ffef61999c389b2d8a45a6`. Pin commit `a44d2988333ed5a86762453b75086a9eb6221be2`. 32 themes. The default and the second catalog name is `nocturne`, background `#100C2A`. `python dev/checks/theme-canonical.py` is the scripted check. `design_sha256` stays that digest on a CRLF checkout. Changing one catalog byte raises `DESIGN_PIN`.

## Performance

Keep admission, render, export, and the process working set separate. Do not call `gc()` inside a timed section. Do not adopt a number from the retired implementer history or from an older appendix. Remeasure.

Plain shape, 0-based index `i`:

- `id`: `"r" + i`
- `region`: `North` when `i` is even, otherwise `South`
- `period`: `2025` when `i` is divisible by 3, otherwise `2024`
- `amount`: missing when `i` is divisible by 17, otherwise `i mod 50` as an integer

Extra columns `c5` onward are missing when `i` is divisible by the column number, otherwise `i mod 100`.

For this 4-column shape the HTML size is part of the result you record. A candidate whose renderer matches this one produces 823,435 bytes at 10,000 rows, 8,271,195 bytes at 100,000 rows, 33,397,075 bytes at 400,000 rows, and 83,648,833 bytes at 1,000,000 rows. A different byte count means the rendered text changed. Investigate that before comparing times.

Record 10,000, 100,000, 400,000, one 1,000,000-row run, and one wider frame (10,000 by 64, or 100,000 by 16). Conditional and scientific rendering do more work than the plain path. A slower conditional run is not, by itself, a failed plain path.

The working set after `del` and `gc()` need not return to the baseline. Windows and the Python allocator keep arenas. The failed case is a live `Table` or window frame that remains reachable after the caller dropped it. `gc.get_objects()` in Python, after collection, should show no `constructor == "Table"` object from the released cycle.

`Rscript dev/checks/identity-memory.R` and `python dev/checks/identity-memory.py` are the governed-receipt checks. A receipt at or above 200,000 bytes after the payload is dropped fails that check. `object.size` of an R ALTREP wrapper is not the column-store size.

## Visual output and accessibility

Generate or open the gallery from the install. `docs/REPRODUCE.md` is the generation procedure. Check the pages you open for a replacement character, a missing image, a broken relative link, a stretched screenshot, clipped currency, and an example that calls a removed argument.

At 1280 by 800 and at 390 by 844, device scale 1:

- The scroll region has `role="region"`, `tabindex="0"`, and an accessible name.
- A missing numeric cell is empty, has `data-missing="true"`, and `aria-label="missing"`. It does not show the word `missing`.
- A grouped header is a `th` with `scope="colgroup"`.
- A scientific interval rendered with `UncertaintyStyle(..., digits=2)` contains the supplied text, for example `1.20 (1.00, 1.40)`.
- From the scroll region, ArrowDown enters the grid. Arrow keys move among header and body cells. End moves to the last cell in the current row.
- A cell value that contains `<script>` is text, not an element, and does not open a dialog.

These are DOM and keyboard checks. They are not a screen-reader qualification. Record a screen-reader result only from a supported reader you actually ran. If you did not run one, say so. WSL with Python older than 3.11 is not a second operating system. If that system is unavailable, say so.

## How to record the result

Score ordinary presentation and governed authoring separately where a behavior belongs to both. The lower result is the one you report. A limit you accept has to be named. An unnamed limit is not an 8. Disabling a check, widening a hash, or dropping a test is not a higher score.

Write your own totals: commit, tree, parent, R version, Python version, Polars version, install paths, test counts, documentation-example counts, theme digest, the plain-table byte sizes, and the admission, render, export, and working-set figures you measured. the retired implementer history is the implementer's history. It is not your score.
