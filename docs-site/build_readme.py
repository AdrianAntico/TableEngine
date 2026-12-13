"""Write README.md and python/README.md from the docs sources."""
from __future__ import annotations

import sys
from pathlib import Path

from generate import EXAMPLES, scale_facts

ROOT = Path(__file__).resolve().parents[1]
SITE = Path(__file__).resolve().parent
PICTURES = (
    "hero", "themes", "ledger", "intervals", "hierarchy", "currency",
    "months", "integer", "threshold", "ink", "quality", "example",
)

CLINIC_PY = '''import polars as pl
import tableengine as te

clinic = pl.DataFrame({"region": ["North", "South", "West"], "visits": [18420, 15110, 9080]})
table = te.Table(clinic, title="Clinic visits")
te.Export(table, "clinic.html")
'''


def why(prefix):
    text = (SITE / "why.md").read_text(encoding="utf-8").strip()
    for folder in ("reference/", "components/", "guides/"):
        text = text.replace(f"]({folder}", f"]({prefix}{folder}")
    return text


def scale_line():
    _data, rows = scale_facts()
    count, seconds, size = next(item for item in rows if item[0] == 1_000_000)
    if seconds is None:
        return "The 1,000,000-row run exceeded the harness limit. The JSON records the timeout."
    return f"A 1,000,000-row table took {seconds:.2f} seconds. The file was {size / 1_000_000:.2f} MB."


def gallery():
    cells = []
    for index, name in enumerate(PICTURES):
        if index % 3 == 0:
            cells.append("<tr>")
        cells.append(
            f'<td align="center"><img src="docs/images/readme/launch/{name}.png" width="280" alt="Launch picture {name}"></td>'
        )
        if index % 3 == 2:
            cells.append("</tr>")
    return "<table>\n" + "\n".join(cells) + "\n</table>"


def github():
    r = (EXAMPLES / "clinic.R").read_text(encoding="utf-8").strip()
    return f"""# TableEngine

Build the same table in R and Python.

[![Version 2.0.0](https://img.shields.io/badge/version-2.0.0-3776ab)](pyproject.toml)
[![Python 3.11 or newer](https://img.shields.io/badge/Python-3.11%2B-3776ab)](pyproject.toml)
[![R](https://img.shields.io/badge/R-4.5%20and%204.6-276DC3)](DESCRIPTION)
[![Apache 2.0](https://img.shields.io/badge/license-Apache%202.0-blue)](LICENSE)
[![Documentation](https://img.shields.io/badge/docs-R%20%7C%20Python-indigo)](docs-site/docs/index.md)

![TableEngine clinic visits](docs/images/readme/launch/hero.png)

{why("docs-site/docs/")}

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
{r}
```

</td>
<td valign="top">

```python
{CLINIC_PY.strip()}
```

</td>
</tr>
</table>

Open `clinic.html`. [The same program is the getting-started page](docs-site/docs/start/python.md).

## Built for big jobs

{scale_line()}

One thousand rows and one hundred thousand rows were timed on the same machine. The middle run at each size, the host, and every trial are in [table-results.json](dev/tools/table-results.json). [Read the note](docs-site/docs/guides/scale.md).

## Real measurements

The tables in the gallery read public files retrieved on 13 December 2026.

![Annual carbon dioxide](docs-site/docs/images/rw-co2.png)

[Sources](docs-site/real-world-gallery/SOURCES.md) · [The ten tables](docs-site/docs/gallery/real-world.md)

## Launch pictures

These twelve pictures are written by [dev/examples/readme_gallery.py](dev/examples/readme_gallery.py).

{gallery()}

## Continue

[Documentation](docs-site/docs/index.md) · [R reference](docs-site/docs/reference/r.md) · [Python reference](docs-site/docs/reference/python.md) · [Limitations](docs-site/docs/limitations.md)

## License

TableEngine is available under the [Apache License, Version 2.0](LICENSE).
Bundled components retain their own licenses. See [third-party notices](THIRD_PARTY_NOTICES).
"""


def pypi():
    raw = "https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/"
    pictures = "\n".join(f"![Launch picture {name}]({raw}{name}.png)" for name in PICTURES)
    base = "https://github.com/AdrianAntico/TableEngine/blob/main/"
    return f"""# TableEngine

Build the same table in R and Python.

Version 2.0.0.

```sh
pip install tableengine
```

Import as `tableengine`.

{why(base + "docs-site/docs/")}

## A table in 30 seconds

```python
{CLINIC_PY.strip()}
```

Open `clinic.html`.

## Built for big jobs

{scale_line()}

[Every trial]({base}dev/tools/table-results.json)

## Pictures

{pictures}

[TableEngine on GitHub]({base[:-1]}) · [Apache License 2.0]({base}LICENSE)
"""


def emit(check):
    planned = {
        ROOT / "README.md": github(),
        ROOT / "python" / "README.md": pypi(),
    }
    if check:
        drifted = [str(path.relative_to(ROOT)) for path, text in planned.items() if path.read_text(encoding="utf-8") != text]
        if drifted:
            raise SystemExit("README drift: " + ", ".join(drifted))
        print("README matches")
        return
    for path, text in planned.items():
        path.write_text(text, encoding="utf-8", newline="\n")
    print("wrote README.md and python/README.md")


if __name__ == "__main__":
    emit("--check" in sys.argv)
