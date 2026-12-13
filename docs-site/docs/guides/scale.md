# Built for big jobs

A 1,000,000-row table took 3.31 seconds. The file was 38.54 MB.

Each table is two columns, an integer and its decimal text, written with Table and then one HTML export. The clock includes building the frame. The same machine recorded three runs at each size. The table shows the middle run. The HTML file includes the bundled grid.

| Rows | Seconds | File, MB |
|---:|---:|---:|
| 1000 | 0.23 | 2.01 |
| 100000 | 0.47 | 5.24 |
| 1000000 | 3.31 | 38.54 |

The host, the three runs, and the byte counts are in [table-results.json](https://github.com/AdrianAntico/TableEngine/blob/main/dev/tools/table-results.json).

Measured on Windows-10-10.0.19045-SP0. Python 3.12.6. TableEngine 2.0.0.
