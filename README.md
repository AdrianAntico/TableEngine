# TableEngine

Build the same table in R and Python.

[![Version 2.0.0](https://img.shields.io/badge/version-2.0.0-3776ab)](pyproject.toml)
[![Python 3.11 or newer](https://img.shields.io/badge/Python-3.11%2B-3776ab)](pyproject.toml)
[![R](https://img.shields.io/badge/R-4.5%20and%204.6-276DC3)](DESCRIPTION)
[![Apache 2.0](https://img.shields.io/badge/license-Apache%202.0-blue)](LICENSE)
[![Documentation](https://img.shields.io/badge/docs-R%20%7C%20Python-indigo)](docs-site/docs/index.md)

![TableEngine clinic visits](docs/images/readme/launch/hero.png)

Choose TableEngine when the same prepared table has to be built in R and Python, the cells have to stay the values you supplied, and the page you send is that grid.

- **Use the same constructors in R and Python.** The [R reference](docs-site/docs/reference/r.md) and the [Python reference](docs-site/docs/reference/python.md) list one signature per constructor.
- **Show a supplied figure as itself.** The [gross domestic product](docs-site/docs/components/formatting.md) page places the published current-dollar values on the grid. TableEngine does not rank them and does not convert currency.
- **Keep an integer past 2^53 as decimal text.** The [witness](docs-site/docs/components/witness.md) page supplies 9007199254740993. The painted cell is that integer.
- **Indent a hierarchy without rolling it up.** The [population](docs-site/docs/components/hierarchy.md) page leaves region totals empty. The country figures are the published counts, not a sum.
- **Mark cells only with the comparison you write.** The [spread](docs-site/docs/components/conditional.md) page compares the stored spread with zero. The comparison does not invent a cutoff.
- **Keep a large frame in one file.** [Built for big jobs](docs-site/docs/guides/scale.md) records how long a 1,000,000-row table took on the machine that ran the harness, and how large the HTML file was.

## Install

**Python 3.11 or newer.** This package is not on PyPI yet. From a checkout:

```sh
python -m pip install .
```

Import as `tableengine`. Version 2.0.0.

**R.** Install this repository. The package needs data.table.

## A table in 30 seconds

<table>
<tr><th>R</th><th>Python</th></tr>
<tr>
<td valign="top">

```r
library(TableEngine)
library(data.table)

clinic <- data.table(region = c("North", "South", "West"), visits = c(18420, 15110, 9080))
table <- Table(clinic, title = "Clinic visits")
Export(table, "clinic.html")
```

</td>
<td valign="top">

```python
import polars as pl
import tableengine as te

clinic = pl.DataFrame({"region": ["North", "South", "West"], "visits": [18420, 15110, 9080]})
table = te.Table(clinic, title="Clinic visits")
te.Export(table, "clinic.html")
```

</td>
</tr>
</table>

Open `clinic.html`. [The same program is the getting-started page](docs-site/docs/start/python.md).

## Built for big jobs

A 1,000,000-row table took 3.31 seconds. The file was 38.54 MB.

One thousand rows and one hundred thousand rows were timed on the same machine. The middle run at each size, the host, and every trial are in [table-results.json](dev/tools/table-results.json). [Read the note](docs-site/docs/guides/scale.md).

## Real measurements

The tables in the gallery read public files retrieved on 13 December 2026.

![Annual carbon dioxide](docs-site/docs/images/rw-co2.png)

[Sources](docs-site/real-world-gallery/SOURCES.md) · [The ten tables](docs-site/docs/gallery/real-world.md)

## Launch pictures

These twelve pictures are written by [dev/examples/readme_gallery.py](dev/examples/readme_gallery.py).

<table>
<tr>
<td align="center"><img src="docs/images/readme/launch/hero.png" width="280" alt="Launch picture hero"></td>
<td align="center"><img src="docs/images/readme/launch/themes.png" width="280" alt="Launch picture themes"></td>
<td align="center"><img src="docs/images/readme/launch/ledger.png" width="280" alt="Launch picture ledger"></td>
</tr>
<tr>
<td align="center"><img src="docs/images/readme/launch/intervals.png" width="280" alt="Launch picture intervals"></td>
<td align="center"><img src="docs/images/readme/launch/hierarchy.png" width="280" alt="Launch picture hierarchy"></td>
<td align="center"><img src="docs/images/readme/launch/currency.png" width="280" alt="Launch picture currency"></td>
</tr>
<tr>
<td align="center"><img src="docs/images/readme/launch/months.png" width="280" alt="Launch picture months"></td>
<td align="center"><img src="docs/images/readme/launch/integer.png" width="280" alt="Launch picture integer"></td>
<td align="center"><img src="docs/images/readme/launch/threshold.png" width="280" alt="Launch picture threshold"></td>
</tr>
<tr>
<td align="center"><img src="docs/images/readme/launch/ink.png" width="280" alt="Launch picture ink"></td>
<td align="center"><img src="docs/images/readme/launch/quality.png" width="280" alt="Launch picture quality"></td>
<td align="center"><img src="docs/images/readme/launch/example.png" width="280" alt="Launch picture example"></td>
</tr>
</table>

## Continue

[Documentation](docs-site/docs/index.md) · [R reference](docs-site/docs/reference/r.md) · [Python reference](docs-site/docs/reference/python.md) · [Limitations](docs-site/docs/limitations.md)

## License

TableEngine is available under the [Apache License, Version 2.0](LICENSE).
Bundled components retain their own licenses. See [third-party notices](THIRD_PARTY_NOTICES).
