# Offline grid and chart runtime

The bike report contains 294 paired predictions. Its later case table opens with a 100-row window. The same installed ReportIntelligence publication code, Chrome viewport, selection, feature, filter, CSV and PDF assertions were used throughout. Before used TableEngine 4d40a5a81dc86fa6e13d707a934a552dd1e2883b and PlotEngine 7d5fcde04d4210fcc42eef1750dbe548dab4c7df. After uses the TableEngine changes here and [PlotEngine 832bad7e](https://github.com/AdrianAntico/PlotEngine/commit/832bad7ea3d3312aed37188c95b173aea3f3216f). RI was f0694f6238551125f9030def6a9dba183d71eaa2.

| Milliseconds, medians | R before | R after | Python before | Python after |
|---|---:|---:|---:|---:|
| TableEngine.mount, grid runtime already loaded (3 fresh browsers each) | 139.3 | 123.3 | 136.8 | 116.8 |
| Native updateGridOptions during search (same diagnostic) | 22.1 | 23.1 | 23.7 | 22.4 |
| Scroll to correct later table rows (5 fresh browsers each) | 400 | 420 | 400 | 383 |
| Filter to correct rows (5 browsers) | 108 | 110 | 104 | 105 |
| Whole reader task including PDF and filter restoration (5 browsers) | 3112 | 3014 | 2723 | 2727 |

The handwritten Jinja report took 1381 ms for the complete task. It uses direct ECharts and ordinary HTML tables; it is a product comparison with different widgets. Each complete task checked both predictions, the selected feature, exact matching CSV values, 294 rows in 42 printed periods, and the restored filter. Results are descriptive and include ordinary cold-browser variation. An earlier prototype removed selection scans and redundant theme construction alone without a measurable mount benefit.

TableEngine eliminated two full selection-preservation scans on window replacement and an unused theme construction on automatic viewport sizing. Module registration is shared across grids using the same registry and module. The hidden export menu now calculates its scopes when opened. The initial horizontal scrollbar calculation uses the browser's first ResizeObserver delivery where supported; this last change moves a geometry read out of synchronous mount. The complete-action numbers above include the subsequent frames. A separate experiment reduced native row overscan from 10 to 3 on normal windowed grids, built 24 instead of 31 rows initially, and had overlapping mount times. The shipped default retains the upstream buffer.

The [grid probes](grid-runs.json), [buffer experiment](buffer-experiment.json), [complete reader actions](reader-runs.jsonl) and [instrumented grid mount phases](mount-phases.json) preserve the individual observations. To repeat from the prior and current offline bike bundles, run `python measure.py BEFORE AFTER` in a fresh directory and `python profile-mount.py AFTER`. For the complete task run `python measure-reader.py PATH_TO_LINKED_INVESTIGATION BEFORE AFTER`. Use the [matched reader harness](https://github.com/AdrianAntico/ReportIntelligence/tree/f0694f6238551125f9030def6a9dba183d71eaa2/docs/competitive/suite/desktop-reader/linked-investigation) and its Playwright environment.

In five additional instrumented cold mounts on each host, native AG Grid createGrid took 119.4 ms in R and 118.3 ms in Python. Complete synchronous TableEngine mount medians in that instrumented series were 125.8 and 125.3 ms respectively. Scrollbar visibility agreed with actual overflow at 1440, 390 and 1440 pixels, and a selected row survived filtering and clearing the filter on both hosts. [State checks](scroll-and-selection.json).
