"""ThemeParams defaults, table overrides, cell overrides, and explicit clears."""
import polars as pl
import pytest

import tableengine as te


def grid_payload(html):
    marker = 'id="te-grid-payload">'
    start = html.index(marker) + len(marker)
    return html[start:html.index("</script>", start)]


def frame():
    return pl.DataFrame({"account": ["Cash", "Fees"], "amount": [19.5, None]})


def ledger():
    return te.ThemeParams(
        "ledger",
        extends="journal",
        TitleStyleParams=te.TitleStyleParams(text="From the theme", fontSize=30, fontFamily="Georgia, serif"),
        ColumnStyleParams=te.ColumnStyleParams(column="*", digits=2, color="#111111"),
        HeaderStyleParams=te.HeaderStyleParams(fill="#F7F1E5"),
    )


def test_theme_defaults_apply_and_table_properties_replace_them():
    table = te.Table(frame(), ThemeParams=ledger())
    html = te.Render(table)
    assert "From the theme" in html
    assert "--te-title-size: 30px" in html
    assert '"amount":["19.50",null]' in grid_payload(html)
    assert "background:#F7F1E5" in html
    assert "color:#111111" in html
    assert "font-family:Georgia, serif" in html
    assert te.theme_tokens(ledger())["font_family"] == te.theme_tokens("journal")["font_family"]
    assert te.theme_tokens(ledger())["title_family"] == "Georgia, serif"
    named = te.Update(table, title="From the table", ColumnStyleParams=te.ColumnStyleParams("amount", digits=0))
    named_html = te.Render(named)
    assert "From the table" in named_html and "From the theme" not in named_html
    named_payload = grid_payload(named_html)
    assert '"amount":["20",null]' in named_payload and "19.50" not in named_payload
    assert te.values_digest(named) == te.values_digest(table)


def test_none_resets_a_theme_default_and_a_cell_overrides_column_color():
    table = te.Table(frame(), ThemeParams=ledger(), title="Ledger")
    cleared = te.Update(table, ColumnStyleParams=te.ColumnStyleParams("amount", digits=None), title=None)
    html = te.Render(cleared)
    assert '"amount":["19.50",null]' in grid_payload(html)
    assert "From the theme" in html
    assert cleared["presentation"]["ColumnStyleParams"]["amount"]["digits"] is None
    painted = te.Update(table, CellStyleParams=te.CellStyleParams(1, "amount", color="#9A3412"))
    body = te.Render(painted)
    assert body.index("color:#9A3412") > body.index("color:#111111")
    assert '"amount":["19.50",null]' in grid_payload(body)
    assert 'setAttribute("data-missing", "true")' in body
    assert ">0<" not in grid_payload(body)


def test_star_targets_every_column_and_unknown_theme_columns_are_refused():
    starred = te.Table(frame(), ColumnStyleParams=te.ColumnStyleParams("*", digits=2))
    assert starred["presentation"]["ColumnStyleParams"]["account"]["digits"] == 2
    assert starred["presentation"]["ColumnStyleParams"]["amount"]["digits"] == 2
    assert "*" not in starred["presentation"]["ColumnStyleParams"]
    with pytest.raises(te.TableError, match="COLUMN_UNKNOWN"):
        te.Table(frame(), ThemeParams=te.ThemeParams("missing", extends="journal", ColumnStyleParams=te.ColumnStyleParams("absent", digits=1)))
    with pytest.raises(te.TableError, match="TITLE_CONFLICT"):
        te.Table(frame(), title="One", TitleStyleParams=te.TitleStyleParams(text="Other"))


def test_column_annotation_is_drawn_and_save_keeps_the_theme(tmp_path):
    table = te.Table(
        frame(),
        ThemeParams=ledger(),
        title="Ledger",
        AnnotationStyleParams=te.AnnotationStyleParams(["Table note.", "Amount note."], column=[None, "amount"]),
    )
    html = te.Render(table)
    assert '<p class="te-annotation">Table note.</p>' in html
    assert 'id="an-1"><sup>1</sup> Amount note.</p>' in html
    assert '"id":"amount","marks":["1"]' in grid_payload(html)
    path = tmp_path / "ledger.json"
    te.Save(table, path)
    opened = te.Open(path)
    assert te.Render(opened) == html
    assert te.values_digest(opened) == te.values_digest(table)


def test_header_on_the_table_replaces_the_theme_header():
    table = te.Table(frame(), ThemeParams=ledger(), HeaderStyleParams=te.HeaderStyleParams(fill="#112233"))
    html = te.Render(table)
    assert "background:#112233" in html
    assert "background:#F7F1E5" not in html
