"""Browser acceptance for AG Grid defaults, themes, interaction, and scale.

Run from the repository root with the package importable:

    python dev/checks/ag-grid-acceptance.py

Playwright drives Edge. Screenshots land in docs/images/ag-grid/.
The clinic cards under docs/images/themes/standard/ are produced by
dev/checks/capture-theme-readme.py, not by this script.
"""
from __future__ import annotations

import json
import tempfile
import time
from pathlib import Path

import polars as pl
import tableengine as te

ROOT = Path(__file__).resolve().parents[2]
GALLERY = ROOT / "docs" / "images" / "ag-grid"
STANDARD = ROOT / "docs" / "images" / "themes" / "standard"
LEDGER = ROOT / 'docs/qualification' / 'AG-GRID-LEDGER.json'
ASSET = ROOT / "python" / "tableengine" / "assets" / "ag-grid-community.min.js"
STATES = ("nocturne", "editorial", "journal", "studio", "clinical", "ember")


def ordinary_frame():
    return pl.DataFrame({
        "region": ["North", "South", "East", "West"],
        "service": ["Primary", "Urgent", "Primary", "Clinic"],
        "visits": [18420, 15110, 9080, 7320],
        "rate": [0.184, 0.207, 0.156, 0.142],
    })


def scientific_frame():
    return pl.DataFrame({
        "endpoint": ["Readmission", "Follow-up", "Transfer", "Observation"],
        "estimate": [0.184, 0.612, None, 0.0],
        "lower": [0.161, 0.574, 0.02, -0.01],
        "upper": [0.209, 0.649, 0.05, 0.01],
        "status": ["supplied", "supplied", "not supplied", "supplied zero"],
    })


def financial_frame():
    return pl.DataFrame({
        "line": ["Cash", "Receivables", "Fees", "Operating result"],
        "section": ["Assets", "Assets", "Expenses", "Result"],
        "y2024": [1250430.5, 84210.25, -18640.0, 980000.0],
        "y2025": [1312000.0, 79000.0, -21450.5, 1010000.0],
    })


def wide_frame():
    columns = {"site": ["North", "South", "East", "West"]}
    for index in range(24):
        columns[f"measure_{index + 1:02d}"] = [1000 + index, 2000 + index, None, 4000 + index]
    return pl.DataFrame(columns)


def hierarchy_frame():
    return pl.DataFrame({
        "name": ["All clinics", "North", "Primary", "South"],
        "id": ["all", "north", "primary", "south"],
        "parent": [None, "all", "north", "all"],
        "visits": [40, 25, 25, 15],
    })


def write_page(directory: Path, name: str, table) -> Path:
    path = directory / f"{name}.html"
    path.write_bytes(te.Render(table).encode("utf-8"))
    return path


def timed(rows, cols):
    frame = pl.DataFrame({
        "region": ["North"] * rows,
        **{f"n{index}": list(range(rows)) for index in range(cols - 1)},
    })
    started = time.perf_counter()
    table = te.Table(frame)
    constructed = time.perf_counter()
    html = te.Render(table)
    rendered = time.perf_counter()
    return {
        "rows": rows,
        "cols": cols,
        "construct_s": round(constructed - started, 4),
        "render_s": round(rendered - constructed, 4),
        "html_bytes": len(html.encode("utf-8")),
    }


def direct_grid_page(directory: Path, rows: int) -> Path:
    library = ASSET.read_text(encoding="utf-8")
    body = {
        "columnDefs": [{"field": "region"}, {"field": "n"}],
        "rowData": [{"region": "North", "n": index} for index in range(rows)],
        "domLayout": "normal",
    }
    html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>html,body,#g{{height:100%;margin:0}}</style></head>
