"""Ordinary Table() presentation, pinned themes, and governed authoring beside it."""
import hashlib
import json
from importlib.resources import files
from pathlib import Path

import polars as pl
import pytest

import tableengine as te

ROOT = Path(__file__).resolve().parents[1]
PIN = "a44d2988333ed5a86762453b75086a9eb6221be2"
SHA = "bc6244635defa88eea3d2211d92e3f1ed13251b6f1ffef61999c389b2d8a45a6"


def frame():
    return pl.DataFrame({"model": ["ridge", "forest"], "n": [240, None], "ok": [True, False]})


def grid_payload(html):
    marker = 'id="te-grid-payload">'
    start = html.index(marker) + len(marker)
    return html[start:html.index("</script>", start)]


def test_design_pin_matches_both_packaged_copies():
    from tableengine import table as table_mod
    packaged = files("tableengine").joinpath("plotengine-curated-1.0.json").read_bytes()
    pin = json.loads(files("tableengine").joinpath("PLOTENGINE-PIN.json").read_text(encoding="utf-8"))
    canonical = table_mod._canonical_newlines(packaged)
    assert hashlib.sha256(canonical).hexdigest() == pin["sha256"] == SHA
    assert len(canonical) == pin["bytes"] == 517857 and pin["canonical"] == "lf"
    assert pin["commit"] == PIN and pin["themes"] == 32 and pin["default"] == "nocturne"
    crlf = canonical.replace(b"\n", b"\r\n")
    assert hashlib.sha256(crlf).hexdigest() == "ad9a548ea4a24b66cc23744bd55e389e2c4220e6557d0915c7b648992063eabe"
    assert table_mod._catalog_from_bytes(crlf)["entries"]["nocturne"]["native"]["backgroundColor"] == "#100C2A"
    assert table_mod._catalog_from_bytes(canonical.replace(b"\n", b"\r", 1))["contract"] == "plotengine.designs"
    flipped = bytearray(canonical)
    flipped[80] ^= 1
    with pytest.raises(te.TableError, match="DESIGN_PIN"):
        table_mod._catalog_from_bytes(bytes(flipped))
    with pytest.raises(te.TableError, match="DESIGN_PIN"):
        table_mod._catalog_from_bytes(b"")
    with pytest.raises(te.TableError, match="DESIGN_PIN"):
        table_mod._catalog_from_bytes(b"\xef\xbb\xbf" + canonical)
    catalogs = []
    pins = []
    for relative in (Path("inst/designs/plotengine-curated-1.0.json"), Path("python/tableengine/plotengine-curated-1.0.json")):
        source = ROOT / relative
        if source.exists():
            catalogs.append(table_mod._canonical_newlines(source.read_bytes()))
    for relative in (Path("inst/designs/PLOTENGINE-PIN.json"), Path("python/tableengine/PLOTENGINE-PIN.json")):
        source = ROOT / relative
        if source.exists():
            pins.append(table_mod._canonical_newlines(source.read_bytes()))
    if catalogs:
        assert catalogs == [canonical] * len(catalogs)
    if len(pins) == 2:
        assert pins[0] == pins[1]
        assert json.loads(pins[0])["sha256"] == SHA


def test_public_table_formals_are_explicit():
    import inspect
    for name in ("Table", "Update", "ThemeParams", "TitleStyleParams", "ColumnStyleParams", "HeaderPathParams", "HeaderStyleParams", "CellStyleParams", "ConditionalStyleParams", "Save", "Open", "Export"):
        assert name in te.__all__
        assert "..." not in str(inspect.signature(getattr(te, name)))
        assert "kwargs" not in inspect.signature(getattr(te, name)).parameters
    caps = te.engine_capabilities()
    assert caps["package_version"] == "2.0.1"
    assert caps["table"]["default_theme"] == "nocturne"
    assert "Table" in caps["discoverability"]
    assert "save" not in te.__all__


