"""README pictures from real TableEngine pages.

    python dev/examples/readme_gallery.py

Each PNG is a screenshot of a rendered table. HTML is written to a temporary
directory and is not part of the repository. The hero is a composition of
those screenshots. Gallery tiles share one frame so the grid is even.
"""
from __future__ import annotations

import struct
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "python"))

import polars as pl
import tableengine as te
from playwright.sync_api import sync_playwright

OUT = ROOT / "docs" / "images" / "readme" / "launch"
def png_size(path):
    data = Path(path).read_bytes()
    return struct.unpack(">II", data[16:24])


def pages():
    ledger = te.Table(
        pl.DataFrame({
            "account": ["Cash", "Card receipts", "Grants", "Payroll", "Supplies", "Facilities"],
            "q1": [842300.00, 316450.25, 120000.00, -488200.00, -62440.50, -91000.00],
            "q2": [801150.00, 298220.50, 0.00, -501330.00, -58810.00, -91000.00],
            "year": [1643450.00, 614670.75, 120000.00, -989530.00, -121251.00, -182000.00],
            "kept": [0.962, 0.941, 1.0, None, 0.884, 0.910],
        }),
        theme="nocturne",
        title="2024 operating review",
        subtitle="Quarters, the year, and the kept share were supplied. The table did not add them.",
        HeaderPathParams=te.HeaderPathParams(
            ["q1", "q2", "year"],
            [["2024"], ["2024"], ["2024"]],
        ),
        ColumnStyleParams=te.ColumnStyleParams(
            ["account", "q1", "q2", "year", "kept"],
            header={"account": "Account", "q1": "Q1", "q2": "Q2", "year": "Year", "kept": "Kept"},
            currency={"q1": "USD", "q2": "USD", "year": "USD"},
            digits={"q1": 2, "q2": 2, "year": 2, "kept": 1},
            grouping={"q1": True, "q2": True, "year": True},
            percent={"kept": True},
        ),
        ConditionalStyleParams=te.ConditionalStyleParams("kept", "gt", 0.95, fill="#1f6f5b", color="#f3fffb"),
        footnotes=["Kept is the supplied share of billed visits. A highlight is the comparison you wrote, not a test."],
        density="compact",
    )
    ledger = te.Update(
        ledger,
        ConditionalStyleParams=te.ConditionalStyleParams("kept", "lt", 0.90, fill="#7a3040", color="#fff6f7"),
    )
    intervals = te.Table(
        pl.DataFrame({
            "endpoint": [
                "Readmission",
                "Follow-up kept",
                "Return within 7 days",
                "Transfer",
                "Infection",
                "Unplanned visit",
            ],
            "estimate": [0.184, 0.612, 0.097, None, 0.041, 0.128],
            "lower": [0.161, 0.574, 0.081, 0.020, 0.028, 0.109],
            "upper": [0.209, 0.649, 0.116, 0.050, 0.058, 0.149],
            "n": [240, 240, 240, 18, 240, 240],
        }),
        theme="journal",
        title="Supplied endpoint estimates",
        subtitle="Each interval was supplied. The transfer estimate was not.",
        UncertaintyStyleParams=te.UncertaintyStyleParams("estimate", "lower", "upper", digits=3),
        ColumnStyleParams=te.ColumnStyleParams(
            ["endpoint", "estimate", "lower", "upper", "n"],
            header={"endpoint": "Endpoint", "estimate": "Estimate (interval)", "lower": "Lower", "upper": "Upper", "n": "Rows"},
            digits={"n": 0},
        ),
        footnotes=["Bounds are the numbers you supplied. They are not a calculated confidence interval."],
        density="compact",
    )
    hierarchy = te.Table(
        pl.DataFrame({
            "account": ["All clinics", "North", "Primary", "Urgent", "South", "Primary", "Urgent", "West"],
            "depth": [0, 1, 2, 2, 1, 2, 2, 1],
            "visits": [45870, 21680, 18420, 3260, 15110, 12040, 3070, 9080],
        }),
        theme="clinical",
        title="Supplied clinic tree",
        subtitle="Depth and visits were supplied. The table did not roll the visits up.",
        HierarchyStyleParams=te.HierarchyStyleParams("depth"),
        ColumnStyleParams=te.ColumnStyleParams(
            ["account", "depth", "visits"],
            header={"account": "Account", "depth": "Depth", "visits": "Visits"},
            digits={"depth": 0, "visits": 0},
            grouping={"visits": True},
        ),
        density="compact",
    )
    currency = te.Table(
        pl.DataFrame({
            "account": ["Cash", "Card receipts", "Grants", "Fees", "Credit", "Supplies"],
            "amount": [1250430.50, 316450.25, 120000.00, None, -18640.00, -62440.50],
        }),
        theme="editorial",
        title="Supplied amounts",
        subtitle="Currency, digits, and grouping were requested. The blank fee was not supplied.",
        ColumnStyleParams=te.ColumnStyleParams(
            ["account", "amount"],
            header={"account": "Account", "amount": "Amount"},
            currency={"amount": "USD"},
            digits={"amount": 2},
            grouping={"amount": True},
        ),
        density="compact",
    )
    months = te.Table(
        pl.DataFrame({
            "account": ["Cash", "Card receipts", "Payroll", "Supplies"],
            "apr": [280400.00, 101200.50, -162100.00, -20110.00],
            "may": [274900.00, 98640.25, -168440.00, -19880.50],
            "jun": [265850.00, 98380.00, -170790.00, -18820.00],
            "quarter": [821150.00, 298220.75, -501330.00, -58810.50],
        }),
        theme="journal",
        title="Prepared second quarter",
        subtitle="April, May, June, and the quarter were all supplied.",
        HeaderPathParams=te.HeaderPathParams(
            ["apr", "may", "jun", "quarter"],
            [["2024", "Q2"], ["2024", "Q2"], ["2024", "Q2"], ["2024", "Q2"]],
        ),
        ColumnStyleParams=te.ColumnStyleParams(
            ["account", "apr", "may", "jun", "quarter"],
            header={"account": "Account", "apr": "Apr", "may": "May", "jun": "Jun", "quarter": "Total"},
            currency={"apr": "USD", "may": "USD", "jun": "USD", "quarter": "USD"},
            digits={"apr": 2, "may": 2, "jun": 2, "quarter": 2},
            grouping={"apr": True, "may": True, "jun": True, "quarter": True},
        ),
        footnotes=["The quarter column is the supplied total, not a sum the table computed."],
        density="compact",
    )
    integer = te.Table(
        pl.DataFrame({
            "label": ["Beyond 2^53", "Ordinary", "Zero", "Missing"],
            "n": [9007199254740993, 18420, 0, None],
        }),
        theme="studio",
        title="The integer you supplied",
        subtitle="9007199254740993 is stored as decimal text. A JavaScript number would round it.",
        ColumnStyleParams=te.ColumnStyleParams(
            ["label", "n"],
            header={"label": "Label", "n": "Integer"},
        ),
        density="compact",
    )
    threshold = te.Table(
        pl.DataFrame({
            "model": ["North ridge", "South ridge", "West ridge", "Holdout", "Prior year"],
            "rmse": [0.08, 0.21, 0.14, 0.16, 0.11],
        }),
        theme="nocturne",
        title="Explicit threshold",
        subtitle="The 0.15 cutoff was supplied by the caller. It is not a significance test.",
        ColumnStyleParams=te.ColumnStyleParams(
            ["model", "rmse"],
            header={"model": "Model", "rmse": "RMSE"},
            digits={"rmse": 2},
        ),
        ConditionalStyleParams=te.ConditionalStyleParams("rmse", "gt", 0.15, fill="#FF6E76", color="#1a1020"),
        density="compact",
    )
    ink = te.Table(
        pl.DataFrame({
            "region": ["North", "South", "West", "Central", "Coast", "Highlands"],
            "visits": [18420, 15110, 9080, 12640, 7340, 4120],
            "kept": [0.184, 0.207, 0.156, 0.172, 0.149, 0.133],
        }),
        theme="ink",
        title="Six regions on the ink theme",
        subtitle="Ink is one of the 32 installed themes. Grouping and percent were requested.",
        ColumnStyleParams=te.ColumnStyleParams(
            ["region", "visits", "kept"],
            header={"region": "Region", "visits": "Visits", "kept": "Kept"},
            digits={"visits": 0, "kept": 1},
            grouping={"visits": True},
            percent={"kept": True},
        ),
        density="compact",
    )
    quality = te.Table(
        pl.DataFrame({
            "site": ["North", "South", "West", "Central", "Coast", "Highlands"],
            "reviewed": [240, 240, 180, 210, 160, 96],
            "complete": [0.962, 0.941, 0.884, 0.910, 0.973, 0.896],
        }),
        theme="journal",
        title="Supplied completion",
        subtitle="Complete is a supplied share. The mark is the comparison you wrote.",
        ColumnStyleParams=te.ColumnStyleParams(
            ["site", "reviewed", "complete"],
            header={"site": "Site", "reviewed": "Reviewed", "complete": "Complete"},
            digits={"reviewed": 0, "complete": 1},
            grouping={"reviewed": True},
            percent={"complete": True},
        ),
        ConditionalStyleParams=te.ConditionalStyleParams("complete", "lt", 0.90, fill="#f4c7c3"),
        footnotes=["Sites under 0.90 are marked because the call said lt 0.90. The cutoff is not a default."],
        density="compact",
    )
    example = te.Table(
        pl.DataFrame({
            "region": ["North", "South", "West"],
            "visits": [18420, 15110, 9080],
        }),
        title="Clinic visits",
        ColumnStyleParams=te.ColumnStyleParams("visits", header="Visits", grouping=True, digits=0),
    )
    return {
        "ledger": ledger,
        "intervals": intervals,
        "hierarchy": hierarchy,
        "currency": currency,
        "months": months,
        "integer": integer,
        "threshold": threshold,
        "ink": ink,
        "quality": quality,
        "example": example,
    }


