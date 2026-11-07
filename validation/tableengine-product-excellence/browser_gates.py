"""Headless Edge gates for the TableEngine product-excellence milestone.

Writes browser-gates.json and screenshots beside this file. Exit 0 only when
every functional check passes. Timings are recorded. They are not invented.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "python"))

import polars as pl
import tableengine as te
from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parent
SHOTS = OUT / "screenshots"
PAGES = Path(os.environ.get("TEMP", ".")) / "te-excellence-pages"
AG_SHA = "5fc8736cc0726dcd2e2901681180462fe4d1a519b31a2b4ab7268a97a52a3532"
CHECKS = []


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    digest.update(path.read_bytes())
    return digest.hexdigest()


def check(name, ok, **detail):
    row = {"name": name, "ok": bool(ok)}
    row.update(detail)
    CHECKS.append(row)
    print(("OK   " if ok else "FAIL ") + name)
    if not ok and detail:
        print("     ", detail)


def section(name, fn):
    try:
        fn()
    except Exception as exc:
        check(name, False, error=str(exc), trace=traceback.format_exc(limit=4))


def main():
    SHOTS.mkdir(parents=True, exist_ok=True)
    if PAGES.exists():
        for old in PAGES.glob("*.html"):
            old.unlink()
    PAGES.mkdir(parents=True, exist_ok=True)
    assets()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page(viewport={"width": 1200, "height": 800})
        page.set_default_timeout(60000)
        errors = []
        page.on("pageerror", lambda err: errors.append(str(err)))

        def open_html(name, html, width=1200, height=800):
            errors.clear()
            path = PAGES / f"{name}.html"
            path.write_text(html, encoding="utf-8")
            page.set_viewport_size({"width": width, "height": height})
            started = time.perf_counter()
            page.goto(path.as_uri())
            page.wait_for_selector("[data-te-ready='1']")
            page.wait_for_timeout(180)
            elapsed = time.perf_counter() - started
            check(f"{name} page errors", not errors, errors=errors[:4], seconds=round(elapsed, 3))
            return elapsed

        section("defaults", lambda: defaults(page, open_html))
        section("hierarchy", lambda: hierarchy(page, open_html))
        section("groups", lambda: groups(page, open_html))
        section("columns", lambda: columns(page, open_html))
        section("navigation", lambda: navigation(page, open_html))
        section("csv", lambda: csv_export(page, open_html))
        section("scientific", lambda: scientific(page, open_html))
        section("embeds", lambda: embeds(page, open_html))
        section("combined", lambda: combined(page, open_html))
        section("themes", lambda: themes(page, open_html))
        section("scale", lambda: scale(page, open_html))
        browser.close()
    failed = [row for row in CHECKS if not row["ok"]]
    receipt = {
        "renderer": "ag-grid-community",
        "version": "36.3.0",
        "browser": "msedge-headless",
        "checks": len(CHECKS),
        "failed": len(failed),
        "results": CHECKS,
    }
    (OUT / "browser-gates.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
    print(f"CHECKS {len(CHECKS)} FAILED {len(failed)}")
    return 1 if failed else 0


def assets():
    inst = ROOT / "inst" / "assets"
    py = ROOT / "python" / "tableengine" / "assets"
    for name in ("tableengine-grid.js", "tableengine-grid.css", "ag-grid-community.min.js"):
        left = (inst / name).read_bytes()
        right = (py / name).read_bytes()
        check(f"asset copies match {name}", left == right, bytes=len(left))
    canonical = (inst / "ag-grid-community.min.js").read_bytes().replace(b"\r\n", b"\n")
    check("ag grid sha256", hashlib.sha256(canonical).hexdigest() == AG_SHA, bytes=len(canonical))


def defaults(page, open_html):
    clinic = pl.DataFrame({
        "region": ["North", "North", "South", "South", "West"],
        "service": ["Primary", "Urgent", "Primary", "Urgent", "Primary"],
        "visits": [18420, 3260, 15110, None, 9080],
        "rate": [0.184, 0.121, 0.207, 0.098, 0.156],
        "revenue": [240150.0, 81240.5, 198440.0, 22110.0, None],
    })
    open_html("clinic", te.Render(te.Table(clinic, theme="nocturne")))
    present = page.evaluate("""() => ({
      search: !!document.querySelector('.te-search'),
      columns: !!document.querySelector('.te-columns'),
      copy: !!document.querySelector('.te-copy'),
      export: !!document.querySelector('.te-export'),
      reset: !!document.querySelector('.te-reset'),
      visible: !!document.querySelector('.te-visible-rows'),
      jump: !!document.querySelector('.te-jump'),
      page: !!document.querySelector('.te-page-size'),
      layout: document.querySelector('.te-grid-host').dataset.layout,
      rows: document.querySelectorAll('.ag-row').length
    })""")
    check("default toolbar", present["search"] and present["columns"] and present["copy"] and present["export"] and present["reset"] and not present["visible"] and not present["jump"] and not present["page"], **present)
    check("short table is compact", present["layout"] == "autoHeight" and present["rows"] == 5, **present)
    box = page.evaluate("""() => {
      const input = document.querySelector('.ag-floating-filter input');
      const cell = input.closest('.ag-floating-filter');
      const ir = input.getBoundingClientRect();
      const cr = cell.getBoundingClientRect();
      return {top: ir.top - cr.top, bottom: cr.bottom - ir.bottom, left: ir.left - cr.left, right: cr.right - ir.right, inputH: ir.height, cellH: cr.height};
    }""")
    check("filter clearance", box["top"] >= 4 and box["bottom"] >= 4 and box["inputH"] >= 28 and box["cellH"] >= 44, **box)
    page.locator("main.te-wrap").screenshot(path=str(SHOTS / "nocturne-filters.png"))


def hierarchy(page, open_html):
    tree = pl.DataFrame({
        "label": ["All", "North", "Primary", "Urgent", "South"],
        "depth": [0, 1, 2, 2, 1],
        "visits": [10, 40, 5, 30, 1],
    })
    open_html("tree", te.Render(te.Table(tree, theme="clinical", HierarchyStyleParams=te.HierarchyStyleParams("depth"))))
    metrics = page.evaluate("""() => {
      const button = document.querySelector('.te-expand');
      const text = button.parentElement.querySelector('.te-cell-text');
      const parent = document.querySelector('.ag-row.te-parent .ag-cell');
      const br = button.getBoundingClientRect();
      const tr = text.getBoundingClientRect();
      return {
        gap: tr.left - br.right,
        weight: getComputedStyle(parent).fontWeight,
        expanded: button.getAttribute('aria-expanded'),
        level: button.getAttribute('aria-level') || button.closest('[aria-level]') && null,
        rows: document.querySelectorAll('.ag-row').length
      };
    }""")
    check("parent row is distinct", metrics["weight"] in ("600", "700") and metrics["gap"] >= 8, **metrics)
    page.locator("main.te-wrap").screenshot(path=str(SHOTS / "hierarchy-open.png"))
    page.locator(".te-expand").first.click()
    page.wait_for_timeout(200)
    collapsed = page.locator(".ag-row").count()
    check("collapse hides children", collapsed == 1, rows=collapsed)
    page.locator("main.te-wrap").screenshot(path=str(SHOTS / "hierarchy-collapsed.png"))
    page.locator(".te-expand").first.click()
    page.wait_for_timeout(150)
    page.evaluate("() => TableEngineGrid.api('te-grid').setFocusedCell(0, 'label')")
    page.keyboard.press("ArrowLeft")
    page.wait_for_timeout(150)
    check("arrow left collapses", page.locator(".ag-row").count() == 1)
    page.keyboard.press("ArrowRight")
    page.wait_for_timeout(150)
    check("arrow right expands", page.locator(".ag-row").count() == 5)
    page.locator("[role='columnheader'][col-id='visits'] .te-header-label").click()
    page.wait_for_timeout(200)
    order = page.evaluate("""() => {
      const rows = [];
      TableEngineGrid.api('te-grid').forEachNodeAfterFilterAndSort(node => rows.push(node.data.c0.t));
      return rows;
    }""")
    check("siblings sort under parents", order == ["All", "South", "North", "Primary", "Urgent"], order=order)
    page.locator(".te-search").fill("Urgent")
    page.wait_for_timeout(250)
    matched = page.evaluate("""() => {
      const rows = [];
      TableEngineGrid.api('te-grid').forEachNodeAfterFilterAndSort(node => {
        if (node.displayed) rows.push(node.data.c0.t);
      });
      return rows;
    }""")
    check("search keeps ancestors", matched == ["All", "North", "Urgent"], matched=matched)
    page.locator(".te-expand").first.click()
    page.wait_for_timeout(200)
    hidden = page.evaluate("""() => [...document.querySelectorAll('.ag-row')].map(row => row.innerText)""")
    check("collapsed match stays hidden", len(hidden) == 1 and "Urgent" not in " ".join(hidden), shown=hidden)


def groups(page, open_html):
    frame = pl.DataFrame({"account": ["Cash", "Fees"], "jan": [10, 3], "feb": [12, 4], "q1": [22, 7]})
    html = te.Render(te.Table(
        frame,
        theme="nocturne",
        HeaderPathParams=te.HeaderPathParams(["jan", "feb", "q1"], [["2024", "Q1"]] * 3),
        ColumnStyleParams=te.ColumnStyleParams("q1", groupShow="closed"),
    ))
    open_html("groups", html)
    def leaves():
        return page.evaluate("""() => [...document.querySelectorAll("[role='columnheader'][col-id]")].map(el => el.getAttribute('col-id')).filter(id => !id.startsWith('g'))""")
    opened = leaves()
    check("group starts expanded without the summary", opened == ["account", "jan", "feb"], opened=opened)
    page.locator(".ag-header-group-cell", has_text="Q1").locator(".ag-header-expand-icon:not(.ag-hidden)").click()
    page.wait_for_timeout(200)
    closed = leaves()
    check("group collapse shows the supplied summary", closed == ["account", "q1"], closed=closed)
    page.locator("main.te-wrap").screenshot(path=str(SHOTS / "groups-collapsed.png"))
    page.locator(".ag-header-group-cell", has_text="Q1").focus()
    page.keyboard.press(" ")
    page.wait_for_timeout(200)
    check("space expands the group", leaves() == ["account", "jan", "feb"], leaves=leaves())
    page.keyboard.press("ArrowLeft")
    page.wait_for_timeout(200)
    check("arrow left collapses the group", leaves() == ["account", "q1"], leaves=leaves())
    page.locator("main.te-wrap").screenshot(path=str(SHOTS / "groups-keyboard.png"))


def columns(page, open_html):
    frame = pl.DataFrame({f"c{i}": [i, i + 1] for i in range(8)})
    open_html("pins", te.Render(te.Table(frame, theme="nocturne")), width=560, height=700)
    page.locator(".te-columns").click()
    page.wait_for_selector(".te-columns-pop")
    for index in (1, 2, 3, 4):
        page.locator("select.te-pin").nth(index).select_option("left")
        page.wait_for_timeout(80)
    pinned = page.evaluate("""() => ({
      note: document.querySelector('.te-column-note') ? document.querySelector('.te-column-note').textContent : '',
      pins: TableEngineGrid.api('te-grid').getColumnState().filter(col => col.pinned).map(col => col.colId + ':' + col.pinned)
    })""")
    check("pin limit keeps the body readable", "Pin limit" in pinned["note"] and len(pinned["pins"]) >= 1, **pinned)
    page.locator(".te-reset").click()
    page.wait_for_timeout(200)
    page.locator(".te-columns").click()
    page.wait_for_timeout(150)
    page.evaluate("""() => document.querySelectorAll('input.te-show').forEach(box => box.click())""")
    page.wait_for_timeout(150)
    hidden = page.evaluate("""() => ({
      note: document.querySelector('.te-column-note') ? document.querySelector('.te-column-note').textContent : '',
      visible: TableEngineGrid.api('te-grid').getColumnState().filter(col => !col.hide).map(col => col.colId)
    })""")
    check("last data column stays visible", hidden["note"] == "At least one data column stays visible." and len(hidden["visible"]) >= 1, **hidden)
    page.locator(".te-column-search").fill("c7")
    page.wait_for_timeout(100)
    found = page.evaluate("""() => [...document.querySelectorAll('.te-columns-line')].filter(line => !line.hidden).map(line => line.dataset.id)""")
    check("column search finds c7", found == ["c7"], found=found)
    page.locator(".te-columns-pop").get_by_role("button", name="Show all").click()
    page.wait_for_timeout(100)
    page.locator("select.te-pin").nth(1).select_option("right")
    page.locator(".te-reset").click()
    page.wait_for_timeout(200)
    restored = page.evaluate("""() => TableEngineGrid.api('te-grid').getColumnState().map(col => col.colId + ':' + (col.hide ? 'hide' : (col.pinned || 'free')))""")
    check("reset restores the original pins", restored[0].endswith(":left") and all(item.endswith(":free") for item in restored[1:]) and not any(item.endswith(":hide") for item in restored), restored=restored)
    page.screenshot(path=str(SHOTS / "columns-menu.png"))


def navigation(page, open_html):
    wide = pl.DataFrame({"id": [f"r{i}" for i in range(40)], **{f"m{i:02d}": [i + n for n in range(40)] for i in range(20)}})
    open_html("wide-tall", te.Render(te.Table(wide, theme="nocturne")))
    bar = page.evaluate("""() => {
      const bar = document.querySelector('.te-hscroll');
      const center = document.querySelector('.ag-body-horizontal-scroll-viewport');
      const host = document.querySelector('.te-grid-host').getBoundingClientRect();
      const box = center.getBoundingClientRect();
      return {hidden: bar.hidden, layout: document.querySelector('.te-grid-host').dataset.layout, margin: parseFloat(bar.style.marginLeft || '0'), offset: Math.round(box.left - host.left), sw: center.scrollWidth, cw: center.clientWidth};
    }""")
    check("top scrollbar on a long wide table", bar["hidden"] is False and bar["layout"] == "normal" and bar["sw"] > bar["cw"] + 2 and abs(bar["margin"] - bar["offset"]) <= 2, **bar)
    page.locator(".te-hscroll").evaluate("el => { el.scrollLeft = 140; el.dispatchEvent(new Event('scroll')); }")
    page.wait_for_timeout(120)
    sync = page.evaluate("""() => {
      const bar = document.querySelector('.te-hscroll');
      const center = document.querySelector('.ag-body-horizontal-scroll-viewport');
      return {bar: Math.round(bar.scrollLeft), center: Math.round(center.scrollLeft)};
    }""")
    check("top scrollbar tracks the grid", abs(sync["bar"] - sync["center"]) <= 2 and sync["center"] > 0, **sync)
    page.locator(".te-jump").fill("m18")
    page.locator(".te-jump").press("Enter")
    page.wait_for_timeout(200)
    reached = page.evaluate("""() => {
      const header = document.querySelector("[role='columnheader'][col-id='m18']");
      const view = document.querySelector('.ag-body-horizontal-scroll-viewport').getBoundingClientRect();
      const box = header.getBoundingClientRect();
      return {left: box.left, right: box.right, viewL: view.left, viewR: view.right};
    }""")
    check("jump reaches m18", reached["right"] > reached["viewL"] + 8 and reached["left"] < reached["viewR"] - 8, **reached)
    page.locator(".te-visible-rows").select_option("10")
    page.wait_for_timeout(200)
    window = page.evaluate("""() => {
      const grid = document.querySelector('.te-grid');
      const row = document.querySelector('.ag-row');
      return {height: grid.getBoundingClientRect().height, row: row.getBoundingClientRect().height, rows: document.querySelector('.te-grid-host').dataset.rows, displayed: TableEngineGrid.api('te-grid').getDisplayedRowCount(), dom: document.querySelectorAll('.ag-row').length};
    }""")
    usable = window["height"] / window["row"]
    check("visible rows resizes the window", window["rows"] == "40" and window["displayed"] == 40 and 8 <= usable <= 16, **window)
    page.locator("main.te-wrap").screenshot(path=str(SHOTS / "wide-navigation.png"))
    short = pl.DataFrame({f"c{i}": [i] for i in range(24)})
    open_html("wide-short", te.Render(te.Table(short, theme="nocturne")))
    short_bar = page.evaluate("""() => ({hidden: document.querySelector('.te-hscroll').hidden, layout: document.querySelector('.te-grid-host').dataset.layout, jump: !!document.querySelector('.te-jump')})""")
    check("short wide table has jump and no second scrollbar", short_bar["hidden"] is True and short_bar["layout"] == "autoHeight" and short_bar["jump"], **short_bar)
    paged = pl.DataFrame({"n": list(range(30, 0, -1))})
    open_html("paged", te.Render(te.Table(paged, theme="journal", InteractionParams=te.InteractionParams(pagination=True, pageSize=5))))
    page.locator("[role='columnheader'][col-id='n'] .te-header-label").click()
    page.wait_for_timeout(200)
    status = page.locator(".te-page-status").inner_text()
    first = page.locator(".ag-row").first.inner_text()
    check("pagination sorts the whole table", "1" in first and "Page 1 of 6" in status and "30 rows" in status, first=first, status=status)
    page.locator(".ag-floating-filter input").first.click()
    page.locator(".ag-floating-filter input").first.fill("1")
    page.locator(".ag-floating-filter input").first.press("Enter")
    page.wait_for_timeout(800)
    filtered = page.evaluate("""() => ({
      status: document.querySelector('.te-page-status').textContent,
      rows: TableEngineGrid.api('te-grid').paginationGetRowCount()
    })""")
    check("filter runs before paging", filtered["rows"] < 30 and filtered["rows"] > 0 and "30 rows" not in filtered["status"], **filtered)
    page.locator(".te-page-size").select_option("25")
    page.wait_for_timeout(150)
    sized = page.evaluate("() => TableEngineGrid.api('te-grid').paginationGetPageSize()")
    check("page size follows the control", sized == 25, size=sized)


def csv_export(page, open_html):
    frame = pl.DataFrame({
        "label": ["=cmd", "ok", "plain"],
        "n": [9007199254740993, -2, None],
        "=note": ["x", "y", "z"],
    })
    open_html("csv", te.Render(te.Table(frame, theme="nocturne")))
    page.evaluate("""() => {
      TableEngineGrid.api('te-grid').forEachNode(node => {
        if (node.data.c0.t === 'ok') node.data.c0.k = 's';
      });
    }""")
    page.locator(".te-export").click()
    page.locator(".te-export-all").click()
    page.wait_for_timeout(150)
    text = page.evaluate("() => TableEngineGrid.lastCsv()")
    lines = text.split("\n")
    negative = next((line for line in lines if ",-2" in line), "")
    check(
        "csv keeps scientific values and formula text",
        "'=note" in (lines[0] if lines else "") and any(line.startswith("'=cmd,9007199254740993") for line in lines) and negative.startswith(",") and "'-2" not in negative and any(line.startswith("plain,") for line in lines),
        csv=text,
    )
    page.locator(".ag-row").nth(2).click()
    page.locator(".te-export").click()
    page.locator(".te-export-selected").click()
    page.wait_for_timeout(100)
    selected = page.evaluate("() => TableEngineGrid.lastCsv()")
    check("csv selected scope", selected.count("\n") == 1 and "plain," in selected, csv=selected)


def scientific(page, open_html):
    estimates = te.Table(
        pl.DataFrame({
            "endpoint": ["Readmission", "Follow-up kept", "Transfer"],
            "estimate": [0.184, 0.612, None],
            "lower": [0.161, 0.574, 0.02],
            "upper": [0.209, 0.649, 0.05],
            "n": [240, 240, 18],
        }),
        theme="journal",
        UncertaintyStyleParams=te.UncertaintyStyleParams("estimate", "lower", "upper", digits=3),
        ColumnStyleParams=te.ColumnStyleParams(["estimate", "lower", "upper"], groupShow={"lower": "open", "upper": "open"}),
        HeaderPathParams=te.HeaderPathParams(["estimate", "lower", "upper"], [["Interval"], ["Interval"], ["Interval"]]),
        ConditionalStyleParams=te.ConditionalStyleParams("n", "gt", 100, fill="#E8F5E9"),
    )
    open_html("scientific", te.Render(estimates))
    compare = page.evaluate("""() => {
      const payload = JSON.parse(document.getElementById('te-grid-payload').textContent);
      return {text: payload.text.estimate[0], sort: payload.sort.estimate[0]};
    }""")
    page.locator(".te-export").click()
    page.locator(".te-export-all").click()
    page.wait_for_timeout(100)
    exported = page.evaluate("() => TableEngineGrid.lastCsv()")
    header, first = exported.split("\n")[:2]
    uses_sort = compare["sort"] in first
    check("scientific csv uses the sort token", uses_sort and "Transfer" in exported, display=compare["text"], sort=compare["sort"], line=first)
    page.locator("main.te-wrap").screenshot(path=str(SHOTS / "scientific.png"))


def embeds(page, open_html):
    left = te.Render(te.Table(pl.DataFrame({"region": ["North", "South"], "visits": [3, 9]}), theme="journal"), embed=True, id="alpha")
    right = te.Render(te.Table(pl.DataFrame({"region": ["East"], "visits": [4]}), theme="nocturne"), embed=True, id="beta")
    assets = te.grid_assets()
    html = f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="{Path(assets['style']).as_uri()}">
<script src="{Path(assets['script']).as_uri()}"></script>
<script src="{Path(assets['boot']).as_uri()}"></script>
</head><body>{left}{right}</body></html>"""
    open_html("embeds", html)
    ready = page.evaluate("""() => ({
      alpha: document.querySelector('#alpha-host') && document.querySelector('#alpha-host').dataset.teReady,
      beta: document.querySelector('#beta-host') && document.querySelector('#beta-host').dataset.teReady,
      themes: [document.querySelector('#alpha-host').dataset.theme, document.querySelector('#beta-host').dataset.theme],
      instances: TableEngineGrid.instances()
    })""")
    check("two embeds stay independent", ready["alpha"] == "1" and ready["beta"] == "1" and ready["instances"] == 2 and ready["themes"][0] != ready["themes"][1], **ready)
    page.locator("#alpha .ag-row").first.click()
    page.evaluate("""() => {
      const payload = JSON.parse(document.getElementById('alpha-payload').textContent);
      payload.text.region[0] = 'CHANGED';
      TableEngineGrid.update('alpha', payload);
    }""")
    page.wait_for_timeout(200)
    isolation = page.evaluate("""() => ({
      alpha: document.querySelector('#alpha .ag-row').innerText,
      beta: document.querySelector('#beta .ag-row').innerText,
      selected: TableEngineGrid.api('alpha').getSelectedRows().length
    })""")
    check("update does not leak across embeds", "CHANGED" in isolation["alpha"] and "East" in isolation["beta"] and isolation["selected"] == 1, **isolation)


