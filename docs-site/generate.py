"""Write the documentation pages from the example programs and the measured JSON."""
from __future__ import annotations

import inspect
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
SITE = Path(__file__).resolve().parent
DOCS = SITE / "docs"
EXAMPLES = SITE / "examples"
REPO = "https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/"

COMPONENTS = [
    ("data", "Data", "A table is the frame you pass and the title you pass.", "clinic", "clinic.html", [
        "The frame has three rows. The visits are the numbers in the frame.",
        "The default theme is nocturne.",
        "Search, filtering, and CSV export stay on unless InteractionParams turns them off.",
    ]),
    ("grouping", "Grouping", "Place one header path over the columns you name.", "rw-treasury", "rw-treasury.html", [
        "The path Percent is one header over the three yield columns.",
        "The latest row is 2026-12-10: two-year 4.78, ten-year 4.93, spread 0.15.",
    ]),
    ("hierarchy", "Hierarchy", "Indent each row by the depth you supply, and show the published counts.", "rw-population", "rw-population.html", [
        "Depth 0 is the region. Its population cell is empty in the file.",
        "Depth 1 is the country. The United States figure is 340003797.",
        "Name and Population are wide enough to read the header and the country.",
    ]),
    ("formatting", "Formatting", "Set the currency, the digits, and the grouping on the columns you name.", "rw-gdp", "rw-gdp.html", [
        "The unit is current US dollars. The call sets currency to USD.",
        "Twelve countries. The United States value is 29298013000000.",
        "This column is currency, with grouping and two digits.",
    ]),
    ("witness", "Exact integer", "Show 9007199254740993 as that integer.", "witness", "witness.html", [
        "The page prints 9007199254740993.",
        "digits is 0. Grouping is off.",
        "The R program uses bit64, a suggested package, so the value stays an integer64.",
    ]),
    ("conditional", "Conditional mark", "Color a cell from the comparison you write.", "rw-spread", "rw-spread.html", [
        "The comparison is lt and the value is 0. Both are arguments.",
        "The comparison uses the stored spread.",
        "The operating review fills kept share: Cash 96.2 percent in green, Supplies 88.4 percent in rose.",
    ]),
    ("interactive", "Interactive grid", "Leave search, filters, and CSV export on for a table a reader will use.", "rw-earthquakes", "rw-earthquakes.html", [
        "This call leaves search, filtering, and CSV export on.",
        "The program sorts by magnitude before Table.",
        "The window is 1 June through 30 November 2026. The file has 83 earthquakes.",
    ]),
    ("exports", "Exports", "Write the HTML page, or a CSV of the cells.", "exports", "exports.html", [
        "format html is the page. format csv is the admitted cells, one row per line.",
        "This program writes the HTML page and the CSV.",
    ]),
    ("uncertainty", "Uncertainty", "Show the published uncertainty beside the mean.", "rw-co2", "rw-co2.html", [
        "The last row is 2025: mean 425.63 ppm, supplied uncertainty 0.05 ppm.",
        "The footnote states that supplied uncertainty.",
    ]),
    ("footnotes", "Footnotes", "Put the sentence you want under the table.", "rw-co2", "rw-co2.html", [
        "The footnote states the supplied uncertainty, 0.05 ppm for 2025.",
        "The same program is the uncertainty page.",
    ]),
]

GALLERY = [
    ("rw-gdp", "Gross domestic product", "The 12 largest published 2024 values, current US dollars. The United States value is 29298013000000."),
    ("rw-treasury", "Treasury yields", "The last 21 dates with both prints. The latest is 2026-12-10: two-year 4.78, ten-year 4.93, spread 0.15."),
    ("rw-earthquakes", "Earthquakes", "83 earthquakes of magnitude 6 and above, 1 June through 30 November 2026, sorted by magnitude, with search left on."),
    ("rw-co2", "Annual carbon dioxide", "47 years, 1979 through 2025. The last row is 2025: mean 425.63 ppm, supplied uncertainty 0.05 ppm."),
    ("rw-temperature", "Temperature anomaly", "GISTEMP J-D, degrees Celsius. The last kept year is 2025: 1.19."),
    ("rw-population", "Population", "224 rows for 2024. Countries sit under their regions. The United States figure is 340003797."),
    ("rw-mlo", "Mauna Loa months", "The last 24 months with a published average, 2024-11 through 2026-10."),
    ("rw-unemployment", "Unemployment", "The last 24 prints. The latest is 2026-11-01: 4.0 percent."),
    ("rw-prices", "Consumer price index", "The last 24 prints of CPIAUCSL. The latest is 2026-11-01: 337.196."),
    ("rw-spread", "Treasury spread", "The same 21 dates. The latest spread, on 2026-12-10, is 0.15."),
]


