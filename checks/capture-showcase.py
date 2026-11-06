"""Render the README showcase from the public Table API and screenshot it.

Usage, from the repository root, with the qualified package importable:

    python checks/capture-showcase.py

Set TE_RLIB to an installed TableEngine library to also check the R markers.
Playwright drives Edge. The pictures are screenshots of Render output.
"""
from __future__ import annotations

import json
import os
import subprocess
import tempfile
from pathlib import Path

import polars as pl
import tableengine as te
from tableengine.table import _luminance

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "images" / "showcase"
STANDARD = ROOT / "docs" / "images" / "themes" / "standard"
RSCRIPT = os.environ.get("TE_RSCRIPT", "Rscript")
RLIB = os.environ.get("TE_RLIB", "")

EXPECTED = {
    "Light presentation": ["studio", "ink", "laboratory", "clinical", "contrast-light", "swiss", "arctic", "bauhaus"],
    "Light paper": ["fieldnotes", "graphite", "porcelain", "linen", "orchid"],
    "Editorial": ["editorial", "journal", "gazette", "folio", "atlas", "letterpress"],
    "Minimalist": ["vellum", "silence"],
    "Dark presentation": ["nocturne", "aurora", "copper", "contrast-dark", "slate"],
    "Dark instrument": ["blueprint", "observatory", "signal", "velvet", "ember", "circuit"],
}
GROUP_COPY = {
    "Light presentation": "Light ground, a sans-serif face, solid rules, and a heavy title.",
    "Light paper": "Light ground with a serif face, or a dotted or dashed rule.",
    "Editorial": "Title weight 500. Letterpress pairs that weight with a monospace face.",
    "Minimalist": "The chart hides its grid. The table still draws a one-pixel separator. Vellum is light and silence is dark.",
    "Dark presentation": "Dark ground, solid rules, and a proportional face.",
    "Dark instrument": "Dark ground with a monospace face, or a dotted or dashed rule.",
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


def clinic():
    return pl.DataFrame({
        "region": ["North", "North", "South", "South", "West"],
        "service": ["Primary", "Urgent", "Primary", "Urgent", "Primary"],
        "visits": [18420, 3260, 15110, None, 9080],
        "rate": [0.184, 0.121, 0.207, 0.098, 0.156],
        "revenue": [240150.0, 81240.5, 198440.0, 22110.0, None],
    })


def clinic_columns():
    return te.ColumnStyle(
        column=["region", "service", "visits", "rate", "revenue"],
        header=["Region", "Service", "Visits", "Kept rate", "Revenue"],
        group={
            "region": "Where",
            "service": "Where",
            "visits": "Supplied results",
            "rate": "Supplied results",
            "revenue": "Supplied results",
        },
        grouping={"visits": True, "revenue": True},
        digits={"visits": 0, "rate": 1, "revenue": 2},
        percent={"rate": True},
        currency={"revenue": "USD"},
    )


def pages():
    frame = clinic()
    plain = te.Table(
        frame,
        Theme="nocturne",
        title="Regional clinic activity",
        subtitle="Synthetic counts prepared for this guide. A blank cell was not supplied.",
        caption="Records",
    )
    grouped = te.Table(
        frame,
        Theme="journal",
        title="Regional clinic activity",
        subtitle="The same supplied rows, with headers gathered into two groups.",
        caption="Grouped headers",
        ColumnStyle=clinic_columns(),
    )
    leveled = te.Table(
        frame.select(["region", "service", "visits", "rate"]),
        Theme="editorial",
        title="Where the visits were supplied",
        subtitle="Each column has its own header path. TableEngine did not aggregate the rows.",
        caption="Two header levels",
        HeaderPath=te.HeaderPath(
            ["region", "service", "visits", "rate"],
            [["Place", "Region"], ["Place", "Service"], ["Activity", "Visits"], ["Activity", "Kept rate"]],
        ),
        ColumnStyle=te.ColumnStyle(
            column=["visits", "rate"],
            grouping={"visits": True},
            digits={"visits": 0, "rate": 1},
            percent={"rate": True},
        ),
    )
    hierarchy = te.Table(
        pl.DataFrame({
            "label": ["All clinics", "North", "Primary", "Urgent", "South", "Primary", "West"],
            "depth": [0, 1, 2, 2, 1, 2, 1],
            "visits": [45900, 21680, 18420, 3260, 15110, 15110, 9080],
        }),
        Theme="clinical",
        title="Supplied clinic tree",
        subtitle="Depth is a column the caller supplied. Parent rows are not rolled-up totals.",
        caption="Hierarchy",
        HierarchyStyle=te.HierarchyStyle("depth"),
        ColumnStyle=te.ColumnStyle("visits", header="Visits", grouping=True, digits=0),
    )
    scientific = te.Table(
        pl.DataFrame({
            "endpoint": ["Readmission", "Follow-up kept", "Transfer"],
            "estimate": [0.184, 0.612, None],
            "lower": [0.161, 0.574, 0.02],
            "upper": [0.209, 0.649, 0.05],
            "n": [240, 240, 18],
        }),
        Theme="journal",
        title="Supplied endpoint estimates",
        subtitle="Each interval was supplied with its estimate. TableEngine did not compute it.",
        caption="Scientific results",
        UncertaintyStyle=te.UncertaintyStyle("estimate", "lower", "upper", digits=3),
        ColumnStyle=te.ColumnStyle(
            column=["endpoint", "estimate", "lower", "upper", "n"],
            header=["Endpoint", "Estimate (interval)", "Lower", "Upper", "Rows"],
            digits={"n": 0},
        ),
        AnnotationStyle=te.AnnotationStyle("The transfer estimate was not supplied. Its bounds remain visible."),
    )
    financial = te.Table(
        pl.DataFrame({
            "account": ["Cash", "Receivables", "Fees", "Supplies", "Operating result"],
            "amount": [1250430.5, 84210.25, -18640.0, None, 980000.0],
        }),
        Theme="editorial",
        title="Treasury snapshot",
        subtitle="Synthetic amounts. The operating result is a supplied figure, not a sum of the rows above.",
        caption="Financial",
        ColumnStyle=te.ColumnStyle("amount", header="Amount", currency="USD", digits=2, grouping=True),
        FootnoteStyle=te.FootnoteStyle("Negative fees were supplied as a credit."),
    )
    numbers_before = te.Table(
        frame.select(["region", "service", "visits", "rate", "revenue"]),
        Theme="ink",
        title="Before number formatting",
        subtitle="The same values, shown with the default plain display.",
        caption="Plain numbers",
    )
    numbers_after = te.Table(
        frame,
        Theme="ink",
        title="After number formatting",
        subtitle="Grouping, a percent, and USD were requested explicitly.",
        caption="Formatted numbers",
        ColumnStyle=te.ColumnStyle(
            column=["visits", "rate", "revenue"],
            header=["Visits", "Kept rate", "Revenue"],
            grouping={"visits": True, "revenue": True},
            digits={"visits": 0, "rate": 1, "revenue": 2},
            percent={"rate": True},
            currency={"revenue": "USD"},
        ),
    )
    conditional_before = te.Table(
        frame.select(["region", "service", "rate"]),
        Theme="nocturne",
        title="Kept rate, unmarked",
        subtitle="No comparison has been declared.",
        caption="Before a highlight",
        ColumnStyle=te.ColumnStyle("rate", header="Kept rate", percent=True, digits=1),
    )
    conditional_after = te.Update(
        conditional_before,
        title="Kept rate above 18%",
        subtitle="The cutoff 0.18 was supplied by the caller. It is not a significance test.",
        caption="After a highlight",
        ConditionalStyle=te.ConditionalStyle("rate", "gt", 0.18, fill="#FF6E76"),
    )
    cells_before = te.Table(
        pl.DataFrame({"region": ["North", "South", "West"], "visits": [18420, 15110, 9080]}),
        Theme="slate",
        title="Visits",
        caption="Before a cell note",
        ColumnStyle=te.ColumnStyle("visits", header="Visits", grouping=True, digits=0),
    )
    cells_after = te.Update(
        cells_before,
        title="Visits, with one note",
        caption="After a cell note",
        CellStyle=te.CellStyle(row=1, column="visits", fill="#4992FF", note="Includes the urgent-care site."),
    )
    comfortable = te.Table(
        frame.select(["region", "service", "visits"]),
        Theme="swiss",
        density="comfortable",
        title="Comfortable density",
        caption="Comfortable",
        ColumnStyle=te.ColumnStyle("visits", header="Visits", grouping=True, digits=0),
    )
    compact = te.Update(comfortable, density="compact", title="Compact density", caption="Compact")
    wide = te.Table(
        pl.DataFrame({
            "region": ["North", "South", "West"],
            "primary": [18420, 15110, 9080],
            "urgent": [3260, None, 1140],
            "telehealth": [980, 640, 410],
            "laboratory": [2200, 1800, 960],
            "imaging": [740, 510, 260],
            "pharmacy": [4100, 3600, 1900],
            "outreach": [860, 430, 210],
        }),
        Theme="journal",
        title="Service columns that do not fit a narrow window",
        subtitle="The page scrolls sideways. Arrow keys move the focused cell.",
        caption="Wide layout",
        ColumnStyle=te.ColumnStyle(
            column=["primary", "urgent", "telehealth", "laboratory", "imaging", "pharmacy", "outreach"],
            grouping=True,
            digits=0,
        ),
    )
    derived = te.Theme(
        "room",
        extends="nocturne",
        TitleStyle=te.TitleStyle(fontSize=34, color="#E7C27A"),
        TextStyle=te.TextStyle(fontSize=16),
    )
    theme_base = te.Table(
        frame.select(["region", "visits", "rate"]),
        Theme="nocturne",
        title="Nocturne, unchanged",
        subtitle="Built-in type size and title color.",
        caption="Built-in theme",
        ColumnStyle=te.ColumnStyle(
            column=["visits", "rate"],
            grouping={"visits": True},
            digits={"visits": 0, "rate": 1},
            percent={"rate": True},
        ),
    )
    theme_extended = te.Table(
        frame.select(["region", "visits", "rate"]),
        Theme=derived,
        title="Nocturne, with a derived title",
        subtitle="The background stays nocturne. The title size, title color, and body size were supplied.",
        caption="Extended theme",
        ColumnStyle=te.ColumnStyle(
            column=["visits", "rate"],
            grouping={"visits": True},
            digits={"visits": 0, "rate": 1},
            percent={"rate": True},
        ),
    )
    headers_before = te.Table(
        frame.select(["region", "service", "visits"]),
        Theme="laboratory",
        title="Default headers",
        caption="Before header color",
        ColumnStyle=te.ColumnStyle("visits", header="Visits", grouping=True, digits=0),
    )
    headers_after = te.Update(
        headers_before,
        title="Colored headers",
        caption="After header color",
        HeaderStyle=te.HeaderStyle(color="#0B3A75", fill="#D7E8FF"),
    )
    crosstab = te.Table(
        pl.DataFrame({
            "region": ["North", "South", "West"],
            "baseline_2024": [12840, 11120, 6420],
            "stretch_2024": [14110, 10980, 7010],
            "baseline_2025": [18420, 15110, 9080],
        }),
        Theme="atlas",
        title="Supplied scenario coordinates",
        subtitle="These cells were prepared. Table() did not pivot or fill an empty coordinate with zero.",
        caption="Prepared cross-tab",
        ColumnStyle=te.ColumnStyle(
            column=["baseline_2024", "stretch_2024", "baseline_2025"],
            header=["2024 baseline", "2024 stretch", "2025 baseline"],
            grouping=True,
            digits=0,
        ),
    )
    comparison = te.Table(
        pl.DataFrame({
            "measure": ["Visits", "Kept rate", "Revenue"],
            "north": ["18,420", "18.4%", "$240,150.00"],
            "south": ["15,110", "20.7%", "$198,440.00"],
            "west": ["9,080", "15.6%", "not supplied"],
        }),
        Theme="folio",
        title="North, South, and West side by side",
        subtitle="A prepared comparison. The text is display text, not a second numeric admission.",
        caption="Prepared comparison",
        HeaderStyle=te.HeaderStyle(align="left"),
    )
    listed = te.Table(
        pl.DataFrame({
            "property": ["Owner", "Grain", "Unit", "Missing visits", "Aggregation"],
            "value": ["Clinic owner r1", "clinic id", "visits", "left missing", "not inferred"],
        }),
        Theme="linen",
        title="What this table claims",
        subtitle="A prepared property list. The document property mode is a separate layout.",
        caption="Property list",
    )
    flagged = te.Table(
        frame,
        Theme="nocturne",
        title="Regional clinic activity",
        subtitle="Synthetic counts. Blank means not supplied. A kept rate above 18% uses the caller's cutoff.",
        caption="Composed table",
        ColumnStyle=clinic_columns(),
        ConditionalStyle=te.ConditionalStyle("rate", "gt", 0.18, fill="#FF6E76"),
        HeaderStyle=te.HeaderStyle(align="left"),
        FootnoteStyle=te.FootnoteStyle(["Visits and revenue were supplied.", "The 18% mark is not a test."], marker=[None, "a"]),
        AnnotationStyle=te.AnnotationStyle("TableEngine did not rank regions or services."),
    )
    authored = te.Table(
        pl.DataFrame({"id": ["north-1", "north-2"], "amount": [5, 0]}),
        Theme="clinical",
        title="A supplied zero, and a suppressed amount",
        subtitle="The zero remains a value. The owner suppressed the second amount.",
        caption="Suppression",
        Authoring=te.Authoring("observations", "id", ["id"], ["Clinic owner"], ["Supplied counts."]),
        ColumnStyle=te.ColumnStyle(column=["id", "amount"], header=["Clinic", "Visits"], digits={"amount": 0}),
    )
    source = te.annotate_source(
        te.authoring_document(authored)["sources"][0],
        suppressions=[{"field": "amount", "row_id": te.cell("north-2"), "reason": "small cell"}],
    )
    document = te.authoring_document(authored)
    document["sources"][0] = source
    suppressed = te.project_authoring(te.replace_authoring(authored, document))
    return {
        "records": plain,
        "grouped": grouped,
        "headers": leveled,
        "hierarchy": hierarchy,
        "scientific": scientific,
        "financial": financial,
        "numbers-before": numbers_before,
        "numbers-after": numbers_after,
        "conditional-before": conditional_before,
        "conditional-after": conditional_after,
        "cells-before": cells_before,
        "cells-after": cells_after,
        "density-comfortable": comfortable,
        "density-compact": compact,
        "wide": wide,
        "theme-base": theme_base,
        "theme-extended": theme_extended,
        "headers-before": headers_before,
        "headers-after": headers_after,
        "crosstab": crosstab,
        "comparison": comparison,
        "property": listed,
        "flagship": flagged,
        "suppressed": suppressed,
    }


def write_html(directory, built):
    directory.mkdir(parents=True, exist_ok=True)
    markers = {}
    for name, table in built.items():
        html = te.Render(table)
        path = directory / f"{name}.html"
        path.write_bytes(html.encode("utf-8"))
        markers[name] = {
            "theme": te.Inspect(table)["theme"],
            "bytes": path.stat().st_size,
        }
    text = (directory / "flagship.html").read_text(encoding="utf-8")
    for needle in ("18.4%", "$240,150.00", "18,420", "data-missing=\"true\"", "te-mark"):
        if needle not in text:
            raise SystemExit(f"flagship missing {needle}")
    scientific = (directory / "scientific.html").read_text(encoding="utf-8")
    if "0.184 (0.161, 0.209)" not in scientific:
        raise SystemExit("scientific interval text missing")
    if "suppressed" not in (directory / "suppressed.html").read_text(encoding="utf-8"):
        raise SystemExit("suppressed text missing")
    extended = (directory / "theme-extended.html").read_text(encoding="utf-8")
    if "--te-title-size: 34px" not in extended or "#E7C27A" not in extended:
        raise SystemExit("extended theme did not reach the CSS")
    return markers


def r_markers(directory):
    if not RLIB or not Path(RLIB).is_dir():
        print("TE_RLIB is unset or missing; R markers skipped")
        return
    script = directory / "markers.R"
    script.write_text(
        "\n".join([
            f".libPaths(c({Path(RLIB).as_posix()!r}, .libPaths()))",
            "library(TableEngine)",
            "frame <- data.table::data.table(account=c('Cash','Fees'), amount=c(1250430.5, -18640))",
            "financial <- Table(frame, Theme='editorial', ColumnStyle=ColumnStyle('amount', header='Amount', currency='USD', digits=2, grouping=TRUE))",
            "html <- Render(financial)",
            "stopifnot(grepl('$1,250,430.50', html, fixed=TRUE))",
            "stopifnot(grepl('-$18,640.00', html, fixed=TRUE) || grepl('-$18,640', html, fixed=TRUE))",
            "science <- Table(data.table::data.table(endpoint='Readmission', estimate=0.184, lower=0.161, upper=0.209, n=240L),",
            "  Theme='journal', UncertaintyStyle=UncertaintyStyle('estimate','lower','upper', digits=3L),",
            "  ColumnStyle=ColumnStyle('estimate', header='Estimate (interval)'))",
            "science_html <- Render(science)",
            "stopifnot(grepl('0.184 (0.161, 0.209)', science_html, fixed=TRUE))",
            "room <- Theme('room', extends='nocturne', TitleStyle=TitleStyle(fontSize=34, color='#E7C27A'), TextStyle=TextStyle(fontSize=16))",
            "extended <- Table(data.table::data.table(region='North', visits=18420L), Theme=room, title='Derived')",
            "extended_html <- Render(extended)",
            "stopifnot(grepl('--te-title-size: 34px', extended_html, fixed=TRUE))",
            "stopifnot(grepl('#E7C27A', extended_html, fixed=TRUE))",
            "cat('R markers passed\\n')",
        ]),
        encoding="utf-8",
    )
    subprocess.run([RSCRIPT, str(script)], check=True)


def shoot(html_dir):
    from playwright.sync_api import sync_playwright

    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page(viewport={"width": 980, "height": 1200}, device_scale_factor=2)
        page.emulate_media(reduced_motion="reduce")

        def grab(name):
            page.goto((html_dir / f"{name}.html").resolve().as_uri())
            page.wait_for_selector("main.te-wrap")
            page.evaluate("() => document.fonts.ready")
            page.locator("main.te-wrap").screenshot(path=str(OUT / f"{name}.png"))

        for name in pages():
            grab(name)
        page.set_viewport_size({"width": 390, "height": 780})
        page.goto((html_dir / "wide.html").resolve().as_uri())
        page.wait_for_selector(".te-scroll")
        page.screenshot(path=str(OUT / "wide-narrow.png"))
        page.locator(".te-scroll").focus()
        page.keyboard.press("ArrowDown")
        page.keyboard.press("ArrowRight")
        page.screenshot(path=str(OUT / "wide-focus.png"))
        browser.close()


def sheets():
    names = list(te.theme_names())
    buckets = groups_of(names)
    if buckets != EXPECTED:
        raise SystemExit(f"theme groups drifted: {buckets}")
    missing = [name for name in names if not (STANDARD / f"{name}.png").is_file()]
    if missing:
        raise SystemExit(f"missing theme screenshots: {missing}")
    from playwright.sync_api import sync_playwright

    sheet_dir = Path(tempfile.gettempdir()) / "te-showcase-sheets"
    sheet_dir.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page(viewport={"width": 1180, "height": 900}, device_scale_factor=2)
        for title, members in EXPECTED.items():
            figures = []
            for name in members:
                src = (STANDARD / f"{name}.png").resolve().as_uri()
                figures.append(f"<figure><img src=\"{src}\" alt=\"{name}\"><figcaption>{name}</figcaption></figure>")
            html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>{title}</title>
<style>
body {{ margin: 0; background: #12141a; color: #e7edf6; font-family: "Segoe UI", sans-serif; }}
h1 {{ font-size: 28px; margin: 22px 24px 6px; }}
p {{ margin: 0 24px 18px; color: #b7c3d4; font-size: 16px; max-width: 78ch; }}
.grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 18px; padding: 0 18px 22px; }}
figure {{ margin: 0; background: #1b1f29; border-radius: 12px; overflow: hidden; }}
figcaption {{ padding: 10px 14px 12px; font-size: 18px; font-weight: 650; }}
img {{ width: 100%; height: auto; display: block; }}
</style></head><body>
<h1>{title}</h1>
<p>{GROUP_COPY[title]}</p>
<div class="grid">{''.join(figures)}</div>
</body></html>"""
            path = sheet_dir / f"{title.lower().replace(' ', '-')}.html"
            path.write_text(html, encoding="utf-8")
            page.goto(path.resolve().as_uri())
            page.wait_for_selector("img")
            page.evaluate("() => document.fonts.ready")
            page.locator("body").screenshot(path=str(OUT / f"themes-{title.lower().replace(' ', '-')}.png"))
        browser.close()


def main():
    if te.theme_names() != list(_theme_order()):
        raise SystemExit("theme_names() does not match the pinned order")
    html_dir = Path(os.environ.get("TE_SHOWCASE_HTML", str(Path(tempfile.gettempdir()) / "te-showcase-html")))
    if html_dir.exists():
        for child in html_dir.glob("*"):
            if child.is_file():
                child.unlink()
    built = pages()
    markers = write_html(html_dir, built)
    r_markers(html_dir)
    shoot(html_dir)
    sheets()
    manifest = {
        "package": te.engine_capabilities()["package_version"],
        "themes": te.theme_names(),
        "groups": EXPECTED,
        "pages": markers,
        "images": sorted(path.name for path in OUT.glob("*.png")),
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"pages": len(markers), "images": len(manifest["images"]), "html": str(html_dir)}))


def _theme_order():
    from tableengine.table import _THEME_ORDER
    return _THEME_ORDER


if __name__ == "__main__":
    main()