def combined(page, open_html):
    frame = pl.DataFrame({
        "account": ["All", "Cash", "Fees"],
        "depth": [0, 1, 1],
        "jan": [22, 10, 12],
        "feb": [16, 12, 4],
        "q1": [38, 22, 16],
    })
    table = te.Table(
        frame,
        theme="journal",
        HierarchyStyleParams=te.HierarchyStyleParams("depth"),
        HeaderPathParams=te.HeaderPathParams(["jan", "feb", "q1"], [["2024", "Q1"]] * 3),
        ColumnStyleParams=te.ColumnStyleParams("q1", groupShow="closed"),
    )
    open_html("combined", te.Render(table))
    def leaves():
        return page.evaluate("""() => [...document.querySelectorAll("[role='columnheader'][col-id]")].map(el => el.getAttribute('col-id')).filter(id => !id.startsWith('g'))""")
    opened = leaves()
    parent = page.evaluate("() => getComputedStyle(document.querySelector('.ag-row.te-parent .ag-cell')).fontWeight")
    check("combined hierarchy and groups start together", opened == ["account", "depth", "jan", "feb"] and parent in ("600", "700"), opened=opened, parent=parent)
    page.locator(".ag-header-group-cell", has_text="Q1").locator(".ag-header-expand-icon:not(.ag-hidden)").click()
    page.wait_for_timeout(200)
    check("combined collapse keeps the supplied quarter", leaves() == ["account", "depth", "q1"], leaves=leaves())
    page.locator(".te-search").fill("Fees")
    page.wait_for_timeout(250)
    matched = page.evaluate("""() => {
      const rows = [];
      TableEngineGrid.api('te-grid').forEachNodeAfterFilterAndSort(node => {
        if (node.displayed) rows.push(node.data.c0.t);
      });
      return rows;
    }""")
    check("combined search keeps the parent", matched == ["All", "Fees"], matched=matched)
    page.locator(".ag-row", has_text="Fees").click()
    page.locator(".te-export").click()
    page.locator(".te-export-selected").click()
    page.wait_for_timeout(100)
    selected = page.evaluate("() => TableEngineGrid.lastCsv()")
    check(
        "combined export follows the selection and the visible columns",
        selected.startswith("account,depth,q1") and "Fees" in selected and ",16" in selected and "All" in selected and "jan" not in selected.split("\n")[0],
        csv=selected,
    )
    page.evaluate("""() => {
      const payload = JSON.parse(document.getElementById('te-grid-payload').textContent);
      payload.text.account[0] = 'Books';
      TableEngineGrid.update('te-grid', payload);
    }""")
    page.wait_for_timeout(200)
    after = page.evaluate("""() => ({
      shown: [...document.querySelectorAll('.ag-row')].map(row => row.innerText).join(' '),
      selected: TableEngineGrid.api('te-grid').getSelectedRows().length
    })""")
    check("combined update keeps the child and the selection", "Books" in after["shown"] and "Fees" in after["shown"] and after["selected"] == 1, **after)
    page.locator("main.te-wrap").screenshot(path=str(SHOTS / "combined.png"))


