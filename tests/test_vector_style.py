"""Vectorized column configuration: one constructor, named or positional targets."""
import inspect
import os
import sys
from pathlib import Path

import polars as pl
import pytest

import tableengine as te


def grid_payload(html):
    marker = 'id="te-grid-payload">'
    start = html.index(marker) + len(marker)
    return html[start:html.index("</script>", start)]


def frame():
    return pl.DataFrame({"visits": [1280, None], "rate": [0.184, 0.091], "revenue": [19.5, None]})


def style_of(table, column):
    return table["presentation"]["ColumnStyleParams"][column]


def test_signatures_expose_the_constructor_that_the_parameter_names():
    table = inspect.signature(te.Table)
    update = inspect.signature(te.Update)
    assert "ColumnStyleParams" in table.parameters and "HeaderPathParams" in table.parameters
    assert "ColumnStyleParams" in update.parameters and "HeaderPathParams" in update.parameters
    assert list(inspect.signature(te.ColumnStyleParams).parameters) == [
        "column", "digits", "percent", "scientific", "date", "grouping", "width",
        "minWidth", "maxWidth", "align", "header", "fontFamily", "fontSize", "color",
        "currency", "group", "groupShow",
    ]
    assert list(inspect.signature(te.HeaderPathParams).parameters) == ["column", "level"]
    for name in ("ColumnStyleParams", "HeaderPathParams", "HeaderStyleParams", "CellStyleParams", "ConditionalStyleParams"):
        assert name in te.__all__
        assert "kwargs" not in inspect.signature(getattr(te, name)).parameters
    assert "HeaderPathParams" in te.engine_capabilities()["discoverability"]


def test_jedi_completes_column_style_from_the_table_call():
    jedi = pytest.importorskip("jedi")
    # Jedi completes in a fresh interpreter. A sys.path insert in this process
    # is invisible there; PYTHONPATH is how an IDE sees the installed package.
    install = str(Path(te.__file__).resolve().parents[1])
    previous = os.environ.get("PYTHONPATH")
    os.environ["PYTHONPATH"] = install
    try:
        # safe=False: jedi only whitelists interpreters it discovers itself, and
        # 0.19.2 does not discover 3.14. This is the interpreter under test.
        environment = jedi.create_environment(sys.executable, safe=False)

        def parameters(source, prefix):
            items = jedi.Script(source, environment=environment).complete(2, len(prefix))
            return {item.name.rstrip("=") for item in items if item.type == "param"}

        offered = parameters("import tableengine as te\nte.Table(data, ", "te.Table(data, ")
        assert {"theme", "ThemeParams", "ChromeParams", "ColumnStyleParams", "HeaderPathParams", "FootnoteStyleParams", "AnnotationStyleParams", "ConditionalStyleParams"} <= offered
        nested = parameters("import tableengine as te\nte.ColumnStyleParams(", "te.ColumnStyleParams(")
        assert {"column", "digits", "percent", "currency", "group"} <= nested
        notes = parameters("import tableengine as te\nte.FootnoteStyleParams(", "te.FootnoteStyleParams(")
        assert {"text", "marker"} <= notes
    finally:
        if previous is None:
            os.environ.pop("PYTHONPATH", None)
        else:
            os.environ["PYTHONPATH"] = previous


def test_scalar_positional_and_named_values_map_independently():
    table = te.Table(
        frame(),
        ColumnStyleParams=te.ColumnStyleParams(
            column=["visits", "rate", "revenue"],
            digits=[0, 3, 2],
            percent={"rate": True},
            currency={"revenue": "USD"},
            fontSize=14,
        ),
    )
    assert style_of(table, "visits") == {"column": "visits", "digits": 0, "fontSize": 14}
    assert style_of(table, "rate")["digits"] == 3 and style_of(table, "rate")["percent"] is True
    assert style_of(table, "revenue")["currency"] == "USD" and style_of(table, "revenue")["digits"] == 2
    assert "percent" not in style_of(table, "visits") and "currency" not in style_of(table, "rate")
    broadcast = te.ColumnStyleParams(column=["visits", "rate", "revenue"], digits=2)
    assert [item["digits"] for item in broadcast["assignments"]] == [2, 2, 2]
    positional = te.ColumnStyleParams(column=["visits", "rate"], header=["Visits", "Rate"])
    assert [item["header"] for item in positional["assignments"]] == ["Visits", "Rate"]
    assert [item["digits"] for item in te.ColumnStyleParams(column="visits", digits=[2])["assignments"]] == [2]
    html = te.Render(table)
    assert "1,280" not in html and "1280" in html and "18.400%" in html and "$19.50" in html


