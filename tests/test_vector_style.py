"""Vectorized column configuration: one constructor, named or positional targets."""
import inspect
import os
import sys
from pathlib import Path

import polars as pl
import pytest

import tableengine as te


def frame():
    return pl.DataFrame({"visits": [1280, None], "rate": [0.184, 0.091], "revenue": [19.5, None]})


def style_of(table, column):
    return table["presentation"]["ColumnStyle"][column]


def test_signatures_expose_the_constructor_that_the_parameter_names():
    table = inspect.signature(te.Table)
    update = inspect.signature(te.Update)
    assert "ColumnStyle" in table.parameters and "HeaderPath" in table.parameters
    assert "ColumnStyle" in update.parameters and "HeaderPath" in update.parameters
    assert list(inspect.signature(te.ColumnStyle).parameters) == [
        "column", "digits", "percent", "scientific", "date", "grouping", "width",
        "align", "header", "fontFamily", "fontSize", "color", "currency", "group",
    ]
    assert list(inspect.signature(te.HeaderPath).parameters) == ["column", "level"]
    for name in ("ColumnStyle", "HeaderPath", "HeaderStyle", "CellStyle", "ConditionalStyle"):
        assert name in te.__all__
        assert "kwargs" not in inspect.signature(getattr(te, name)).parameters
    assert "HeaderPath" in te.engine_capabilities()["discoverability"]


def test_jedi_completes_column_style_from_the_table_call():
    jedi = pytest.importorskip("jedi")
    # Jedi completes in a fresh interpreter. A sys.path insert in this process
    # is invisible there; PYTHONPATH is how an IDE sees the installed package.
    install = str(Path(te.__file__).resolve().parents[1])
    previous = os.environ.get("PYTHONPATH")
    os.environ["PYTHONPATH"] = install
    try:
        environment = jedi.create_environment(sys.executable)

        def parameters(source, prefix):
            items = jedi.Script(source, environment=environment).complete(2, len(prefix))
            return {item.name.rstrip("=") for item in items if item.type == "param"}

        offered = parameters("import tableengine as te\nte.Table(data, ", "te.Table(data, ")
        assert {"ColumnStyle", "HeaderPath", "Theme", "FootnoteStyle", "AnnotationStyle", "ConditionalStyle"} <= offered
        nested = parameters("import tableengine as te\nte.ColumnStyle(", "te.ColumnStyle(")
        assert {"column", "digits", "percent", "currency", "group"} <= nested
        notes = parameters("import tableengine as te\nte.FootnoteStyle(", "te.FootnoteStyle(")
        assert {"text", "marker"} <= notes
    finally:
        if previous is None:
            os.environ.pop("PYTHONPATH", None)
        else:
            os.environ["PYTHONPATH"] = previous


