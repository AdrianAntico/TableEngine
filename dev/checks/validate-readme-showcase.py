"""Check the generated README, its anchors, theme pictures, and example fences.

Usage:
    python dev/checks/validate-readme-showcase.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(ROOT / "dev" / "tools"))

import tableengine as te
from render_readme import render

README_PATH = ROOT / "README.md"
REQUIRED = [
    "docs/images/readme/architecture.svg",
    "docs/images/readme/default.png",
    "docs/images/readme/search.png",
    "docs/images/readme/selected.png",
    "docs/images/readme/columns.png",
    "docs/images/readme/export-menu.png",
    "docs/images/readme/hierarchy.png",
    "docs/images/readme/groups.png",
    "docs/images/readme/groups-collapsed.png",
    "docs/images/readme/wide.png",
    "docs/images/readme/narrow.png",
    "docs/images/readme/visible-rows.png",
    "docs/images/readme/pagination.png",
    "docs/images/readme/scientific.png",
    "docs/images/readme/financial.png",
]


def slug(heading: str) -> str:
    text = heading.strip().lower()
    text = text.replace("&", " and ")
    text = re.sub(r"[^a-z0-9\s-]", "", text)
    text = re.sub(r"\s+", "-", text.strip())
    return re.sub(r"-+", "-", text)


def main() -> None:
    expected = render()
    current = README_PATH.read_text(encoding="utf-8").replace("\r\n", "\n")
    if current != expected:
        raise SystemExit("README.md does not match dev/tools/render_readme.py")
    missing = []
    for match in re.finditer(r"!\[[^\]]*\]\(([^)]+)\)", current):
        target = match.group(1).split()[0]
        if target.startswith("http"):
            continue
        if not (ROOT / target).is_file():
            missing.append(target)
    for match in re.finditer(r"\[[^\]]+\]\(([^)#][^)]*)\)", current):
        target = match.group(1).split()[0]
        if target.startswith("http") or target.startswith("mailto:"):
            continue
        path = target.split("#", 1)[0]
        if path and not (ROOT / path).exists():
            missing.append(path)
    for relative in REQUIRED:
        if relative not in current or not (ROOT / relative).is_file():
            missing.append(relative)
    if missing:
        raise SystemExit("missing README targets: " + ", ".join(missing[:20]))

    headings = [slug(item) for item in re.findall(r"^#{1,3} (.+)$", current, re.M)]
    for anchor in re.findall(r"\]\(#([^)]+)\)", current):
        if anchor not in headings:
            raise SystemExit(f"README anchor has no heading: {anchor}")
    if "reproduce-the-entire-gallery" not in headings:
        raise SystemExit("gallery anchor missing")

    for fence in re.findall(r"```(?:python|r)\n(.*?)```", current, re.S):
        if re.search(r"\bassert\s*\(|\bstopifnot\s*\(", fence):
            raise SystemExit("README example still contains assert or stopifnot")

    absent = [name for name in te.theme_names() if name not in current]
    if absent:
        raise SystemExit("themes missing from README: " + ", ".join(absent))
    if len(te.theme_names()) != 32:
        raise SystemExit("theme count")
    cards = []
    for name in te.theme_names():
        relative = f"docs/images/readme/themes/{name}.png"
        if relative not in current or not (ROOT / relative).is_file():
            cards.append(relative)
    if cards:
        raise SystemExit("current theme cards missing: " + ", ".join(cards[:12]))

    depth = 0
    for line in current.splitlines():
        if re.search(r"<details\b", line):
            depth += 1
        if "</details>" in line:
            depth -= 1
        if depth < 0:
            raise SystemExit("details closed too early")
        if line.startswith("#") and "<img" in line:
            raise SystemExit("image is inside a heading")
    if depth != 0:
        raise SystemExit(f"details depth {depth}")
    if 'align="right"' in current:
        raise SystemExit("floated image remains")
    if "docs/images/ag-grid/" in current:
        raise SystemExit("README still points at the earlier AG Grid gallery")

    examples = list((ROOT / "dev" / "tools" / "readme_examples").glob("*"))
    py = [path for path in examples if path.suffix == ".py"]
    r = [path for path in examples if path.suffix == ".R"]
    if len(py) != len(r) or len(py) < 20:
        raise SystemExit(f"example pairs: python {len(py)} R {len(r)}")
    print({
        "readme_themes": 32,
        "theme_cards": len(te.theme_names()),
        "anchors": len(headings),
        "capability_images": len(REQUIRED),
        "example_pairs": len(py),
        "details": current.count("<details>"),
    })


if __name__ == "__main__":
    main()