def test_bad_vectors_are_refused_and_lists_of_constructors_are_refused():
    columns = ["visits", "rate", "revenue"]
    with pytest.raises(te.TableError, match="TARGET_LENGTH"):
        te.ColumnStyleParams(column=columns, digits=[0, 3])
    with pytest.raises(te.TableError, match="TARGET_LENGTH"):
        te.ColumnStyleParams(column=["visits", "rate"], digits=[2])
    with pytest.raises(te.TableError, match="TARGET_UNKNOWN"):
        te.ColumnStyleParams(column=columns, digits={"missing": 1})
    with pytest.raises(te.TableError, match="TARGET_DUPLICATE"):
        te.ColumnStyleParams(column=["visits", "visits"], digits=0)
    with pytest.raises(te.TableError, match="TARGET_VALUE"):
        te.ColumnStyleParams(column=columns, digits=object())
    with pytest.raises(te.TableError, match="DIGITS"):
        te.ColumnStyleParams(column="visits", digits=True)
    with pytest.raises(te.TableError, match="STYLE_OBJECT"):
        te.Table(frame(), ColumnStyleParams=[te.ColumnStyleParams("visits", digits=0), te.ColumnStyleParams("rate", digits=3)])
    with pytest.raises(te.TableError, match="HIERARCHY_COLUMN"):
        te.HierarchyStyleParams(["visits", "rate"])
    with pytest.raises(te.TableError, match="COLUMN_UNKNOWN"):
        te.Table(frame(), ColumnStyleParams=te.ColumnStyleParams("missing", digits=1))


def test_successive_updates_match_one_vector_and_keep_the_value_digest(tmp_path):
    vector = te.Table(
        frame(),
        title="Clinic",
        ColumnStyleParams=te.ColumnStyleParams(
            column=["visits", "rate", "revenue"],
            digits=[0, 3, 2],
            percent={"rate": True},
            currency={"revenue": "USD"},
        ),
    )
    stepped = te.Table(frame(), title="Clinic")
    stepped = te.Update(stepped, ColumnStyleParams=te.ColumnStyleParams(column="visits", digits=0))
    stepped = te.Update(stepped, ColumnStyleParams=te.ColumnStyleParams(column="rate", digits=3, percent=True))
    stepped = te.Update(stepped, ColumnStyleParams=te.ColumnStyleParams(column="revenue", digits=2, currency="USD"))
    assert stepped["presentation"]["ColumnStyleParams"] == vector["presentation"]["ColumnStyleParams"]
    digest = te.values_digest(vector)
    colored = te.Update(
        vector,
        ColumnStyleParams=te.ColumnStyleParams(column=["visits", "rate", "revenue"], color={"rate": "#2563EB"}),
    )
    assert te.values_digest(colored) == digest
    assert colored["columns"] is vector["columns"]
    assert style_of(colored, "rate")["digits"] == 3 and style_of(colored, "rate")["percent"] is True
    assert style_of(colored, "rate")["color"] == "#2563EB"
    assert "color" not in style_of(colored, "visits") and "color" not in vector["presentation"]["ColumnStyleParams"]["rate"]
    cleared = te.Update(colored, ColumnStyleParams=te.ColumnStyleParams(column="rate", digits=None))
    assert style_of(cleared, "rate")["digits"] is None and style_of(cleared, "rate")["percent"] is True
    reordered = te.Update(
        colored,
        data=pl.DataFrame({"revenue": [19.5, None], "visits": [1280, None], "rate": [0.184, 0.091]}),
    )
    assert reordered["order"] == ["revenue", "visits", "rate"]
    assert style_of(reordered, "visits")["digits"] == 0 and style_of(reordered, "revenue")["currency"] == "USD"
    info = te.Inspect(colored)
    assert info["theme"] == "nocturne" and info["contrast_body"] >= 4.5
    path = tmp_path / "columns.json"
    te.Save(colored, path)
    opened = te.Open(path)
    assert te.Render(opened) == te.Render(colored)
    assert te.values_digest(opened) == digest
    csv_path = tmp_path / "columns.csv"
    te.Export(colored, csv_path, format="csv")
    assert csv_path.read_text(encoding="utf-8").splitlines()[1] == "1280,0.184,19.5"
    te.Export(colored, tmp_path / "columns.html")