def test_scalar_positional_and_named_values_map_independently():
    table = te.Table(
        frame(),
        ColumnStyle=te.ColumnStyle(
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
    broadcast = te.ColumnStyle(column=["visits", "rate", "revenue"], digits=2)
    assert [item["digits"] for item in broadcast["assignments"]] == [2, 2, 2]
    positional = te.ColumnStyle(column=["visits", "rate"], header=["Visits", "Rate"])
    assert [item["header"] for item in positional["assignments"]] == ["Visits", "Rate"]
    assert [item["digits"] for item in te.ColumnStyle(column="visits", digits=[2])["assignments"]] == [2]
    html = te.Render(table)
    assert "1,280" not in html and "1280" in html and "18.400%" in html and "$19.50" in html


def test_bad_vectors_are_refused_and_lists_of_constructors_are_refused():
    columns = ["visits", "rate", "revenue"]
    with pytest.raises(te.TableError, match="TARGET_LENGTH"):
        te.ColumnStyle(column=columns, digits=[0, 3])
    with pytest.raises(te.TableError, match="TARGET_LENGTH"):
        te.ColumnStyle(column=["visits", "rate"], digits=[2])
    with pytest.raises(te.TableError, match="TARGET_UNKNOWN"):
        te.ColumnStyle(column=columns, digits={"missing": 1})
    with pytest.raises(te.TableError, match="TARGET_DUPLICATE"):
        te.ColumnStyle(column=["visits", "visits"], digits=0)
    with pytest.raises(te.TableError, match="TARGET_VALUE"):
        te.ColumnStyle(column=columns, digits=object())
    with pytest.raises(te.TableError, match="DIGITS"):
        te.ColumnStyle(column="visits", digits=True)
    with pytest.raises(te.TableError, match="STYLE_OBJECT"):
        te.Table(frame(), ColumnStyle=[te.ColumnStyle("visits", digits=0), te.ColumnStyle("rate", digits=3)])
    with pytest.raises(te.TableError, match="HIERARCHY_COLUMN"):
        te.HierarchyStyle(["visits", "rate"])
    with pytest.raises(te.TableError, match="COLUMN_UNKNOWN"):
        te.Table(frame(), ColumnStyle=te.ColumnStyle("missing", digits=1))


def test_successive_updates_match_one_vector_and_keep_the_value_digest(tmp_path):
    vector = te.Table(
        frame(),
        title="Clinic",
        ColumnStyle=te.ColumnStyle(
            column=["visits", "rate", "revenue"],
            digits=[0, 3, 2],
            percent={"rate": True},
            currency={"revenue": "USD"},
        ),
    )
    stepped = te.Table(frame(), title="Clinic")
    stepped = te.Update(stepped, ColumnStyle=te.ColumnStyle(column="visits", digits=0))
    stepped = te.Update(stepped, ColumnStyle=te.ColumnStyle(column="rate", digits=3, percent=True))
    stepped = te.Update(stepped, ColumnStyle=te.ColumnStyle(column="revenue", digits=2, currency="USD"))
    assert stepped["presentation"]["ColumnStyle"] == vector["presentation"]["ColumnStyle"]
    digest = te.values_digest(vector)
    colored = te.Update(
        vector,
        ColumnStyle=te.ColumnStyle(column=["visits", "rate", "revenue"], color={"rate": "#2563EB"}),
    )
    assert te.values_digest(colored) == digest
    assert colored["columns"] is vector["columns"]
    assert style_of(colored, "rate")["digits"] == 3 and style_of(colored, "rate")["percent"] is True
    assert style_of(colored, "rate")["color"] == "#2563EB"
    assert "color" not in style_of(colored, "visits") and "color" not in vector["presentation"]["ColumnStyle"]["rate"]
    cleared = te.Update(colored, ColumnStyle=te.ColumnStyle(column="rate", digits=None))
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
    shared = te.Table(frame(), HeaderPath=te.HeaderPath(column=["visits", "rate"], level=["Activity", "Volume"]))
    html = te.Render(shared)
    assert html.count('colspan="2">Activity</th>') == 1
    assert html.count('colspan="2">Volume</th>') == 1
    assert style_of(shared, "visits")["header_path"] == ["Activity", "Volume"]
    assert "revenue" not in shared["presentation"]["ColumnStyle"]
    labels = te.Table(frame(), ColumnStyle=te.ColumnStyle(column=["visits", "rate"], group=["Activity", "Volume"]))
    labeled = te.Render(labels)
    assert 'data-col="0">Activity</th>' in labeled and 'data-col="1">Volume</th>' in labeled
    assert 'colspan="2">Activity</th>' not in labeled
    assert style_of(labels, "visits").get("header_path") is None
    split = te.Table(
        frame(),
        HeaderPath=te.HeaderPath(
            column=["visits", "rate"],
            level=[["Activity", "Volume"], ["Activity", "Value"]],
        ),
    )
    split_html = te.Render(split)
    assert 'colspan="2">Activity</th>' in split_html
    assert ">Volume</th>" in split_html and ">Value</th>" in split_html
    assert 'colspan="2">Volume</th>' not in split_html
    with pytest.raises(te.TableError, match="HEADER_GROUP"):
        te.HeaderPath(column=["visits", "rate"], level=["Activity", ""])
    with pytest.raises(te.TableError, match="TARGET_LENGTH"):
        te.HeaderPath(column=["visits", "rate"], level=[["Activity"]])
    replaced = te.Update(shared, ColumnStyle=te.ColumnStyle(column="visits", group="Place"))
    assert style_of(replaced, "visits")["group"] == "Place"
    assert style_of(replaced, "visits").get("header_path") is None
    assert style_of(replaced, "rate")["header_path"] == ["Activity", "Volume"]
    cleared = te.Update(shared, HeaderPath=None)
    assert cleared["presentation"]["ColumnStyle"]["visits"].get("group") is None
    assert cleared["presentation"]["ColumnStyle"]["rate"].get("header_path") is None
    path = tmp_path / "headers.json"
    te.Save(shared, path)
    assert te.Render(te.Open(path)) == html
    room = te.Theme("room", extends="nocturne", TitleStyle=te.TitleStyle(fontSize=22))
    assert "--te-title-size: 22px" in te.Render(te.Table(frame(), Theme=room, title="Clinic"))


def test_header_cell_and_conditional_targets_follow_the_same_rules():
    headers = te.Table(
        frame(),
        HeaderStyle=te.HeaderStyle(column=["visits", "rate"], align={"rate": "left"}, fill="#111111"),
    )
    assert headers["presentation"]["HeaderStyle"]["rate"]["align"] == "left"
    assert headers["presentation"]["HeaderStyle"]["rate"]["fill"] == "#111111"
    assert headers["presentation"]["HeaderStyle"]["visits"]["fill"] == "#111111"
    assert "align" not in headers["presentation"]["HeaderStyle"]["visits"]
    assert headers["presentation"]["HeaderStyle"]["*"].get("fill") is None
    starred = te.Table(frame(), HeaderStyle=te.HeaderStyle(align="left"))
    assert starred["presentation"]["HeaderStyle"]["*"]["align"] == "left"
    cells = te.Table(
        frame(),
        CellStyle=te.CellStyle(1, ["visits", "rate"], note={"visits": "Primary"}, fill={"rate": "#2563EB"}),
    )
    assert cells["presentation"]["CellStyle"]["1:visits"]["note"] == "Primary"
    assert "fill" not in cells["presentation"]["CellStyle"]["1:visits"]
    assert cells["presentation"]["CellStyle"]["1:rate"]["fill"] == "#2563EB"
    paired = te.CellStyle([1, 2], ["visits", "rate"], fill=["#111111", "#222222"])
    assert [(item["row"], item["column"], item["fill"]) for item in paired["assignments"]] == [
        (1, "visits", "#111111"), (2, "rate", "#222222"),
    ]
    with pytest.raises(te.TableError, match="TARGET_LENGTH"):
        te.CellStyle([1, 2], ["visits", "rate", "revenue"], fill="#111111")
    with pytest.raises(te.TableError, match="TARGET_LENGTH"):
        te.CellStyle([1, 2], "visits", fill=["#111111"])
    rules = te.Table(
        frame(),
        ConditionalStyle=te.ConditionalStyle(
            ["visits", "rate"], "gt", {"rate": 0.1}, fill="#FF6E76",
        ),
    )
    assert [rule["column"] for rule in rules["presentation"]["ConditionalStyle"]] == ["rate"]
    interval = te.ConditionalStyle(["visits", "rate"], "between", [0, 1])
    assert interval["assignments"][0]["value"] == [0, 1]
    assert interval["assignments"][1]["value"] == [0, 1]
    with pytest.raises(te.TableError, match="TARGET_NAMES"):
        te.ConditionalStyle(["visits", "rate"], "between", {"rate": [0, 1]})
    noted = te.Table(frame(), FootnoteStyle=te.FootnoteStyle(["Supplied.", "Second."], marker=[None, "a"]))
    assert [note["text"] for note in noted["presentation"]["FootnoteStyle"]] == ["Supplied.", "Second."]
    assert noted["presentation"]["FootnoteStyle"][0]["marker"] == "1"
    assert noted["presentation"]["FootnoteStyle"][0]["marker_supplied"] is False
    assert noted["presentation"]["FootnoteStyle"][1]["marker"] == "a"
    assert noted["presentation"]["FootnoteStyle"][1]["marker_supplied"] is True
    with pytest.raises(te.TableError, match="TARGET_LENGTH"):
        te.FootnoteStyle(["Supplied.", "Second."], marker=["a"])
    with pytest.raises(te.TableError, match="TARGET_LENGTH"):
        te.FootnoteStyle(["Supplied.", "Second."], marker="a")
    with pytest.raises(te.TableError, match="TARGET_DUPLICATE"):
        te.Table(frame(), FootnoteStyle=te.FootnoteStyle(["Supplied.", "Second."], marker=["a", "a"]))
    with pytest.raises(te.TableError, match="STYLE_OBJECT"):
        te.Table(frame(), FootnoteStyle=[te.FootnoteStyle("Supplied."), te.FootnoteStyle("Second.")])
    annotated = te.Table(
        frame(),
        AnnotationStyle=te.AnnotationStyle(["Supplied interval.", "Caller threshold."], column=[None, "rate"]),
    )
    assert [note["text"] for note in annotated["presentation"]["AnnotationStyle"]] == ["Supplied interval.", "Caller threshold."]
    assert "column" not in annotated["presentation"]["AnnotationStyle"][0]
    assert annotated["presentation"]["AnnotationStyle"][1]["column"] == "rate"
    added = te.Update(annotated, AnnotationStyle=te.AnnotationStyle("Kept."))
    assert len(added["presentation"]["AnnotationStyle"]) == 3
    assert added["presentation"]["AnnotationStyle"][0]["text"] == "Supplied interval."
    with pytest.raises(te.TableError, match="STYLE_OBJECT"):
        te.Table(frame(), AnnotationStyle=[te.AnnotationStyle("Supplied.")])
    with pytest.raises(te.TableError, match="COLUMN_UNKNOWN"):
        te.Table(frame(), AnnotationStyle=te.AnnotationStyle("Missing.", column="absent"))
