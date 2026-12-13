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
    ("grouping", "Grouping", "One header path sits above the columns you name.", "rw-treasury", "rw-treasury.html", [
        "The path Percent is one level. It is not a second copy of the column title.",
        "Spread was calculated while the snapshot was built. It is not a published series.",
        "The latest row is 2026-12-10: two-year 4.78, ten-year 4.93, spread 0.15.",
    ]),
    ("hierarchy", "Hierarchy", "Depth indents the rows you supply. It does not add a total.", "rw-population", "rw-population.html", [
        "Depth 0 is the region. Its population cell is empty in the file.",
        "Depth 1 is the country. The United States figure is 340003797.",
        "The country figures are not a rollup of the region row.",
    ]),
    ("formatting", "Formatting", "Currency, digits, and grouping are arguments. They are not inferred.", "rw-gdp", "rw-gdp.html", [
        "The unit is current US dollars. The call sets currency to USD.",
        "The twelve rows are the largest published values, ordered while the snapshot was built.",
        "The United States value is 29298013000000.",
        "Currency and percent on the same column raise FORMAT_CONFLICT. This column is currency only.",
    ]),
    ("witness", "Exact integer", "An integer past 2^53 stays decimal text.", "witness", "witness.html", [
        "The supplied value is 9007199254740993.",
        "digits is 0. Grouping is off.",
        "The sentence in the subtitle is the whole claim. The number is not a measurement.",
    ]),
    ("conditional", "Conditional mark", "A cell is marked only by the comparison you write.", "rw-spread", "rw-spread.html", [
        "The comparison is lt and the value is 0. Both are arguments.",
        "The comparison uses the stored spread, not a displayed percent.",
        "Every spread in these 21 dates is positive, so no cell is filled.",
    ]),
    ("interactive", "Interactive grid", "Search stays on when the call does not turn it off.", "rw-earthquakes", "rw-earthquakes.html", [
        "This call does not pass InteractionParams, so search, filtering, and CSV export stay on.",
        "The program sorts by magnitude before Table. TableEngine does not choose the order.",
        "The window is 1 June through 30 November 2026. The file has 83 earthquakes.",
    ]),
    ("exports", "Exports", "Export writes the HTML page or a CSV of the admitted cells.", "exports", "exports.html", [
        "format html is the page. format csv is the admitted cells, one row per line.",
        "A slide needs the tableengine[slides] extra. This program does not write one.",
    ]),
    ("uncertainty", "Uncertainty", "One published uncertainty stays one column.", "rw-co2", "rw-co2.html", [
        "The last row is 2025: mean 425.63 ppm, supplied uncertainty 0.05 ppm.",
        "That uncertainty is the published figure. It is not a confidence interval.",
        "UncertaintyStyleParams is for a frame that already has lower and upper columns. Those columns stay visible. This file does not have them, so this table does not use it.",
    ]),
    ("footnotes", "Footnotes", "A footnote is the sentence you pass.", "rw-co2", "rw-co2.html", [
        "The footnote repeats the uncertainty sentence. It does not calculate a new one.",
        "The same program is the uncertainty page.",
    ]),
]

GALLERY = [
    ("rw-co2", "Annual carbon dioxide", "47 years, 1979 through 2025. The last row is 2025: mean 425.63 ppm, supplied uncertainty 0.05 ppm."),
    ("rw-mlo", "Mauna Loa months", "The last 24 months with a published average, 2024-11 through 2026-10. The table shows the average. The trend column in the file is the deseasonalized series."),
    ("rw-treasury", "Treasury yields", "The last 21 dates with both prints. The latest is 2026-12-10. Spread was calculated while the snapshot was built."),
    ("rw-temperature", "Temperature anomaly", "GISTEMP J-D, degrees Celsius. A year whose J-D cell is *** is omitted. The last kept year is 2025: 1.19."),
    ("rw-earthquakes", "Earthquakes", "83 earthquakes of magnitude 6 and above, 1 June through 30 November 2026. The program sorts by magnitude."),
    ("rw-unemployment", "Unemployment", "The last 24 prints. The latest is 2026-11-01: 4.0. The value is already in percent."),
    ("rw-population", "Population", "224 rows for 2024. Region cells are empty. The United States figure is 340003797."),
    ("rw-gdp", "Gross domestic product", "The 12 largest published 2024 values, current US dollars. The United States value is 29298013000000."),
    ("rw-spread", "Spread below zero", "The same 21 treasury dates. The mark is spread below zero. None of these spreads are negative."),
    ("rw-prices", "Consumer price index", "The last 24 prints of CPIAUCSL. The latest is 2026-11-01: 337.196. The figure is an index level, not a rate of change."),
]