def test_header_path_is_one_hierarchy_and_group_is_one_label_per_column(tmp_path):
    shared = te.Table(frame(), HeaderPathParams=te.HeaderPathParams(column=["visits", "rate"], level=["Activity", "Volume"]))
    html = te.Render(shared)
    shared_payload = grid_payload(html)
    assert shared_payload.count('{"label":"Activity","level":0,"span":2,"start":0}') == 1
    assert shared_payload.count('{"label":"Volume","level":1,"span":2,"start":0}') == 1
    assert style_of(shared, "visits")["header_path"] == ["Activity", "Volume"]
    assert "revenue" not in shared["presentation"]["ColumnStyleParams"]
    labels = te.Table(frame(), ColumnStyleParams=te.ColumnStyleParams(column=["visits", "rate"], group=["Activity", "Volume"]))
    labeled = te.Render(labels)
    labeled_payload = grid_payload(labeled)
    assert '{"label":"Activity","level":0,"span":1,"start":0}' in labeled_payload
    assert '{"label":"Volume","level":0,"span":1,"start":1}' in labeled_payload
    assert '{"label":"Activity","level":0,"span":2,"start":0}' not in labeled_payload
    assert style_of(labels, "visits").get("header_path") is None
    split = te.Table(
        frame(),
        HeaderPathParams=te.HeaderPathParams(
            column=["visits", "rate"],
            level=[["Activity", "Volume"], ["Activity", "Value"]],
        ),
    )
    split_html = te.Render(split)
    split_payload = grid_payload(split_html)
    assert '{"label":"Activity","level":0,"span":2,"start":0}' in split_payload
    assert '{"label":"Volume","level":1,"span":1,"start":0}' in split_payload
    assert '{"label":"Value","level":1,"span":1,"start":1}' in split_payload
    assert '{"label":"Volume","level":1,"span":2,"start":0}' not in split_payload
    with pytest.raises(te.TableError, match="HEADER_GROUP"):
        te.HeaderPathParams(column=["visits", "rate"], level=["Activity", ""])
    with pytest.raises(te.TableError, match="TARGET_LENGTH"):
        te.HeaderPathParams(column=["visits", "rate"], level=[["Activity"]])
    replaced = te.Update(shared, ColumnStyleParams=te.ColumnStyleParams(column="visits", group="Place"))
    assert style_of(replaced, "visits")["group"] == "Place"
    assert style_of(replaced, "visits").get("header_path") is None
    assert style_of(replaced, "rate")["header_path"] == ["Activity", "Volume"]
    cleared = te.Update(shared, HeaderPathParams=None)
    assert cleared["presentation"]["ColumnStyleParams"]["visits"].get("group") is None
    assert cleared["presentation"]["ColumnStyleParams"]["rate"].get("header_path") is None
    path = tmp_path / "headers.json"
    te.Save(shared, path)
    assert te.Render(te.Open(path)) == html
    room = te.ThemeParams("room", extends="nocturne", TitleStyleParams=te.TitleStyleParams(fontSize=22))
    assert "--te-title-size: 22px" in te.Render(te.Table(frame(), ThemeParams=room, title="Clinic"))