<body><div id="g"></div>
<script>{library}</script>
<script>
const started = performance.now();
if (agGrid.ModuleRegistry && agGrid.AllCommunityModule) agGrid.ModuleRegistry.registerModules([agGrid.AllCommunityModule]);
const options = {json.dumps(body)};
if (agGrid.themeQuartz) options.theme = agGrid.themeQuartz;
agGrid.createGrid(document.getElementById("g"), options);
document.body.dataset.directMs = String(performance.now() - started);
document.body.dataset.directReady = "1";
</script></body></html>
"""
    path = directory / "direct.html"
    path.write_text(html, encoding="utf-8")
    return path


def main():
    GALLERY.mkdir(parents=True, exist_ok=True)
    STANDARD.mkdir(parents=True, exist_ok=True)
    checks = []
    shots = []

    def record(name, ok, **detail):
        checks.append({"name": name, "ok": bool(ok), **detail})
        if not ok:
            print(f"FAIL {name} {detail}")
        else:
            print(f"ok   {name}")

    scale = [timed(12, 3), timed(100, 10), timed(1000, 20), timed(20000, 8), timed(50000, 6)]
    huge = timed(100000, 4)
    exact = te.Table(pl.DataFrame({"n": [9007199254740993, 0, None]}))
    exact_html = te.Render(exact)
    record("exact-integer-in-payload", "9007199254740993" in exact_html and '"n":["9007199254740993","0",null]' in exact_html)

    from playwright.sync_api import sync_playwright

    with tempfile.TemporaryDirectory(prefix="te-ag-") as temp_name:
        temp = Path(temp_name)
        with sync_playwright() as pw:
            browser = pw.chromium.launch(channel="msedge", headless=True)
            page = browser.new_page(viewport={"width": 1100, "height": 800}, device_scale_factor=1)
            page.emulate_media(reduced_motion="reduce")

            def open_table(name, table, viewport=None):
                if viewport:
                    page.set_viewport_size(viewport)
                path = write_page(temp, name, table)
                started = time.perf_counter()
                page.goto(path.resolve().as_uri())
                page.wait_for_selector("[data-te-ready='1']")
                page.wait_for_selector(".ag-cell")
                elapsed = time.perf_counter() - started
                path.unlink(missing_ok=True)
                return elapsed

            def metrics():
                return page.evaluate(
                    """() => {
                      const host = document.querySelector(".te-grid-host");
                      const grid = document.querySelector(".te-grid");
                      const box = grid.getBoundingClientRect();
                      return {
                        layout: host.dataset.layout,
                        rows: host.dataset.rows,
                        domRows: document.querySelectorAll(".ag-row").length,
                        height: Math.round(box.height),
                        search: !!document.querySelector(".te-search"),
                        columns: !!document.querySelector("button.te-columns"),
                        copy: !!document.querySelector("button.te-copy"),
                        renderer: host.dataset.renderer,
                        theme: host.dataset.theme
                      };
                    }"""
                )

            names = list(te.theme_names())
            record("theme-count", len(names) == 32, count=len(names))
            for name in names:
                elapsed = open_table(f"ordinary-{name}", te.Table(ordinary_frame(), theme=name))
                info = metrics()
                record(
                    f"default-{name}",
                    info["layout"] == "autoHeight"
                    and info["domRows"] == 4
                    and info["height"] < 520
                    and info["search"]
                    and info["columns"]
                    and info["copy"]
                    and info["renderer"] == "ag-grid-community"
                    and info["theme"] == name,
                    **info,
                    ready_s=round(elapsed, 3),
                )
                target = GALLERY / name
                target.mkdir(parents=True, exist_ok=True)
                page.locator("main.te-wrap").screenshot(path=str(target / "ordinary.png"))
                shots.append(f"{name}/ordinary.png")

                open_table(f"scientific-{name}", te.Table(scientific_frame(), theme=name))
                page.locator("main.te-wrap").screenshot(path=str(target / "scientific.png"))
                open_table(f"financial-{name}", te.Table(financial_frame(), theme=name))
                page.locator("main.te-wrap").screenshot(path=str(target / "financial.png"))
                open_table(f"wide-{name}", te.Table(wide_frame(), theme=name), viewport={"width": 1100, "height": 700})
                wide_info = metrics()
                record(
                    f"wide-{name}",
                    wide_info["layout"] == "autoHeight" and int(wide_info["rows"]) == 4 and wide_info["domRows"] == 4,
                    **wide_info,
                )
                page.locator("main.te-wrap").screenshot(path=str(target / "wide.png"))
                page.set_viewport_size({"width": 390, "height": 780})
                page.locator("main.te-wrap").screenshot(path=str(target / "narrow.png"))
                page.set_viewport_size({"width": 1100, "height": 800})

            open_table("interact", te.Table(ordinary_frame(), theme="nocturne"))
            before = page.locator(".ag-cell").first.inner_text()
            visits = page.locator("[role='columnheader'][col-id='visits']")
            visits.locator(".te-header-label").click()
            page.wait_for_timeout(150)
            sorted_text = page.locator(".ag-cell").nth(2).inner_text()
            aria = visits.get_attribute("aria-sort")
            record("sort", aria == "ascending" and sorted_text == "7320", aria=aria, sorted=sorted_text)
            page.locator("main.te-wrap").screenshot(path=str(GALLERY / "state-sorted.png"))
            visits.focus()
            page.keyboard.press("Enter")
            page.wait_for_timeout(150)
            keyed = visits.get_attribute("aria-sort")
            record("keyboard-sort", keyed == "descending", aria=keyed)
            page.locator(".te-search").fill("Urgent")
            page.wait_for_timeout(200)
            visible = page.locator(".ag-row").count()
            record("search", visible == 1, visible=visible, before=before, sorted=sorted_text)
            page.locator("main.te-wrap").screenshot(path=str(GALLERY / "state-filtered.png"))
            page.locator(".te-search").fill("")
            page.wait_for_timeout(150)
            page.locator(".ag-row").first.click()
            record("select", page.locator(".ag-row-selected").count() >= 1)
            page.locator("main.te-wrap").screenshot(path=str(GALLERY / "state-selected.png"))
            page.locator("[role='columnheader'][col-id='region']").focus()
            record("focus", page.evaluate("() => !!document.activeElement && document.activeElement.closest('.ag-header-cell')"))
            page.locator("main.te-wrap").screenshot(path=str(GALLERY / "state-focus.png"))
            page.locator("button.te-columns").click()
            page.wait_for_selector(".te-columns-pop")
            page.locator("select.te-pin").nth(0).select_option("left")
            pinned = page.evaluate(
                """() => document.querySelectorAll(
                  ".ag-pinned-left-header .ag-header-cell, .ag-cell.ag-cell-last-left-pinned, .ag-grid-pinned-left-cells .ag-cell"
                ).length"""
            )
            record("pin", pinned >= 1, pinned=pinned)
            page.locator("input.te-show").nth(1).uncheck()
            hidden = page.evaluate(
                """() => document.querySelectorAll("[role='columnheader'][col-id='service']").length"""
            )
            record("hide-column", hidden == 0, visible_headers=hidden)
            page.locator("main.te-wrap").screenshot(path=str(GALLERY / "state-columns.png"))

            for name in STATES:
                open_table(f"state-{name}", te.Table(ordinary_frame(), theme=name))
                page.locator(".ag-row").first.hover()
                page.locator("main.te-wrap").screenshot(path=str(GALLERY / f"state-hover-{name}.png"))

            open_table(
                "hierarchy",
                te.Table(
                    hierarchy_frame(),
                    theme="clinical",
                    HierarchyStyleParams=te.HierarchyStyleParams("name", parent="parent", id="id"),
                ),
            )
            expand = page.locator("button.te-expand")
            record("hierarchy-buttons", expand.count() >= 1, buttons=expand.count())
            before_rows = page.locator(".ag-row").count()
            expand.first.click()
            page.wait_for_timeout(150)
            after_rows = page.locator(".ag-row").count()
            record("hierarchy-collapse", after_rows < before_rows, before=before_rows, after=after_rows)
            page.locator("main.te-wrap").screenshot(path=str(GALLERY / "hierarchy.png"))

            open_table("exact", exact)
            shown = page.locator(".ag-cell").nth(0).inner_text()
            record("exact-integer-painted", shown == "9007199254740993", shown=shown)
            missing = page.locator("[data-missing='true']").count()
            record("missing-painted", missing == 1, missing=missing)

            base = te.Table(pl.DataFrame({"region": ["North", "South"], "visits": [10, 20]}), theme="studio")
            revised = te.Update(base, data=pl.DataFrame({"region": ["North", "South"], "visits": [11, 20]}))
            open_table("update-base", base)
            page.locator(".ag-row").nth(1).click()
            selected = page.evaluate("() => document.querySelector('.ag-row-selected')?.getAttribute('row-id')")
            marker = 'id="te-grid-payload">'
            revised_html = te.Render(revised)
            start = revised_html.index(marker) + len(marker)
            payload = json.loads(revised_html[start:revised_html.index("</script>", start)])
            page.evaluate("(payload) => window.TableEngineGrid.update('te-grid', payload)", payload)
            page.wait_for_timeout(200)
            texts = page.locator(".ag-cell").all_inner_texts()
            selected_after = page.evaluate("() => document.querySelector('.ag-row-selected')?.getAttribute('row-id')")
            record(
                "incremental-update",
                "11" in texts and selected is not None and selected == selected_after,
                texts=texts,
                selected=selected,
                selected_after=selected_after,
            )

            open_table("large", te.Table(pl.DataFrame({"region": ["North"] * 50000, "n": list(range(50000))})))
            large = metrics()
            record(
                "virtualized-50000",
                large["layout"] == "normal" and large["domRows"] < 80 and int(large["rows"]) == 50000,
                **large,
            )

            direct = direct_grid_page(temp, 1000)
            page.goto(direct.resolve().as_uri())
            page.wait_for_selector("[data-direct-ready='1']")
            direct_ms = float(page.locator("body").get_attribute("data-direct-ms") or "nan")
            direct.unlink(missing_ok=True)
            engine = open_table("engine-1000", te.Table(pl.DataFrame({"region": ["North"] * 1000, "n": list(range(1000))})))
            record("engine-1000-ready", engine < 5, ready_s=round(engine, 3), direct_grid_ms=round(direct_ms, 1))
            browser.close()

    failed = [item["name"] for item in checks if not item["ok"]]
    ledger = {
        "renderer": "ag-grid-community",
        "version": "36.3.0",
        "sha256": "5fc8736cc0726dcd2e2901681180462fe4d1a519b31a2b4ab7268a97a52a3532",
        "license": "MIT",
        "enterprise": False,
        "themes": list(te.theme_names()),
        "scale": scale,
        "rows_100000": huge,
        "historical_native_render_median_s": {
            "source": "measured on the native HTML renderer before this candidate",
            "rows_2000": 0.04697,
            "rows_20000": 0.3343,
            "rows_50000": 0.8102,
        },
        "checks": checks,
        "failed": failed,
        "screenshots": shots,
    }
    LEDGER.write_text(json.dumps(ledger, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"checks": len(checks), "failed": len(failed), "ledger": str(LEDGER)}))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
