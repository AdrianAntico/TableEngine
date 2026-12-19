"""README pictures from real TableEngine pages.

    python dev/examples/readme_gallery.py

Each PNG is a screenshot of a rendered table. HTML is written to a temporary
directory and is not part of the repository. The theme strip is a composition
of those screenshots. Gallery tiles keep the table's own height.
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

import polars as pl
import tableengine as te
from playwright.sync_api import sync_playwright

OUT = ROOT / "docs" / "images" / "readme" / "launch"


def pages():
# tile: hero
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
        subtitle="Operating accounts for 2024, in US dollars.",
        HeaderPathParams=te.HeaderPathParams(column=["q1", "q2", "year"], level=[["2024"], ["2024"], ["2024"]]),
        ColumnStyleParams=te.ColumnStyleParams(
            column=["account", "q1", "q2", "year", "kept"],
            header={"account": "Account", "q1": "Q1", "q2": "Q2", "year": "Year", "kept": "Kept"},
            currency={"q1": "USD", "q2": "USD", "year": "USD"},
            digits={"q1": 2, "q2": 2, "year": 2, "kept": 1},
            grouping={"q1": True, "q2": True, "year": True},
            percent={"kept": True},
        ),
        ConditionalStyleParams=te.ConditionalStyleParams(column="kept", comparison="gt", value=0.95, fill="#1f6f5b", color="#f3fffb"),
        footnotes=["Kept is the share you supplied. Green is above 95%. Rose is under 90%."],
        density="comfortable",
        InteractionParams=te.InteractionParams(
            search=False,
            filtering=False,
            columnVisibility=False,
            pinning=False,
            copy=False,
            export=False,
        ),
    )
    ledger = te.Update(
        ledger,
        ConditionalStyleParams=te.ConditionalStyleParams(column="kept", comparison="lt", value=0.90, fill="#7a3040", color="#fff6f7"),
    )
# tile: ledger
    kept = te.Table(
        pl.DataFrame({
            "account": ["Cash", "Card receipts", "Grants", "Supplies", "Facilities"],
            "year": [1643450.00, 614670.75, 120000.00, -121251.00, -182000.00],
            "kept": [0.962, 0.941, 1.0, 0.884, 0.910],
        }),
        theme="nocturne",
        title="Kept share",
        HeaderPathParams=te.HeaderPathParams(column=["year"], level=[["2024"]]),
        ColumnStyleParams=te.ColumnStyleParams(
            column=["account", "year", "kept"],
            header={"account": "Account", "year": "Year", "kept": "Kept"},
            currency={"year": "USD"},
            digits={"year": 2, "kept": 1},
            grouping={"year": True},
            percent={"kept": True},
        ),
        ConditionalStyleParams=te.ConditionalStyleParams(column="kept", comparison="gt", value=0.95, fill="#1f6f5b", color="#f3fffb"),
        density="comfortable",
        InteractionParams=te.InteractionParams(
            search=False,
            filtering=False,
            columnVisibility=False,
            pinning=False,
            copy=False,
            export=False,
        ),
    )
    kept = te.Update(
        kept,
        ConditionalStyleParams=te.ConditionalStyleParams(column="kept", comparison="lt", value=0.90, fill="#7a3040", color="#fff6f7"),
    )
# tile: intervals
    intervals = te.Table(
        pl.DataFrame({
            "endpoint": ["Readmission", "Follow-up", "Return", "Transfer", "Infection"],
            "estimate": [0.184, 0.612, 0.097, None, 0.041],
            "lower": [0.161, 0.574, 0.081, 0.020, 0.028],
            "upper": [0.209, 0.649, 0.116, 0.050, 0.058],
        }),
        theme="journal",
        title="Endpoint estimates",
        ColumnStyleParams=te.ColumnStyleParams(
            column=["endpoint", "estimate", "lower", "upper"],
            header={"endpoint": "Endpoint", "estimate": "Estimate", "lower": "Lower", "upper": "Upper"},
            digits={"estimate": 3, "lower": 3, "upper": 3},
            align={"estimate": "right", "lower": "right", "upper": "right"},
            minWidth={"estimate": 112, "lower": 72, "upper": 72},
        ),
        density="comfortable",
        InteractionParams=te.InteractionParams(
            search=False,
            filtering=False,
            columnVisibility=False,
            pinning=False,
            copy=False,
            export=False,
        ),
    )
# tile: hierarchy
    hierarchy = te.Table(
        pl.DataFrame({
            "account": ["All clinics", "North", "Primary", "South", "West"],
            "depth": [0, 1, 2, 1, 1],
            "visits": [45870, 21680, 18420, 15110, 9080],
        }),
        theme="clinical",
        title="Clinic tree",
        HierarchyStyleParams=te.HierarchyStyleParams(column="depth"),
        ColumnStyleParams=te.ColumnStyleParams(
            column=["account", "depth", "visits"],
            header={"account": "Account", "depth": "Depth", "visits": "Visits"},
            digits={"visits": 0},
            grouping={"visits": True},
        ),
        density="comfortable",
        InteractionParams=te.InteractionParams(
            search=False,
            filtering=False,
            columnVisibility=False,
            pinning=False,
            copy=False,
            export=False,
        ),
    )
# tile: currency
    currency = te.Table(
        pl.DataFrame({
            "account": ["Cash", "Card fee", "Credit", "Wire", "Refund"],
            "amount": [18420.00, None, -320.50, 9600.00, -75.00],
        }),
        theme="editorial",
        title="Amounts",
        ColumnStyleParams=te.ColumnStyleParams(
            column=["account", "amount"],
            header={"account": "Account", "amount": "Amount"},
            currency={"amount": "USD"},
            digits={"amount": 2},
            grouping={"amount": True},
        ),
        density="comfortable",
        InteractionParams=te.InteractionParams(
            search=False,
            filtering=False,
            columnVisibility=False,
            pinning=False,
            copy=False,
            export=False,
        ),
    )
# tile: months
    months = te.Table(
        pl.DataFrame({
            "account": ["Cash", "Card receipts", "Payroll", "Supplies", "Facilities"],
            "jun": [268400.00, 101220.50, -166110.00, -19440.00, -30330.00],
            "quarter": [801150.00, 298220.50, -501330.00, -58810.00, -91000.00],
        }),
        theme="journal",
        title="Second quarter",
        HeaderPathParams=te.HeaderPathParams(column=["jun", "quarter"], level=[["Q2"], ["Q2"]]),
        ColumnStyleParams=te.ColumnStyleParams(
            column=["account", "jun", "quarter"],
            header={"account": "Account", "jun": "June", "quarter": "Total"},
            currency={"jun": "USD", "quarter": "USD"},
            digits={"jun": 2, "quarter": 2},
            grouping={"jun": True, "quarter": True},
        ),
        density="comfortable",
        InteractionParams=te.InteractionParams(
            search=False,
            filtering=False,
            columnVisibility=False,
            pinning=False,
            copy=False,
            export=False,
        ),
    )
# tile: integer
    integer = te.Table(
        pl.DataFrame({
            "label": ["Witness", "Visits", "Zero", "Blank", "Shift"],
            "value": pl.Series([9007199254740993, 18420, 0, None, 2], dtype=pl.Int64),
        }),
        theme="studio",
        title="Exact integer",
        ColumnStyleParams=te.ColumnStyleParams(
            column=["label", "value"],
            header={"label": "Label", "value": "Value"},
            digits={"value": 0},
        ),
        density="comfortable",
        InteractionParams=te.InteractionParams(
            search=False,
            filtering=False,
            columnVisibility=False,
            pinning=False,
            copy=False,
            export=False,
        ),
    )
# tile: threshold
    threshold = te.Table(
        pl.DataFrame({
            "model": ["Ridge", "Forest", "Boost", "Linear", "Median"],
            "rmse": [0.11, 0.18, 0.22, 0.09, 0.16],
        }),
        theme="nocturne",
        title="Caller cutoff",
        ColumnStyleParams=te.ColumnStyleParams(
            column=["model", "rmse"],
            header={"model": "Model", "rmse": "RMSE"},
            digits={"rmse": 2},
        ),
        ConditionalStyleParams=te.ConditionalStyleParams(column="rmse", comparison="gt", value=0.15, fill="#FF6E76", color="#2b1020"),
        density="comfortable",
        InteractionParams=te.InteractionParams(
            search=False,
            filtering=False,
            columnVisibility=False,
            pinning=False,
            copy=False,
            export=False,
        ),
    )
# tile: ink
    ink = te.Table(
        pl.DataFrame({
            "region": ["North", "South", "West", "Central", "Islands"],
            "kept": [0.962, 0.941, 0.884, 0.910, 0.973],
        }),
        theme="ink",
        title="Ink",
        ColumnStyleParams=te.ColumnStyleParams(
            column=["region", "kept"],
            header={"region": "Region", "kept": "Kept"},
            digits={"kept": 1},
            percent={"kept": True},
        ),
        ConditionalStyleParams=te.ConditionalStyleParams(column="kept", comparison="lt", value=0.90, fill="#f4c7c3", color="#3d1218"),
        density="comfortable",
        InteractionParams=te.InteractionParams(
            search=False,
            filtering=False,
            columnVisibility=False,
            pinning=False,
            copy=False,
            export=False,
        ),
    )
# tile: quality
    quality = te.Table(
        pl.DataFrame({
            "site": ["Alpha", "Bravo", "Cedar", "Delta", "Echo"],
            "done": [0.97, 0.86, 0.91, 0.74, 0.88],
        }),
        theme="journal",
        title="Completion",
        ColumnStyleParams=te.ColumnStyleParams(
            column=["site", "done"],
            header={"site": "Site", "done": "Done"},
            digits={"done": 1},
            percent={"done": True},
        ),
        ConditionalStyleParams=te.ConditionalStyleParams(column="done", comparison="lt", value=0.90, fill="#f4c7c3", color="#3d1218"),
        density="comfortable",
        InteractionParams=te.InteractionParams(
            search=False,
            filtering=False,
            columnVisibility=False,
            pinning=False,
            copy=False,
            export=False,
        ),
    )
# tile: example
    example = te.Table(
        pl.DataFrame({
            "region": ["North", "South", "West"],
            "visits": [18420, 15110, 9080],
        }),
        title="Clinic visits",
        ColumnStyleParams=te.ColumnStyleParams(
            column="visits", header="Visits", grouping=True, digits=0
        ),
    )
    theme_rows = pl.DataFrame({
        "region": ["North", "South", "West", "Central"],
        "visits": [18420, 15110, 9080, 12040],
        "kept": [0.962, 0.941, 0.884, 0.910],
    })
# tile: themes
    strips = {}
    for name in ("nocturne", "journal", "blueprint"):
        strips[name] = te.Table(
            theme_rows,
            theme=name,
            title=name,
            ColumnStyleParams=te.ColumnStyleParams(
                column=["region", "visits", "kept"],
                header={"region": "Region", "visits": "Visits", "kept": "Kept"},
                digits={"visits": 0, "kept": 1},
                grouping={"visits": True},
                percent={"kept": True},
            ),
            density="comfortable",
            InteractionParams=te.InteractionParams(
                search=False,
                filtering=False,
                columnVisibility=False,
                pinning=False,
                copy=False,
                export=False,
            ),
        )
    return {
        "hero_ledger": ledger,
        "ledger": kept,
        "intervals": intervals,
        "hierarchy": hierarchy,
        "currency": currency,
        "months": months,
        "integer": integer,
        "threshold": threshold,
        "ink": ink,
        "quality": quality,
        "example": example,
        **strips,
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
          return "rgb(16, 12, 42)";
        }""",
        selector,
    )


