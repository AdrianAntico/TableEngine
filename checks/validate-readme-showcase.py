"""Check the README showcase links, theme names, and example fences.

Usage:
    python checks/validate-readme-showcase.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import tableengine as te

ROOT = Path(__file__).resolve().parents[1]
README = (ROOT / "README.md").read_text(encoding="utf-8")


def slug(heading: str) -> str:
    text = heading.strip().lower()
    text = text.replace("&", " and ")
    text = re.sub(r"[^a-z0-9\s-]", "", text)
    text = re.sub(r"\s+", "-", text.strip())
    return re.sub(r"-+", "-", text)


def main() -> None:
    missing = []
    for match in re.finditer(r"!\[[^\]]*\]\(([^)]+)\)", README):
        target = match.group(1).split()[0]
        if target.startswith("http"):
            continue
        if not (ROOT / target).is_file():
            missing.append(target)
    for match in re.finditer(r"\[[^\]]+\]\(([^)#][^)]*)\)", README):
        target = match.group(1).split()[0]
        if target.startswith("http") or target.startswith("mailto:"):
            continue
        path = target.split("#", 1)[0]
        if path and not (ROOT / path).exists():
            missing.append(path)
    if missing:
        raise SystemExit("missing README targets: " + ", ".join(missing[:20]))

    headings = [slug(item) for item in re.findall(r"^#{1,3} (.+)$", README, re.M)]
    for anchor in re.findall(r"\]\(#([^)]+)\)", README):
        if anchor not in headings:
            raise SystemExit(f"README anchor has no heading: {anchor}")

    for fence in re.findall(r"```(?:python|r)\n(.*?)```", README, re.S):
        if re.search(r"\bassert\s*\(|\bstopifnot\s*\(", fence):
            raise SystemExit("README example still contains assert or stopifnot")

    absent = [name for name in te.theme_names() if name not in README]
    if absent:
        raise SystemExit("themes missing from README: " + ", ".join(absent))
    if len(te.theme_names()) != 32:
        raise SystemExit("theme count")

    kinds = ("ordinary", "financial", "scientific", "wide", "narrow")
    cards = []
    for name in te.theme_names():
        for kind in kinds:
            relative = f"docs/images/ag-grid/{name}/{kind}.png"
            if relative not in README or not (ROOT / relative).is_file():
                cards.append(relative)
    if cards:
        raise SystemExit("theme showcase cards missing: " + ", ".join(cards[:12]))

    images = list((ROOT / "docs" / "images" / "showcase").glob("*.png"))
    if len(images) < 30:
        raise SystemExit(f"showcase images: {len(images)}")
    manifest = ROOT / "docs" / "images" / "showcase" / "manifest.json"
    if not manifest.is_file():
        raise SystemExit("showcase manifest missing")
    print({"readme_themes": 32, "theme_cards": len(te.theme_names()) * len(kinds), "anchors": len(headings), "showcase_png": len(images)})


if __name__ == "__main__":
    main()
