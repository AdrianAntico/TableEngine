"""Cloned slide cells must match the XML _paint_cell writes for the same style.

python-pptx reads the package. This file does not claim PowerPoint, Office, or
LibreOffice acceptance.
"""
import re
import zipfile

import polars as pl
import pytest

import tableengine as te
from tableengine.slides import _paint_cell, _paint_shared, _pptx
from tableengine.table import _column_text

pytest.importorskip("pptx")

A_NS = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
_GUID = re.compile(r"\{?[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}\}?")
_SHA = re.compile(r"\b[0-9a-f]{64}\b")
_TIME = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z")
_DOCID = re.compile(r"\bn-[0-9a-f]{8,}\b")


def _frame():
    return te.PptxFrameParams(457200, 457200, 10058400, 5486400)


def _rich_table():
    frame = pl.DataFrame({
        "name": ["Root", "Child", "Sibling", "Leaf", "Other", ""],
        "amount": [1.5, None, 2.0, 0.0, 3.25, 4.0],
        "code": [10, 20, 30, 40, 50, 60],
        "note": ["alpha", "beta", "gamma", "delta", "epsilon", "zeta"],
        "depth": [0, 1, 1, 0, 0, 0],
    })
    return te.Table(
        frame,
        title="Clone witness",
        HeaderPathParams=te.HeaderPathParams(["amount", "code"], "Measure"),
        HeaderStyleParams=te.HeaderStyleParams(fill="#F4F1EA", color="#222222", fontSize=12, fontWeight=600),
        ColumnStyleParams=te.ColumnStyleParams(
            ["name", "amount", "code", "note"],
            digits={"amount": 2},
            align={"note": "center"},
            fontFamily={"name": "Calibri"},
            fontSize={"name": 16},
            color={"name": "#112233"},
        ),
        CellStyleParams=te.CellStyleParams(row=4, column="note", fill="#ABCDEF"),
        HierarchyStyleParams=te.HierarchyStyleParams("depth"),
    )


def _canon(node):
    attrs = tuple(sorted((key.split("}")[-1], value) for key, value in node.attrib.items()))
    children = tuple(_canon(child) for child in node)
    return (node.tag.split("}")[-1], attrs, node.text or "", children)


def _local(node, name):
    found = node.find(".//" + A_NS + name)
    return found


def _paint_reference(text, align, family, size, color, bold, fill, border, missing, indent):
    pptx, qn = _pptx()
    presentation = pptx.Presentation()
    presentation.slide_width = 12192000
    presentation.slide_height = 6858000
    slide = presentation.slides.add_slide(presentation.slide_layouts[-1])
    shape = slide.shapes.add_table(1, 1, 0, 0, 2000000, 400000)
    _paint_cell(
        shape.table.cell(0, 0), text, align, family, size, color, bold, fill, border, missing, indent, pptx, qn,
    )
    return shape.table.cell(0, 0)._tc


def _fill_val(node):
    for item in node.iter():
        if not item.tag.endswith("solidFill"):
            continue
        parent = item.getparent()
        if parent is None or not parent.tag.endswith("tcPr"):
            continue
        color = item.find(A_NS + "srgbClr")
        return None if color is None else color.get("val")
    return None


def _run_color(node):
    for item in node.iter():
        if not item.tag.endswith("rPr"):
            continue
        color = item.find(".//" + A_NS + "srgbClr")
        if color is not None:
            return color.get("val")
    return None


def _style_facts(node):
    latin = _local(node, "latin")
    size = _local(node, "sz")
    paragraph = _local(node, "pPr")
    borders = {}
    for edge in ("lnL", "lnR", "lnT", "lnB"):
        line = _local(node, edge)
        borders[edge] = None if line is None else line.get("w")
    bold = None
    for item in node.iter():
        if item.tag.endswith("rPr") and item.get("b") is not None:
            bold = item.get("b")
            break
    return {
        "fill": _fill_val(node),
        "color": _run_color(node),
        "family": None if latin is None else latin.get("typeface"),
        "size": None if size is None else size.get("val"),
        "align": None if paragraph is None else paragraph.get("algn"),
        "indent": None if paragraph is None else paragraph.get("marL"),
        "bold": bold,
        "borders": borders,
        "text": "".join(item.text or "" for item in node.iter() if item.tag.endswith("}t")),
        "runs": len([item for item in node.iter() if item.tag.endswith("}r")]),
    }


