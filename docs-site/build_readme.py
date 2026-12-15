"""Write README.md and python/README.md from the docs sources."""
from __future__ import annotations

import sys
from pathlib import Path

from generate import EXAMPLES, scale_facts

ROOT = Path(__file__).resolve().parents[1]
SITE = Path(__file__).resolve().parent
GALLERY_PY = ROOT / "dev" / "examples" / "readme_gallery.py"
BANNER = (
    "hero",
    "2024 operating review. Supplies kept 88.4 percent, shown in rose, and Cash kept 96.2 percent, shown in green",
    "Supplies kept 88.4 percent, under 90 percent, in rose. Cash kept 96.2 percent, above 95 percent, in green.",
)
TILES = (
    ("themes", "The same clinic frame on nocturne, journal, and blueprint", "Three themes, one frame.", "themes"),
    ("ledger", "Kept share for five accounts, with the 2024 year in US dollars", "The year and the kept share.", "ledger"),
    ("threshold", "Five models with RMSE, cells above 0.15 filled", "A cutoff you name, already painted.", "threshold"),
    ("currency", "Five accounts with US dollar amounts, including a blank and a refund", "Dollars, including a blank cell.", "currency"),
    ("intervals", "Five endpoints with estimate, lower, and upper, three digits", "Estimate, lower, and upper.", "intervals"),
    ("hierarchy", "Clinic tree with All clinics, North, Primary, South, and West", "A tree of clinic visits.", "hierarchy"),
    ("ink", "Kept share on the light ink surface, with a mark under 90 percent", "Ink, with the mark under 90 percent.", "ink"),
    ("quality", "Completion by site, with a mark under 90 percent", "Completion, marked under 90 percent.", "quality"),
    ("months", "June and the second-quarter total in US dollars", "June under a Q2 header.", "months"),
    ("integer", "The witness integer 9007199254740993 beside ordinary counts", "9007199254740993 on the page.", "integer"),
    ("example", "Three clinic regions and their visits", "North, South, and West.", "example"),
)
LEAD = {"themes", "ledger", "threshold"}
CLINIC_PY = '''import polars as pl
import tableengine as te

clinic = pl.DataFrame({"region": ["North", "South", "West"], "visits": [18420, 15110, 9080]})
table = te.Table(clinic, title="Clinic visits")
te.Export(table, "clinic.html")
'''


def why(prefix):
    text = (SITE / "why.md").read_text(encoding="utf-8").strip()
    for folder in ("reference/", "components/", "guides/", "gallery/", "images/"):
        text = text.replace(f"]({folder}", f"]({prefix}{folder}")
    return text


def scale_line():
    _data, rows = scale_facts()
    count, seconds, size = next(item for item in rows if item[0] == 1_000_000)
    if seconds is None:
        return "The 1,000,000-row run exceeded the harness limit. The JSON records the timeout."
    return f"A 1,000,000-row table took {seconds:.2f} seconds. The file was {size / 1_000_000:.2f} MB."


def line_of(label):
    marker = f"# tile: {label}"
    for number, line in enumerate(GALLERY_PY.read_text(encoding="utf-8").splitlines(), 1):
        if line.strip() == marker:
            return number
    raise SystemExit(f"missing tile marker {label}")


def script_for(label, blob):
    line = line_of(label)
    if blob:
        return f"https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py#L{line}"
    return f"dev/examples/readme_gallery.py#L{line}"


def tile(name, alt, caption, src, href):
    return (
        '<td align="center">'
        f'<img src="{src}{name}.png" width="280" alt="{alt}">'
        f"<br>{caption}<br>"
        f'<a href="{href}">Script</a>'
        "</td>"
    )


def gallery(src, blob):
    blocks = []
    row = []
    rows = []
    for name, alt, caption, label in TILES:
        href = script_for(label, blob)
        if name in LEAD:
            if row:
                rows.append("<tr>" + "".join(row) + "</tr>")
                row = []
            blocks.append(f"![{alt}]({src}{name}.png)\n\n{caption} [Script]({href})")
            continue
        row.append(tile(name, alt, caption, src, href))
        if len(row) == 3:
            rows.append("<tr>" + "".join(row) + "</tr>")
            row = []
    if row:
        rows.append("<tr>" + "".join(row) + "</tr>")
    if rows:
        blocks.append("<table>\n" + "\n".join(rows) + "\n</table>")
    return "\n\n".join(blocks)


def fill(template, **values):
    text = template
    for key, value in values.items():
        text = text.replace("@@" + key + "@@", value)
    return text