def test_nocturne_tokens_are_the_pinned_plotengine_identity():
    tokens = te.theme_tokens("nocturne")
    assert tokens["background"] == "#100C2A"
    assert tokens["foreground"] == "#DEEAFC"
    assert tokens["title_size"] == 28 and tokens["title_weight"] == 700
    assert tokens["palette"] == ["#4992FF", "#7CFFB2", "#FDDD60", "#FF6E76", "#58D9F9", "#DD79FF"]
    assert tokens["font_family"] == "Segoe UI, system-ui, sans-serif"
    assert tokens["grid"] == "#363448" and tokens["radius"] == 10 and tokens["dark"] is True
    assert tokens["design_commit"] == PIN
    assert te.table_defaults()["theme"] == "nocturne"
    assert te.table_defaults()["design_sha256"] == SHA


def test_every_theme_keeps_readable_contrast_and_chart_grid_is_recorded():
    assert len(te.theme_names()) == 32
    hidden = []
    for name in te.theme_names():
        tokens = te.theme_tokens(name)
        info = te.Inspect(te.Table(pl.DataFrame({"x": [1]}), theme=name))
        assert info["contrast_body"] >= 4.5
        assert info["contrast_muted"] >= 4.5
        assert tokens["grid_style"] in {"solid", "dashed", "dotted"}
        if info["chart_grid"] is False:
            hidden.append(name)
    assert hidden == ["vellum", "silence"]


def test_omission_inherits_and_none_clears_without_touching_values():
    table = te.Table(frame(), TitleStyleParams=te.TitleStyleParams(text="Model Performance", fontSize=22), ColumnStyleParams=te.ColumnStyleParams("n", digits=3))
    assert table["presentation"]["TitleStyleParams"]["fontSize"] == 22
    assert te.ColumnStyleParams("n", digits=3)["assignments"] == [{"column": "n", "digits": 3}]
    same = te.Update(table, ColumnStyleParams=te.ColumnStyleParams("n", digits=4))
    assert same["presentation"]["ColumnStyleParams"]["n"]["digits"] == 4
    assert same["presentation"]["TitleStyleParams"]["text"] == "Model Performance"
    assert te.values_digest(same) == te.values_digest(table)
    cleared = te.Update(same, ColumnStyleParams=te.ColumnStyleParams("n", digits=None), TitleStyleParams=None)
    assert cleared["presentation"]["ColumnStyleParams"]["n"]["digits"] is None
    assert cleared["presentation"]["TitleStyleParams"] == {}
    assert te.values_digest(cleared) == te.values_digest(table)


def test_conditional_rules_reject_inferred_authority_and_missing_is_not_zero():
    with pytest.raises(te.TableError, match="CONDITIONAL_AUTHORITY"):
        te.ConditionalStyleParams("n", "significant", 0.05)
    with pytest.raises(te.TableError, match="THEME_UNKNOWN"):
        te.Table(frame(), theme="light")
    table = te.Table(
        frame(),
        ConditionalStyleParams=te.ConditionalStyleParams("n", "gt", 100, fill="#FF6E76"),
        ColumnStyleParams=te.ColumnStyleParams("n", digits=0),
    )
    html = te.Render(table)
    payload = grid_payload(html)
    assert '"n":["240",null]' in payload
    assert 'setAttribute("data-missing", "true")' in html and 'setAttribute("aria-label", "missing")' in html
    assert ">0<" not in payload
    assert "#100C2A" in html and "240" in html and "640px" in html and "prefers-reduced-motion" in html
    assert 'data-renderer="ag-grid-community"' in html and "width: max-content" in html
    assert "te-swatch" not in html and "te-palette" not in html
    ruled = te.Table(pl.DataFrame({"n": [10, 20]}), ConditionalStyleParams=te.ConditionalStyleParams("n", "gt", 15, fill="#FF6E76"))
    body = te.Render(ruled)
    assert grid_payload(body).count('{"color":null,"column":"n","fill":"#FF6E76","row":2}') == 1
    assert 'style="background:#FF6E76">20</td>' not in body


def test_title_size_reaches_the_rendered_css():
    table = te.Table(frame(), TitleStyleParams=te.TitleStyleParams(text="Model Performance", fontSize=22))
    assert "--te-title-size: 22px" in te.Render(table)
    assert "Model Performance" in te.Render(table)