def test_cloned_cell_xml_matches_paint_cell():
    pptx, qn = _pptx()
    presentation = pptx.Presentation()
    presentation.slide_width = 12192000
    presentation.slide_height = 6858000
    slide = presentation.slides.add_slide(presentation.slide_layouts[-1])
    shape = slide.shapes.add_table(2, 3, 0, 0, 6000000, 800000)
    table = shape.table
    prototypes = {}
    body = dict(family="Calibri", size_px=16, color="#112233", bold=False, fill="#FFFFFF", border="#888888", missing=False, indent=0)
    _paint_shared(table.cell(0, 0), "Root", "left", **body, pptx=pptx, qn=qn, role="body", prototypes=prototypes)
    _paint_shared(table.cell(0, 1), "1.50", "right", **body, pptx=pptx, qn=qn, role="body", prototypes=prototypes)
    _paint_shared(table.cell(0, 2), "", "center", **body, pptx=pptx, qn=qn, role="body", prototypes=prototypes)
    band = dict(body, fill="#F3F3F3")
    _paint_shared(table.cell(1, 0), "Band", "left", **band, pptx=pptx, qn=qn, role="band", prototypes=prototypes)
    _paint_shared(table.cell(1, 1), "Header", "center", family="Calibri", size_px=12, color="#222222", bold=True, fill="#F4F1EA", border="#888888", missing=False, indent=0, pptx=pptx, qn=qn, role="header", prototypes=prototypes)
    _paint_shared(table.cell(1, 2), "Also", "right", family="Calibri", size_px=12, color="#222222", bold=True, fill="#F4F1EA", border="#888888", missing=False, indent=0, pptx=pptx, qn=qn, role="header", prototypes=prototypes)

    cases = [
        (table.cell(0, 1)._tc, "1.50", "right", body),
        (table.cell(0, 2)._tc, "", "center", body),
        (table.cell(1, 2)._tc, "Also", "right", dict(family="Calibri", size_px=12, color="#222222", bold=True, fill="#F4F1EA", border="#888888", missing=False, indent=0)),
    ]
    for node, text, align, style in cases:
        reference = _paint_reference(text, align, style["family"], style["size_px"], style["color"], style["bold"], style["fill"], style["border"], style["missing"], style["indent"])
        assert _canon(node) == _canon(reference)
        facts = _style_facts(node)
        assert facts["fill"] == style["fill"].lstrip("#")
        assert facts["color"] == style["color"].lstrip("#") if text else facts["runs"] == 0
        assert facts["family"] == style["family"] if text else facts["family"] is None
        assert facts["align"] == {"left": "l", "right": "r", "center": "ctr"}[align]
        assert facts["text"] == text
        assert facts["borders"] == {"lnL": "6350", "lnR": "6350", "lnT": "6350", "lnB": "6350"}
        assert facts["runs"] == (0 if text == "" else 1)
        if text and style["bold"]:
            assert facts["bold"] == "1"
        elif text:
            assert facts["bold"] == "0"
        if text:
            assert facts["size"] == _style_facts(reference)["size"]


