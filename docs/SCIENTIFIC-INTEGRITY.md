# Scientific integrity and portable admission

TableEngine renders caller-prepared values. A successful admission must preserve a supported value exactly; an unsupported representation must produce a refusal. Display formatting is separate from admitted values. These rules apply to the ordinary `Table` lifecycle as well as agent adapters.

## Values and time

Python formats Polars nanosecond timestamps before converting to Python objects. Their nine fractional digits and timezone offsets, including historical second-resolution offsets, stay in portable text, rendered payloads and Save/Open. Millisecond and microsecond timestamps also retain their native precision. Dates and timestamps outside the supported host temporal range are refused before admission. Portable timestamps preserve the instant and explicit offset; a named IANA zone is not a separate persisted field.

R POSIXct carries binary64 seconds. Serialization separates whole seconds, the nanosecond decimal fraction and the supplied zone offset. It refuses a value whose nanosecond decimal does not round-trip to the supplied binary64 seconds. This avoids `%OS6` truncation. An arbitrary sub-nanosecond POSIXct value is unsupported; it is not silently rounded. R reopens portable nanosecond timestamp text without converting it through POSIXct.

R authoring projection restores integers through the same exact decimal restoration used by Open. Wide values stay exact decimal strings where an R int32 would overflow. Save/Open can carry signed/unsigned 64-bit decimal values across languages. The R agent authoring adapter uses native int32 or bit64: it explicitly refuses values outside `[-9223372036854775807, 9223372036854775807]`, including bit64's reserved minimum sentinel. That adapter limit does not prevent Open or governed projection from preserving those decimal values. Python's agent adapter supports Int64 and nonnegative UInt64; larger or mixed out-of-range columns are refused.

An agent number must be a finite numeric value. Numeric strings, nonfinite values and lossy integer-to-double conversion are refused. The Python-to-R adapter transports exact integer input as decimal text before R's JSON parser can round it. Declared types survive null-only and empty columns.

## Persistence

Open validates unique JSON object keys, document version, unique column order, exact column/type identities, array lengths, scalar type compatibility, temporal text, suppression indices, presentation shape and target identities before returning a table. Stored presentation properties are checked using the public Params constructors. Unknown properties and ineffective targets are refused. Valid Save output continues to reopen in either language; binary64 values and decimal integers remain separate portable types.

## Comparisons and presentation

Integer conditional rules compare mathematical values without casting exact integers to imprecise floating point. R's decimal integer storage is compared by sign and decimal magnitude against the exact integral part of a finite binary64 threshold; it is never ordered lexicographically as a measurement. Missing values never match a rule. Ordinary numeric integer/double equality is independent of R storage mode.

An explicit estimate format composes with the supplied interval: `ColumnStyleParams` supplies the estimate/interval formatting overrides and `UncertaintyStyleParams` supplies the bounds and fallback digits. Currency, percent, grouping and scientific notation do not silently remove the interval. Currency plus percent remains an explicit format conflict. Underlying estimates and bounds remain unchanged.

The shared grid exporter evaluates supported compound text filters recursively, including AND/OR, while retaining supplied hierarchy ancestors. Filtered export uses the complete filtered client data, not only the current pagination page. File export still writes admitted values; a browser export retains its existing nonnumeric formula-text protection.

## Reproducible checks

Independent audit tests remain unchanged on `dots/independent-product-audit-20261108` at `38cbe37e1a413040d3df2d524d5431137c82f765`. Implementation regressions are `tests/test_scientific_closure.py` and `tests/testthat/test-scientific-closure.R`.

Use fresh installed packages and external output directories:

```text
python dev/checks/test-installed.py <python-target> <fresh-pytest-temp>
Rscript dev/checks/test-installed.R <repo> <R-library>
node dev/checks/compound-filter-test.js
python dev/checks/scientific-browser.py --output <fresh-external-directory> --r-pages <installed-R-HTML-directory>
python dev/tools/build_agent_manifest.py --check
python dev/tools/render_agent_guide.py --check
python -m pytest tests/test_readme_launch.py -q
```

`dev/checks/browser_runtime.py` selects an installed supported Chromium browser; `TABLEENGINE_BROWSER` explicitly selects another executable. JavaScript function checks are not browser evidence. The browser driver downloads actual CSV files, reads native cells, checks instance/selection preservation, and captures responsive R/Python pages. These checks do not establish full assistive-technology qualification, cross-platform R support, universal performance, or independent Product-Ready certification.