def _one_theme(page, open_html, frame, name, ratios):
    table = te.Table(
        frame,
        theme=name,
        HierarchyStyleParams=te.HierarchyStyleParams("depth"),
        HeaderPathParams=te.HeaderPathParams(["jan", "feb"], ["Quarter"]),
    )
    open_html(f"theme-{name}", te.Render(table), width=1100, height=720)
    sample = page.evaluate("""() => {
      function parse(color) {
        const match = String(color).match(/rgba?\\(([^)]+)\\)/);
        if (!match) return null;
        const parts = match[1].split(',').map(Number);
        return {r: parts[0], g: parts[1], b: parts[2], a: parts.length > 3 ? parts[3] : 1};
      }
      function opaque(node) {
        while (node) {
          const color = parse(getComputedStyle(node).backgroundColor);
          if (color && color.a > 0.9) return [color.r, color.g, color.b];
          node = node.parentElement;
        }
        return [255, 255, 255];
      }
      function lum(rgb) {
        const scaled = rgb.map(value => {
          const channel = value / 255;
          return channel <= 0.03928 ? channel / 12.92 : Math.pow((channel + 0.055) / 1.055, 2.4);
        });
        return 0.2126 * scaled[0] + 0.7152 * scaled[1] + 0.0722 * scaled[2];
      }
      function ratio(node) {
        const ink = parse(getComputedStyle(node).color);
        const paper = opaque(node);
        const fore = lum([ink.r, ink.g, ink.b]);
        const back = lum(paper);
        const lighter = Math.max(fore, back);
        const darker = Math.min(fore, back);
        return Math.round(((lighter + 0.05) / (darker + 0.05)) * 100) / 100;
      }
      const cell = document.querySelector('.ag-cell');
      const header = document.querySelector("[role='columnheader']");
      const input = document.querySelector('.ag-floating-filter input');
      return {cell: ratio(cell), header: ratio(header), input: input ? ratio(input) : null};
    }""")
    sample["theme"] = name
    ratios.append(sample)
    page.locator("main.te-wrap").screenshot(path=str(SHOTS / f"theme-{name}.png"))
    check(
        f"theme contrast {name}",
        sample["cell"] >= 4.5 and sample["header"] >= 4.5 and (sample["input"] or 0) >= 4.5,
        **sample,
    )


