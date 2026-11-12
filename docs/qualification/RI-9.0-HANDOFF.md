# TableEngine RI 9.0 handoff

Base: `77e38996bd96f3808de84554e8789543ab167d28` (tree `9fc26f14cdf4ba16cafd16decae9db32089c812f`). `origin/main` matched that commit when this branch was created. Branch: `grok/ri90-a11y-widths-slides`. Implementation commit: `5d940811e1e14385f289f2af6e7b49fe78820116` (tree `02ad8b43112a33b402f07bf06c6903f750c294e6`). This handoff revision is the commit after that one; use `git rev-parse HEAD` on the branch.

## Done

- Export menu buttons `te-export-all`, `te-export-filtered`, and `te-export-selected` are named at creation. Stable accessible names are "Export all rows", "Export filtered rows", and "Export selected rows" (windowed all-scope: "Export loaded window rows"). The row count stays in `aria-describedby` and in the visible label. The popup actions are `role="menu"` and the buttons are `role="menuitem"` with arrow keys, Home, End, and Escape. Escape returns focus to `.te-export`. CSV construction is unchanged.
- `ColumnStyleParams` accepts `minWidth` and `maxWidth` (integers 48–1200, `NULL`/`None` resets) in R and Python. `width` alone still fixes min = max = width. `minWidth` above the effective max, or `width` outside the bounds, raises `WIDTH_BOUNDS`. `maxWidth` alone clamps the default minimum down so min ≤ max. The tree column's 220px floor in the grid boot is unchanged. Static HTML writes `min-width`/`max-width`, and `width` only when it was given. Save/Open round-trips the fields.
- Native PowerPoint tables: `PptxFrameParams`, `SlideExportParams`, `SlideTargetParams`, `AddToSlide`, and `Export(format="pptx")`. Python writer is `python/tableengine/slides.py` (`python -m tableengine.slides add|export`). R validates, `Save`s, and calls that module. Optional extra `tableengine[slides]` = `python-pptx>=1.0.2,<2`. Missing extra raises `SLIDES_UNAVAILABLE`. Tables come from the admitted frame and resolved presentation. `values="exact"` uses `repr` for binary64 and the decimal text of wide integers. Missing cells are empty. Suppressed cells are `suppressed`. Hierarchy is flat and indented. Overflow raises `SLIDES_TABLE_OVERFLOW` unless `DataWindowParams` supplies a window.

## Tests

Fresh Python install (`/tmp/te-py`, Python 3.12.3, pytest against that install): 330 passed, 5 failed, 3 skipped. The 3 skips are the pre-existing optional jedi, mcp, and Node checks. Three failures were `import numpy` in the fresh env; after `numpy` was installed those three passed. Two failures are `tests/test_agent_coverage.py` headless Chrome `--dump-dom` waits: Chrome printed the full document (including the named export buttons) and did not exit, so the 90s wait expired. Playwright against the same Chrome binary completed the accessibility and resize checks. Do not treat the dump-dom timeout as a product failure of the export names.

`tests/slides_conformance.py` on system Python 3.12.3 with python-pptx 1.0.2 and LibreOffice 24.2.7.2: structure, exact text (`-0.0`, `0.30000000000000004`, `9007199254740993`, empty missing, `suppressed`), hierarchy without roll-up, overflow refusal, and a 5-row window all passed. LibreOffice round trip kept the table and reported no target-application text differences. python-pptx then LibreOffice re-save kept a changed cell and a changed text run. LibreOffice UNO changed a table cell (`UNO-CELL`) and a text portion and those edits survived reopen. Chart and diagram edits do not apply. Microsoft PowerPoint is not installed.

R 4.3.3, `R CMD INSTALL --library=/tmp/te-r-lib` then `Rscript checks/test-installed.R`: the suite finished with one skip (the pptx witness, because that run's `python3` did not have `tableengine[slides]`). Re-running `tests/testthat/test-slides.R` with `TABLEENGINE_PYTHON` pointed at the fresh install passed, including `executor` `python`.

`tools/build_agent_manifest.py --check`, `tools/render_agent_guide.py --check`, `tools/render_readme.py --check`, and `checks/validate-readme-showcase.py` passed.

Chromium accessibility tree (automated, not a human reader): menuitem names "Export all rows", "Export filtered rows", "Export selected rows"; descriptions "2 rows", "2 rows", "0 rows". Escape returns focus to `.te-export`. Column drag: a column with `minWidth=160` and `maxWidth=220` stopped at 220 and then at 160; `width=180` stayed at 180.

Orca 46.1 started and spoke "Screen reader on." The AT-SPI tree Orca reads then showed menu items "Export all rows", "Export filtered rows", and "Export selected rows", and focus requests on those items returned true. The Orca debug log did not record speech lines for those three names. That is an automated AT-SPI session, not a human screen-reader pass.

Conformance JSON: `docs/qualification/RI-9.0-slides-conformance.json`.

## Next

If `origin/main` is still `77e38996`, fast-forward it from this branch. If it moved, rebase this branch only and re-run the native commands. Do not force-push.

## Reproduce

```text
python -m venv /tmp/te-py
/tmp/te-py/bin/pip install '.[slides]' numpy pytest
/tmp/te-py/bin/python checks/test-installed.py /tmp/te-py/lib/python3.12/site-packages /tmp/te-pytest
R CMD INSTALL --no-multiarch --library=/tmp/te-r-lib .
TABLEENGINE_PYTHON=/tmp/te-py/bin/python Rscript checks/test-installed.R "$PWD" /tmp/te-r-lib
python tools/build_agent_manifest.py --check
python tools/render_agent_guide.py --check
python tools/render_readme.py --check
python checks/validate-readme-showcase.py
python tests/slides_conformance.py docs/qualification
```
