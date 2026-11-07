# Package boundaries

`Table()` admits a frame and draws it. It does not aggregate. An authorized sum is `pivot_measure`, and only with the owner's authority and an explicit missingness rule.

ShinyCapabilities owns the interactive host. ReportIntelligence owns report placement. PlotEngine owns charts and the theme designs. None of those repositories is edited as part of using TableEngine. `engine_capabilities()["ownership"]` records the split.

AG Grid Community 36.3.0 is vendored. Enterprise row grouping, pivoting, Excel export, and the server-side row model are not included. Do not point the grid at a CDN.

The agent runner used by MCP accepts 32 columns and 200 rows. `Table()` itself is not limited to that bound. `render_table` writes one `.html` or `.csv` name. `save_table` and `open_table` use one `.json` name. `embed_table` writes one `.html` name. The file has to be inside the explicit workspace. An existing file is kept unless `overwrite` is true. `open_table` does not create a file.

`production_SC_integration` is unsupported. A remote governed window is `window_fetch`, and one page of it is not the whole source.
