# Changelog

## 2.0.2

- Large read-only linked tables render visible blocks from the complete offline data. Filtering and CSV export still use every matching row.
- Compatible linked updates retain the grid and its active filters. Flat tables avoid allocating tree state per row.

- OpenBytes restores a saved table or theme directly from ArchiveBytes in Python and R, without temporary files.

## 2.0.1

- Python requires the compiled decimal encoder. A missing module stops the import with installation instructions.
- Nullable floating-point columns use the same native encoder at every length and magnitude. Saved numbers preserve signed zero and binary64 precision.
- Developers can run `python -m pip install -e .` before running tests, examples or documentation tools. R and Python report package version 2.0.1. The archive format is unchanged.

## 2.0.0

R and Python are both version 2.0.0. Python installs from PyPI with `pip install tableengine` (wheels for Linux x86_64 and aarch64, macOS Intel and Apple silicon, and Windows on CPython 3.11 to 3.14). R installs from GitHub with `remotes::install_github("AdrianAntico/TableEngine")`.

- `Table(data)` renders an interactive grid. Sorting, filtering, search, selection, resizing, reordering, pinning, column visibility, keyboard use, copying, CSV export, and reset are on. Pagination stays off until the call asks for it.
- R takes a data.table. Python takes a Polars frame. The two packages share the constructor and parameter names.
- Supplied values are admitted. The table does not aggregate, invent a format from a column name, or fill a missing cell.
- Integers past 2^53 are carried as decimal text. 9007199254740993 is not rounded to a JavaScript number.
- Thirty-two themes are installed. Nocturne is the default. AG Grid Community 36.3.0 ships inside the package under the MIT license.
- Licensed under the Apache License, Version 2.0. `NOTICE` and `THIRD_PARTY_NOTICES` name the attributions.