def test_save_open_export_round_trip(tmp_path):
    table = te.Table(frame(), title="Kept", ColumnStyleParams=te.ColumnStyleParams("n", digits=0, header="Rows"), footnotes=["Supplied."])
    path = tmp_path / "table.json"
    te.Save(table, path)
    raw = path.read_bytes()
    assert raw.endswith(b"\n") and b"\r" not in raw
    opened = te.Open(path)
    assert opened["order"] == ["model", "n", "ok"]
    assert opened["columns"]["n"] == [240, None]
    assert te.values_digest(opened) == te.values_digest(table)
    assert te.Render(opened) == te.Render(table)
    csv_path = tmp_path / "rows.csv"
    te.Export(table, csv_path, format="csv")
    assert csv_path.read_text(encoding="utf-8").splitlines() == ["model,n,ok", "ridge,240,TRUE", "forest,,FALSE"]
    with pytest.raises(te.TableError, match="TABLE_CONTRACT"):
        te.Open(ROOT / "dev" / "fixtures" / "records.json")
    with pytest.raises(te.TableError, match="SAVE_DIRECTORY"):
        te.Save(table, tmp_path)


def test_theme_update_does_not_change_authoring_digest(tmp_path):
    table = te.Table(
        pl.DataFrame({"id": ["a1"], "amount": [0]}),
        theme="nocturne",
        Authoring=te.Authoring("observations", "id", ["id"], ["Clinic owner r1"], ["A zero is not missing."]),
    )
    original = te.portable_digest(te.authoring_document(table))
    styled = te.Update(table, theme="journal", ColumnStyleParams=te.ColumnStyleParams("amount", digits=1))
    assert te.portable_digest(te.authoring_document(styled)) == original
    assert te.values_digest(styled) == te.values_digest(table)
    assert styled["columns"]["amount"] == [0]
    with pytest.raises(te.TableError, match="AUTHORING_DATA"):
        te.Update(styled, data=pl.DataFrame({"id": ["a1"], "amount": [1]}))
    document = te.authoring_document(styled)
    document = te.command(document, expected_revision=0, operation_id="rows", rows=["id"])
    undone = te.command(document, expected_revision=1, operation_id="undo", action="undo")
    replaced = te.replace_authoring(styled, undone)
    assert te.portable_digest(te.authoring_document(replaced)) != original
    assert te.values_digest(replaced) == te.values_digest(table)
    te.Save(replaced, tmp_path / "authored.json")
    reopened = te.Open(tmp_path / "authored.json")
    assert te.portable_digest(te.authoring_document(reopened)) == te.portable_digest(te.authoring_document(replaced))


def test_suppressed_cells_stay_distinct_from_missing(tmp_path):
    table = te.Table(
        pl.DataFrame({"id": ["a1", "a2"], "amount": [5, 0]}),
        Authoring=te.Authoring("observations", "id", ["id"], ["Owner"], ["Supplied."]),
    )
    source = te.annotate_source(
        te.authoring_document(table)["sources"][0],
        suppressions=[{"field": "amount", "row_id": te.cell("a2"), "reason": "small cell"}],
    )
    document = te.authoring_document(table)
    document["sources"][0] = source
    te.validate(document)
    projected = te.project_authoring(te.replace_authoring(table, document))
    assert projected["columns"]["amount"] == [5, None]
    assert projected["suppressed"] == {"amount": [2]}
    assert te.values_digest(projected) != te.values_digest(table)
    html = te.Render(projected)
    payload = grid_payload(html)
    assert '"amount":["5","suppressed"]' in payload and '"suppressed":{"amount":[2]}' in payload
    assert 'setAttribute("data-suppressed", "true")' in html
    assert '"text":{"amount":["5","suppressed"]' in payload or '"amount":["5","suppressed"]' in payload.split('"sort"')[0]
    csv_path = tmp_path / "suppressed.csv"
    te.Export(projected, csv_path, format="csv")
    assert csv_path.read_text(encoding="utf-8").splitlines()[2] == "a2,"


def test_derived_theme_does_not_mutate_the_builtin():
    derived = te.ThemeParams("room", extends="nocturne", TextStyleParams=te.TextStyleParams(fontSize=16))
    assert te.theme_tokens("nocturne")["font_size"] == 14
    assert te.theme_tokens(derived)["font_size"] == 16
    assert te.theme_tokens(derived)["background"] == "#100C2A"
    parent = te.ThemeParams("nocturne")
    assert parent["extends"] is None and parent["styles"] == []