def themes(page, open_html):
    frame = pl.DataFrame({
        "account": ["North", "Primary", "A very long account name that should stay inside the cell"],
        "depth": [0, 1, 1],
        "jan": [10, 4, 6],
        "feb": [12, 5, 7],
        "note": ["Short", "Kept", "North region follow-up with a long supplied note that wraps inside the cell"],
    })
    names = list(te.theme_names())
    check("thirty two themes", len(names) == 32, count=len(names))
    ratios = []
    for name in names:
        try:
            _one_theme(page, open_html, frame, name, ratios)
        except Exception as exc:
            check(f"theme {name}", False, error=str(exc))
    (OUT / "theme-contrast.json").write_text(json.dumps(ratios, indent=2), encoding="utf-8")
    open_html("narrow", te.Render(te.Table(frame, theme="nocturne", HierarchyStyleParams=te.HierarchyStyleParams("depth"))), width=390, height=780)
    overflow = page.evaluate("""() => {
      const bar = document.querySelector('.te-toolbar');
      return {width: bar.scrollWidth, client: bar.clientWidth, search: document.querySelector('.te-search').getBoundingClientRect().width};
    }""")
    check("narrow toolbar stays usable", overflow["search"] > 80, **overflow)
    wrapped = page.evaluate("""() => {
      const cell = [...document.querySelectorAll('.ag-cell')].find(node => (node.innerText || '').includes('very long'));
      const text = cell.querySelector('.te-cell-text') || cell;
      const line = parseFloat(getComputedStyle(text).lineHeight) || 18;
      return {height: text.getBoundingClientRect().height, line: line, wrap: getComputedStyle(cell).overflowWrap};
    }""")
    check(
        "long text wraps on word boundaries",
        wrapped["wrap"] == "break-word" and wrapped["height"] <= wrapped["line"] * 8,
        **wrapped,
    )
    page.screenshot(path=str(SHOTS / "narrow-nocturne.png"))


