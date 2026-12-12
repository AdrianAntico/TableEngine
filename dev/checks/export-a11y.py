"""Chromium accessibility names for the three export actions.

This is an automated browser check. It is not a human screen-reader session.
"""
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


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    table = te.Table(
        pl.DataFrame({"region": ["North", "South"], "amount": [3, 4]}),
        title="Export names",
    )
    page_path = out / "export.html"
    te.Export(table, page_path)
    names = {}
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=str(browser_executable()), headless=True)
        page = browser.new_page()
        page.goto(page_path.as_uri())
        page.wait_for_selector(".te-export-all", state="attached")
        before_dom = page.eval_on_selector_all(
            ".te-export-actions [role='menuitem']",
            "nodes => nodes.map(node => ({className: node.className, name: node.getAttribute('aria-label'), text: node.textContent}))",
        )
        page.locator(".te-export").click()
        page.wait_for_selector(".te-export-pop:not([hidden])")
        session = page.context.new_cdp_session(page)
        session.send("Accessibility.enable")
        tree = session.send("Accessibility.getFullAXTree")
        found = []
        for node in tree["nodes"]:
            name = (node.get("name") or {}).get("value")
            role = (node.get("role") or {}).get("value")
            if name and name.startswith("Export "):
                found.append({"role": role, "name": name, "description": (node.get("description") or {}).get("value")})
        page.keyboard.press("Escape")
        focused = page.evaluate("document.activeElement && document.activeElement.className")
        page.keyboard.press("ArrowDown")
        page.keyboard.press("ArrowDown")
        page.keyboard.press("Escape")
        focused_again = page.evaluate("document.activeElement && document.activeElement.className")
        browser.close()
    report = {
        "automated": True,
        "tool": "Chromium accessibility tree",
        "human_screen_reader": False,
        "dom_names_before_open": before_dom,
        "accessibility_names_after_open": found,
        "focus_after_escape": focused,
        "focus_after_arrow_and_escape": focused_again,
    }
    (out / "export-a11y.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    expected = {"Export all rows", "Export filtered rows", "Export selected rows"}
    dom_names = {item["name"] for item in before_dom}
    ax_names = {item["name"] for item in found}
    if dom_names != expected or not expected <= ax_names:
        raise SystemExit("export names missing: " + json.dumps(report))
    if "te-export" not in focused or "te-export" not in focused_again:
        raise SystemExit("focus did not return to the export trigger: " + json.dumps(report))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
