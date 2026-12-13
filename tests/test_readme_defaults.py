"""Contracts the README demonstrates as ordinary programs."""
from pathlib import Path

import polars as pl
import pytest

import tableengine as te


def clinic():
    return pl.DataFrame({
        "region": ["North", "North", "South", "South", "West"],
        "service": ["Primary", "Urgent", "Primary", "Urgent", "Primary"],
        "visits": [18420, 3260, 15110, None, 9080],
        "rate": [0.184, 0.121, 0.207, 0.098, 0.156],
        "revenue": [240150.0, 81240.5, 198440.0, 22110.0, None],
    })


def test_default_page_uses_ag_grid_and_keeps_editing_off():
    page = te.Render(te.Table(clinic()))
    assert 'data-renderer="ag-grid-community"' in page
    assert 'data-ag-grid="36.3.0"' in page
    assert 'data-layout="autoHeight"' in page
    assert '<input class="te-search"' in page
    assert "te-columns" in page and "te-copy" in page
    assert '"editable":false' in page


def test_layout_follows_row_count_and_pagination():
    short_page = te.Render(te.Table(pl.DataFrame({"n": list(range(4))})))
    longer_page = te.Render(te.Table(pl.DataFrame({"n": list(range(40))})))
    paged = te.Table(clinic(), InteractionParams=te.InteractionParams(pagination=True, pageSize=5))
    assert 'data-layout="autoHeight"' in short_page
    assert 'data-layout="normal"' in longer_page
    assert 'data-layout="normal"' in te.Render(paged)


def test_currency_and_percent_on_one_property_are_refused():
    with pytest.raises(te.TableError) as caught:
        te.Table(
            pl.DataFrame({"amount": [1.0]}),
            ColumnStyleParams=te.ColumnStyleParams("amount", currency="USD", percent=True),
        )
    assert str(caught.value) == "FORMAT_CONFLICT: column amount cannot use currency and percent together"


def test_interaction_overrides_are_written_into_the_page():
    quiet_page = te.Render(te.Table(
        clinic(),
        InteractionParams=te.InteractionParams(
            filtering=False, search=False, selection="none", reordering=False,
        ),
    ))
    assert '<input class="te-search"' not in quiet_page
    assert '"filtering":false' in quiet_page
    assert '"selection":"none"' in quiet_page
    multiple_page = te.Render(te.Table(
        clinic(),
        InteractionParams=te.InteractionParams(selection="multiple", editable=True),
    ))
    assert '"selection":"multiple"' in multiple_page
    assert '"editable":true' in multiple_page


def test_exact_integer_stays_a_decimal_token():
    exact_page = te.Render(te.Table(pl.DataFrame({"n": [9007199254740993, 0, None]})))
    assert "9007199254740993" in exact_page
    assert '"n":["9007199254740993","0",null]' in exact_page


def test_short_default_offers_export_without_a_row_window_or_jump_box():
    page = te.Render(te.Table(clinic()))
    assert 'class="te-export"' in page
    assert 'class="te-reset"' in page
    assert 'class="te-visible-rows"' not in page
    assert 'class="te-jump"' not in page
    assert '"export":true' in page
    assert '"visibleRows":"auto"' in page


def test_visible_rows_pagination_and_jump_are_separate_controls():
    wide = te.Render(te.Table(pl.DataFrame({f"c{i}": [i] for i in range(8)})))
    assert 'class="te-jump"' in wide
    long_page = te.Render(te.Table(pl.DataFrame({"n": list(range(30))})))
    assert 'class="te-visible-rows"' in long_page
    window = te.Render(te.Table(
        pl.DataFrame({"n": list(range(30))}),
        InteractionParams=te.InteractionParams(visibleRows=10),
    ))
    assert 'data-layout="normal"' in window
    assert 'data-rows="30"' in window
    assert '<option value="10" selected>10</option>' in window
    paged = te.Render(te.Table(
        clinic(),
        InteractionParams=te.InteractionParams(pagination=True, pageSize=5),
    ))
    assert 'class="te-page-size"' in paged
    assert '<option value="5" selected>5</option>' in paged
    assert 'class="te-visible-rows"' not in paged


def test_quiet_long_table_scrolls_without_a_row_widget():
    page = te.Render(te.Table(
        pl.DataFrame({"n": list(range(30))}),
        InteractionParams=te.InteractionParams(
            search=False, filtering=False, columnVisibility=False, pinning=False, copy=False, export=False,
        ),
    ))
    assert 'class="te-visible-rows"' not in page
    assert '<div class="te-toolbar">' not in page
    assert 'data-layout="normal"' in page


def test_turning_toolbar_controls_off_removes_the_toolbar():
    page = te.Render(te.Table(
        pl.DataFrame({"a": [1], "b": [2], "c": [3], "d": [4]}),
        InteractionParams=te.InteractionParams(
            export=False, search=False, copy=False, columnVisibility=False, pinning=False,
        ),
    ))
    assert '<div class="te-toolbar">' not in page


def test_group_show_is_explicit_and_unknown_values_are_refused():
    page = te.Render(te.Table(
        pl.DataFrame({"jan": [1], "feb": [2]}),
        HeaderPathParams=te.HeaderPathParams(["jan", "feb"], ["2024", "Q1"]),
        ColumnStyleParams=te.ColumnStyleParams(["jan", "feb"], groupShow={"jan": "closed", "feb": "open"}),
    ))
    assert '"groupShow":"closed"' in page
    assert '"groupShow":"open"' in page
    with pytest.raises(te.TableError, match="GROUP_SHOW"):
        te.ColumnStyleParams("jan", groupShow="sideways")
    with pytest.raises(te.TableError, match="VISIBLE_ROWS"):
        te.InteractionParams(visibleRows=12)


def test_save_open_embed_and_replacement(tmp_path):
    frame = clinic()
    plain = te.Table(frame)
    kept = te.values_digest(plain)
    restyled = te.Update(plain, theme="journal", density="compact")
    path = tmp_path / "clinic-restyled.json"
    te.Save(restyled, str(path))
    reopened = te.Open(str(path))
    assert te.values_digest(reopened) == kept
    assert te.Inspect(reopened)["theme"] == "journal"
    fragment = te.Render(reopened, embed=True, id="clinic")
    assets = te.grid_assets()
    assert "<!DOCTYPE html>" not in fragment
    assert "ag-grid-community.min.js" not in fragment
    assert 'TableEngineGrid.mount("clinic")' in fragment
    assert assets["version"] == "36.3.0"
    assert assets["enterprise"] is False
    assert assets["license"] == "MIT"
    assert Path(assets["script"]).is_file()
    replaced = te.Update(plain, data=frame.with_columns(pl.col("visits") + 1))
    assert te.values_digest(replaced) != te.values_digest(plain)
