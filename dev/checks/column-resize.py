"""Drag a column and confirm the pointer stops at minWidth and maxWidth."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import polars as pl
from playwright.sync_api import sync_playwright

import tableengine as te

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "dev" / "checks"))
from browser_runtime import browser_executable


def width(page, column):
    box = page.eval_on_selector(
        f'.ag-header-cell[col-id="{column}"]',
        "node => node.getBoundingClientRect().width",
    )
    api = page.evaluate(
        """(column) => {
          const state = TableEngineGrid.inspect().columns.find((item) => item.colId === column);
          return state ? state.width : null;
        }""",
        column,
    )
    return {"box": box, "api": api}


def drag(page, column, dx):
    handle = page.locator(f'.ag-header-cell[col-id="{column}"] .ag-header-cell-resize')
    box = handle.bounding_box()
    if not box:
        raise SystemExit("missing resize handle for " + column)
    x = box["x"] + box["width"] / 2
    y = box["y"] + box["height"] / 2
    page.mouse.move(x, y)
    page.mouse.down()
    page.mouse.move(x + dx, y, steps=12)
    page.mouse.up()


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    frame = pl.DataFrame({"note": ["alpha", "beta"], "amount": [10, 12]})
    table = te.Table(
        frame,
        ColumnStyleParams=te.ColumnStyleParams(
            ["note", "amount"],
            minWidth={"note": 160},
            maxWidth={"note": 220},
            width={"amount": 180},
        ),
    )
    page_path = out / "resize.html"
    te.Export(table, page_path)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=str(browser_executable()), headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 800})
        page.goto(page_path.as_uri())
        page.wait_for_selector('.ag-header-cell[col-id="note"] .ag-header-cell-resize')
        before = {"note": width(page, "note"), "amount": width(page, "amount")}
        drag(page, "note", 800)
        wide = width(page, "note")
        drag(page, "note", -1200)
        narrow = width(page, "note")
        drag(page, "amount", 600)
        fixed_wide = width(page, "amount")
        drag(page, "amount", -600)
        fixed_narrow = width(page, "amount")
        browser.close()
    report = {
        "automated": True,
        "before": before,
        "note_after_widen": wide,
        "note_after_narrow": narrow,
        "amount_after_widen": fixed_wide,
        "amount_after_narrow": fixed_narrow,
        "note_bounds": [160, 220],
        "amount_fixed": 180,
    }
    (out / "column-resize.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    if not (abs(wide["api"] - 220) <= 1 and abs(narrow["api"] - 160) <= 1):
        raise SystemExit("note column did not stop on minWidth and maxWidth")
    if abs(fixed_wide["api"] - 180) > 1 or abs(fixed_narrow["api"] - 180) > 1:
        raise SystemExit("fixed width column moved")


if __name__ == "__main__":
    main()
