# TableEngine

Build the same table in R and Python.

Version 2.0.0.

```sh
pip install tableengine
```

Import as `tableengine`.

Choose TableEngine when the same prepared table has to be built in R and Python, the cells have to stay the values you supplied, and the page you send is that grid.

- **Use the same constructors in R and Python.** The [R reference](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/docs/reference/r.md) and the [Python reference](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/docs/reference/python.md) list one signature per constructor.
- **Show a supplied figure as itself.** The [gross domestic product](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/docs/components/formatting.md) page places the published current-dollar values on the grid. TableEngine does not rank them and does not convert currency.
- **Keep an integer past 2^53 as decimal text.** The [witness](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/docs/components/witness.md) page supplies 9007199254740993. The painted cell is that integer.
- **Indent a hierarchy without rolling it up.** The [population](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/docs/components/hierarchy.md) page leaves region totals empty. The country figures are the published counts, not a sum.
- **Mark cells only with the comparison you write.** The [spread](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/docs/components/conditional.md) page compares the stored spread with zero. The comparison does not invent a cutoff.
- **Keep a large frame in one file.** [Built for big jobs](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/docs/guides/scale.md) records how long a 1,000,000-row table took on the machine that ran the harness, and how large the HTML file was.

## A table in 30 seconds

```python
import polars as pl
import tableengine as te

clinic = pl.DataFrame({"region": ["North", "South", "West"], "visits": [18420, 15110, 9080]})
table = te.Table(clinic, title="Clinic visits")
te.Export(table, "clinic.html")
```

Open `clinic.html`.

## Built for big jobs

A 1,000,000-row table took 3.31 seconds. The file was 38.54 MB.

[Every trial](https://github.com/AdrianAntico/TableEngine/blob/main/dev/tools/table-results.json)

## Pictures

![Launch picture hero](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/hero.png)
![Launch picture themes](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/themes.png)
![Launch picture ledger](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/ledger.png)
![Launch picture intervals](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/intervals.png)
![Launch picture hierarchy](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/hierarchy.png)
![Launch picture currency](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/currency.png)
![Launch picture months](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/months.png)
![Launch picture integer](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/integer.png)
![Launch picture threshold](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/threshold.png)
![Launch picture ink](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/ink.png)
![Launch picture quality](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/quality.png)
![Launch picture example](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/example.png)

[TableEngine on GitHub](https://github.com/AdrianAntico/TableEngine/blob/main) · [Apache License 2.0](https://github.com/AdrianAntico/TableEngine/blob/main/LICENSE)