def test_different_cells_still_call_paint_cell():
    pptx, qn = _pptx()
    presentation = pptx.Presentation()
    slide = presentation.slides.add_slide(presentation.slide_layouts[-1])
    shape = slide.shapes.add_table(1, 4, 0, 0, 6000000, 400000)
    table = shape.table
    prototypes = {}
    common = dict(family="Calibri", size_px=16, color="#112233", bold=False, fill="#FFFFFF", border="#888888", pptx=pptx, qn=qn, prototypes=prototypes)
    _paint_shared(table.cell(0, 0), "Root", "left", missing=False, indent=0, role="body", **common)
    originals = [table.cell(0, index)._tc for index in range(4)]
    _paint_shared(table.cell(0, 1), "", "left", missing=True, indent=0, role="body", **common)
    _paint_shared(table.cell(0, 2), "Child", "left", missing=False, indent=9525, role="body", **common)
    bold_body = dict(common)
    bold_body["bold"] = True
    _paint_shared(table.cell(0, 3), "Parent", "left", missing=False, indent=0, role="body", **bold_body)
    # The three differing cells keep the tc python-pptx created. A clone would replace it.
    assert table.cell(0, 1)._tc is originals[1]
    assert table.cell(0, 2)._tc is originals[2]
    assert table.cell(0, 3)._tc is originals[3]
    missing_ref = _paint_reference("", "left", "Calibri", 16, "#112233", False, "#FFFFFF", "#888888", True, 0)
    indent_ref = _paint_reference("Child", "left", "Calibri", 16, "#112233", False, "#FFFFFF", "#888888", False, 9525)
    bold_ref = _paint_reference("Parent", "left", "Calibri", 16, "#112233", True, "#FFFFFF", "#888888", False, 0)
    custom_shape = slide.shapes.add_table(1, 1, 0, 0, 2000000, 400000)
    custom = custom_shape.table.cell(0, 0)
    custom_id = custom._tc
    _paint_shared(custom, "Marked", "left", family="Calibri", size_px=16, color="#112233", bold=False, fill="#ABCDEF", border="#888888", missing=False, indent=0, pptx=pptx, qn=qn, role=None, prototypes=prototypes)
    assert custom._tc is custom_id
    assert _canon(table.cell(0, 1)._tc) == _canon(missing_ref)
    assert _canon(table.cell(0, 2)._tc) == _canon(indent_ref)
    assert _canon(table.cell(0, 3)._tc) == _canon(bold_ref)
    assert _style_facts(table.cell(0, 1)._tc)["borders"]["lnB"] == "12700"
    assert _style_facts(table.cell(0, 2)._tc)["indent"] == "9525"
    assert _style_facts(custom._tc)["fill"] == "ABCDEF"
    assert _style_facts(table.cell(0, 1)._tc)["runs"] == 0


def _graphic(slide):
    for shape in slide.shapes:
        if getattr(shape, "has_table", False):
            return shape
    raise AssertionError("table shape missing")


def _heights(table, qn):
    return [row.get("h") for row in table._tbl.findall(qn("a:tr"))]


def _normalize(blob):
    try:
        text = blob.decode("utf-8")
    except UnicodeDecodeError:
        return blob
    text = _GUID.sub("{GUID}", text)
    text = _SHA.sub("SHA", text)
    text = _TIME.sub("TIME", text)
    text = _DOCID.sub("n-ID", text)
    return text.encode("utf-8")


def _export(path, table, paint_only):
    import tableengine.slides as slides

    real_shared = slides._paint_shared
    clones = []
    paints = {"shared": [], "direct": 0}

    def counting_paint(*args, **kwargs):
        paints["direct"] += 1
        return slides._paint_cell_impl(*args, **kwargs)

    def counting_shared(*args, **kwargs):
        before = paints["direct"]
        real_shared(*args, **kwargs)
        entry = {
            "text": args[1],
            "bold": args[6],
            "fill": args[7],
            "missing": args[9],
            "indent": args[10],
            "role": args[13],
        }
        if paints["direct"] == before:
            clones.append(entry)
        else:
            paints["shared"].append(entry)

    slides._paint_cell_impl = real_paint = slides._paint_cell
    slides._paint_cell = counting_paint
    if paint_only:
        def always(*args, **kwargs):
            slides._paint_cell(*args[:13])
        slides._paint_shared = always
    else:
        slides._paint_shared = counting_shared
    try:
        te.Export(
            table, path, format="pptx",
            PptxFrameParams=_frame(),
            SlideExportParams=te.SlideExportParams(values="display", title=False, caption=False),
        )
    finally:
        slides._paint_cell = real_paint
        slides._paint_shared = real_shared
        if hasattr(slides, "_paint_cell_impl"):
            del slides._paint_cell_impl
    return clones, paints