def shoot(page, html_path, dest, width, height):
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


def themes(page, shots, dest):
    html = f"""<!doctype html><meta charset="utf-8">
<style>
  html, body {{ margin: 0; background: #d5dbe3; }}
  .sheet {{
    width: 1140px; box-sizing: border-box; padding: 16px;
    display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 14px;
    background: #d5dbe3; align-items: start;
  }}
  img {{ width: 100%; height: auto; display: block; }}
</style>
<body><div class="sheet">
  <img src="{shots['nocturne'].resolve().as_uri()}">
  <img src="{shots['journal'].resolve().as_uri()}">
  <img src="{shots['blueprint'].resolve().as_uri()}">
</div></body>"""
    path = dest.with_suffix(".frame.html")
    path.write_text(html, encoding="utf-8")
    page.set_viewport_size({"width": 1180, "height": 900})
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
            te.Export(table, folder / f"{name}.html")
        with sync_playwright() as playwright:
            browser = launch(playwright)
            page = browser.new_page(viewport={"width": 1100, "height": 900}, device_scale_factor=2)
            page.emulate_media(reduced_motion="reduce")
            shots = {}
            backgrounds = {}
            backgrounds["hero"] = shoot(page, folder / "hero_ledger.html", OUT / "hero.png", 1100, 900)
            shots["hero"] = OUT / "hero.png"
            for name in ("example",):
                dest = folder / f"{name}.png"
                backgrounds[name] = shoot(page, folder / f"{name}.html", dest, 760, 700)
                shots[name] = dest
            for name in ("nocturne", "journal", "blueprint"):
                dest = folder / f"{name}.png"
                backgrounds[name] = shoot(page, folder / f"{name}.html", dest, 420, 700)
                shots[name] = dest
            for name in tiles:
                dest = folder / f"{name}.png"
                backgrounds[name] = shoot(page, folder / f"{name}.html", dest, 1100, 900)
                shots[name] = dest
            themes(page, shots, OUT / "themes.png")
            for name in tiles:
                (OUT / f"{name}.png").write_bytes(shots[name].read_bytes())
            (OUT / "example.png").write_bytes(shots["example"].read_bytes())
            browser.close()
    expected = ["hero", "themes", *tiles, "example"]
    missing = [name for name in expected if not (OUT / f"{name}.png").is_file()]
    if missing:
        raise SystemExit(f"missing screenshots: {missing}")
    print(f"wrote {len(expected)} pictures to {OUT}")


if __name__ == "__main__":
    main()
