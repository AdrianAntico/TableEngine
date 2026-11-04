# TableEngine 1.0.0 evidence

This file records what was executed for the 1.0.0 public surface. It does not assign readiness scores.

Source history is TableIntelligence `21b0cf891928631eddb328a5703d1e8c3fcd8f80` and its ancestors. TableIntelligence was not modified. Document schema versions remain `0.1` and `0.2`.

## Executed

- Installed Python 1.0.0: `checks/test-installed.py` against a fresh target, 84 tests passed.
- Installed R 1.0.0: `R CMD INSTALL` then `checks/test-installed.R`. The testthat suite passed, including signature and clinic-workflow tests. `tests/bounded.R`, `tests/scientific.R`, and `tests/view-order.R` passed.
- The clinic workflow checks a supplied integer zero, a calculated number from an authorized sum, a missing amount that stays missing, hierarchy nodes, a narrowed detail branch, save/reopen equality, and a caller-supplied `studio` adapter.
- Public signatures reject `...` and `**kwargs`. `layout_options` and `source_field_options` return the schema constraints.

## Performance on this machine

Python 3.12, installed tableengine 1.0.0, one process, synthetic visits. Times are seconds. Pivot commit is faster than propose because the runtime cache already holds the validated document. Interaction time was not measured.

| Rows | Build source | `document` | Group edit | Pivot propose | Pivot commit | Preview | Save | Reopen | Missing amounts |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1,000 | 0.004 | 0.205 | 0.143 | 0.245 | 0.037 | 0.021 | 0.017 | 0.022 | 59 |
| 20,000 | 0.091 | 4.004 | 2.767 | 4.534 | 0.701 | 0.381 | 0.282 | 0.257 | 1,177 |
| 100,000 | 0.589 | 19.749 | 13.927 | 23.106 | 3.711 | 1.980 | 1.368 | 1.263 | 5,883 |

Validation of the whole resident source dominates `document`, edit, and pivot propose. These numbers are one run. They are not a competitive benchmark and they do not include browser interaction.

## Not executed

- Browser rendering and interactive workflows through ShinyCapabilities. `studio` was called with a local function adapter only. The package still reports canonical SC installation as pending, and `sc-owned-studio` is not in this checkout.
- ReportIntelligence placement or export. A search of the local ReportIntelligence and shinycapabilities checkouts found no TableIntelligence or TableEngine consumer calls to update.
- Live Python refresh. `studio` accepts `refresh_handler`, and the documented Python host still does not.
- Accessibility, keyboard, and mobile interaction.
- A second machine or a warmed-versus-cold statistical performance study.

## Inapplicable here

TableEngine does not own Shiny transport or report publishing. Those workflows cannot be qualified from this package alone.

## Open product decision

`SIGNATURES.md` lists proposed constructors (`field`, `filter`, `branch`, `header`, and the related records). They are not implemented. `dataset` still accepts `field_metadata`, and `changes` remains the persisted operation record used by `commit_proposal`.