def test_currency_grouping_and_percent_are_explicit():
    table = te.Table(
        pl.DataFrame({"amount": [1250.5], "share": [0.125]}),
        ColumnStyleParams=te.ColumnStyleParams(
            column=["amount", "share"],
            currency={"amount": "USD"},
            digits={"amount": 2, "share": 1},
            grouping={"amount": True},
            percent={"share": True},
        ),
    )
    html = te.Render(table)
    assert "$1,250.50" in html and "12.5%" in html
    with pytest.raises(te.TableError, match="CURRENCY_UNKNOWN"):
        te.ColumnStyleParams("amount", currency="yen")


def test_integer_archive_digest_is_stable_and_style_updates_reuse_it():
    table = te.Table(
        pl.DataFrame({"model": ["ridge", "forest"], "n": [240, None]}),
        title="Model Performance",
        ColumnStyleParams=te.ColumnStyleParams("n", digits=0, header="Rows"),
        footnotes=["Supplied."],
    )
    assert te.values_digest(table) == "afc86eb084903fecfca25b02b7c8783e43f0341d17641ada160658df769bc72a"
    assert te.values_digest(te.Update(table, theme="studio")) == te.values_digest(table)
    changed = te.Update(table, data=pl.DataFrame({"model": ["ridge", "forest"], "n": [241, None]}))
    assert te.values_digest(changed) != te.values_digest(table)


def test_unstyled_numbers_follow_the_plain_contract():
    table = te.Table(pl.DataFrame({"v": [1.0, 1.2, 1e-7, 1e-4, 1e12, 1234.0, -1000000.25, 0.0]}))
    html = te.Render(table)
    payload = grid_payload(html)
    assert '"v":["1","1.2","1e-07","0.0001","1e+12","1234","-1000000.25","0"]' in payload
    assert '"1.0"' not in payload


def test_gallery_index_and_scientific_page_share_one_line_ending(tmp_path):
    output = tmp_path / "gallery"
    te.presentation_gallery(output)
    index = (output / "index.html").read_bytes()
    assert index.endswith(b"</html>\n") and b"\r" not in index
    scientific = (output / "families" / "scientific.html").read_text(encoding="utf-8")
    scientific_payload = grid_payload(scientific)
    assert '"estimate":["1.20 (1.00, 1.40)",null]' in scientific_payload
    assert '"lower":["1.00","0.40"]' in scientific_payload and '"upper":["1.40","0.90"]' in scientific_payload
    assert '"1.0"' not in scientific_payload
    assert scientific.endswith("</html>\n") and "\r" not in scientific
    nocturne = (output / "theme-nocturne.html").read_text(encoding="utf-8")
    assert "list-style: none" in nocturne and "<sup>1</sup>" in nocturne
    assert "Series colors for nocturne" in nocturne and "#4992FF" in nocturne
    assert "te-swatch" not in nocturne and "te-swatch" not in scientific
    financial = (output / "families" / "financial.html").read_text(encoding="utf-8")
    assert "$1,250.50" in financial and "te-palette" not in financial and "te-swatch" not in financial