def test_header_cell_and_conditional_targets_follow_the_same_rules():
    headers = te.Table(
        frame(),
        HeaderStyleParams=te.HeaderStyleParams(column=["visits", "rate"], align={"rate": "left"}, fill="#111111"),
    )
    assert headers["presentation"]["HeaderStyleParams"]["rate"]["align"] == "left"
    assert headers["presentation"]["HeaderStyleParams"]["rate"]["fill"] == "#111111"
    assert headers["presentation"]["HeaderStyleParams"]["visits"]["fill"] == "#111111"
    assert "align" not in headers["presentation"]["HeaderStyleParams"]["visits"]
    assert headers["presentation"]["HeaderStyleParams"]["*"].get("fill") is None
    starred = te.Table(frame(), HeaderStyleParams=te.HeaderStyleParams(align="left"))
    assert starred["presentation"]["HeaderStyleParams"]["*"]["align"] == "left"
    cells = te.Table(
        frame(),
        CellStyleParams=te.CellStyleParams(1, ["visits", "rate"], note={"visits": "Primary"}, fill={"rate": "#2563EB"}),
    )
    assert cells["presentation"]["CellStyleParams"]["1:visits"]["note"] == "Primary"
    assert "fill" not in cells["presentation"]["CellStyleParams"]["1:visits"]
    assert cells["presentation"]["CellStyleParams"]["1:rate"]["fill"] == "#2563EB"
    paired = te.CellStyleParams([1, 2], ["visits", "rate"], fill=["#111111", "#222222"])
    assert [(item["row"], item["column"], item["fill"]) for item in paired["assignments"]] == [
        (1, "visits", "#111111"), (2, "rate", "#222222"),
    ]
    with pytest.raises(te.TableError, match="TARGET_LENGTH"):
        te.CellStyleParams([1, 2], ["visits", "rate", "revenue"], fill="#111111")
    with pytest.raises(te.TableError, match="TARGET_LENGTH"):
        te.CellStyleParams([1, 2], "visits", fill=["#111111"])
    rules = te.Table(
        frame(),
        ConditionalStyleParams=te.ConditionalStyleParams(
            ["visits", "rate"], "gt", {"rate": 0.1}, fill="#FF6E76",
        ),
    )
    assert [rule["column"] for rule in rules["presentation"]["ConditionalStyleParams"]] == ["rate"]
    interval = te.ConditionalStyleParams(["visits", "rate"], "between", [0, 1])
    assert interval["assignments"][0]["value"] == [0, 1]
    assert interval["assignments"][1]["value"] == [0, 1]
    with pytest.raises(te.TableError, match="TARGET_NAMES"):
        te.ConditionalStyleParams(["visits", "rate"], "between", {"rate": [0, 1]})
    noted = te.Table(frame(), FootnoteStyleParams=te.FootnoteStyleParams(["Supplied.", "Second."], marker=[None, "a"]))
    assert [note["text"] for note in noted["presentation"]["FootnoteStyleParams"]] == ["Supplied.", "Second."]
    assert noted["presentation"]["FootnoteStyleParams"][0]["marker"] == "1"
    assert noted["presentation"]["FootnoteStyleParams"][0]["marker_supplied"] is False
    assert noted["presentation"]["FootnoteStyleParams"][1]["marker"] == "a"
    assert noted["presentation"]["FootnoteStyleParams"][1]["marker_supplied"] is True
    with pytest.raises(te.TableError, match="TARGET_LENGTH"):
        te.FootnoteStyleParams(["Supplied.", "Second."], marker=["a"])
    with pytest.raises(te.TableError, match="TARGET_LENGTH"):
        te.FootnoteStyleParams(["Supplied.", "Second."], marker="a")
    with pytest.raises(te.TableError, match="TARGET_DUPLICATE"):
        te.Table(frame(), FootnoteStyleParams=te.FootnoteStyleParams(["Supplied.", "Second."], marker=["a", "a"]))
    with pytest.raises(te.TableError, match="STYLE_OBJECT"):
        te.Table(frame(), FootnoteStyleParams=[te.FootnoteStyleParams("Supplied."), te.FootnoteStyleParams("Second.")])
    annotated = te.Table(
        frame(),
        AnnotationStyleParams=te.AnnotationStyleParams(["Supplied interval.", "Caller threshold."], column=[None, "rate"]),
    )
    assert [note["text"] for note in annotated["presentation"]["AnnotationStyleParams"]] == ["Supplied interval.", "Caller threshold."]
    assert "column" not in annotated["presentation"]["AnnotationStyleParams"][0]
    assert annotated["presentation"]["AnnotationStyleParams"][1]["column"] == "rate"
    added = te.Update(annotated, AnnotationStyleParams=te.AnnotationStyleParams("Kept."))
    assert len(added["presentation"]["AnnotationStyleParams"]) == 3
    assert added["presentation"]["AnnotationStyleParams"][0]["text"] == "Supplied interval."
    with pytest.raises(te.TableError, match="STYLE_OBJECT"):
        te.Table(frame(), AnnotationStyleParams=[te.AnnotationStyleParams("Supplied.")])
    with pytest.raises(te.TableError, match="COLUMN_UNKNOWN"):
        te.Table(frame(), AnnotationStyleParams=te.AnnotationStyleParams("Missing.", column="absent"))

def test_column_vector_preserves_sparse_clears_and_order():
    names = ["v" + str(i) for i in range(300)]
    styles = te.ColumnStyleParams(column=names, digits=2, width={"v299": 96, "v0": None})
    rows = styles["assignments"]
    assert [row["column"] for row in rows] == names
    assert rows[0]["width"] is None and rows[-1]["width"] == 96
    assert all(row["digits"] == 2 for row in rows)
    assert all("width" not in row for row in rows[1:-1])
