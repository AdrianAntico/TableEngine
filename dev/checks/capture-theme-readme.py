"""README theme gallery from the installed TableEngine packages.

Renders every public theme, and the same themes on each table family, with
the public Table, Render, Export, and authoring APIs. R and Python HTML must
match before Playwright screenshots the page. Family pages do not add the
series-color legend. Standard pages do.

Usage:
  PYTHONPATH=<installed target> R_LIBS=<installed library> python dev/checks/capture-theme-readme.py
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import polars as pl
import tableengine as te
from tableengine.table import _contrast, _luminance, _resolved_tokens, _series_legend

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "images" / "themes"
WORK = Path(os.environ.get("TE_GALLERY_WORK", r"C:\Users\Bizon\AppData\Local\Temp\te-theme-gallery"))
RSCRIPT = os.environ.get("TE_RSCRIPT", r"C:\Program Files\R\R-4.5.2\bin\Rscript.exe")
FAMILIES = ("records", "scientific", "financial", "grouped", "hierarchy", "governed", "conditional")
FAMILY_SHOW = {
    "records": ["editorial", "nocturne", "silence", "clinical"],
    "scientific": ["clinical", "journal", "blueprint", "vellum"],
    "financial": ["ink", "editorial", "contrast-dark", "linen"],
    "grouped": ["journal", "swiss", "slate", "fieldnotes"],
    "hierarchy": ["nocturne", "clinical", "gazette", "circuit"],
    "governed": ["slate", "journal", "laboratory", "ember"],
    "conditional": ["nocturne", "journal", "clinical", "silence"],
}
EXPECTED = {
    "Light presentation": ["studio", "ink", "laboratory", "clinical", "contrast-light", "swiss", "arctic", "bauhaus"],
    "Light paper": ["fieldnotes", "graphite", "porcelain", "linen", "orchid"],
    "Editorial": ["editorial", "journal", "gazette", "folio", "atlas", "letterpress"],
    "Minimalist": ["vellum", "silence"],
    "Dark presentation": ["nocturne", "aurora", "copper", "contrast-dark", "slate"],
    "Dark instrument": ["blueprint", "observatory", "signal", "velvet", "ember", "circuit"],
}
GROUP_COPY = {
    "Light presentation": "Light ground, sans-serif, solid rules, title weight 700. Laboratory and clinical are the light scientific faces in this group.",
    "Light paper": "Light ground with a serif face or a dotted or dashed rule.",
    "Editorial": "Title weight 500. Letterpress uses that weight with a monospace face.",
    "Minimalist": "The chart hides its grid. The table still draws a one-pixel separator in the theme grid color. Vellum is light and silence is dark.",
    "Dark presentation": "Dark ground, solid rules, and a proportional face.",
    "Dark instrument": "Dark ground with a monospace face or a dotted or dashed rule.",
}


def groups_of(names):
    buckets = {key: [] for key in EXPECTED}
    for name in names:
        tokens = te.theme_tokens(name)
        font = tokens["font_family"].lower()
        editorial = tokens["title_weight"] == 500
        minimal = (not tokens["chart_grid"]) and not editorial
        dark = _luminance(tokens["background"]) < 0.2
        mono = ("monospace" in font) or ("consolas" in font)
        sans = ("sans-serif" in font) or ("segoe ui" in font)
        serif = (not sans) and (("serif" in font) or ("georgia" in font))
        instrument = mono or tokens["grid_style"] != "solid"
        paper = serif or tokens["grid_style"] != "solid"
        if editorial:
            buckets["Editorial"].append(name)
        elif minimal:
            buckets["Minimalist"].append(name)
        elif dark and instrument:
            buckets["Dark instrument"].append(name)
        elif dark:
            buckets["Dark presentation"].append(name)
        elif paper:
            buckets["Light paper"].append(name)
        else:
            buckets["Light presentation"].append(name)
    return buckets


def write_html(path, table, legend=False):
    html = te.Render(table)
    if legend:
        tokens = _resolved_tokens(table["presentation"])
        html = html.replace("</main>", _series_legend(tokens["name"], tokens["palette"]) + "</main>", 1)
    data = html.encode("utf-8")
    if b"\r" in data:
        raise SystemExit(f"CR in {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return html


def standard_table(name):
    return te.Table(
        pl.DataFrame({"region": ["North", "South", "West"], "visits": [1280, None, 640], "rate": [0.184, 0.121, None]}),
        theme=name,
        title="Clinic visits",
        subtitle="Supplied counts. A missing visit is not zero.",
        caption="Standard comparison",
        footnotes=["The same three rows and column widths in every theme."],
        ColumnStyleParams=te.ColumnStyleParams(
            column=["region", "visits", "rate"],
            header=["Region", "Visits", "Rate"],
            grouping={"visits": True},
            digits={"rate": 3},
        ),
    )


def records_table(name):
    base = te.Table(
        pl.DataFrame({
            "region": ["North", "South", "West"],
            "visits": [1280, 12, 640],
            "rate": [0.184, 0.121, None],
            "status": ["reported", "held", "partial"],
        }),
        theme=name,
        title="Clinic records",
        subtitle="One note, one suppressed count, and one missing rate.",
        caption=name,
        ColumnStyleParams=te.ColumnStyleParams(
            column=["region", "visits", "rate", "status"],
            header=["Region", "Visits", "Rate", "Status"],
            grouping={"visits": True},
            digits={"rate": 3},
        ),
        CellStyleParams=te.CellStyleParams(1, "region", note="Primary clinic"),
        Authoring=te.Authoring("observations", "region", ["region"], ["Clinic owner r1"], ["One visit count is suppressed."]),
    )
    authored = te.authoring_document(base)
    authored["sources"][0]["rows"][1]["values"]["visits"] = te.suppressed("below threshold")
    return te.project_authoring(te.replace_authoring(base, authored))


def scientific_table(name):
    return te.Table(
        pl.DataFrame({"lab": ["A", "B"], "estimate": [1.2, None], "lower": [1.0, 0.4], "upper": [1.4, 0.9]}),
        theme=name,
        title="Supplied estimates",
        subtitle="The interval was supplied. It was not computed here.",
        caption=name,
        UncertaintyStyleParams=te.UncertaintyStyleParams("estimate", "lower", "upper", digits=2),
        ColumnStyleParams=te.ColumnStyleParams(
            column=["lab", "estimate", "lower", "upper"],
            header=["Lab", "Estimate (interval)", "Lower", "Upper"],
        ),
    )


def financial_table(name):
    return te.Table(
        pl.DataFrame({"account": ["Cash", "Fees"], "amount": [1250.5, None]}),
        theme=name,
        title="Treasury",
        subtitle="Currency and grouping are column styles. A missing amount stays blank.",
        caption=name,
        ColumnStyleParams=te.ColumnStyleParams(
            column=["account", "amount"],
            header=["Account", "Amount"],
            currency={"amount": "USD"},
            digits={"amount": 2},
            grouping={"amount": True},
        ),
    )


def grouped_table(name):
    return te.Table(
        pl.DataFrame({"region": ["North", "South"], "visits": [1280, None], "rate": [0.184, 0.091]}),
        theme=name,
        title="Grouped headers",
        subtitle="Place and Activity are supplied header groups.",
        caption=name,
        ColumnStyleParams=te.ColumnStyleParams(
            column=["region", "visits", "rate"],
            header=["Region", "Visits", "Rate"],
            group=["Place", "Activity", "Activity"],
            grouping={"visits": True},
            digits={"rate": 3},
        ),
    )


def hierarchy_table(name):
    return te.Table(
        pl.DataFrame({"label": ["All", "North", "Clinic"], "depth": [0, 1, 2], "visits": [40, 25, 25]}),
        theme=name,
        title="Supplied hierarchy",
        subtitle="Depth is supplied. The label indents; the depth value stays visible.",
        caption=name,
        HierarchyStyleParams=te.HierarchyStyleParams("depth"),
        ColumnStyleParams=te.ColumnStyleParams(
            column=["label", "depth", "visits"],
            header=["Label", "Depth", "Visits"],
        ),
    )


def conditional_table(name):
    return te.Table(
        pl.DataFrame({"model": ["ridge", "forest"], "rmse": [0.184, 0.098]}),
        theme=name,
        title="Explicit threshold",
        subtitle="The cutoff and both cell colors were supplied by the caller.",
        caption=name,
        ColumnStyleParams=te.ColumnStyleParams(
            column=["model", "rmse"],
            header=["Model", "RMSE"],
            digits={"rmse": 3},
        ),
        ConditionalStyleParams=te.ConditionalStyleParams("rmse", "gt", 0.15, fill="#FF6E76", color="#1A1020"),
    )


def governed_frame():
    source = te.dataset(
        pl.DataFrame({
            "id": ["a1", "a2", "b1"],
            "region": ["North", "North", "South"],
            "period": ["2024", "2025", "2024"],
            "amount": [10, None, 0],
        }),
        id="observations", key="id", grain=["id"], lineage=["Clinic owner r1"],
        qualifications=["Supplied observations. Missing amount is not zero."],
        field={"amount": te.field(unit="visits", definition="Supplied visit count.")},
    )
    document = te.document([source], id="clinic")
    measure = te.pivot_measure("amount", "sum", authority="Clinic owner authorized an additive visit sum", missing="exclude")
    pivoted = te.commit_proposal(document, te.propose_pivot(
        document, rows=["region"], columns=["period"], pivot_measure=[measure],
        expected_revision=0, operation_id="pivot", rows_are_disjoint=True,
        totals=[{"rows_depth": 0, "columns_depth": 0}],
    ))
    plan = te.preview(pivoted)
    regions, periods, visits, kinds = [], [], [], []
    for item in plan["pivot"]:
        def text(cell):
            if cell is None or cell.get("type") == "missing" or cell.get("raw") is None:
                return None
            return str(cell["raw"])
        def number(cell):
            if cell is None or cell.get("type") == "missing" or cell.get("raw") is None:
                return None
            return float(cell["raw"])
        regions.append(text(item["coordinates"].get("region")))
        periods.append(text(item["coordinates"].get("period")))
        visits.append(number(item["values"]["amount"]))
        kinds.append(item["kind"])
    return pl.DataFrame({"region": regions, "period": periods, "visits": visits, "kind": kinds})


def governed_table(name, frame):
    return te.Table(
        frame,
        theme=name,
        title="Authorized visit sum",
        subtitle="Collapsed coordinates stay blank. The total is the authorized reduction, not a second one.",
        caption=name,
        ColumnStyleParams=te.ColumnStyleParams(
            column=["region", "period", "visits", "kind"],
            header=["Region", "Period", "Visits", "Scope"],
            digits={"visits": 2},
        ),
    )


def wide_table():
    return te.Table(
        pl.DataFrame({
            "region": ["North", "South"],
            "visits": [1280, 640],
            "note": [
                "Owner qualification for the northern clinics, supplied with the row.",
                "Southern qualification supplied with the row.",
            ],
        }),
        theme="journal",
        title="Wide qualification",
        subtitle="The note column is 720 pixels. Arrow keys scroll it into view.",
        caption="journal",
        ColumnStyleParams=te.ColumnStyleParams(
            column=["region", "visits", "note"],
            header=["Region", "Visits", "Qualification"],
            grouping={"visits": True},
            width={"note": 720},
        ),
    )


def compact_table():
    table = standard_table("nocturne")
    return te.Update(table, density="compact", caption="Compact density")


def build_python(py_dir, names, pivot_frame):
    builders = {
        "records": records_table,
        "scientific": scientific_table,
        "financial": financial_table,
        "grouped": grouped_table,
        "hierarchy": hierarchy_table,
        "conditional": conditional_table,
    }
    for name in names:
        write_html(py_dir / "standard" / f"{name}.html", standard_table(name), legend=True)
        for family, builder in builders.items():
            write_html(py_dir / family / f"{name}.html", builder(name))
        write_html(py_dir / "governed" / f"{name}.html", governed_table(name, pivot_frame))
    write_html(py_dir / "wide.html", wide_table())
    write_html(py_dir / "compact.html", compact_table())


def build_r(r_dir):
    script = r'''
library(TableEngine)
root <- "WORK"
themes <- jsonlite::fromJSON(file.path(root, "themes.json"), simplifyVector=TRUE)
write_html <- function(path, table) {
  html <- Render(table)
  if (grepl("\r", html, fixed=TRUE)) stop("CR")
  dir.create(dirname(path), recursive=TRUE, showWarnings=FALSE)
  writeBin(charToRaw(enc2utf8(html)), path)
}
for (name in themes) {
  write_html(file.path(root, "r", "standard", paste0(name, ".html")), Table(
    data.table::data.table(region=c("North","South","West"), visits=c(1280L, NA_integer_, 640L), rate=c(0.184, 0.121, NA_real_)),
    theme=name, title="Clinic visits", subtitle="Supplied counts. A missing visit is not zero.",
    caption="Standard comparison", footnotes="The same three rows and column widths in every theme.",
    ColumnStyleParams=ColumnStyleParams(column=c("region","visits","rate"), header=c("Region","Visits","Rate"), grouping=c(visits=TRUE), digits=c(rate=3L))))
  base <- Table(
    data.table::data.table(region=c("North","South","West"), visits=c(1280L, 12L, 640L), rate=c(0.184, 0.121, NA_real_), status=c("reported","held","partial")),
    theme=name, title="Clinic records", subtitle="One note, one suppressed count, and one missing rate.", caption=name,
    ColumnStyleParams=ColumnStyleParams(column=c("region","visits","rate","status"), header=c("Region","Visits","Rate","Status"), grouping=c(visits=TRUE), digits=c(rate=3L)),
    CellStyleParams=CellStyleParams(1L, "region", note="Primary clinic"),
    Authoring=Authoring("observations", "region", "region", "Clinic owner r1", "One visit count is suppressed."))
  authored <- authoring_document(base)
  authored$sources[[1]]$rows[[2]]$values$visits <- suppressed("below threshold")
  write_html(file.path(root, "r", "records", paste0(name, ".html")), project_authoring(replace_authoring(base, authored)))
  write_html(file.path(root, "r", "scientific", paste0(name, ".html")), Table(
    data.table::data.table(lab=c("A","B"), estimate=c(1.2, NA_real_), lower=c(1.0, 0.4), upper=c(1.4, 0.9)),
    theme=name, title="Supplied estimates", subtitle="The interval was supplied. It was not computed here.", caption=name,
    UncertaintyStyleParams=UncertaintyStyleParams("estimate", "lower", "upper", digits=2L),
    ColumnStyleParams=ColumnStyleParams(column=c("lab","estimate","lower","upper"), header=c("Lab","Estimate (interval)","Lower","Upper"))))
  write_html(file.path(root, "r", "financial", paste0(name, ".html")), Table(
    data.table::data.table(account=c("Cash","Fees"), amount=c(1250.5, NA_real_)),
    theme=name, title="Treasury", subtitle="Currency and grouping are column styles. A missing amount stays blank.", caption=name,
    ColumnStyleParams=ColumnStyleParams(column=c("account","amount"), header=c("Account","Amount"), currency=c(amount="USD"), digits=c(amount=2L), grouping=c(amount=TRUE))))
  write_html(file.path(root, "r", "grouped", paste0(name, ".html")), Table(
    data.table::data.table(region=c("North","South"), visits=c(1280L, NA_integer_), rate=c(0.184, 0.091)),
    theme=name, title="Grouped headers", subtitle="Place and Activity are supplied header groups.", caption=name,
    ColumnStyleParams=ColumnStyleParams(column=c("region","visits","rate"), header=c("Region","Visits","Rate"), group=c("Place","Activity","Activity"), grouping=c(visits=TRUE), digits=c(rate=3L))))
  write_html(file.path(root, "r", "hierarchy", paste0(name, ".html")), Table(
    data.table::data.table(label=c("All","North","Clinic"), depth=c(0L,1L,2L), visits=c(40L,25L,25L)),
    theme=name, title="Supplied hierarchy", subtitle="Depth is supplied. The label indents; the depth value stays visible.", caption=name,
    HierarchyStyleParams=HierarchyStyleParams("depth"), ColumnStyleParams=ColumnStyleParams(column=c("label","depth","visits"), header=c("Label","Depth","Visits"))))
  write_html(file.path(root, "r", "conditional", paste0(name, ".html")), Table(
    data.table::data.table(model=c("ridge","forest"), rmse=c(0.184, 0.098)),
    theme=name, title="Explicit threshold", subtitle="The cutoff and both cell colors were supplied by the caller.", caption=name,
    ColumnStyleParams=ColumnStyleParams(column=c("model","rmse"), header=c("Model","RMSE"), digits=c(rmse=3L)),
    ConditionalStyleParams=ConditionalStyleParams("rmse", "gt", 0.15, fill="#FF6E76", color="#1A1020")))
  source <- dataset(data.table::data.table(id=c("a1","a2","b1"), region=c("North","North","South"), period=c("2024","2025","2024"), amount=c(10L, NA_integer_, 0L)),
    id="observations", key="id", grain="id", lineage="Clinic owner r1",
    qualifications="Supplied observations. Missing amount is not zero.",
    field=list(amount=field(unit="visits", definition="Supplied visit count.")))
  clinic <- document(list(source), id="clinic")
  measure <- pivot_measure("amount", "sum", authority="Clinic owner authorized an additive visit sum", missing="exclude")
  pivoted <- commit_proposal(clinic, propose_pivot(clinic, rows=list("region"), columns=list("period"), pivot_measure=list(measure),
    expected_revision=0L, operation_id="pivot", rows_are_disjoint=TRUE, totals=list(list(rows_depth=0L, columns_depth=0L))))
  plan <- preview(pivoted)
  text_cell <- function(cell) if (is.null(cell) || identical(cell$type, "missing") || is.null(cell$raw)) NA_character_ else as.character(cell$raw)
  number_cell <- function(cell) if (is.null(cell) || identical(cell$type, "missing") || is.null(cell$raw)) NA_real_ else as.numeric(cell$raw)
  frame <- data.table::data.table(
    region=vapply(plan$pivot, function(item) text_cell(item$coordinates$region), character(1)),
    period=vapply(plan$pivot, function(item) text_cell(item$coordinates$period), character(1)),
    visits=vapply(plan$pivot, function(item) number_cell(item$values$amount), numeric(1)),
    kind=vapply(plan$pivot, function(item) as.character(item$kind), character(1)))
  write_html(file.path(root, "r", "governed", paste0(name, ".html")), Table(
    frame, theme=name, title="Authorized visit sum",
    subtitle="Collapsed coordinates stay blank. The total is the authorized reduction, not a second one.",
    caption=name, ColumnStyleParams=ColumnStyleParams(column=c("region","period","visits","kind"), header=c("Region","Period","Visits","Scope"), digits=c(visits=2L))))
}
write_html(file.path(root, "r", "wide.html"), Table(
  data.table::data.table(region=c("North","South"), visits=c(1280L, 640L),
    note=c("Owner qualification for the northern clinics, supplied with the row.", "Southern qualification supplied with the row.")),
  theme="journal", title="Wide qualification", subtitle="The note column is 720 pixels. Arrow keys scroll it into view.", caption="journal",
  ColumnStyleParams=ColumnStyleParams(column=c("region","visits","note"), header=c("Region","Visits","Qualification"), grouping=c(visits=TRUE), width=c(note=720L))))
compact <- Table(
  data.table::data.table(region=c("North","South","West"), visits=c(1280L, NA_integer_, 640L), rate=c(0.184, 0.121, NA_real_)),
  theme="nocturne", title="Clinic visits", subtitle="Supplied counts. A missing visit is not zero.",
  caption="Standard comparison", footnotes="The same three rows and column widths in every theme.",
  ColumnStyleParams=ColumnStyleParams(column=c("region","visits","rate"), header=c("Region","Visits","Rate"), grouping=c(visits=TRUE), digits=c(rate=3L)))
write_html(file.path(root, "r", "compact.html"), Update(compact, density="compact", caption="Compact density"))
cat("R_OK\n")
'''
    script = script.replace("WORK", WORK.as_posix())
    path = WORK / "render.R"
    path.write_bytes(script.replace("\r\n", "\n").encode("utf-8"))
    env = os.environ.copy()
    completed = subprocess.run([RSCRIPT, str(path)], capture_output=True, text=True, env=env)
    if completed.returncode != 0:
        sys.stderr.write(completed.stdout)
        sys.stderr.write(completed.stderr)
        raise SystemExit(completed.returncode)
    print(completed.stdout.strip())


def compare(py_dir, r_dir):
    mismatches = []
    for path in sorted(py_dir.rglob("*.html")):
        if path.parent.name == "standard":
            continue
        other = r_dir / path.relative_to(py_dir)
        if path.read_bytes() != other.read_bytes():
            mismatches.append(str(path.relative_to(py_dir)))
    for path in sorted((py_dir / "standard").glob("*.html")):
        raw = path.read_bytes()
        other = (r_dir / "standard" / path.name).read_bytes()
        if b"Series colors for" not in raw or b"te-palette" not in raw:
            raise SystemExit(f"standard page missing legend: {path.name}")
        if b"Series colors for" in other or b"te-palette" in other:
            raise SystemExit(f"R standard page gained a legend: {path.name}")
        stripped = raw.replace(_series_legend(
            path.stem, te.theme_tokens(path.stem)["palette"]
        ).encode("utf-8"), b"")
        if stripped != other:
            mismatches.append(f"standard/{path.name}")
    if mismatches:
        raise SystemExit("HTML mismatch: " + ", ".join(mismatches[:12]))
    print(f"HTML match {sum(1 for _ in py_dir.rglob('*.html'))} pages")


def shoot(py_dir, names):
    from playwright.sync_api import sync_playwright
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page(viewport={"width": 720, "height": 1000}, device_scale_factor=1)
        page.emulate_media(reduced_motion="reduce")
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))

        def grab(html_path, image_path):
            image_path.parent.mkdir(parents=True, exist_ok=True)
            page.goto(html_path.resolve().as_uri())
            page.wait_for_selector("[data-te-ready='1']")
            page.wait_for_selector(".ag-cell")
            page.evaluate("() => document.fonts.ready")
            page.locator("main.te-wrap").screenshot(path=str(image_path))
            if errors:
                raise RuntimeError(errors)

        for name in names:
            grab(py_dir / "standard" / f"{name}.html", OUT / "standard" / f"{name}.png")
        for family, shown in FAMILY_SHOW.items():
            folder = OUT / family
            if folder.exists():
                for stale in folder.glob("*.png"):
                    if stale.stem not in shown:
                        stale.unlink()
            for name in shown:
                grab(py_dir / family / f"{name}.html", folder / f"{name}.png")
        grab(py_dir / "compact.html", OUT / "density-compact.png")
        grab(py_dir / "wide.html", OUT / "wide-journal.png")

        page.set_viewport_size({"width": 390, "height": 844})
        page.goto((py_dir / "financial" / "editorial.html").resolve().as_uri())
        page.wait_for_selector(".ag-cell")
        financial = page.evaluate("""() => {
          const cell = [...document.querySelectorAll('.ag-cell')].find(node => node.textContent.includes('$1,250.50'));
          const box = cell.getBoundingClientRect();
          const fees = document.querySelector('[data-missing="true"]');
          return {right: box.right, innerWidth: window.innerWidth, text: cell.textContent, fee: fees ? fees.textContent : null, feeLabel: fees ? fees.getAttribute('aria-label') : null};
        }""")
        page.locator("main.te-wrap").screenshot(path=str(OUT / "financial-editorial-390.png"))
        page.goto((py_dir / "wide.html").resolve().as_uri())
        page.wait_for_selector("[data-te-ready='1']")
        page.locator(".ag-cell").first.click()
        typed = []
        for key in ("ArrowDown", "ArrowRight"):
            page.keyboard.press(key)
            page.wait_for_timeout(50)
            typed.append(page.evaluate("() => document.activeElement ? document.activeElement.textContent : ''"))
        page.locator("main.te-wrap").screenshot(path=str(OUT / "wide-journal-390.png"))
        page.keyboard.press("End")
        page.wait_for_timeout(50)
        typed.append(page.evaluate("() => document.activeElement ? document.activeElement.textContent : ''"))
        wide = page.evaluate("""() => {
          const cell = document.activeElement;
          const scroller = document.querySelector('.ag-body-horizontal-scroll-viewport') || document.querySelector('.ag-body-viewport');
          const box = cell.getBoundingClientRect();
          return {text: cell.textContent, scrollLeft: scroller ? scroller.scrollLeft : null, scrollWidth: scroller ? scroller.scrollWidth : null, clientWidth: scroller ? scroller.clientWidth : null, right: box.right, innerWidth: window.innerWidth};
        }""")
        page.set_viewport_size({"width": 1280, "height": 800})
        page.goto((py_dir / "standard" / "nocturne.html").resolve().as_uri())
        page.wait_for_selector("[data-te-ready='1']")
        page.locator(".ag-cell").first.click()
        keyboard = []
        for key in ("ArrowDown", "ArrowRight", "ArrowDown", "ArrowUp", "ArrowDown", "End"):
            page.keyboard.press(key)
            page.wait_for_timeout(30)
            keyboard.append(page.evaluate("() => document.activeElement ? document.activeElement.textContent : ''"))
        name = page.evaluate("""() => {
          const region = document.querySelector('.te-grid');
          const title = document.querySelector('h1');
          return {label: region ? region.getAttribute('aria-label') : null, caption: title ? title.textContent : null};
        }""")
        browser.close()
    return {"financial_390": financial, "wide_keys": typed, "wide_390": wide, "nocturne_keys": keyboard, "nocturne_name": name}


def gallery_markdown(groups):
    lines = ["<!-- theme-gallery:start -->", ""]
    for title, names in groups.items():
        lines.append(f"### {title}")
        lines.append("")
        lines.append(GROUP_COPY[title])
        lines.append("")
        for name in names:
            lines.append(f"![{name}](docs/images/themes/standard/{name}.png)")
            lines.append("")
    lines.append("<details>")
    lines.append("<summary>Seven table families on four faces each</summary>")
    lines.append("")
    lines.append("Each family keeps one supplied table. The four faces are a light, an editorial, a dark, and a minimal or instrument theme. The capture still renders all 32 themes in both languages and requires the HTML to match.")
    lines.append("")
    blurbs = {
        "records": "Ordinary records. South's visit count is suppressed, West has no rate, and North carries a supplied note.",
        "scientific": "Scientific uncertainty. Lab B has no estimate. The bounds stay visible and use the supplied digits.",
        "financial": "Financial values. Currency, grouping, and a blank missing amount.",
        "grouped": "Grouped headers. The group rule uses the theme emphasis color. Place covers region. Activity covers visits and rate.",
        "hierarchy": "Hierarchy. The label indents by supplied depth and keeps an emphasis bar. The depth column stays visible.",
        "governed": "Governed pivot. These cells are the authorized visit sum. A blank coordinate is a collapsed total, not a zero.",
        "conditional": "Conditional formatting. The supplied fill and text color wrap the value. They do not paint the rest of the cell. The 0.15 cutoff was supplied by the caller.",
    }
    for family in FAMILIES:
        lines.append(f"#### {family}")
        lines.append("")
        lines.append(blurbs[family])
        lines.append("")
        for name in FAMILY_SHOW[family]:
            lines.append(f"![{name} {family}](docs/images/themes/{family}/{name}.png)")
            lines.append("")
    lines.append("</details>")
    lines.append("")
    lines.append("Compact density uses the same nocturne rows as the standard card.")
    lines.append("")
    lines.append("![nocturne compact](docs/images/themes/density-compact.png)")
    lines.append("")
    lines.append("A 720-pixel qualification column scrolls inside the table. The mobile frame is 390 pixels wide.")
    lines.append("")
    lines.append("![journal wide qualification](docs/images/themes/wide-journal.png)")
    lines.append("")
    lines.append("![journal wide qualification at 390 pixels](docs/images/themes/wide-journal-390.png)")
    lines.append("")
    lines.append("The editorial treasury at the same 390-pixel width keeps `$1,250.50` inside the card. The fee amount stays blank.")
    lines.append("")
    lines.append("![editorial treasury at 390 pixels](docs/images/themes/financial-editorial-390.png)")
    lines.append("")
    lines.append("<!-- theme-gallery:end -->")
    lines.append("")
    return "\n".join(lines)


def splice_readme(fragment):
    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8").replace("\r\n", "\n").replace("\r", "\n")
    if "<!-- theme-gallery:start -->" not in text:
        print("README has no theme-gallery markers; left the sheet gallery in place")
        return
    start = text.index("<!-- theme-gallery:start -->")
    end = text.index("<!-- theme-gallery:end -->") + len("<!-- theme-gallery:end -->")
    body = fragment.replace("\r\n", "\n").replace("\r", "\n").strip("\n")
    updated = text[:start] + body + text[end:]
    readme.write_bytes(updated.encode("utf-8"))


def main():
    names = te.theme_names()
    if names != [
        "studio", "nocturne", "editorial", "aurora", "copper", "ink", "laboratory", "fieldnotes",
        "blueprint", "observatory", "clinical", "journal", "gazette", "folio", "atlas", "letterpress",
        "contrast-light", "contrast-dark", "signal", "vellum", "swiss", "graphite", "silence", "porcelain",
        "linen", "arctic", "slate", "velvet", "ember", "circuit", "bauhaus", "orchid",
    ]:
        raise SystemExit("theme catalog order changed")
    groups = groups_of(names)
    if groups != EXPECTED:
        raise SystemExit(json.dumps(groups, indent=2))
    if _contrast("#1A1020", "#FF6E76") < 4.5:
        raise SystemExit("conditional text contrast")
    if WORK.exists():
        import shutil
        shutil.rmtree(WORK)
    WORK.mkdir(parents=True)
    (WORK / "themes.json").write_text(json.dumps(names), encoding="utf-8")
    pivot = governed_frame()
    print("pivot rows", pivot.height)
    print(pivot)
    build_python(WORK / "py", names, pivot)
    build_r(WORK)
    compare(WORK / "py", WORK / "r")
    measured = shoot(WORK / "py", names)
    (OUT / "measurement.json").write_text(json.dumps(measured, indent=2) + "\n", encoding="utf-8")
    fragment = gallery_markdown(groups)
    (WORK / "gallery.md").write_bytes(fragment.replace("\r\n", "\n").encode("utf-8"))
    splice_readme(fragment)
    print(json.dumps(measured, indent=2))
    pngs = list(OUT.rglob("*.png"))
    small = [str(path) for path in pngs if path.stat().st_size < 3000]
    if small:
        raise SystemExit("small png: " + ", ".join(small[:8]))
    print(f"png {len(pngs)} bytes {sum(path.stat().st_size for path in pngs)}")


if __name__ == "__main__":
    main()
