"""Render the README showcase from the public Table API and screenshot it.

Usage, from the repository root, with the qualified package importable:

    python dev/checks/capture-showcase.py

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

ROOT = Path(__file__).resolve().parents[2]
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
    return te.ColumnStyleParams(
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
        theme="nocturne",
        title="Regional clinic activity",
        subtitle="Synthetic counts prepared for this guide. A blank cell was not supplied.",
        caption="Records",
    )
    grouped = te.Table(
        frame,
        theme="journal",
        title="Regional clinic activity",
        subtitle="The same supplied rows, with headers gathered into two groups.",
        caption="Grouped headers",
        ColumnStyleParams=clinic_columns(),
    )
    leveled = te.Table(
        frame.select(["region", "service", "visits", "rate"]),
        theme="editorial",
        title="Where the visits were supplied",
        subtitle="Each column has its own header path. TableEngine did not aggregate the rows.",
        caption="Two header levels",
        HeaderPathParams=te.HeaderPathParams(
            ["region", "service", "visits", "rate"],
            [["Place", "Region"], ["Place", "Service"], ["Activity", "Visits"], ["Activity", "Kept rate"]],
        ),
        ColumnStyleParams=te.ColumnStyleParams(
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
        theme="clinical",
        title="Supplied clinic tree",
        subtitle="Depth is a column the caller supplied. Parent rows are not rolled-up totals.",
        caption="Hierarchy",
        HierarchyStyleParams=te.HierarchyStyleParams("depth"),
        ColumnStyleParams=te.ColumnStyleParams("visits", header="Visits", grouping=True, digits=0),
    )
    scientific = te.Table(
        pl.DataFrame({
            "endpoint": ["Readmission", "Follow-up kept", "Transfer"],
            "estimate": [0.184, 0.612, None],
            "lower": [0.161, 0.574, 0.02],
            "upper": [0.209, 0.649, 0.05],
            "n": [240, 240, 18],
        }),
        theme="journal",
        title="Supplied endpoint estimates",
        subtitle="Each interval was supplied with its estimate. TableEngine did not compute it.",
        caption="Scientific results",
        UncertaintyStyleParams=te.UncertaintyStyleParams("estimate", "lower", "upper", digits=3),
        ColumnStyleParams=te.ColumnStyleParams(
            column=["endpoint", "estimate", "lower", "upper", "n"],
            header=["Endpoint", "Estimate (interval)", "Lower", "Upper", "Rows"],
            digits={"n": 0},
        ),
        AnnotationStyleParams=te.AnnotationStyleParams("The transfer estimate was not supplied. Its bounds remain visible."),
    )
    financial = te.Table(
        pl.DataFrame({
            "account": ["Cash", "Receivables", "Fees", "Supplies", "Operating result"],
            "amount": [1250430.5, 84210.25, -18640.0, None, 980000.0],
        }),
        theme="editorial",
        title="Treasury snapshot",
        subtitle="Synthetic amounts. The operating result is a supplied figure, not a sum of the rows above.",
        caption="Financial",
        ColumnStyleParams=te.ColumnStyleParams("amount", header="Amount", currency="USD", digits=2, grouping=True),
        FootnoteStyleParams=te.FootnoteStyleParams("Negative fees were supplied as a credit."),
    )
    numbers_before = te.Table(
        frame.select(["region", "service", "visits", "rate", "revenue"]),
        theme="ink",
        title="Before number formatting",
        subtitle="The same values, shown with the default plain display.",
        caption="Plain numbers",
    )
    numbers_after = te.Table(
        frame,
        theme="ink",
        title="After number formatting",
        subtitle="Grouping, a percent, and USD were requested explicitly.",
        caption="Formatted numbers",
        ColumnStyleParams=te.ColumnStyleParams(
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
        theme="nocturne",
        title="Kept rate, unmarked",
        subtitle="No comparison has been declared.",
        caption="Before a highlight",
        ColumnStyleParams=te.ColumnStyleParams("rate", header="Kept rate", percent=True, digits=1),
    )
    conditional_after = te.Update(
        conditional_before,
        title="Kept rate above 18%",
        subtitle="The cutoff 0.18 was supplied by the caller. It is not a significance test.",
        caption="After a highlight",
        ConditionalStyleParams=te.ConditionalStyleParams("rate", "gt", 0.18, fill="#FF6E76"),
    )
    cells_before = te.Table(
        pl.DataFrame({"region": ["North", "South", "West"], "visits": [18420, 15110, 9080]}),
        theme="slate",
        title="Visits",
        caption="Before a cell note",
        ColumnStyleParams=te.ColumnStyleParams("visits", header="Visits", grouping=True, digits=0),
    )
    cells_after = te.Update(
        cells_before,
        title="Visits, with one note",
        caption="After a cell note",
        CellStyleParams=te.CellStyleParams(row=1, column="visits", fill="#4992FF", note="Includes the urgent-care site."),
    )
    comfortable = te.Table(
        frame.select(["region", "service", "visits"]),
        theme="swiss",
        density="comfortable",
        title="Comfortable density",
        caption="Comfortable",
        ColumnStyleParams=te.ColumnStyleParams("visits", header="Visits", grouping=True, digits=0),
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
        theme="journal",
        title="Service columns that do not fit a narrow window",
        subtitle="The page scrolls sideways. Arrow keys move the focused cell.",
        caption="Wide layout",
        ColumnStyleParams=te.ColumnStyleParams(
            column=["primary", "urgent", "telehealth", "laboratory", "imaging", "pharmacy", "outreach"],
            grouping=True,
            digits=0,
        ),
    )
    derived = te.ThemeParams(
        "room",
        extends="nocturne",
        TitleStyleParams=te.TitleStyleParams(fontSize=34, color="#E7C27A"),
        TextStyleParams=te.TextStyleParams(fontSize=16),
    )
    theme_base = te.Table(
        frame.select(["region", "visits", "rate"]),
        theme="nocturne",
        title="Nocturne, unchanged",
        subtitle="Built-in type size and title color.",
        caption="Built-in theme",
        ColumnStyleParams=te.ColumnStyleParams(
            column=["visits", "rate"],
            grouping={"visits": True},
            digits={"visits": 0, "rate": 1},
            percent={"rate": True},
        ),
    )
    theme_extended = te.Table(
        frame.select(["region", "visits", "rate"]),
        ThemeParams=derived,
        title="Nocturne, with a derived title",
        subtitle="The background stays nocturne. The title size, title color, and body size were supplied.",
        caption="Extended theme",
        ColumnStyleParams=te.ColumnStyleParams(
            column=["visits", "rate"],
            grouping={"visits": True},
            digits={"visits": 0, "rate": 1},
            percent={"rate": True},
        ),
    )
    headers_before = te.Table(
        frame.select(["region", "service", "visits"]),
        theme="laboratory",
        title="Default headers",
        caption="Before header color",
        ColumnStyleParams=te.ColumnStyleParams("visits", header="Visits", grouping=True, digits=0),
    )
    headers_after = te.Update(
        headers_before,
        title="Colored headers",
        caption="After header color",
        HeaderStyleParams=te.HeaderStyleParams(color="#0B3A75", fill="#D7E8FF"),
    )
    crosstab = te.Table(
        pl.DataFrame({
            "region": ["North", "South", "West"],
            "baseline_2024": [12840, 11120, 6420],
            "stretch_2024": [14110, 10980, 7010],
            "baseline_2025": [18420, 15110, 9080],
        }),
        theme="atlas",
        title="Supplied scenario coordinates",
        subtitle="These cells were prepared. Table() did not pivot or fill an empty coordinate with zero.",
        caption="Prepared cross-tab",
        ColumnStyleParams=te.ColumnStyleParams(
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
        theme="folio",
        title="North, South, and West side by side",
        subtitle="A prepared comparison. The text is display text, not a second numeric admission.",
        caption="Prepared comparison",
        HeaderStyleParams=te.HeaderStyleParams(align="left"),
    )
    listed = te.Table(
        pl.DataFrame({
            "property": ["Owner", "Grain", "Unit", "Missing visits", "Aggregation"],
            "value": ["Clinic owner r1", "clinic id", "visits", "left missing", "not inferred"],
        }),
        theme="linen",
        title="What this table claims",
        subtitle="A prepared property list. The document property mode is a separate layout.",
        caption="Property list",
    )
    flagged = te.Table(
        frame,
        theme="nocturne",
        title="Regional clinic activity",
        subtitle="Synthetic counts. Blank means not supplied. A kept rate above 18% uses the caller's cutoff.",
        caption="Composed table",
        ColumnStyleParams=clinic_columns(),
        ConditionalStyleParams=te.ConditionalStyleParams("rate", "gt", 0.18, fill="#FF6E76"),
        HeaderStyleParams=te.HeaderStyleParams(align="left"),
        FootnoteStyleParams=te.FootnoteStyleParams(["Visits and revenue were supplied.", "The 18% mark is not a test."], marker=[None, "a"]),
        AnnotationStyleParams=te.AnnotationStyleParams("TableEngine did not rank regions or services."),
    )
    authored = te.Table(
        pl.DataFrame({"id": ["north-1", "north-2"], "amount": [5, 0]}),
        theme="clinical",
        title="A supplied zero, and a suppressed amount",
        subtitle="The zero remains a value. The owner suppressed the second amount.",
        caption="Suppression",
        Authoring=te.Authoring("observations", "id", ["id"], ["Clinic owner"], ["Supplied counts."]),
        ColumnStyleParams=te.ColumnStyleParams(column=["id", "amount"], header=["Clinic", "Visits"], digits={"amount": 0}),
    )
    source = te.annotate_source(
        te.authoring_document(authored)["sources"][0],
        suppressions=[{"field": "amount", "row_id": te.cell("north-2"), "reason": "small cell"}],
    )
    document = te.authoring_document(authored)
    document["sources"][0] = source
    suppressed = te.project_authoring(te.replace_authoring(authored, document))
    ledger = te.ThemeParams(
        "ledger",
        extends="journal",
        ColumnStyleParams=te.ColumnStyleParams(column="*", digits=2),
        HeaderStyleParams=te.HeaderStyleParams(fill="#F7F1E5"),
    )
    theme_defaults = te.Table(
        pl.DataFrame({"account": ["Cash"], "amount": [19.5]}),
        ThemeParams=ledger,
        title="Theme default digits",
    )
    column_override = te.Update(
        theme_defaults,
        title="Column override",
        ColumnStyleParams=te.ColumnStyleParams("amount", digits=0, color="#9A3412"),
    )
    cell_override = te.Update(
        column_override,
        title="Cell override",
        CellStyleParams=te.CellStyleParams(1, "amount", color="#1D4ED8", fill="#FEF3C7"),
    )
    cleared_digits = te.Update(
        theme_defaults,
        title="Cleared digits",
        ColumnStyleParams=te.ColumnStyleParams("amount", digits=None),
    )
    cleared_digits = te.Update(cleared_digits, theme="ember")
    chrome = te.Table(
        pl.DataFrame({"account": ["Cash"], "amount": [19.5]}),
        theme="journal",
        title="Painted chrome",
        subtitle="Background, grid, radius, padding, and palette were supplied.",
        caption="Chrome",
        TitleStyleParams=te.TitleStyleParams(color="#F4EFE4", fontSize=28),
        TextStyleParams=te.TextStyleParams(color="#F4EFE4"),
        ChromeParams=te.ChromeParams(
            background="#102030",
            surface="#1C3148",
            foreground="#F4EFE4",
            muted="#D5CBB8",
            label="#F4EFE4",
            border="#E7C27A",
            grid="#E7C27A",
            gridStyle="dashed",
            radius=16,
            padding=22,
            palette=["#E7C27A", "#7EB6FF", "#7DCEA0"],
        ),
        ColumnStyleParams=te.ColumnStyleParams("amount", digits=2, header="Amount"),
    )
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
        "theme-defaults": theme_defaults,
        "column-override": column_override,
        "cell-override": cell_override,
        "cleared-digits": cleared_digits,
        "chrome": chrome,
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
    def payload_of(html):
        marker = 'id="te-grid-payload">'
        start = html.index(marker) + len(marker)
        return html[start:html.index("</script>", start)]

    text = (directory / "flagship.html").read_text(encoding="utf-8")
    flagship_payload = payload_of(text)
    for needle in ("18.4%", "$240,150.00", "18,420", '"fill":"#FF6E76"'):
        if needle not in flagship_payload:
            raise SystemExit(f"flagship missing {needle}")
    if "null" not in flagship_payload or 'setAttribute("data-missing", "true")' not in text or "te-mark" not in text:
        raise SystemExit("flagship missing missing-cell or highlight contract")
    scientific = (directory / "scientific.html").read_text(encoding="utf-8")
    if "0.184 (0.161, 0.209)" not in scientific:
        raise SystemExit("scientific interval text missing")
    if "suppressed" not in (directory / "suppressed.html").read_text(encoding="utf-8"):
        raise SystemExit("suppressed text missing")
    extended = (directory / "theme-extended.html").read_text(encoding="utf-8")
    if "--te-title-size: 34px" not in extended or "#E7C27A" not in extended:
        raise SystemExit("extended theme did not reach the CSS")
    defaults = (directory / "theme-defaults.html").read_text(encoding="utf-8")
    if '"19.50"' not in payload_of(defaults) or "#F7F1E5" not in defaults:
        raise SystemExit("theme defaults did not reach the HTML")
    column = (directory / "column-override.html").read_text(encoding="utf-8")
    if '"amount":["20"]' not in payload_of(column) or "#9A3412" not in column:
        raise SystemExit("column override did not reach the HTML")
    cell = (directory / "cell-override.html").read_text(encoding="utf-8")
    if "#1D4ED8" not in cell or "#FEF3C7" not in cell:
        raise SystemExit("cell override did not reach the HTML")
    cleared = (directory / "cleared-digits.html").read_text(encoding="utf-8")
    cleared_payload = payload_of(cleared)
    if '"19.5"' not in cleared_payload or '"19.50"' in cleared_payload:
        raise SystemExit("reset digits did not follow the ember theme")
    chrome = (directory / "chrome.html").read_text(encoding="utf-8")
    for needle in ("--te-background: #102030;", "--te-radius: 16px;", "--te-pad-x: 22px;", "1px dashed", "te-palette", "#E7C27A,#7EB6FF,#7DCEA0"):
        if needle not in chrome:
            raise SystemExit(f"chrome missing {needle}")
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
            "financial <- Table(frame, theme='editorial', ColumnStyleParams=ColumnStyleParams('amount', header='Amount', currency='USD', digits=2, grouping=TRUE))",
            "html <- Render(financial)",
            "stopifnot(grepl('$1,250,430.50', html, fixed=TRUE))",
            "stopifnot(grepl('-$18,640.00', html, fixed=TRUE) || grepl('-$18,640', html, fixed=TRUE))",
            "science <- Table(data.table::data.table(endpoint='Readmission', estimate=0.184, lower=0.161, upper=0.209, n=240L),",
            "  theme='journal', UncertaintyStyleParams=UncertaintyStyleParams('estimate','lower','upper', digits=3L),",
            "  ColumnStyleParams=ColumnStyleParams('estimate', header='Estimate (interval)'))",
            "science_html <- Render(science)",
            "stopifnot(grepl('0.184 (0.161, 0.209)', science_html, fixed=TRUE))",
            "room <- ThemeParams('room', extends='nocturne', TitleStyleParams=TitleStyleParams(fontSize=34, color='#E7C27A'), TextStyleParams=TextStyleParams(fontSize=16))",
            "extended <- Table(data.table::data.table(region='North', visits=18420L), ThemeParams=room, title='Derived')",
            "extended_html <- Render(extended)",
            "stopifnot(grepl('--te-title-size: 34px', extended_html, fixed=TRUE))",
            "stopifnot(grepl('#E7C27A', extended_html, fixed=TRUE))",
            "ledger <- ThemeParams('ledger', extends='journal', ColumnStyleParams=ColumnStyleParams(column='*', digits=2L), HeaderStyleParams=HeaderStyleParams(fill='#F7F1E5'))",
            "defaults <- Table(data.table::data.table(account='Cash', amount=19.5), ThemeParams=ledger, title='Theme default digits')",
            "defaults_html <- Render(defaults)",
            "stopifnot(grepl('\"19.50\"', defaults_html, fixed=TRUE))",
            "stopifnot(grepl('#F7F1E5', defaults_html, fixed=TRUE))",
            "cleared <- Update(defaults, ColumnStyleParams=ColumnStyleParams('amount', digits=NULL))",
            "cleared <- Update(cleared, theme='ember')",
            "cleared_html <- Render(cleared)",
            "stopifnot(grepl('\"19.5\"', cleared_html, fixed=TRUE))",
            "stopifnot(!grepl('\"19.50\"', cleared_html, fixed=TRUE))",
            "painted <- Table(data.table::data.table(account='Cash', amount=19.5), theme='journal', title='Painted chrome',",
            "  TextStyleParams=TextStyleParams(color='#F4EFE4'),",
            "  ChromeParams=ChromeParams(background='#102030', foreground='#F4EFE4', gridStyle='dashed', radius=16L, padding=22L, palette=c('#E7C27A','#7EB6FF')))",
            "painted_html <- Render(painted)",
            "stopifnot(grepl('--te-background: #102030;', painted_html, fixed=TRUE))",
            "stopifnot(grepl('--te-radius: 16px;', painted_html, fixed=TRUE))",
            "stopifnot(grepl('te-palette', painted_html, fixed=TRUE))",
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
            page.wait_for_selector("[data-te-ready='1']")
            page.wait_for_selector(".ag-root")
            page.evaluate("() => document.fonts.ready")
            page.locator("main.te-wrap").screenshot(path=str(OUT / f"{name}.png"))

        for name in pages():
            grab(name)
        page.set_viewport_size({"width": 390, "height": 780})
        page.goto((html_dir / "wide.html").resolve().as_uri())
        page.wait_for_selector("[data-te-ready='1']")
        page.screenshot(path=str(OUT / "wide-narrow.png"))
        page.locator(".ag-header-cell").first.click()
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