def read_example(stem):
    python = (EXAMPLES / f"{stem}.py").read_text(encoding="utf-8").strip("\n")
    r = (EXAMPLES / f"{stem}.R").read_text(encoding="utf-8").strip("\n")
    return python, r


def present_r(source):
    """Show the table call. The download link keeps the script's path finder."""
    lines = source.splitlines()
    out = []
    index = 0
    while index < len(lines):
        if lines[index].startswith("args <- commandArgs"):
            index += 1
            while index < len(lines) and (lines[index].startswith("match <-") or lines[index].startswith("here <-")):
                index += 1
            if index < len(lines) and lines[index].startswith("read_rows <-"):
                index += 1
                while index < len(lines) and lines[index] != "}":
                    index += 1
                index += 1
            elif index < len(lines) and "file.path(here," in lines[index]:
                found = re.search(r'"([^"]+\.csv)"', lines[index])
                name = found.group(1) if found else "data.csv"
                out.append(f'path <- "{name}"')
                index += 1
            if index < len(lines) and lines[index].strip() == "":
                index += 1
            continue
        line = re.sub(
            r'read_rows\("([^"]+)"\)',
            r'utils::read.csv("\1", colClasses = "character", check.names = FALSE)',
            lines[index],
        )
        out.append(line)
        index += 1
    return "\n".join(out).strip("\n")


def present_python(source):
    """Show the table call. The download link keeps the script's path finder."""
    source = re.sub(
        r"def load\(name\):\n    path = Path\(__file__\).*\n    return pl\.read_csv\(path, infer_schema_length=0\)\n",
        "def load(name):\n    return pl.read_csv(name, infer_schema_length=0)\n",
        source,
        count=1,
    )
    lines = source.splitlines()
    if not any(line.startswith("def render(") for line in lines):
        rewritten = []
        for line in lines:
            found = re.search(r'"([^"]+\.csv)"\s*$', line.strip())
            if "real-world-gallery" in line and found:
                indent = line[:len(line) - len(line.lstrip())]
                rewritten.append(f'{indent}path = Path("{found.group(1)}")')
            elif line.startswith("from pathlib import Path") and "Path(" not in source.split("from pathlib import Path", 1)[-1]:
                continue
            else:
                rewritten.append(line)
        return "\n".join(rewritten).strip("\n")
    out = []
    inside = False
    for line in lines:
        if line.startswith("from pathlib import Path"):
            continue
        if line.startswith("def render("):
            inside = True
            continue
        if line.startswith("if __name__"):
            break
        if not inside:
            out.append(line)
            continue
        body = line[4:] if line.startswith("    ") else line
        if body.strip() == "folder = Path(folder)":
            continue
        if body.strip().startswith("return "):
            continue
        body = re.sub(r'folder / "([^"]+)"', r'"\1"', body)
        out.append(body)
    return "\n".join(out).strip("\n")


def tabs(python, r, stem):
    def one(label, lang, source, name):
        shown = present_r(source) if lang == "r" else present_python(source)
        body = "\n".join(("    " + line) if line else "" for line in shown.splitlines())
        return (
            f'=== "{label}"\n\n'
            f"    ```{lang}\n{body}\n    ```\n\n"
            f"    [Download the {label} program]({REPO}{name})\n"
        )
    return one("R", "r", r, f"{stem}.R") + "\n" + one("Python", "python", python, f"{stem}.py")


def shot(title, image, depth, live):
    prefix = "../" * depth
    kind = "live tall" if live.startswith("rw-") else "live"
    lines = [f'<iframe class="{kind}" src="{prefix}live/{live}" title="{title}"></iframe>', ""]
    lines.append(f"![{title}]({prefix}images/{image}){{.shot}}")
    return "\n".join(lines)


