"""Columns fill the width when they fit, and one themed horizontal scrollbar appears only on overflow."""
from pathlib import Path

import polars as pl

import tableengine as te

PACKAGE = Path(te.__file__).resolve().parent
ASSETS = PACKAGE / "assets"
REPO = Path(__file__).resolve().parents[1]


def test_markup_has_one_horizontal_scrollbar_contract():
    html = te.Render(te.Table(pl.DataFrame({"account": ["Cash"], "kept": [0.962]}), title="Fit"))
    assert 'class="te-hscroll"' not in html
    assert "te-hscroll-inner" not in html
    css = (ASSETS / "tableengine-grid.css").read_text(encoding="utf-8")
    script = (ASSETS / "tableengine-grid.js").read_text(encoding="utf-8")
    assert "te-hscroll-on" in css
    assert "scrollbar-color: var(--te-muted) var(--te-surface)" in css
    assert "definition.flex = 1" in script
    assert "bindHorizontalScroll" in script
    assert 'querySelector(".te-hscroll")' not in script
    assert "Static band: no groupShow means every column stays visible" in script
    assert "justify-content: center" in css
    bundled = (REPO / "inst" / "assets" / "tableengine-grid.js").read_bytes()
    assert bundled == (ASSETS / "tableengine-grid.js").read_bytes()
    assert (REPO / "inst" / "assets" / "tableengine-grid.css").read_bytes() == (ASSETS / "tableengine-grid.css").read_bytes()


def test_r_page_omits_the_top_scrollbar():
    source = (REPO / "R" / "grid.R").read_text(encoding="utf-8")
    assert "te-hscroll" not in source