def launch(playwright):
    for channel in ("chrome", "msedge"):
        try:
            return playwright.chromium.launch(channel=channel, headless=True)
        except Exception:
            continue
    return playwright.chromium.launch(headless=True)


def opaque_background(page, selector):
    return page.evaluate(
        """(selector) => {
          let el = document.querySelector(selector);
          while (el) {
            const bg = getComputedStyle(el).backgroundColor;
            const match = bg.match(/rgba?\\((\\d+),\\s*(\\d+),\\s*(\\d+)(?:,\\s*([\\d.]+))?\\)/);
            if (match && (match[4] === undefined || Number(match[4]) > 0.95)) return bg;
            el = el.parentElement;
          }
          return "rgb(255, 255, 255)";
        }""",
        selector,
    )


def shoot(page, html_path, dest, width=1480, height=1600):
    page.set_viewport_size({"width": width, "height": height})
    page.goto(html_path.resolve().as_uri())
    page.wait_for_selector("[data-te-ready='1']")
    page.wait_for_selector(".ag-row")
    page.evaluate("() => document.fonts.ready")
    background = opaque_background(page, "main.te-wrap")
    page.evaluate(
        """(bg) => {
          document.documentElement.style.background = bg;
          document.body.style.background = bg;
          document.body.style.margin = "0";
        }""",
        background,
    )
    box = page.locator("main.te-wrap").bounding_box()
    page.screenshot(path=str(dest), clip=box)
    return background


