"""ChromeParams paints, and theme names stay separate from ThemeParams."""
import polars as pl
import pytest

import tableengine as te


def frame():
    return pl.DataFrame({"account": ["Cash"], "amount": [19.5]})


def test_catalog_theme_and_theme_object_are_different_arguments():
    named = te.Table(frame(), theme="journal", title="Named")
    room = te.ThemeParams("room", extends="journal", TitleStyleParams=te.TitleStyleParams(fontSize=30))
    built = te.Table(frame(), ThemeParams=room, title="Derived")
    assert named["presentation"]["theme"]["name"] == "journal"
    assert built["presentation"]["theme"]["name"] == "room"
    assert "--te-title-size: 30px" in te.Render(built)
    with pytest.raises(te.TableError, match="THEME_CONFLICT"):
        te.Table(frame(), theme="editorial", ThemeParams=room)
    assert not hasattr(te, "Theme")
    assert not hasattr(te, "ColumnStyle")


def test_chrome_is_painted_and_a_clear_survives_a_theme_change():
    table = te.Table(
        frame(),
        theme="journal",
        ChromeParams=te.ChromeParams(
            background="#102030",
            surface="#F7F1E5",
            gridStyle="dashed",
            radius=12,
            padding=20,
            palette=["#AA1122", "#2244AA", "#228844"],
        ),
    )
    html = te.Render(table)
    assert "--te-background: #102030" in html
    assert "--te-surface: #F7F1E5" in html
    assert "--te-radius: 12px" in html
    assert "--te-pad-x: 20px" in html
    assert "1px dashed" in html
    assert 'class="te-palette"' in html
    assert "#AA1122,#2244AA,#228844" in html
    assert "--te-emphasis: #AA1122" in html
    cleared = te.Update(table, ChromeParams=te.ChromeParams(background=None))
    changed = te.Update(cleared, theme="ember")
    rendered = te.Render(changed)
    assert "--te-background: transparent" in rendered
    assert te.values_digest(changed) == te.values_digest(table)
    opened = te.Open(te.Save(changed, __import__("pathlib").Path(__import__("tempfile").mkdtemp()) / "chrome.json"))
    assert te.Render(opened) == rendered


def test_chrome_conflicts_are_refused():
    with pytest.raises(te.TableError, match="CHROME_CONFLICT"):
        te.ChromeParams(emphasis="#111111", palette=["#222222"])
    with pytest.raises(te.TableError, match="CHROME_CONFLICT"):
        te.Table(
            frame(),
            TextStyleParams=te.TextStyleParams(color="#111111"),
            ChromeParams=te.ChromeParams(foreground="#222222"),
        )
    with pytest.raises(te.TableError, match="PALETTE_VALUE"):
        te.ChromeParams(palette=[])
    with pytest.raises(te.TableError, match="GRID_STYLE"):
        te.ChromeParams(gridStyle="double")