def test_table_styles_stay_beside_the_governed_presentation(tmp_path):
    table = te.Table(
        pl.DataFrame({"id": ["a1"], "amount": [1.25]}),
        theme="nocturne",
        TitleStyleParams=te.TitleStyleParams(text="Shown", fontSize=22),
        ColumnStyleParams=te.ColumnStyleParams("amount", digits=2),
        Authoring=te.Authoring("observations", "id", ["id"], ["Owner"], ["Supplied."]),
    )
    before = te.portable_digest(te.authoring_document(table))
    styled = te.Update(table, theme="journal", ColumnStyleParams=te.ColumnStyleParams("amount", digits=3))
    document = te.authoring_document(styled)
    assert te.portable_digest(document) == before
    assert document["layout"]["presentation"] == {}
    assert document["revision"] == 0
    assert 'data-theme="journal"' in te.Render(styled) and "1.250" in te.Render(styled)
    governed = te.style_table(document, expected_revision=0, operation_id="governed-style", theme="dark", title="Governed title")
    assert governed["revision"] == 1
    assert governed["layout"]["presentation"]["theme"] == "dark"
    assert governed["layout"]["presentation"]["title"] == "Governed title"
    replaced = te.replace_authoring(styled, governed)
    assert replaced["presentation"]["theme"]["name"] == "journal"
    assert replaced["presentation"]["ColumnStyleParams"]["amount"]["digits"] == 3
    assert replaced["presentation"] is not governed["layout"]["presentation"]
    rendered = te.Render(replaced)
    assert 'data-theme="journal"' in rendered and "Governed title" not in rendered and "1.250" in rendered
    projected = te.project_authoring(replaced)
    assert projected["presentation"]["ColumnStyleParams"]["amount"]["digits"] == 3
    assert te.authoring_document(projected)["layout"]["presentation"]["title"] == "Governed title"
    assert te.portable_digest(te.authoring_document(projected)) == te.portable_digest(governed)
    archive = tmp_path / "both.json"
    te.Save(projected, archive)
    opened = te.Open(archive)
    assert opened["presentation"]["theme"]["name"] == "journal"
    assert opened["authoring"]["layout"]["presentation"]["theme"] == "dark"
    assert te.Render(opened) == te.Render(projected)
    doc_path = tmp_path / "document.json"
    te.save_document(te.authoring_document(projected), doc_path)
    stored = doc_path.read_text(encoding="utf-8")
    assert "journal" not in stored and '"theme":"dark"' in stored
    assert 'data-theme="journal"' in te.Render(projected)


def test_headers_intervals_missing_and_hierarchy_are_visible():
    with pytest.raises(te.TableError, match="HEADER_GROUP"):
        te.ColumnStyleParams("amount", group="")
    with pytest.raises(te.TableError, match="HEADER_GROUP"):
        te.ColumnStyleParams("amount", group=1)
    shown = te.Table(
        pl.DataFrame({
            "region": ["North", "South"],
            "estimate": [1.2, None],
            "lower": [1.0, 0.4],
            "upper": [1.4, 0.9],
            "amount": [1250.5, None],
        }),
        title="Comparison",
        subtitle="The same supplied rows in every theme.",
        caption="Standard comparison",
        UncertaintyStyleParams=te.UncertaintyStyleParams("estimate", "lower", "upper", digits=2),
        ColumnStyleParams=te.ColumnStyleParams(
            column=["region", "estimate", "lower", "upper", "amount"],
            header=["Region", "Estimate", "Lower", "Upper", "Amount"],
            group={"region": "Place", "estimate": "Uncertainty", "lower": "Uncertainty", "upper": "Uncertainty"},
            currency={"amount": "USD"},
            digits={"amount": 2},
            grouping={"amount": True},
        ),
        HeaderStyleParams=te.HeaderStyleParams("amount", align="left"),
        HierarchyStyleParams=te.HierarchyStyleParams("lower"),
    )
    html = te.Render(shown)
    shown_payload = grid_payload(html)
    assert '{"label":"Uncertainty","level":0,"span":3,"start":1}' in shown_payload
    assert '"header":"Estimate"' in shown_payload and '"header":"Amount"' in shown_payload
    assert '"headerAlign":"left"' in shown_payload and ".te-head-4{text-align:left}" in html
    assert '"1.20 (1.00, 1.40)"' in shown_payload
    assert '"lower":["1.00","0.40"]' in shown_payload and '"upper":["1.40","0.90"]' in shown_payload
    assert '"estimate":["1.20 (1.00, 1.40)",null]' in shown_payload
    assert 'setAttribute("data-missing", "true")' in html and 'setAttribute("aria-label", "missing")' in html
    assert ">missing<" not in html
    assert "letter-spacing: -0.015em" in html and "th.te-numeric" in html
    assert "border-bottom: 2px solid var(--te-foreground)" in html
    assert "white-space: nowrap" in html
    assert "border-bottom: 1px solid var(--te-emphasis)" in html
    assert "border-top: 3px solid var(--te-emphasis)" in html
    assert "overflow-wrap: break-word" in html
    assert ".te-mark { display: inline-block;" in html
    assert 'td.te-missing::after { content: ""; display: inline-block; width: 1em;' in html
    tree = te.Table(
        pl.DataFrame({"name": ["All", "North"], "depth": [0, 1], "n": [10, 4]}),
        HierarchyStyleParams=te.HierarchyStyleParams("depth"),
    )
    nested = te.Render(tree)
    assert "padding-left:12px" in nested
    assert "padding-left:32px" in nested and "box-shadow:inset 3px 0 0 var(--te-emphasis)" in nested
    ruled = te.Table(pl.DataFrame({"n": [10, 20]}), ConditionalStyleParams=te.ConditionalStyleParams("n", "gt", 15, fill="#FF6E76"))
    assert grid_payload(te.Render(ruled)).count('{"color":null,"column":"n","fill":"#FF6E76","row":2}') == 1
    journal = te.Render(te.Table(pl.DataFrame({"n": [1]}), theme="journal", title="Journal"))
    assert "letter-spacing: 0;" in journal
    assert "letter-spacing: -0.015em" not in journal