def test_deck_matches_paint_cell_except_generated_identity(tmp_path):
    table = _rich_table()
    cloned_path = tmp_path / "cloned.pptx"
    painted_path = tmp_path / "painted.pptx"
    clones, paints = _export(cloned_path, table, paint_only=False)
    _export(painted_path, table, paint_only=True)
    assert clones
    assert all(not item["missing"] and not item["indent"] and item["role"] in ("header", "body", "band") for item in clones)
    assert all(item["role"] == "header" or not item["bold"] for item in clones)
    assert any(item["missing"] for item in paints["shared"])
    assert any(item["indent"] for item in paints["shared"])
    assert any(item["bold"] and item["role"] == "body" for item in paints["shared"])
    assert any(item["role"] is None and item["fill"] == "#ABCDEF" for item in paints["shared"])
    formatted = [item if item is not None else "" for item in _column_text(table, "amount", table["columns"])]
    assert any(item for item in formatted)

    from pptx import Presentation
    from pptx.oxml.ns import qn

    cloned = Presentation(str(cloned_path))
    painted = Presentation(str(painted_path))
    left = _graphic(cloned.slides[0]).table
    right = _graphic(painted.slides[0]).table
    heights = _heights(left, qn)
    assert heights == _heights(right, qn)
    header_rows = 2
    assert len(heights) > header_rows
    assert len(set(heights[:header_rows])) == 1
    assert len(set(heights[header_rows:])) == 1
    assert int(heights[header_rows]) >= 22 * 9525
    cells = list(zip(left.iter_cells(), right.iter_cells()))
    assert cells
    compared = 0
    for source, reference in cells:
        assert _canon(source._tc) == _canon(reference._tc)
        compared += 1
    assert compared > 8
    measure = [source for source in left.iter_cells() if source.text == "Measure"]
    assert len(measure) == 1
    assert measure[0]._tc.get("gridSpan") == "2"
    shown = {source.text for source in left.iter_cells()}
    for item in formatted:
        if item:
            assert item in shown
    named = [source for source in left.iter_cells() if source.text == "Leaf"]
    assert named
    facts = _style_facts(named[0]._tc)
    assert facts["family"] == "Calibri"
    assert facts["fill"]
    assert facts["bold"] == "0"
    missing = [source for source in left.iter_cells() if _style_facts(source._tc)["borders"]["lnB"] == "12700"]
    assert missing
    custom = [source for source in left.iter_cells() if _style_facts(source._tc)["fill"] == "ABCDEF"]
    assert len(custom) == 1

    with zipfile.ZipFile(cloned_path) as left_zip, zipfile.ZipFile(painted_path) as right_zip:
        assert left_zip.namelist() == right_zip.namelist()
        differed = []
        for name in left_zip.namelist():
            if _normalize(left_zip.read(name)) != _normalize(right_zip.read(name)):
                differed.append(name)
    assert differed == []


def test_merged_band_header_is_painted(tmp_path):
    table = _rich_table()
    path = tmp_path / "band.pptx"
    try:
        import tableengine.slides as slides

        real_paint = slides._paint_cell
        labels = []

        def watch(*args, **kwargs):
            labels.append(args[1])
            return real_paint(*args, **kwargs)

        slides._paint_cell = watch
        try:
            te.Export(table, path, format="pptx", PptxFrameParams=_frame(), SlideExportParams=te.SlideExportParams(title=False, caption=False))
        finally:
            slides._paint_cell = real_paint
        assert "Measure" in labels
    finally:
        if path.exists():
            path.unlink()


def _direct_model(texts):
    column = {
        "id": "name",
        "label": "Name",
        "align": "left",
        "width": 120,
        "min": 48,
        "max": 400,
        "header": {"align": "left", "fontSize": 12, "color": "#222222", "fontWeight": 600},
        "style": {"fontFamily": "Calibri", "fontSize": 12, "color": "#111111"},
    }
    count = len(texts)
    return {
        "count": count,
        "columns": [column],
        "tokens": {
            "grid": "#888888",
            "background": "#FFFFFF",
            "foreground": "#111111",
            "font_family": "Calibri",
            "label": "#222222",
            "surface": "#F7F7F7",
        },
        "bands": [],
        "shown": {"name": list(texts)},
        "depth": [0] * count,
        "fills": {"name": [None] * count},
        "colors": {"name": [None] * count},
        "hidden": {"name": [False] * count},
        "parent": [False] * count,
    }


def _direct_layout():
    return {
        "header_rows": 1,
        "title_h": 0,
        "needed": 1200000,
        "header_h": 360000,
        "body_h": 280000,
        "header_px": 12,
        "body_px": 12,
    }