def read_example(stem):
    python = (EXAMPLES / f"{stem}.py").read_text(encoding="utf-8").strip("\n")
    r = (EXAMPLES / f"{stem}.R").read_text(encoding="utf-8").strip("\n")
    return python, r


def tabs(python, r, stem):
    def one(label, lang, source, name):
        body = "\n".join(("    " + line) if line else "" for line in source.splitlines())
        return (
            f'=== "{label}"\n\n'
            f"    ```{lang}\n{body}\n    ```\n\n"
            f"    [Download the {label} program]({REPO}{name})\n"
        )
    return one("R", "r", r, f"{stem}.R") + "\n" + one("Python", "python", python, f"{stem}.py")


def shot(title, image, depth, live):
    prefix = "../" * depth
    lines = [f'<iframe class="live" src="{prefix}live/{live}" title="{title}"></iframe>', ""]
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

quiet <- InteractionParams(search = FALSE, filtering = FALSE, columnVisibility = FALSE, pinning = FALSE, copy = FALSE, export = FALSE)
clinic <- data.table(region = c("North", "South", "West"), visits = c(18420, 15110, 9080))
table <- Table(clinic, theme = "{name}", title = "{name}", InteractionParams = quiet)
Export(table, "theme-{name}.html")
'''
    python = f'''import polars as pl
import tableengine as te

quiet = te.InteractionParams(
    search=False, filtering=False, columnVisibility=False, pinning=False, copy=False, export=False,
)
clinic = pl.DataFrame({{"region": ["North", "South", "West"], "visits": [18420, 15110, 9080]}})
table = te.Table(clinic, theme="{name}", title="{name}", InteractionParams=quiet)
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


def python_reference():
    import tableengine as te
    lines = ["# Python reference", "", "Import the package as `tableengine`. Version 2.0.0.", ""]
    for name in te.__all__:
        obj = getattr(te, name)
        try:
            sig = str(inspect.signature(obj))
        except (TypeError, ValueError):
            sig = "()"
        sig = re.sub(r"<object object at 0x[0-9A-Fa-f]+>", "<omitted>", sig)
        lines.append(f"## `{name}{sig}`")
        lines.append("")
        doc = inspect.getdoc(obj) or ""
        if doc:
            lines.append(doc)
            lines.append("")
    return "\n".join(lines)


def r_reference():
    lines = ["# R reference", "", "Each topic is the installed help page.", ""]
    for path in sorted((ROOT / "man").glob("*.Rd")):
        lines.append(f"- [{path.stem}](../rd/{path.stem}.html)")
    lines.append("")
    return "\n".join(lines)


def index():
    why = (SITE / "why.md").read_text(encoding="utf-8").strip()
    python, r = read_example("clinic")
    return "\n".join([
        "# TableEngine",
        "",
        "Build the same table in R and Python.",
        "",
        shot("Clinic visits", "clinic.png", 0, "clinic.html"),
        "",
        "[Build this table in R](start/r.md) · [Build it in Python](start/python.md)",
        "",
        why,
        "",
        "## A table in 30 seconds",
        "",
        tabs(python, r, "clinic"),
        "",
    ])


def start(language):
    if language == "r":
        body = [
            "# Getting started in R",
            "",
            "Install this repository. The package needs data.table. Version 2.0.0.",
            "",
            shot("Clinic visits", "clinic.png", 1, "clinic.html"),
            "",
            tabs(*read_example("clinic"), "clinic"),
            "",
            "## Options that matter",
            "",
            "- `Table` accepts a data.table.",
            "- `Export` writes HTML when the path ends in `.html`.",
            "- The default theme is nocturne. Ink is a light surface.",
            "",
        ]
    else:
        body = [
            "# Getting started in Python",
            "",
            "Python 3.11 or newer. From a checkout, `python -m pip install .`. The distribution name is `tableengine`. Import it as `tableengine`. Version 2.0.0. The PyPI page uses `pip install tableengine`.",
            "",
            shot("Clinic visits", "clinic.png", 1, "clinic.html"),
            "",
            tabs(*read_example("clinic"), "clinic"),
            "",
            "## Options that matter",
            "",
            "- `Table` accepts a polars frame.",
            "- `Export` writes HTML when the path ends in `.html`.",
            "- The default theme is nocturne. Ink is a light surface.",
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
        {"Guides": [{"Built for big jobs": "guides/scale.md"}]},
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
