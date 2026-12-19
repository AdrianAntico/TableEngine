# Selection, filtering, and navigation

`InteractionParams` overrides one default at a time.

| Request | Call |
| --- | --- |
| Turn editing off | `InteractionParams(editable=False)` |
| Several rows | `InteractionParams(selection="multiple")` |
| No selection | `InteractionParams(selection="none")` |
| Sort or filter off | `sorting=False` or `filtering=False` |
| 25 visible rows | `visibleRows=25` (`auto`, 10, 25, 50, or 100) |
| Pages of 5 | `pagination=True, pageSize=5` |
| Pin and the Columns menu | `pinning=True, columnVisibility=True` |

`visibleRows` does not drop rows. One page is not the whole frame. `pageSize` is an integer from 5 to 500.

The first column pins when the table has at least 8 columns. There is no argument that pins a later column or a shorter table. The jump control appears at the same width. Examples `03_search`, `06_columns`, `07_visible_rows`, and `08_pagination`.

`editable` can change browser text. It does not write the admitted value. The browser Export menu can scope to the selected rows. `Export()` cannot see that selection. Filter the frame first when the file should contain a subset.

`visibleRows` and `pagination` do not remove rows from the payload. `DataWindowParams(offset=0, limit=100, fullCount=500)` does. `grid_payload()` returns that object. `fullCount` declares the dataset size. The engine does not create rows the host did not send. On the mounted page, `TableEngineGrid.requestWindow(id, {reason: "next"})` asks for the next slice, and `TableEngineGrid.applyWindow(id, payload)` replaces the loaded rows. `TableEngineGrid.setEditable(id, true)` changes editing without rewriting cell values or remounting.
