# Core installation and tests

## Local development

From the repository root in a fresh virtual environment, build the required
native module before running scripts, gallery examples, agents or tests.

```sh
python -m pip install -e ".[agent,pandas,slides]" -r docs-site/requirements.txt
python -c "import tableengine._decimal_column as ext; print(ext.__file__)"
```

Repeat the install after changing the C++ source. Use a separate environment
for the built wheel. Do not inject the source tree into either test run.


Use a fresh output directory outside the source checkout. Existing Python dependencies: setuptools >=77, Polars >=1, jsonschema >=4, PyArrow >=14, pytest. Existing R dependencies: data.table, jsonlite, digest, testthat. Dependency installation is separate from these no-network reproduction commands. `Table()` imports PyArrow when it copies the admitted frame.

```text
python -m pip install --no-cache-dir --no-deps --no-build-isolation --target <fresh-python-target> <core-checkout>
python <core-checkout>/dev/checks/test-installed.py <fresh-python-target> <fresh-task-local-pytest-temp>
R CMD INSTALL --no-multiarch --library=<fresh-R-library> <core-checkout>
Rscript <core-checkout>/dev/checks/test-installed.R <core-checkout> <fresh-R-library>
Rscript <core-checkout>/tests/bounded.R <core-checkout> <fresh-R-library> <fresh-snapshot-file>
Rscript <core-checkout>/tests/scientific.R <core-checkout> <fresh-R-library> <fresh-snapshot-file>
```

Create the R library directory before installation. Rscript/R and Python must identify the intended installed runtimes. Do not reuse an existing pytest temporary path. The test runners assert the installed package path; Python adds only the chosen installation, never source/python, to sys.path. R explicitly loads the chosen library and sets the process-local shared fixture path, so corpus tests are executed rather than skipped. All tests present in this publishable checkout are core tests. Missing dependencies and failed tests are errors, not silently skipped integration cases.

The core Python suite covers supplied values, forms, guarded commands, mutation isolation, callback contracts, persistence, scientific annotations, windows and discovery. R testthat covers corpus/forms/runtime/windows; the two standalone R scripts additionally cover bounded records and scientific annotations. Fixtures and demos are synthetic and included.

## Separate owner integration suite

SC UI/transport and RI export tests are not in the core publication allowlist. Their unchanged source is retained in the separate authenticated integration bundle. They require SC-owned assets plus vendor transport, RI-owned adapters and a matching installed or source-bound RI consumer. Browser tests additionally require an authorized browser route; they are not core installation prerequisites. Do not invoke the old all-tests integration directory as a standalone core suite, or silently skip a core failure because an adapter is absent.

Integration tests retained separately: test_branch_numeric_binding.py, test_browser.py, test_direct_manipulation.py, test_export_coverage.py, test_numeric_adapter.py, test_ri_adapter.py, test_studio_demos.py, test_subtotal_export.py and test_transport.py; subtotal_fixture.py supports those export cases. Use the authenticated integration bundle's recorded dependency/layout instructions, or stage owner assets in an isolated integration root. Do not copy private SC or RI implementation into this package to make collection succeed.

Owner-workflow examples installed with TI deliberately require an explicit SC adapter root. Studio demo scripts likewise require separate SC assets and Shiny/browser dependencies. See [OWNER-WORKFLOW.md](OWNER-WORKFLOW.md), [BOUNDED.md](BOUNDED.md) and [SUBTOTAL-EXPORT.md](SUBTOTAL-EXPORT.md) for the public contracts. No canonical SC distribution is implied.