def test_control_character_is_refused_when_painted_or_cloned():
    """python-pptx only. _write_table refuses a control character on both paths."""
    from tableengine.core import TableError
    import tableengine.slides as slides

    bad = "a\x01b"
    slides._STYLE_PROTOTYPE.clear()

    def write(texts):
        pptx, qn = _pptx()
        presentation = pptx.Presentation()
        presentation.slide_width = 12192000
        presentation.slide_height = 6858000
        slide = presentation.slides.add_slide(presentation.slide_layouts[-1])
        frame = {"left": 457200, "top": 457200, "width": 8000000}
        slides._write_table(slide, _direct_model(texts), _direct_layout(), frame, "probe", "probe", pptx, qn)

    real_paint = slides._paint_cell
    painted = []

    def watch(cell, text, *args, **kwargs):
        painted.append(text)
        return real_paint(cell, text, *args, **kwargs)

    slides._paint_cell = watch
    try:
        with pytest.raises(TableError) as first:
            write([bad])
        assert first.value.code == "SLIDES_TEXT_XML"
        assert "control character" in str(first.value)
        assert bad in painted

        painted.clear()
        write(["alpha", "beta", "gamma"])
        assert "gamma" not in painted
        assert painted.count("alpha") == 1

        painted.clear()
        with pytest.raises(TableError) as cloned:
            write(["alpha", "beta", bad])
        assert cloned.value.code == "SLIDES_TEXT_XML"
        assert "control character" in str(cloned.value)
        assert bad not in painted
        # The style painted above is copied. The control character is refused
        # before that copy is written.
        assert painted.count("alpha") == 0
    finally:
        slides._paint_cell = real_paint
        slides._STYLE_PROTOTYPE.clear()


def test_table_geometry_matches_one_frame_sum(monkeypatch):
    """python-pptx only. Row and column setters must not rescan the table."""
    from pptx.table import _Column, _Row

    width_calls = []
    height_calls = []
    real_width = _Column.width.fset
    real_height = _Row.height.fset

    def count_width(self, value):
        width_calls.append(value)
        real_width(self, value)

    def count_height(self, value):
        height_calls.append(value)
        real_height(self, value)

    monkeypatch.setattr(_Column, "width", _Column.width.setter(count_width))
    monkeypatch.setattr(_Row, "height", _Row.height.setter(count_height))

    import tableengine.slides as slides

    pptx, qn = _pptx()
    presentation = pptx.Presentation()
    presentation.slide_width = 12192000
    presentation.slide_height = 6858000
    slide = presentation.slides.add_slide(presentation.slide_layouts[-1])
    frame = {"left": 457200, "top": 457200, "width": 8000000}
    shape, _scale = slides._write_table(
        slide, _direct_model(["a", "b", "c", "d"]), _direct_layout(), frame, "probe", "probe", pptx, qn,
    )
    assert width_calls == []
    assert height_calls == []
    table = shape.table
    assert shape.width == sum(int(column.width) for column in table.columns)
    assert shape.height == sum(int(row.height) for row in table.rows)
    assert [int(row.height) for row in table.rows] == [360000, 280000, 280000, 280000, 280000]


def test_style_prototype_is_reused_on_the_next_table():
    """python-pptx only. A second table copies the first painted style."""
    import tableengine.slides as slides

    slides._STYLE_PROTOTYPE.clear()
    pptx, qn = _pptx()
    presentation = pptx.Presentation()
    presentation.slide_width = 12192000
    presentation.slide_height = 6858000
    calls = {"n": 0}
    real = slides._paint_cell

    def count(*args, **kwargs):
        calls["n"] += 1
        return real(*args, **kwargs)

    slides._paint_cell = count
    try:
        def write(texts):
            slide = presentation.slides.add_slide(presentation.slide_layouts[-1])
            frame = {"left": 457200, "top": 457200, "width": 8000000}
            shape, _scale = slides._write_table(
                slide, _direct_model(texts), _direct_layout(), frame, "probe", "probe", pptx, qn,
            )
            return shape.table

        first = write(["alpha", "beta"])
        painted_once = calls["n"]
        second = write(["zeta", ""])
        assert calls["n"] == painted_once
        assert painted_once > 0
        band_fill = slides._blend("#FFFFFF", "#111111", 0.08)

        def reference(text, fill):
            return _paint_reference(text, "left", "Calibri", 12, "#111111", False, fill, "#888888", False, 0)

        assert _canon(first.cell(1, 0)._tc) == _canon(reference("alpha", "#FFFFFF"))
        assert _canon(first.cell(2, 0)._tc) == _canon(reference("beta", band_fill))
        assert _canon(second.cell(1, 0)._tc) == _canon(reference("zeta", "#FFFFFF"))
        assert _canon(second.cell(2, 0)._tc) == _canon(reference("", band_fill))
    finally:
        slides._paint_cell = real
        slides._STYLE_PROTOTYPE.clear()