def test_admitted_table_ignores_caller_mutation(tmp_path):
    import datetime
    import gc

    import numpy as np
    import pyarrow as pa

    amount = np.array([1, 2], dtype=np.int64)
    score = np.array([1.5, 2.5], dtype=np.float64)
    frame = pl.DataFrame({"id": ["a", "b"], "amount": amount, "score": score})
    table = te.Table(frame, title="Kept")
    html = te.Render(table)
    digest = te.values_digest(table)
    amount[0] = 50
    score[0] = 99.0
    frame.replace_column(1, pl.Series("amount", [9, 9]))
    frame[0, "id"] = "z"
    frame.extend(pl.DataFrame({"id": ["c"], "amount": [3], "score": [3.5]}))
    assert table["columns"]["id"] == ["a", "b"]
    assert table["columns"]["amount"] == [1, 2]
    assert table["columns"]["score"] == [1.5, 2.5]
    assert table["order"] == ["id", "amount", "score"]
    assert te.Render(table) == html
    assert te.values_digest(table) == digest
    assert ">50<" not in grid_payload(html) and ">99<" not in grid_payload(html)
    styled = te.Update(table, title="Styled")
    assert te.values_digest(styled) == digest
    assert styled["columns"] == table["columns"]
    assert styled.get("native") is table.get("native")
    styled_html = te.Render(styled)
    assert ">Styled<" in styled_html and '"id":["a","b"]' in grid_payload(styled_html) and ">50<" not in grid_payload(styled_html)
    replaced = te.Update(table, data=pl.DataFrame({"id": ["q"], "amount": [8], "score": [3.0]}))
    assert '"id":["q"]' in grid_payload(te.Render(replaced))
    assert te.Render(table) == html
    assert te.values_digest(replaced) != digest
    path = tmp_path / "owned.json"
    te.Save(table, path)
    opened = te.Open(path)
    assert opened.get("native") is None
    assert te.Render(opened) == te.Render(table)
    assert te.values_digest(opened) == digest
    csv_path = tmp_path / "owned.csv"
    te.Export(table, csv_path, format="csv")
    assert csv_path.read_text(encoding="utf-8").splitlines() == ["id,amount,score", "a,1,1.5", "b,2,2.5"]
    raw = np.array([4, 5], dtype=np.int64)
    arrow_frame = pl.from_arrow(pa.table({"n": pa.array(raw), "s": pa.array(["p", "q"])}))
    from_arrow = te.Table(arrow_frame)
    raw[0] = 70
    arrow_frame = arrow_frame.select(["s", "n"])
    assert from_arrow["columns"]["n"] == [4, 5]
    arrow_html = te.Render(from_arrow)
    assert ">70<" not in arrow_html and '"n":["4","5"]' in grid_payload(arrow_html)
    shared = np.array([1, 2], dtype=np.int64)
    source = pl.DataFrame({"id": ["a", "b"], "n": shared})
    one = te.Table(source)
    two = te.Table(source)
    shared[0] = 9
    source.replace_column(0, pl.Series("id", ["z", "y"]))
    assert te.Render(one) == te.Render(two)
    one_payload = grid_payload(te.Render(one))
    assert one["columns"]["n"] == [1, 2] and ">9<" not in one_payload and '"id":["a","b"]' in one_payload
    te.Save(one, tmp_path / "fast.json")
    assert te.Render(te.Open(tmp_path / "fast.json")) == te.Render(one)
    del source, shared, frame, amount, score
    gc.collect()
    assert te.Render(table) == html
    assert te.Render(one) == te.Render(two)
    ruled_raw = np.array([1.0, 20.0], dtype=np.float64)
    ruled = te.Table(
        pl.DataFrame({"n": ruled_raw}),
        ConditionalStyleParams=te.ConditionalStyleParams("n", "gt", 15, fill="#FF6E76"),
    )
    ruled_html = te.Render(ruled)
    ruled_raw[1] = 0.0
    assert te.Render(ruled) == ruled_html
    assert grid_payload(ruled_html).count('{"color":null,"column":"n","fill":"#FF6E76","row":2}') == 1
    typed = te.Table(pl.DataFrame({
        "d": [datetime.date(2020, 1, 2), None],
        "t": [datetime.datetime(2024, 1, 2, 3, 4, 5), None],
        "c": pl.Series(["aa", "bb"]).cast(pl.Categorical),
        "f": pl.Series([1.25, None], dtype=pl.Float32),
    }))
    typed_html = te.Render(typed)
    typed_payload = grid_payload(typed_html)
    assert '"2020-01-02"' in typed_payload
    assert "2024-01-02T03:04:05" in typed_payload
    assert '"aa"' in typed_payload and '"1.25"' in typed_payload
    te.Save(typed, tmp_path / "typed.json")
    assert te.Render(te.Open(tmp_path / "typed.json")) == typed_html


