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
    assert "--te-background: #281D21" in rendered
    assert te.values_digest(changed) == te.values_digest(table)
    opened = te.Open(te.Save(changed, __import__("pathlib").Path(__import__("tempfile").mkdtemp()) / "chrome.json"))
    assert te.Render(opened) == rendered


def test_a_derived_theme_keeps_its_name_and_catalog_parent(tmp_path):
    custom = te.Table(frame(), ThemeParams=te.ThemeParams("mine", extends="journal"), title="Derived")
    info = te.Inspect(custom)
    assert info["theme"] == "mine" and info["extends"] == "journal"
    html = te.Render(custom)
    assert 'data-theme="mine"' in html and 'data-extends="journal"' in html
    payload = html.split('id="te-grid-payload">', 1)[1].split("</script>", 1)[0]
    assert '"theme":"journal"' in payload and '"theme":"mine"' not in payload
    catalog = te.Render(te.Table(frame(), theme="journal"))
    assert 'data-theme="journal"' in catalog and "data-extends=" not in catalog
    path = tmp_path / "mine.json"
    te.Save(custom, path)
    opened = te.Inspect(te.Open(path))
    assert opened["theme"] == "mine" and opened["extends"] == "journal"


def test_unsupported_polars_types_are_refused_without_converting_to_character():
    from datetime import datetime, timedelta, timezone
    from decimal import Decimal

    samples = [
        pl.Series("value", [Decimal("1.20")], dtype=pl.Decimal(10, 2)),
        pl.Series("value", [[1, 2]]),
        pl.Series("value", [timedelta(seconds=1, microseconds=1)]),
    ]
    for series in samples:
        with pytest.raises(te.TableError, match="UNSUPPORTED_TYPE"):
            te.Table(pl.DataFrame({"label": ["row"], "value": series}))
    zoned = te.Table(pl.DataFrame({"when": [datetime(2020, 1, 1, tzinfo=timezone.utc)]}))
    assert zoned["types"]["when"] == "datetime"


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