def frame(page, image, dest, width, height, background):
    html = f"""<!doctype html><meta charset="utf-8">
<style>
  html, body {{ margin: 0; background: {background}; }}
  .frame {{
    width: {width}px; height: {height}px; overflow: hidden;
    background: {background};
    display: flex; align-items: flex-start; justify-content: center;
  }}
  img {{ max-width: 100%; max-height: 100%; display: block; }}
</style>
<body><div class="frame"><img src="{image.resolve().as_uri()}"></div></body>"""
    path = dest.with_suffix(".frame.html")
    path.write_text(html, encoding="utf-8")
    page.set_viewport_size({"width": width, "height": height})
    page.goto(path.resolve().as_uri())
    page.locator(".frame").screenshot(path=str(dest))
    path.unlink()


def hero(page, folder, dest):
    ledger_png = folder / "hero-ledger.png"
    hierarchy_png = folder / "hero-hierarchy.png"
    intervals_png = folder / "hero-intervals.png"
    sheet = shoot(page, folder / "ledger.html", ledger_png, width=1600, height=1400)
    shoot(page, folder / "hierarchy.html", hierarchy_png, width=790, height=1200)
    shoot(page, folder / "intervals.html", intervals_png, width=790, height=1200)
    html = f"""<!doctype html><meta charset="utf-8">
<style>
  html, body {{ margin: 0; background: {sheet}; }}
  .sheet {{ width: 1600px; box-sizing: border-box; padding: 0; background: {sheet}; }}
  .row {{ display: grid; grid-template-columns: 790px 790px; gap: 20px; padding: 20px 0 0; background: {sheet}; }}
  img {{ width: 100%; height: auto; display: block; }}
</style>
<body><div class="sheet">
  <img src="{ledger_png.resolve().as_uri()}">
  <div class="row">
    <img src="{hierarchy_png.resolve().as_uri()}">
    <img src="{intervals_png.resolve().as_uri()}">
  </div>
</div></body>"""
    path = dest.with_suffix(".frame.html")
    path.write_text(html, encoding="utf-8")
    page.set_viewport_size({"width": 1700, "height": 2400})
    page.goto(path.resolve().as_uri())
    page.locator(".sheet").screenshot(path=str(dest))
    path.unlink()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    built = pages()
    tiles = ["ledger", "intervals", "hierarchy", "currency", "months", "integer", "threshold", "ink", "quality"]
    with tempfile.TemporaryDirectory(prefix="tableengine-readme-") as tmp:
        folder = Path(tmp)
        for name, table in built.items():
            (folder / f"{name}.html").write_text(te.Render(table), encoding="utf-8")
        with sync_playwright() as playwright:
            browser = launch(playwright)
            page = browser.new_page(viewport={"width": 1500, "height": 1400}, device_scale_factor=2)
            page.emulate_media(reduced_motion="reduce")
            shots = {}
            backgrounds = {}
            for name in built:
                dest = folder / f"{name}.png"
                backgrounds[name] = shoot(page, folder / f"{name}.html", dest)
                shots[name] = dest
            hero(page, folder, OUT / "hero.png")
            sizes = [png_size(shots[name]) for name in tiles]
            tile_w = max(size[0] for size in sizes) // 2
            tile_h = max(size[1] for size in sizes) // 2
            for name in tiles:
                frame(page, shots[name], OUT / f"{name}.png", tile_w, tile_h, backgrounds[name])
            (OUT / "example.png").write_bytes(shots["example"].read_bytes())
            browser.close()
    expected = ["hero", *tiles, "example"]
    missing = [name for name in expected if not (OUT / f"{name}.png").is_file()]
    if missing:
        raise SystemExit(f"missing screenshots: {missing}")
    print(f"wrote {len(expected)} pictures to {OUT}")


if __name__ == "__main__":
    main()