def article(title, lede, image, live, stem, depth, options):
    python, r = read_example(stem)
    body = [f"# {title}", "", lede, "", shot(title, image, depth, live), "", tabs(python, r, stem), "", "## Options that matter", ""]
    body.extend(f"- {item}" for item in options)
    body.append("")
    return "\n".join(body)


def scale_facts():
    data = json.loads((ROOT / "dev" / "tools" / "table-results.json").read_text(encoding="utf-8"))
    rows = []
    for item in data["summary"]:
        if item.get("timeout") or not item["seconds"]:
            rows.append((item["rows"], None, None))
            continue
        pairs = sorted(zip(item["seconds"], item["bytes"]))
        median, size = pairs[len(pairs) // 2]
        rows.append((item["rows"], median, size))
    return data, rows


def scale_markdown():
    data, rows = scale_facts()
    headline = next(item for item in rows if item[0] == 1_000_000)
    if headline[1] is None:
        lead = "The 1,000,000-row run exceeded the harness limit. The JSON records the timeout."
    else:
        lead = f"A 1,000,000-row table took {headline[1]:.2f} seconds. The file was {headline[2] / 1_000_000:.2f} MB."
    lines = [
        "# Built for big jobs",
        "",
        lead,
        "",
        "Each table is two columns, an integer and its decimal text, written with Table and then one HTML export. The clock includes building the frame. The same machine recorded three runs at each size. The table shows the middle run. The HTML file includes the bundled grid.",
        "",
        "| Rows | Seconds | File, MB |",
        "|---:|---:|---:|",
    ]
    for count, seconds, size in rows:
        if seconds is None:
            lines.append(f"| {count} | timeout |  |")
        else:
            lines.append(f"| {count} | {seconds:.2f} | {size / 1_000_000:.2f} |")
    host = data["host"]
    lines.extend([
        "",
        "The host, the three runs, and the byte counts are in [table-results.json](https://github.com/AdrianAntico/TableEngine/blob/main/dev/tools/table-results.json).",
        "",
        f"Measured on {host['system']}. Python {host['python']}. TableEngine {host['tableengine']}.",
        "",
    ])
    return "\n".join(lines)


def theme_snippet(name):
    r = f'''library(TableEngine)
library(data.table)

clinic <- data.table(region = c("North", "South", "West"), visits = c(18420, 15110, 9080))
table <- Table(clinic, theme = "{name}", title = "{name}", InteractionParams = InteractionParams(
    search = FALSE, filtering = FALSE, columnVisibility = FALSE,
    pinning = FALSE, copy = FALSE, export = FALSE
  ))
Export(table, "theme-{name}.html")
'''
    python = f'''import polars as pl
import tableengine as te

clinic = pl.DataFrame({{"region": ["North", "South", "West"], "visits": [18420, 15110, 9080]}})
table = te.Table(clinic, theme="{name}", title="{name}", InteractionParams=te.InteractionParams(
    search=False, filtering=False, columnVisibility=False,
    pinning=False, copy=False, export=False,
))
te.Export(table, "theme-{name}.html")
'''
    return python, r


def theme_page(name):
    python, r = theme_snippet(name)
    note = "Ink is a light surface." if name == "ink" else "Nocturne is the default theme." if name == "nocturne" else f"{name} is one of the 32 theme names."
    lede = f"{note} The same three clinics are drawn with this theme. The program that writes every theme is the download."
    body = [
        f"# {name}", "", lede, "",
        shot(name, f"theme-{name}.png", 1, f"theme-{name}.html"), "",
        tabs(python, r, "themes"), "",
        "## Options that matter", "",
        "- `theme` selects the surface. The three rows stay the rows in the frame.",
        "- Nocturne is the theme used when `theme` is omitted." if name == "nocturne" else "- Omit `theme` and the table uses nocturne.",
        "- Ink is a light surface." if name == "ink" else "- Ink is a light surface. It is not the default.",
        "- This page turns the grid chrome off with InteractionParams.",
        "",
    ]
    return "\n".join(body)


def readable_signature(obj):
    """A call a person can type. Style arguments that inherit are shown by name."""
    try:
        signature = inspect.signature(obj)
    except (TypeError, ValueError):
        return "()"
    parts = []
    for name, param in signature.parameters.items():
        if param.kind is inspect.Parameter.VAR_KEYWORD:
            continue
        default = param.default
        if default is inspect.Parameter.empty:
            parts.append(name)
        elif default is None:
            parts.append(f"{name}=None")
        elif isinstance(default, bool):
            parts.append(f"{name}={default}")
        elif isinstance(default, str):
            parts.append(f'{name}="{default}"')
        elif isinstance(default, (int, float)):
            parts.append(f"{name}={default}")
        else:
            parts.append(name)
    return "(" + ", ".join(parts) + ")"


def python_reference():
    import tableengine as te
    lines = ["# Python reference", "", "Import the package as `tableengine`. Version 2.0.2. `Table` is the call that admits a frame.", ""]
    lead = ("Table", "Update", "Inspect", "Render", "Export", "Save", "Open", "dataset", "WindowSource")
    names = [name for name in lead if name in te.__all__] + [name for name in te.__all__ if name not in lead]
    for name in names:
        obj = getattr(te, name)
        lines.append(f"## `{name}{readable_signature(obj)}`")
        lines.append("")
        doc = inspect.getdoc(obj) or ""
        if doc:
            lines.append(doc)
            lines.append("")
    return "\n".join(lines)


def r_reference():
    lines = ["# R reference", "", "Each topic is the installed help page.", ""]
    # Case-insensitive order so Windows and Linux checkouts generate the same page.
    for path in sorted((ROOT / "man").glob("*.Rd"), key=lambda path: (path.stem.lower(), path.stem)):
        lines.append(f"- [{path.stem}](../rd/{path.stem}.html)")
    lines.append("")
    return "\n".join(lines)


def index():
    why = (SITE / "why.md").read_text(encoding="utf-8").strip()
    return "\n".join([
        "# TableEngine",
        "",
        "Publish the table in R and in Python, and hand someone the page.",
        "",
        "Interactive grids powered by [AG Grid](https://www.ag-grid.com/) Community 36.3.0 (MIT).",
        "",
        shot("2024 operating review", "review.png", 0, "review.html"),
        "",
        "Supplies kept 88.4 percent, under 90 percent, in rose. Cash kept 96.2 percent, above 95 percent, in green.",
        "",
        "```sh",
        "pip install tableengine",
        "```",
        "",
        "```r",
        'remotes::install_github("AdrianAntico/TableEngine")',
        "```",
        "",
        "[Build this table in R](start/r.md) · [Build it in Python](start/python.md)",
        "",
        why,
        "",
        "## The operating review",
        "",
        tabs(*read_example("review"), "review"),
        "",
        "## A published figure",
        "",
        shot("Gross domestic product", "rw-gdp.png", 0, "rw-gdp.html"),
        "",
        "The United States value for 2024 is 29298013000000 current US dollars.",
        "",
        "[Open the gross domestic product table](components/formatting.md).",
        "",
    ])


def start(language):
    if language == "r":
        body = [
            "# Getting started in R",
            "",
            "R 4.5 or 4.6. The package needs data.table. Version 2.0.2.",
            "",
            "```r",
            'remotes::install_github("AdrianAntico/TableEngine")',
            "```",
            "",
            shot("2024 operating review", "review.png", 1, "review.html"),
            "",
            tabs(*read_example("review"), "review"),
            "",
            "## Options that matter",
            "",
            "- `Table` accepts a data.table.",
            "- Kept above 95 percent is green. Kept under 90 percent is rose.",
            "- `Export` writes `review.html`.",
            "",
        ]
    else:
        body = [
            "# Getting started in Python",
            "",
            "Python 3.11 or newer. Import the package as `tableengine`. Version 2.0.2.",
            "",
            "```sh",
            "pip install tableengine",
            "```",
            "",
            "From a checkout, `python -m pip install .`.",
            "",
            shot("2024 operating review", "review.png", 1, "review.html"),
            "",
            tabs(*read_example("review"), "review"),
            "",
            "## Options that matter",
            "",
            "- `Table` accepts a Polars or pandas frame.",
            "",
            "```python",
            "import pandas as pd",
            "import tableengine as te",
            "",
            "frame = pd.DataFrame({\"account\": [\"Cash\"], \"amount\": [12.5]})",
            "table = te.Table(frame)",
            "```",
            "",
            "A pandas frame needs `pip install tableengine[pandas]`. A pandas NaN is missing and becomes null. Pandas infinity is refused. A Polars NaN or infinity is refused.",
            "",
            "- Kept above 95 percent is green. Kept under 90 percent is rose.",
            "- `Export` writes `review.html`.",
            "",
        ]
    return "\n".join(body)


def overview():
    lines = ["# Gallery", "", "Ten tables from public files, and the 32 themes on the same three clinics.", ""]
    for stem, title, sentence in GALLERY:
        lines.append(f"[{title}](real-world.md#{title.lower().replace(' ', '-')})")
        lines.append("")
        lines.append(shot(title, f"{stem}.png", 1, f"{stem}.html"))
        lines.append("")
        lines.append(sentence)
        lines.append("")
        lines.append(f"[Python]({REPO}{stem}.py) · [R]({REPO}{stem}.R)")
        lines.append("")
    lines.append("The theme pages use one clinic frame. [Nocturne](../themes/nocturne.md) is the default. [Ink](../themes/ink.md) is a light surface.")
    lines.append("")
    return "\n".join(lines)


def real_world():
    lines = ["# Real-world data", "", "The programs read the snapshot files. Sources, licenses, and the retrieval date are in [SOURCES.md](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/real-world-gallery/SOURCES.md).", ""]
    for stem, title, sentence in GALLERY:
        lines.extend([f"## {title}", "", sentence, "", shot(title, f"{stem}.png", 1, f"{stem}.html"), "", tabs(*read_example(stem), stem), ""])
    return "\n".join(lines)


def nav(themes):
    tables = [{title: f"components/{slug}.md"} for slug, title, *_rest in COMPONENTS]
    theme_nav = [{name: f"themes/{name}.md"} for name in themes]
    data = [
        {"Home": "index.md"},
        {"Getting started": [{"R": "start/r.md"}, {"Python": "start/python.md"}]},
        {"Gallery": [{"Overview": "gallery/overview.md"}, {"Real-world data": "gallery/real-world.md"}]},
        {"Tables": tables},
        {"Guides": [{"Format columns together": "guides/columns.md"}, {"Built for big jobs": "guides/scale.md"}]},
        {"Themes": theme_nav},
        {"Reference": [{"R": "reference/r.md"}, {"Python": "reference/python.md"}]},
        {"Limitations": "limitations.md"},
    ]
    return yaml.safe_dump(data, sort_keys=False, allow_unicode=True)


def emit(check):
    import tableengine as te
    themes = te.theme_names()
    planned = {
        DOCS / "index.md": index(),
        DOCS / "start" / "r.md": start("r"),
        DOCS / "start" / "python.md": start("python"),
        DOCS / "gallery" / "overview.md": overview(),
        DOCS / "gallery" / "real-world.md": real_world(),
        DOCS / "guides" / "scale.md": scale_markdown(),
        DOCS / "reference" / "python.md": python_reference(),
        DOCS / "reference" / "r.md": r_reference(),
        DOCS / "limitations.md": (SITE / "limits.md").read_text(encoding="utf-8"),
        SITE / "nav.yml": nav(themes),
    }
    for slug, title, lede, stem, live, options in COMPONENTS:
        planned[DOCS / "components" / f"{slug}.md"] = article(title, lede, f"{stem}.png", live, stem, 1, options)
    for name in themes:
        planned[DOCS / "themes" / f"{name}.md"] = theme_page(name)
    normalized = {}
    for path, text in planned.items():
        if not text.endswith("\n"):
            text += "\n"
        normalized[path] = text.replace("\r\n", "\n")
    if check:
        drifted = [str(path.relative_to(ROOT)) for path, text in normalized.items() if not path.is_file() or path.read_text(encoding="utf-8") != text]
        if drifted:
            raise SystemExit("docs drift: " + ", ".join(drifted))
        print(f"{len(normalized)} generated files match")
        return
    for path, text in normalized.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {len(normalized)} files")


if __name__ == "__main__":
    emit("--check" in sys.argv)