def test_binary64_identity_and_integer_range(tmp_path):
    import struct

    amount = pl.Series("amount", [0, 1.2, 1e-7, 1e-4, 1e12, -1000000.25, None], dtype=pl.Float64)
    locked = te.Table(pl.DataFrame({"amount": amount}))
    assert te.values_digest(locked) == "08054bbea0875bbc86c1c36e7dd2ded455d6d048074d01fb342254a82a65650b"
    neighbor = 1 + 2**-52
    near = 0.1 + 0.2
    wide = float(2**53)
    wider = float(2**53 + 2)
    assert te.values_digest(te.Table(pl.DataFrame({"amount": pl.Series([1.0], dtype=pl.Float64)}))) != te.values_digest(
        te.Table(pl.DataFrame({"amount": pl.Series([neighbor], dtype=pl.Float64)}))
    )
    assert te.values_digest(te.Table(pl.DataFrame({"amount": pl.Series([near], dtype=pl.Float64)}))) != te.values_digest(
        te.Table(pl.DataFrame({"amount": pl.Series([0.3], dtype=pl.Float64)}))
    )
    assert te.values_digest(te.Table(pl.DataFrame({"amount": pl.Series([wide], dtype=pl.Float64)}))) != te.values_digest(
        te.Table(pl.DataFrame({"amount": pl.Series([wider], dtype=pl.Float64)}))
    )
    frame = pl.DataFrame({
        "amount": pl.Series([1.0, neighbor, near, 0.3, wide, wider, -0.0], dtype=pl.Float64),
    })
    table = te.Table(frame)
    path = tmp_path / "doubles.json"
    te.Save(table, path)
    raw = path.read_text(encoding="utf-8")
    assert "1.0000000000000002" in raw and "-0.0" in raw
    opened = te.Open(path)
    pairs = list(zip(table["columns"]["amount"], opened["columns"]["amount"]))
    assert all(struct.pack("<d", left) == struct.pack("<d", right) for left, right in pairs)
    assert te.values_digest(opened) == te.values_digest(table)
    huge = te.Table(pl.DataFrame({"n": [1, 2**53 + 1, -(2**63)]}))
    assert huge["columns"]["n"][1] == 2**53 + 1
    te.Save(huge, tmp_path / "ints.json")
    text = (tmp_path / "ints.json").read_text(encoding="utf-8")
    assert '"9007199254740993"' in text and '"-9223372036854775808"' in text
    restored = te.Open(tmp_path / "ints.json")
    assert restored["columns"]["n"] == [1, 2**53 + 1, -(2**63)]
    assert "9007199254740993" in te.Render(huge)
    with pytest.raises(te.TableError, match="INTEGER_RANGE"):
        te.Render(te.Update(huge, ColumnStyleParams=te.ColumnStyleParams("n", percent=True)))


