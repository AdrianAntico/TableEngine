# Independent package performance

Fresh-process wall-clock medians in milliseconds; three repetitions each. Peak RSS includes interpreter, dependencies, input data and retained output, not isolated allocator cost. R elapsed timer resolution can show zero for sub-millisecond work. Workloads are synthetic; bytes and raw repetitions are retained. No browser render, response, virtualization or memory claim is made.

Python 3.12.14/Polars 2.1.0; R 4.5.0/data.table 1.17.0, Debian 13 Linux. See source/environment.json and results.json for processor and runtime details. Performance processes can share the machine with tests, so these are bounded observed costs rather than controlled cross-language benchmark rankings.

| Language | Rows × columns | Text length | Table | Render HTML | Save | Open | CSV | Max RSS MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Python | 100 × 5 | 12 | 75.06 | 11.17 | 1.15 | 1.07 | 0.51 | 101.8 |
| Python | 1000 × 8 | 4096 | 125.11 | 69.87 | 27.87 | 40.91 | 62.80 | 166.0 |
| Python | 1000 × 100 | 64 | 280.94 | 376.61 | 145.27 | 178.23 | 72.05 | 148.9 |
| Python | 10000 × 8 | 32 | 197.67 | 245.56 | 97.15 | 123.78 | 52.12 | 142.5 |
| Python | 100000 × 8 | 32 | 1437.17 | 2731.35 | 1109.03 | 1360.92 | 547.76 | 481.4 |
| R | 100 × 5 | 12 | 24.00 | 73.00 | 20.00 | 4.00 | 10.00 | 86.1 |
| R | 1000 × 8 | 4096 | 123.00 | 188.00 | 294.00 | 108.00 | 201.00 | 149.6 |
| R | 1000 × 100 | 64 | 295.00 | 550.00 | 326.00 | 541.00 | 1455.00 | 179.9 |
| R | 10000 × 8 | 32 | 212.00 | 277.00 | 922.00 | 213.00 | 895.00 | 133.4 |
| R | 100000 × 8 | 32 | 1764.00 | 2656.00 | 9572.00 | 2542.00 | 9170.00 | 507.6 |

Python styled workloads additionally combine column formatting, a conditional rule, a cell note and header alignment at 10k and 100k rows. They measure full data replacement as well as cheap style updates; raw results are styled-results.json. A 100k×8 plain table produces about 28.55 MB standalone HTML including vendored assets, 14.83 MB saved JSON and 14.6 MB CSV. All recorded Save/Open digests match. R Save and CSV cost around 9 seconds on that workload, a concrete optimization opportunity rather than proof of a universal scalability failure.

Reproduce with independent_performance.py, independent_performance.R and run_r.py, supplying fresh installed package paths/dependencies. Files use local temporary outputs and synthetic data. The original plain Python results precede adding styled/data-update timing to the same script; the plain columns retained in the report are unchanged. R paths in run_r.py are this audit environment and should be replaced with the intended installed R runtime.
