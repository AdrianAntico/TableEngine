# Changelog

## 2.0.0

R and Python are both version 2.0.0. This version is the current source. It has not been tagged or published to PyPI.

- `Table(data)` renders an interactive grid. Sorting, filtering, search, selection, resizing, reordering, pinning, column visibility, keyboard use, copying, CSV export, and reset are on. Pagination stays off until the call asks for it.
- R takes a data.table. Python takes a Polars frame. The two packages share the constructor and parameter names.
- Supplied values are admitted. The table does not aggregate, invent a format from a column name, or fill a missing cell.
- Integers past 2^53 are carried as decimal text. 9007199254740993 is not rounded to a JavaScript number.
- Thirty-two themes are installed. Nocturne is the default. AG Grid Community 36.3.0 ships inside the package under the MIT license.
- Licensed under the Apache License, Version 2.0. `NOTICE` and `THIRD_PARTY_NOTICES` name the attributions.
