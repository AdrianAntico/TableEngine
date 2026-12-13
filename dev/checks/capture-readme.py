"""Capture the current TableEngine README pictures from Render output.

Usage, from the repository root:

    python dev/checks/capture-readme.py

Playwright drives headless Edge. The script writes docs/images/readme/ and
does not touch docs/images/ag-grid/ or docs/qualification/AG-GRID-LEDGER.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

import polars as pl
import tableengine as te

OUT = ROOT / "docs" / "images" / "readme"
THEMES = OUT / "themes"
HTML = Path(__import__("tempfile").gettempdir()) / "te-readme-html"


def clinic():
    return pl.DataFrame({
        "region": ["North", "North", "South", "South", "West"],
        "service": ["Primary", "Urgent", "Primary", "Urgent", "Primary"],
        "visits": [18420, 3260, 15110, None, 9080],
        "rate": [0.184, 0.121, 0.207, 0.098, 0.156],
        "revenue": [240150.0, 81240.5, 198440.0, 22110.0, None],
    })


def pages():
    frame = clinic()
    built = {
        "default": te.Table(frame),
        "hierarchy": te.Table(
            pl.DataFrame({
                "account": ["All", "North", "Primary", "Urgent", "South", "Primary", "West"],
                "depth": [0, 1, 2, 2, 1, 2, 1],
                "visits": [45870, 21680, 18420, 3260, 15110, 15110, 9080],
            }),
            theme="clinical",
            title="Supplied clinic tree",
            subtitle="Depth and parent visits were supplied. The table did not roll them up.",
            HierarchyStyleParams=te.HierarchyStyleParams("depth"),
            ColumnStyleParams=te.ColumnStyleParams("visits", header="Visits", grouping=True, digits=0),
        ),
        "groups": te.Table(
            pl.DataFrame({
                "account": ["Cash", "Fees"],
                "jan": [10, 4],
                "feb": [12, 5],
                "quarter": [22, 9],
            }),
            theme="journal",
            title="Prepared quarter",
            subtitle="Q1 stays visible when the group is collapsed. Jan and Feb were supplied.",
            HeaderPathParams=te.HeaderPathParams(
                ["jan", "feb", "quarter"],
                [["2024", "Q1"], ["2024", "Q1"], ["2024", "Q1"]],
            ),
            ColumnStyleParams=te.ColumnStyleParams(
                column=["account", "jan", "feb", "quarter"],
                header=["Account", "Jan", "Feb", "Q1"],
                groupShow={"quarter": "closed"},
            ),
        ),
        "wide": te.Table(pl.DataFrame({
            "region": ["North", "South"],
            "jan": [10, 8],
            "feb": [12, 9],
            "mar": [11, 7],
            "apr": [14, 6],
            "may": [13, 8],
            "jun": [15, 9],
            "jul": [16, 10],
            "aug": [12, 11],
            "sep": [9, 8],
            "oct": [10, 7],
            "note": ["Primary", "Primary"],
        })),
        "visible-rows": te.Table(
            pl.DataFrame({
                "region": (["North", "South", "West", "North"] * 10),
                "service": (["Primary", "Urgent"] * 20),
                "visits": list(range(40)),
            }),
            InteractionParams=te.InteractionParams(visibleRows=25, pagination=False),
        ),
        "pagination": te.Table(
            pl.DataFrame({
                "region": (["North", "South", "West"] * 4),
                "service": (["Primary", "Urgent"] * 6),
                "visits": list(range(100, 112)),
            }),
            InteractionParams=te.InteractionParams(pagination=True, pageSize=5),
        ),
        "scientific": te.Table(
            pl.DataFrame({
                "endpoint": ["Readmission", "Follow-up kept", "Transfer"],
                "estimate": [0.184, 0.612, None],
                "lower": [0.161, 0.574, 0.02],
                "upper": [0.209, 0.649, 0.05],
                "n": [240, 240, 18],
            }),
            theme="journal",
            title="Supplied endpoint estimates",
            subtitle="Each interval was supplied. The transfer estimate was not.",
            UncertaintyStyleParams=te.UncertaintyStyleParams("estimate", "lower", "upper", digits=3),
            ColumnStyleParams=te.ColumnStyleParams(
                column=["endpoint", "estimate", "n"],
                header=["Endpoint", "Estimate (interval)", "Rows"],
                digits={"n": 0},
            ),
        ),
        "financial": te.Table(
            pl.DataFrame({
                "account": ["Cash", "Fees", "Credit"],
                "amount": [1250430.5, None, -18640.0],
            }),
            theme="editorial",
            title="Supplied amounts",
            subtitle="Currency, digits, and grouping were requested. The blank was not supplied.",
            ColumnStyleParams=te.ColumnStyleParams(
                "amount", header="Amount", currency="USD", digits=2, grouping=True,
            ),
        ),
    }
    for name in te.theme_names():
        built[f"theme-{name}"] = te.Table(frame, theme=name)
    return built


def write_html(built):
    if HTML.exists():
        for child in HTML.glob("*.html"):
            child.unlink()
    HTML.mkdir(parents=True, exist_ok=True)
    for name, table in built.items():
        (HTML / f"{name}.html").write_text(te.Render(table), encoding="utf-8")


def shoot():
    from playwright.sync_api import sync_playwright

    OUT.mkdir(parents=True, exist_ok=True)
    THEMES.mkdir(parents=True, exist_ok=True)
    report = {"renderer": "ag-grid-community", "version": "36.3.0", "browser": "msedge-headless", "checks": []}

    def record(name, ok, detail):
        report["checks"].append({"name": name, "ok": ok, "detail": detail})
        if not ok:
            raise SystemExit(f"{name}: {detail}")

    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page(viewport={"width": 1180, "height": 900}, device_scale_factor=2)
        page.emulate_media(reduced_motion="reduce")

        def open_page(name):
            page.goto((HTML / f"{name}.html").resolve().as_uri())
            page.wait_for_selector("[data-te-ready='1']")
            page.wait_for_selector(".ag-row")
            page.evaluate("() => document.fonts.ready")

        def grab(name, dest):
            page.locator("main.te-wrap").screenshot(path=str(dest))

        def grab_open_menu(dest, selector):
            box = page.evaluate(
                """(selector) => {
                    const wrap = document.querySelector('main.te-wrap').getBoundingClientRect();
                    const pop = document.querySelector(selector);
                    if (!pop) return null;
                    const extra = pop.getBoundingClientRect();
                    const left = Math.max(0, Math.min(wrap.left, extra.left) - 12);
                    const top = Math.max(0, Math.min(wrap.top, extra.top) - 12);
                    const right = Math.min(window.innerWidth, Math.max(wrap.right, extra.right) + 12);
                    const bottom = Math.min(window.innerHeight, Math.max(wrap.bottom, extra.bottom) + 12);
                    const full = extra.top >= -1
                        && extra.left >= -1
                        && extra.bottom <= window.innerHeight + 1
                        && extra.right <= window.innerWidth + 1;
                    return {
                        x: left, y: top,
                        width: Math.max(1, right - left),
                        height: Math.max(1, bottom - top),
                        full: full,
                        pop: {l: extra.left, t: extra.top, r: extra.right, b: extra.bottom},
                        view: {w: window.innerWidth, h: window.innerHeight}
                    };
                }""",
                selector,
            )
            if not box or not box.get("full"):
                raise SystemExit(f"menu clipped: {dest.name} {box}")
            page.screenshot(path=str(dest), clip={key: box[key] for key in ("x", "y", "width", "height")})

        open_page("default")
        toolbar = page.locator(".te-toolbar").inner_text()
        record("default-toolbar", "Export CSV" in toolbar and "Reset view" in toolbar and "Columns" in toolbar, toolbar)
        record("default-hides-paging", page.locator(".te-visible-rows").count() == 0 and page.locator(".te-page-size").count() == 0, "short default")
        grab("default", OUT / "default.png")

        page.locator("input.te-search").fill("Urgent")
        page.wait_for_timeout(300)
        shown = page.evaluate(
            """() => TableEngineGrid.api('te-grid').paginationGetRowCount
                ? TableEngineGrid.api('te-grid').getDisplayedRowCount()
                : document.querySelectorAll('.ag-row').length"""
        )
        record("search-urgent", shown == 2, str(shown))
        grab("default", OUT / "search.png")

        page.locator("input.te-search").fill("")
        page.wait_for_timeout(200)
        page.locator(".ag-row").nth(1).click()
        page.wait_for_timeout(200)
        selected = page.evaluate("() => TableEngineGrid.api('te-grid').getSelectedRows().length")
        record("selection", selected == 1, str(selected))
        grab("default", OUT / "selected.png")

        page.set_viewport_size({"width": 1440, "height": 1100})
        page.wait_for_timeout(150)
        page.locator("button.te-columns").click()
        page.wait_for_selector(".te-columns-pop:not([hidden])")
        page.wait_for_timeout(200)
        grab_open_menu(OUT / "columns.png", ".te-columns-pop:not([hidden])")
        page.locator("button.te-columns").click()
        page.wait_for_timeout(100)

        page.locator("button.te-export").click()
        page.wait_for_selector(".te-export-pop:not([hidden])")
        menu = page.locator(".te-export-pop").inner_text()
        record("export-menu", "Filtered" in menu and "Selected" in menu, menu.replace("\n", " | "))
        grab_open_menu(OUT / "export-menu.png", ".te-export-pop:not([hidden])")
        page.set_viewport_size({"width": 1180, "height": 900})

        open_page("hierarchy")
        weight = page.evaluate(
            """() => {
                const cell = document.querySelector('.ag-row.te-parent .ag-cell');
                return cell ? getComputedStyle(cell).fontWeight : 'missing';
            }"""
        )
        record("hierarchy-parent", weight in ("600", "700"), weight)
        grab("hierarchy", OUT / "hierarchy.png")

        open_page("groups")
        before = page.evaluate(
            """() => TableEngineGrid.api('te-grid').getAllDisplayedColumns().map(column => column.getColId())"""
        )
        record("groups-open", before == ["account", "jan", "feb"], ",".join(before))
        clicked = page.evaluate(
            """() => {
                const icons = [...document.querySelectorAll('.ag-header-expand-icon-expanded')];
                const visible = icons.find(icon => !icon.classList.contains('ag-hidden'));
                if (!visible) return false;
                visible.click();
                return true;
            }"""
        )
        page.wait_for_timeout(300)
        after = page.evaluate(
            """() => TableEngineGrid.api('te-grid').getAllDisplayedColumns().map(column => column.getColId())"""
        )
        record("groups-collapsed", clicked and after == ["account", "quarter"], ",".join(after))
        grab("groups", OUT / "groups-collapsed.png")
        page.evaluate(
            """() => {
                const icons = [...document.querySelectorAll('.ag-header-expand-icon-collapsed')];
                const visible = icons.find(icon => !icon.classList.contains('ag-hidden'));
                if (visible) visible.click();
            }"""
        )
        page.wait_for_timeout(300)
        reopened = page.evaluate(
            """() => TableEngineGrid.api('te-grid').getAllDisplayedColumns().map(column => column.getColId())"""
        )
        record("groups-reopened", reopened == ["account", "jan", "feb"], ",".join(reopened))
        grab("groups", OUT / "groups.png")

        open_page("wide")
        jump = page.locator("input.te-jump").count()
        record("wide-jump", jump == 1, str(jump))
        grab("wide", OUT / "wide.png")
        page.set_viewport_size({"width": 390, "height": 780})
        page.wait_for_timeout(250)
        grab("wide", OUT / "narrow.png")
        page.set_viewport_size({"width": 1180, "height": 900})

        page.set_viewport_size({"width": 640, "height": 1100})
        open_page("visible-rows")
        choice = page.locator("select.te-visible-rows").input_value()
        record("visible-rows", choice == "25", choice)
        grab("visible-rows", OUT / "visible-rows.png")

        page.set_viewport_size({"width": 640, "height": 560})
        open_page("pagination")
        status = page.locator(".te-page-status").inner_text()
        record("pagination-status", "Page" in status and "rows" in status, status)
        record("pagination-hides-visible-rows", page.locator(".te-visible-rows").count() == 0, "hidden")
        grab("pagination", OUT / "pagination.png")
        page.set_viewport_size({"width": 1180, "height": 900})

        open_page("scientific")
        body = page.locator(".ag-cell").all_inner_texts()
        record("scientific-interval", any("0.184" in text and "0.161" in text for text in body), " | ".join(body[:6]))
        grab("scientific", OUT / "scientific.png")

        open_page("financial")
        amounts = " ".join(page.locator(".ag-cell").all_inner_texts())
        record("financial-currency", "$1,250,430.50" in amounts and "-$18,640.00" in amounts, amounts)
        grab("financial", OUT / "financial.png")

        for name in te.theme_names():
            open_page(f"theme-{name}")
            label = page.locator(".te-toolbar").inner_text()
            record(f"theme-{name}", "Export CSV" in label and "Reset view" in label, name)
            grab(f"theme-{name}", THEMES / f"{name}.png")

        browser.close()
    report["images"] = sorted(path.name for path in OUT.glob("*.png"))
    report["themes"] = te.theme_names()
    (OUT / "capture.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print({"images": len(report["images"]), "themes": len(report["themes"]), "checks": len(report["checks"]), "failed": 0})


def main():
    if not str(te.__file__).startswith(str(ROOT / "python")):
        raise SystemExit(f"Expected this checkout, imported {te.__file__}. Run python -m pip install -e .")
    built = pages()
    write_html(built)
    shoot()


if __name__ == "__main__":
    main()