def scale(page, open_html):
    for count in (50000, 100000):
        started = time.perf_counter()
        frame = pl.DataFrame({
            "region": ["North", "South", "East", "West"] * (count // 4),
            "visits": list(range(count)),
            "rate": [index / count for index in range(count)],
            "open": [index % 2 == 0 for index in range(count)],
        })
        html = te.Render(te.Table(frame, theme="nocturne"))
        construct = time.perf_counter() - started
        elapsed = open_html(f"rows-{count}", html)
        measured = page.evaluate("""() => {
          const memory = performance.memory ? performance.memory.usedJSHeapSize : null;
          return {
            rows: document.querySelector('.te-grid-host').dataset.rows,
            dom: document.querySelectorAll('.ag-row').length,
            layout: document.querySelector('.te-grid-host').dataset.layout,
            memory: memory
          };
        }""")
        check(
            f"virtualized {count}",
            measured["rows"] == str(count) and measured["layout"] == "normal" and measured["dom"] < 80,
            constructSeconds=round(construct, 3),
            paintSeconds=round(elapsed, 3),
            htmlBytes=len(html.encode("utf-8")),
            **measured,
        )
    started = time.perf_counter()
    wide = pl.DataFrame({f"c{i:03d}": list(range(40)) for i in range(200)})
    html = te.Render(te.Table(wide, theme="graphite"))
    construct = time.perf_counter() - started
    elapsed = open_html("cols-200", html)
    reached = page.evaluate("""() => {
      const api = TableEngineGrid.api('te-grid');
      api.ensureColumnVisible('c199');
      const header = document.querySelector("[role='columnheader'][col-id='c199']");
      const view = document.querySelector('.ag-body-horizontal-scroll-viewport');
      const box = header ? header.getBoundingClientRect() : null;
      const viewBox = view ? view.getBoundingClientRect() : null;
      return {dom: document.querySelectorAll('.ag-row').length, box, viewBox, cols: document.querySelector('.te-grid-host').dataset.cols};
    }""")
    visible = False
    if reached["box"] and reached["viewBox"]:
        visible = reached["box"]["right"] > reached["viewBox"]["left"] and reached["box"]["left"] < reached["viewBox"]["right"]
    check("200 columns stay navigable", reached["cols"] == "200" and reached["dom"] < 80 and visible, constructSeconds=round(construct, 3), paintSeconds=round(elapsed, 3), htmlBytes=len(html.encode("utf-8")))
    labels = [f"level-{depth}" for depth in range(12)]
    labels.extend(f"sibling-{index}" for index in range(40))
    depths = list(range(12)) + [3] * 40
    tree = pl.DataFrame({"label": labels, "depth": depths, "n": list(range(len(labels)))})
    open_html("deep-tree", te.Render(te.Table(tree, theme="laboratory", HierarchyStyleParams=te.HierarchyStyleParams("depth"))))
    before = page.locator(".ag-row").count()
    page.locator(".te-expand").first.click()
    page.wait_for_timeout(200)
    check("deep tree collapses", before > 12 and page.locator(".ag-row").count() == 1, before=before)
    small = te.Render(te.Table(pl.DataFrame({"n": list(range(1000))}), theme="slate"))
    open_html("updates", small)
    durations = page.evaluate("""() => {
      const payload = JSON.parse(document.getElementById('te-grid-payload').textContent);
      const times = [];
      for (let step = 0; step < 5; step++) {
        payload.text.n[0] = String(1000 + step);
        const started = performance.now();
        TableEngineGrid.update('te-grid', payload);
        times.push(Math.round(performance.now() - started));
      }
      return {times, shown: document.querySelector('.ag-row .ag-cell').innerText};
    }""")
    check("repeated updates stay responsive", durations["times"] and max(durations["times"]) < 1000 and "1004" in durations["shown"], **durations)


if __name__ == "__main__":
    sys.exit(main())
