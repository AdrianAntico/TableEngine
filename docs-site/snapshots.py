"""Render every committed example and replace the pictures in docs/images.

Live HTML for the site is built again by hooks.py. This script is the one
that writes the committed screenshots.
"""
from __future__ import annotations

import os
import runpy
import subprocess
import sys
import tempfile
from pathlib import Path

SITE = Path(__file__).resolve().parent
ROOT = SITE.parent
EXAMPLES = SITE / "examples"
IMAGES = SITE / "docs" / "images"


def modules():
    return sorted(path for path in EXAMPLES.glob("*.py") if not path.name.startswith("_"))


def export_live(folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    written = []
    for path in modules():
        source = path.read_text(encoding="utf-8")
        if "def render(" in source:
            namespace = runpy.run_path(str(path))
            written.extend(Path(item) for item in namespace["render"](folder))
            continue
        before = {item.name for item in folder.glob("*.html")}
        previous = os.getcwd()
        os.chdir(folder)
        try:
            runpy.run_path(str(path), run_name="__main__")
        finally:
            os.chdir(previous)
        created = [folder / item.name for item in folder.glob("*.html") if item.name not in before]
        if not created:
            raise SystemExit(f"{path.name} wrote no HTML")
        written.extend(created)
    return written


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
    page.goto(Path(html_path).resolve().as_uri())
    page.wait_for_selector("[data-te-ready='1']")
    page.wait_for_selector(".ag-row")
    if Path(html_path).stem in {"rw-treasury", "rw-spread"}:
        page.evaluate("""() => {
          document.querySelectorAll('.ag-body-viewport, .ag-body-vertical-scroll-viewport').forEach((view) => {
            view.scrollTop = view.scrollHeight;
          });
        }""")
        page.wait_for_timeout(250)
        page.evaluate("""() => {
          document.querySelectorAll('.ag-body-viewport, .ag-body-vertical-scroll-viewport').forEach((view) => {
            view.scrollTop = view.scrollHeight;
          });
        }""")
        page.wait_for_timeout(200)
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


def r_programs():
    rscript = os.environ.get("RSCRIPT", "Rscript")
    env = os.environ.copy()
    env["TABLEENGINE_PYTHON"] = env.get("TABLEENGINE_PYTHON") or sys.executable
    for path in sorted(EXAMPLES.glob("*.R")):
        with tempfile.TemporaryDirectory() as folder:
            completed = subprocess.run(
                [rscript, "--vanilla", str(path)],
                cwd=folder,
                env=env,
                text=True,
                capture_output=True,
            )
            if completed.returncode != 0:
                raise SystemExit(f"{path.name} failed\n{completed.stderr}")
            html = list(Path(folder).glob("*.html"))
            if not html:
                raise SystemExit(f"{path.name} wrote no HTML")


def main():
    from playwright.sync_api import sync_playwright

    IMAGES.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as folder:
        written = export_live(folder)
        with sync_playwright() as playwright:
            browser = launch(playwright)
            page = browser.new_page(viewport={"width": 1040, "height": 2200}, device_scale_factor=2)
            page.emulate_media(reduced_motion="reduce")
            for html in written:
                shoot(page, html, IMAGES / f"{html.stem}.png", 1040, 2200)
                print(html.stem, flush=True)
            browser.close()
    if "--skip-r" not in sys.argv:
        r_programs()
    print(f"{len(list(IMAGES.glob('*.png')))} pictures in {IMAGES}")


if __name__ == "__main__":
    main()