def github():
    review_r = (EXAMPLES / "review.R").read_text(encoding="utf-8").strip()
    review_py = (EXAMPLES / "review.py").read_text(encoding="utf-8").strip()
    clinic_r = (EXAMPLES / "clinic.R").read_text(encoding="utf-8").strip()
    name, alt, caption = BANNER
    return fill(
        """# [![TableEngine — Interactive tables for R and Python](docs/images/readme/banner.png)](https://adrianantico.github.io/TableEngine/)

Publish the table in R and in Python, and hand someone the page.

[![PyPI](https://img.shields.io/pypi/v/tableengine)](https://pypi.org/project/tableengine/)
[![Python 3.11 or newer](https://img.shields.io/badge/Python-3.11%2B-3776ab)](https://pypi.org/project/tableengine/)
[![R](https://img.shields.io/badge/R-4.5%20and%204.6-276DC3)](https://github.com/AdrianAntico/TableEngine/blob/main/DESCRIPTION)
[![Apache 2.0](https://img.shields.io/badge/license-Apache%202.0-blue)](https://github.com/AdrianAntico/TableEngine/blob/main/LICENSE)
[![Documentation](https://img.shields.io/badge/docs-site-indigo)](https://adrianantico.github.io/TableEngine/)

Interactive grids powered by [AG Grid](https://www.ag-grid.com/) Community 36.3.0 (MIT).

![@@ALT@@](docs/images/readme/launch/@@NAME@@.png)

@@CAPTION@@ [Script](@@HERO@@)

@@WHY@@

## Install

**Python 3.11 or newer.** Import as `tableengine`. Version 2.0.2.

```sh
pip install tableengine
```

From a checkout, use `python -m pip install .`.

`Table` accepts a Polars or pandas frame.

**R 4.5 or 4.6.** The package needs data.table.

```r
remotes::install_github("AdrianAntico/TableEngine")
```

## The operating review

<table>
<tr><th>R</th><th>Python</th></tr>
<tr>
<td valign="top">

```r
@@REVIEW_R@@
```

</td>
<td valign="top">

```python
@@REVIEW_PY@@
```

</td>
</tr>
</table>

Open `review.html`. [The same program is the getting-started page](docs-site/docs/start/python.md).

## Clinic visits

<table>
<tr><th>R</th><th>Python</th></tr>
<tr>
<td valign="top">

```r
@@CLINIC_R@@
```

</td>
<td valign="top">

```python
@@CLINIC_PY@@
```

</td>
</tr>
</table>

Open `clinic.html`.

## Built for big jobs

@@SCALE@@

One thousand rows and one hundred thousand rows were timed on the same machine. The middle run at each size, the host, and every trial are in [table-results.json](dev/tools/table-results.json). [Read the note](docs-site/docs/guides/scale.md).

## Real measurements

The United States value for 2024 is 29298013000000 current US dollars.

![Gross domestic product, 2024, United States 29298013000000 current US dollars](docs-site/docs/images/rw-gdp.png)

[Python](docs-site/examples/rw-gdp.py) · [R](docs-site/examples/rw-gdp.R) · [Sources](docs-site/real-world-gallery/SOURCES.md) · [The ten tables](docs-site/docs/gallery/real-world.md)

## Gallery

@@GALLERY@@

## Continue

[Documentation](https://adrianantico.github.io/TableEngine/) · [R reference](docs-site/docs/reference/r.md) · [Python reference](docs-site/docs/reference/python.md) · [Limitations](docs-site/docs/limitations.md)

## License

TableEngine is available under the [Apache License, Version 2.0](https://github.com/AdrianAntico/TableEngine/blob/main/LICENSE).
Bundled components retain their own licenses. See [third-party notices](THIRD_PARTY_NOTICES).
""",
        ALT=alt,
        NAME=name,
        CAPTION=caption,
        HERO=script_for("hero", False),
        WHY=why("docs-site/docs/"),
        REVIEW_R=review_r,
        REVIEW_PY=review_py,
        CLINIC_R=clinic_r,
        CLINIC_PY=CLINIC_PY.strip(),
        SCALE=scale_line(),
        GALLERY=gallery("docs/images/readme/launch/", False),
    )


def pypi():
    review_py = (EXAMPLES / "review.py").read_text(encoding="utf-8").strip()
    raw = "https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/"
    name, alt, caption = BANNER
    pictures = "\n\n".join(
        f"![{item_alt}]({raw}{item}.png)\n\n{item_caption} [Script]({script_for(label, True)})"
        for item, item_alt, item_caption, label in TILES
    )
    base = "https://github.com/AdrianAntico/TableEngine/blob/main/"
    gdp = "https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs-site/docs/images/rw-gdp.png"
    return fill(
        """# TableEngine

Publish the table in R and in Python, and hand someone the page.

Version 2.0.2.

Interactive grids powered by [AG Grid](https://www.ag-grid.com/) Community 36.3.0 (MIT).

![@@ALT@@](@@RAW@@@@NAME@@.png)

@@CAPTION@@ [Script](@@HERO@@)

```sh
pip install tableengine
```

Python 3.11 or newer. Import as `tableengine`. Version 2.0.2.

`Table` accepts a Polars or pandas frame.

```r
remotes::install_github("AdrianAntico/TableEngine")
```

@@WHY@@

## The operating review

```python
@@REVIEW_PY@@
```

Open `review.html`.

## Clinic visits

```python
@@CLINIC_PY@@
```

Open `clinic.html`.

## Built for big jobs

@@SCALE@@

[Every trial](@@BASE@@dev/tools/table-results.json)

## Real measurements

The United States value for 2024 is 29298013000000 current US dollars.

![Gross domestic product, 2024, United States 29298013000000 current US dollars](@@GDP@@)

[Python](@@BASE@@docs-site/examples/rw-gdp.py) · [R](@@BASE@@docs-site/examples/rw-gdp.R)

## Gallery

@@PICTURES@@

[TableEngine on GitHub](@@REPO@@) · [Apache License 2.0](@@BASE@@LICENSE)
""",
        ALT=alt,
        RAW=raw,
        NAME=name,
        CAPTION=caption,
        HERO=script_for("hero", True),
        WHY=why(base + "docs-site/docs/"),
        REVIEW_PY=review_py,
        CLINIC_PY=CLINIC_PY.strip(),
        SCALE=scale_line(),
        BASE=base,
        GDP=gdp,
        PICTURES=pictures,
        REPO=base[:-1],
    )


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