def test_timestamps_keep_fractions_and_offsets(tmp_path):
    import datetime as dt

    early = dt.datetime(2020, 1, 1, 0, 0, 0, 1000, tzinfo=dt.timezone.utc)
    later = dt.datetime(2020, 1, 1, 0, 0, 0, 2000, tzinfo=dt.timezone.utc)
    table = te.Table(pl.DataFrame({"when": [early, later]}))
    assert table["columns"]["when"][0] != table["columns"]["when"][1]
    assert "T00:00:00.001000+00:00" in table["columns"]["when"][0]
    assert "-07:00" not in table["columns"]["when"][0]
    naive = te.Table(pl.DataFrame({"when": [dt.datetime(2024, 1, 2, 3, 4, 5)]}))
    assert naive["columns"]["when"][0] == "2024-01-02T03:04:05"
    te.Save(table, tmp_path / "when.json")
    opened = te.Open(tmp_path / "when.json")
    assert opened["columns"]["when"] == table["columns"]["when"]
    assert table["columns"]["when"][0] in te.Render(table)
    assert te.values_digest(te.Table(pl.DataFrame({"when": [early]}))) != te.values_digest(te.Table(pl.DataFrame({"when": [later]})))


def test_native_snapshot_and_portable_body_render_the_same_text(tmp_path):
    import numpy as np

    hostile = "caf\u00e9 \u2603 " + ("long " * 30) + "<script>alert(1)</script> & \"quote\" 'apos'"
    fast = te.Table(
        pl.DataFrame({
            "label": [hostile, "ok", None],
            "n": np.array([1, 0, -2], dtype=np.int64),
        }),
        title="A <title>",
        footnotes=["See <script> and caf\u00e9."],
    )
    direct = te.Render(fast)
    te.Save(fast, tmp_path / "fast-body.json")
    opened = te.Open(tmp_path / "fast-body.json")
    assert opened.get("native") is None
    assert te.Render(opened) == direct
    bare = dict(fast)
    bare.pop("native")
    assert te.Render(bare) == direct
    body = grid_payload(direct)
    assert "<script>" not in body
    assert "\\u003cscript>alert(1)\\u003c/script>" in body
    assert "&" in body and '\\"quote\\"' in body
    assert "caf\u00e9 \u2603" in body
    assert ',"ok",null]' in body
    assert 'setAttribute("data-missing", "true")' in direct
    assert "&lt;title&gt;" in direct
    assert "See &lt;script&gt;" in direct
    complex_table = te.Table(
        pl.DataFrame({
            "label": [hostile, "ok"],
            "n": [10, 1],
            "x": pl.Series([1.25, None], dtype=pl.Float32),
        }),
        HeaderPathParams=te.HeaderPathParams(["label", "n", "x"], ["Group <g>", "Inner"]),
        CellStyleParams=te.CellStyleParams(1, "label", note="note <b>"),
        ConditionalStyleParams=te.ConditionalStyleParams("n", "gt", 5, fill="#FF6E76"),
        footnotes=["Foot <note>"],
    )
    complex_html = te.Render(complex_table)
    te.Save(complex_table, tmp_path / "complex-body.json")
    assert te.Render(te.Open(tmp_path / "complex-body.json")) == complex_html
    without_native = dict(complex_table)
    without_native.pop("native")
    assert te.Render(without_native) == complex_html
    complex_body = grid_payload(complex_html)
    assert "<script>" not in complex_body
    assert "\\u003cscript>alert(1)\\u003c/script>" in complex_body
    assert "note \\u003cb>" in complex_body
    assert "Group \\u003cg>" in complex_body
    assert '{"color":null,"column":"n","fill":"#FF6E76","row":1}' in complex_body
    assert '"x":["1.25",null]' in complex_body
    assert "Foot &lt;note&gt;" in complex_html
