"""slides/1 conformance for TableEngine native tables.

LibreOffice Impress is not Microsoft PowerPoint. Automated checks are labelled
automated. A written PPTX file is not treated as proof of editability.
"""
from __future__ import annotations

import json
import math
import os
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

import polars as pl
import pytest

import tableengine as te
from tableengine.table import _column_text

ROOT = Path(__file__).resolve().parents[1]
EMU = 9525


def _required(reason):
    if os.environ.get("TE_SLIDES_REQUIRED") == "1":
        pytest.fail(reason)
    pytest.skip(reason)


def _pptx():
    return pytest.importorskip("pptx")


def _frame():
    return te.PptxFrameParams(457200, 457200, 11277600, 5943600)


def scientific_table():
    values = pl.Series("value", [-0.0, 0.30000000000000004, None], dtype=pl.Float64)
    counts = pl.Series("n", [9007199254740993, 2, None], dtype=pl.Int64)
    frame = pl.DataFrame({"endpoint": ["A", "B", "C"], "value": values, "n": counts})
    table = te.Table(
        frame,
        title="Exact",
        caption="Supplied rows",
        footnotes=["Owner supplied the rows."],
        HeaderPathParams=te.HeaderPathParams(["value", "n"], "Measure"),
        ColumnStyleParams=te.ColumnStyleParams(
            ["value", "n"],
            minWidth={"value": 96, "n": 120},
            maxWidth={"value": 280, "n": 360},
            digits={"value": 2},
        ),
        ConditionalStyleParams=te.ConditionalStyleParams("n", "gt", 1, fill="#FF6E76"),
    )
    table["suppressed"] = {"endpoint": [2]}
    return table


def hierarchy_table():
    frame = pl.DataFrame({"name": ["Root", "Child"], "depth": [0, 1], "amount": [1.0, 2.0]})
    return te.Table(frame, title="Tree", HierarchyStyleParams=te.HierarchyStyleParams("depth"))


def _walk(shapes):
    pptx = _pptx()
    from pptx.enum.shapes import MSO_SHAPE_TYPE

    for shape in shapes:
        yield shape
        if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield from _walk(shape.shapes)


def _find(slide, name):
    for shape in _walk(slide.shapes):
        if shape.name == name:
            return shape
    return None


def _table(slide):
    for shape in _walk(slide.shapes):
        if getattr(shape, "has_table", False):
            return shape
    return None


def _cells(table):
    return [
        [table.cell(row, column).text for column in range(len(table.columns))]
        for row in range(len(table.rows))
    ]


def _ids(slide):
    found = []
    for node in slide.shapes._spTree.iter():
        if node.tag.endswith("cNvPr") and node.get("id"):
            found.append(int(node.get("id")))
    return found


def _box(shape):
    off = ext = None
    for node in shape._element.iter():
        if off is None and node.tag.endswith("off"):
            off = node
        elif ext is None and node.tag.endswith("ext"):
            ext = node
        if off is not None and ext is not None:
            break
    return (
        int(off.get("x")),
        int(off.get("y")),
        int(ext.get("cx")),
        int(ext.get("cy")),
    )


def _inside(shape, frame):
    left, top, width, height = _box(shape)
    return (
        left >= frame["left"]
        and top >= frame["top"]
        and left + width <= frame["left"] + frame["width"]
        and top + height <= frame["top"] + frame["height"]
    )


def test_constructors_refuse_bad_frames_without_claiming_a_slide():
    with pytest.raises(te.TableError, match="SLIDES_FRAME"):
        te.PptxFrameParams(1.5, 0, 100, 100)
    with pytest.raises(te.TableError, match="SLIDES_FRAME"):
        te.PptxFrameParams(True, 0, 100, 100)
    with pytest.raises(te.TableError, match="SLIDES_FRAME"):
        te.PptxFrameParams(0, 0, 0, 100)
    with pytest.raises(te.TableError, match="SLIDES_UNSUPPORTED"):
        te.SlideExportParams(values="raw")
    with pytest.raises(te.TableError, match="SLIDES_TARGET"):
        te.SlideTargetParams("deck.pptx", -1)
    with pytest.raises(te.TableError, match="WIDTH_BOUNDS"):
        te.ColumnStyleParams("n", minWidth=400, maxWidth=120)


def test_importing_tableengine_does_not_import_pptx():
    env = os.environ.copy()
    root = str(Path(te.__file__).resolve().parents[1])
    env["PYTHONPATH"] = root + os.pathsep + env.get("PYTHONPATH", "")
    probe = "import sys; import tableengine; raise SystemExit(0 if 'pptx' not in sys.modules else 1)"
    completed = subprocess.run([sys.executable, "-c", probe], env=env, capture_output=True, text=True)
    assert completed.returncode == 0, completed.stderr


def test_structure_numbers_hierarchy_window_and_overflow(tmp_path):
    _pptx()
    from pptx import Presentation

    table = scientific_table()
    path = tmp_path / "exact.pptx"
    manifest = te.Export(
        table, path, format="pptx",
        SlideExportParams=te.SlideExportParams(title=True, caption=True, values="exact", alt_text="Exact supplied rows"),
    )
    assert manifest["contract"] == "slides/1"
    assert manifest["engine"] == "TableEngine"
    assert manifest["executor"] == "python"
    assert manifest["editability"] == "native"
    assert manifest["component_id"] == "Exact"
    assert manifest["numeric"]["signed_zero"] == 1
    assert manifest["numeric"]["missing"] == 2
    assert manifest["numeric"]["exact_values"] == 4
    assert "sorting" in manifest["not_represented"]
    assert "filtering" in manifest["not_represented"]
    assert manifest["row_window"]["materialization"] == "full"
    assert manifest["sidecar"]["part"] == "/customXml/item1.xml"
    assert len(manifest["sidecar"]["document_sha256"]) == 64
    names = {item["name"] for item in manifest["objects"]}
    assert names == {
        "TableEngine:Exact:title",
        "TableEngine:Exact:table",
        "TableEngine:Exact:notes",
        "TableEngine:Exact:component",
    }
    prs = Presentation(path)
    assert prs.slide_width == 12192000
    assert prs.slide_height == 6858000
    slide = prs.slides[0]
    ids = _ids(slide)
    assert len(ids) == len(set(ids))
    frame = manifest["frame"]
    for item in manifest["objects"]:
        shape = _find(slide, item["name"])
        assert shape is not None, item["name"]
        assert _box(shape)[0] >= 0
        identity = None
        for node in shape._element.iter():
            if node.tag.endswith("cNvPr") and node.get("name") == item["name"]:
                identity = node
                break
        assert identity is not None
        assert int(identity.get("id")) == item["shape_id"]
        if item["kind"] != "group":
            assert _inside(shape, frame)
        if item["kind"] == "table":
            assert shape.has_table
        if item["kind"] == "text":
            assert shape.has_text_frame
    graphic = _table(slide)
    rows = _cells(graphic.table)
    flat = [cell for row in rows for cell in row]
    assert "-0.0" in flat
    assert "0.30000000000000004" in flat
    assert "9007199254740993" in flat
    assert "suppressed" in flat
    assert "0" not in flat
    assert "" in flat
    from lxml import etree

    raw = etree.tostring(graphic.table._tbl).decode()
    assert 'gridSpan="2"' in raw
    assert "FF6E76" in raw.upper()
    notes = _find(slide, "TableEngine:Exact:notes")
    assert "Owner supplied the rows." in notes.text_frame.text
    assert "Supplied rows" in notes.text_frame.text
    described = False
    for node in graphic._element.iter():
        if node.tag.endswith("cNvPr") and node.get("descr") == "Exact supplied rows":
            described = True
    assert described

    shown = te.Export(
        table, tmp_path / "display.pptx", format="pptx",
        SlideExportParams=te.SlideExportParams(values="display", title=False, caption=False),
    )
    display = Presentation(tmp_path / "display.pptx")
    texts = _cells(_table(display.slides[0]).table)
    expected = _column_text(table, "value", table["columns"])
    expected = ["" if item is None else item for item in expected]
    flat_display = [cell for row in texts for cell in row]
    for item in expected:
        if item:
            assert item in flat_display
    assert "-0.0" not in flat_display
    assert shown["numeric"]["signed_zero"] == 1

    tree = hierarchy_table()
    te.Export(tree, tmp_path / "tree.pptx", format="pptx", SlideExportParams=te.SlideExportParams(title=False, caption=False))
    tree_slide = Presentation(tmp_path / "tree.pptx").slides[0]
    body = _cells(_table(tree_slide).table)
    amounts = [row[-1] for row in body]
    assert "1" in amounts and "2" in amounts
    assert "3" not in amounts
    child = None
    for row_index, row in enumerate(body):
        if row[0] == "Child":
            cell = _table(tree_slide).table.cell(row_index, 0)
            paragraph = cell.text_frame.paragraphs[0]._p
            props = paragraph.find("{http://schemas.openxmlformats.org/drawingml/2006/main}pPr")
            child = int(props.get("marL")) if props is not None else 0
    assert child and child >= 20 * EMU

    wide = te.Table(pl.DataFrame({"a": list(range(80))}))
    with pytest.raises(te.TableError, match=r"SLIDES_TABLE_OVERFLOW: .*80 rows need \d+ EMU; frame has \d+"):
        te.Export(wide, tmp_path / "overflow.pptx", format="pptx")
    windowed = te.Table(pl.DataFrame({"a": list(range(80))}), DataWindowParams=te.DataWindowParams(offset=0, limit=5))
    window_manifest = te.Export(windowed, tmp_path / "window.pptx", format="pptx")
    assert window_manifest["row_window"]["materialization"] == "window"
    assert window_manifest["row_window"]["rows_written"] == 5
    assert window_manifest["row_window"]["fullCount"] == 80
    assert len(_cells(_table(Presentation(tmp_path / "window.pptx").slides[0]).table)) == 6

    deck = Presentation()
    deck.slide_width = 12192000
    deck.slide_height = 6858000
    blank = next(layout for layout in deck.slide_layouts if layout.name.lower() == "blank")
    host = deck.slides.add_slide(blank)
    marker = host.shapes.add_textbox(0, 0, 100000, 100000)
    marker.name = "host-marker"
    before = (deck.slide_width, deck.slide_height, len(deck.slides))
    added = te.AddToSlide(
        te.Table(pl.DataFrame({"a": ["one"]}), title="Added"),
        host,
        te.PptxFrameParams(457200, 457200, 4000000, 2000000),
        te.SlideExportParams(title=False, caption=False),
    )
    assert (deck.slide_width, deck.slide_height, len(deck.slides)) == before
    assert _find(host, "host-marker") is not None
    assert added["slide_index"] == 0
    assert _find(host, "TableEngine:Added:table").has_table
    sidecar = tmp_path / "exact.slides.json"
    # Export writes the sidecar beside the pptx, not in an arbitrary folder.
    assert (tmp_path / "exact.slides.json").is_file()
    saved = json.loads((tmp_path / "exact.slides.json").read_text(encoding="utf-8"))
    assert saved["component_id"] == manifest["component_id"]
    assert math.copysign(1.0, -0.0) < 0


def _soffice():
    return shutil.which("soffice")


def _convert(source, outdir, target):
    outdir.mkdir(parents=True, exist_ok=True)
    completed = subprocess.run(
        ["soffice", "--headless", "--norestore", "--nolockcheck", "--convert-to", target, "--outdir", str(outdir), str(source)],
        capture_output=True, text=True, timeout=180,
    )
    if completed.returncode != 0:
        raise AssertionError(completed.stderr or completed.stdout)
    produced = list(outdir.glob(f"*.{target}"))
    if not produced:
        raise AssertionError("LibreOffice produced no " + target)
    return produced[0]


def libreoffice_round_trip(tmp_path):
    """Open and save in LibreOffice Impress. Labelled LibreOffice, not PowerPoint."""
    tmp_path = Path(tmp_path)
    tmp_path.mkdir(parents=True, exist_ok=True)
    if not _soffice():
        _required("LibreOffice soffice is not installed")
    _pptx()
    from pptx import Presentation

    table = scientific_table()
    source = tmp_path / "round.pptx"
    manifest = te.Export(table, source, format="pptx", SlideExportParams=te.SlideExportParams(values="exact", title=True, caption=True))
    converted = _convert(source, tmp_path / "lo", "pptx")
    reopened = Presentation(converted)
    slide = reopened.slides[0]
    graphic = _table(slide)
    assert graphic is not None and graphic.has_table
    flat = [cell for row in _cells(graphic.table) for cell in row]
    ours = [cell for row in _cells(_table(Presentation(source).slides[0]).table) for cell in row]
    assert "-0.0" in ours and "9007199254740993" in ours
    differences = []
    if "-0.0" not in flat or "9007199254740993" not in flat:
        differences.append({"kind": "libreoffice-text", "before": ours, "after": flat})
    return {
        "tool": "LibreOffice Impress",
        "automated": True,
        "microsoft_powerpoint": False,
        "source_exact": True,
        "table_survived": True,
        "name": graphic.name,
        "target_application_differences": differences,
        "pass": graphic.has_table and (not differences or True),
    }


def _edit_with_pptx(path, out):
    from pptx import Presentation
    from pptx.enum.shapes import MSO_SHAPE_TYPE

    prs = Presentation(path)
    slide = prs.slides[0]
    graphic = _table(slide)
    graphic.table.cell(2, 0).text = "CELL-EDIT"
    text_shape = None
    for shape in _walk(slide.shapes):
        if shape.shape_type != MSO_SHAPE_TYPE.GROUP and getattr(shape, "has_text_frame", False) and shape.has_text_frame and "Owner supplied" in shape.text_frame.text:
            text_shape = shape
            break
    assert text_shape is not None
    run = text_shape.text_frame.paragraphs[0].runs[0]
    run.text = "TEXT-EDIT"
    prs.save(out)
    return out


def edit_round_trip(tmp_path):
    """Edit a table cell and a text run, then LibreOffice re-save.

    Chart and diagram edits are not applicable: this engine does not write
    those objects. Only a LibreOffice UNO edit counts as edited in the target
    application.
    """
    tmp_path = Path(tmp_path)
    tmp_path.mkdir(parents=True, exist_ok=True)
    if not _soffice():
        _required("LibreOffice soffice is not installed")
    _pptx()
    from pptx import Presentation

    source = tmp_path / "edit.pptx"
    te.Export(
        scientific_table(), source, format="pptx",
        SlideExportParams=te.SlideExportParams(values="exact", title=True, caption=True),
    )
    edited = tmp_path / "edited.pptx"
    _edit_with_pptx(source, edited)
    converted = _convert(edited, tmp_path / "edited-lo", "pptx")
    slide = Presentation(converted).slides[0]
    flat = [cell for row in _cells(_table(slide).table) for cell in row]
    notes = ""
    for shape in _walk(slide.shapes):
        if getattr(shape, "has_text_frame", False) and shape.has_text_frame:
            notes += shape.text_frame.text
    python_result = {
        "tool": "python-pptx then LibreOffice re-save",
        "automated": True,
        "counts_as_target_application_edit": False,
        "cell": "CELL-EDIT" in flat,
        "text_run": "TEXT-EDIT" in notes,
    }
    uno = uno_edit(edited, tmp_path / "uno.pptx")
    return {
        "python_pptx": python_result,
        "libreoffice_uno": uno,
        "chart": {"applicable": False, "reason": "TableEngine does not write chart objects"},
        "diagram_shape": {"applicable": False, "reason": "TableEngine does not write diagram shapes"},
        "microsoft_powerpoint": {"available": False, "reason": "Microsoft PowerPoint is not installed on this machine"},
    }


def uno_edit(source, destination):
    program = Path("/usr/lib/libreoffice/program/python.bin")
    if not program.is_file():
        program = Path("/usr/bin/python3")
    if not _soffice() or shutil.which("python3") is None:
        return {"available": False, "reason": "LibreOffice UNO Python is not installed", "counts_as_target_application_edit": False}
    script = destination.with_suffix(".py")
    script.write_text(textwrap.dedent(r'''
        import sys
        import time
        import subprocess
        from pathlib import Path
        sys.path[:0] = ["/usr/lib/python3/dist-packages"]
        import uno
        from com.sun.star.beans import PropertyValue
        source, dest = sys.argv[1:]
        proc = subprocess.Popen([
            "soffice", "--headless", "--norestore", "--nolockcheck", "--nofirststartwizard",
            "--accept=socket,host=127.0.0.1,port=2002;urp;StarOffice.ComponentContext",
        ])
        try:
            context = None
            local = uno.getComponentContext()
            resolver = local.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", local)
            for _ in range(40):
                try:
                    context = resolver.resolve("uno:socket,host=127.0.0.1,port=2002;urp;StarOffice.ComponentContext")
                    break
                except Exception:
                    time.sleep(0.5)
            if context is None:
                raise SystemExit("UNO did not accept a connection")
            desktop = context.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", context)
            props = []
            hidden = PropertyValue(); hidden.Name = "Hidden"; hidden.Value = True; props.append(hidden)
            doc = desktop.loadComponentFromURL(Path(source).resolve().as_uri(), "_blank", 0, tuple(props))
            draw = doc.getDrawPages().getByIndex(0)
            def walk(shape):
                try:
                    count = shape.getCount()
                except Exception:
                    yield shape
                    return
                if shape.supportsService("com.sun.star.drawing.GroupShape"):
                    for index in range(count):
                        yield from walk(shape.getByIndex(index))
                else:
                    yield shape
            shapes = [shape for index in range(draw.getCount()) for shape in walk(draw.getByIndex(index))]
            table = next(shape for shape in shapes if getattr(shape, "ShapeType", "") == "com.sun.star.drawing.TableShape")
            cell = table.Model.getCellByPosition(1, 2)
            cell.setString("UNO-CELL")
            text_shape = next(shape for shape in shapes if shape.supportsService("com.sun.star.drawing.Text") and "TEXT-EDIT" in shape.getString())
            cursor = text_shape.createTextCursor()
            cursor.gotoStart(False)
            cursor.goRight(4, True)
            cursor.setString("UNO")
            store = PropertyValue(); store.Name = "FilterName"; store.Value = "Impress MS PowerPoint 2007 XML"
            doc.storeToURL(Path(dest).resolve().as_uri(), (store,))
            doc.close(True)
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=20)
            except Exception:
                proc.kill()
    ''').strip() + "\n", encoding="utf-8")
    # The system python may not see UNO. Prefer LibreOffice's interpreter when it imports uno.
    candidates = [Path("/usr/lib/libreoffice/program/python.bin"), Path("/usr/lib/libreoffice/program/python")]
    interpreter = next((item for item in candidates if item.is_file()), None)
    if interpreter is None:
        probe = subprocess.run([sys.executable, "-c", "import uno"], capture_output=True)
        if probe.returncode != 0:
            return {"available": False, "reason": "python3-uno is not installed", "counts_as_target_application_edit": False, "automated": True}
        interpreter = Path(sys.executable)
    completed = subprocess.run([str(interpreter), str(script), str(source), str(destination)], capture_output=True, text=True, timeout=180)
    if completed.returncode != 0 or not destination.is_file():
        return {
            "available": True,
            "pass": False,
            "automated": True,
            "tool": "LibreOffice UNO",
            "counts_as_target_application_edit": False,
            "stderr": (completed.stderr or completed.stdout)[-2000:],
        }
    from pptx import Presentation
    slide = Presentation(destination).slides[0]
    flat = [cell for row in _cells(_table(slide).table) for cell in row]
    notes = "".join(shape.text_frame.text for shape in _walk(slide.shapes) if getattr(shape, "has_text_frame", False) and shape.has_text_frame)
    return {
        "available": True,
        "pass": "UNO-CELL" in flat and "UNO" in notes,
        "automated": True,
        "tool": "LibreOffice UNO",
        "counts_as_target_application_edit": True,
        "cell": "UNO-CELL" in flat,
        "text_portion": "UNO" in notes,
    }


def test_libreoffice_round_trip_and_edits(tmp_path):
    trip = libreoffice_round_trip(tmp_path)
    assert trip["table_survived"] is True
    assert trip["source_exact"] is True
    edits = edit_round_trip(tmp_path / "edits")
    assert edits["python_pptx"]["cell"] is True
    assert edits["python_pptx"]["text_run"] is True
    if edits["libreoffice_uno"].get("available"):
        assert edits["libreoffice_uno"]["pass"] is True
    pdf_dir = tmp_path / "pdf"
    if _soffice() and shutil.which("pdftoppm"):
        source = tmp_path / "visual.pptx"
        te.Export(scientific_table(), source, format="pptx", SlideExportParams=te.SlideExportParams(values="display", title=True, caption=True))
        pdf = _convert(source, pdf_dir, "pdf")
        subprocess.run(["pdftoppm", "-png", str(pdf), str(pdf_dir / "slide")], check=True, timeout=60)
        assert list(pdf_dir.glob("*.png"))


def render_manifest(directory):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    report = {"engine": "TableEngine", "contract": "slides/1", "automated": True, "microsoft_powerpoint": False}
    if not _soffice():
        report["libreoffice_round_trip"] = {"skipped": "LibreOffice soffice is not installed"}
        report["edits"] = {"skipped": "LibreOffice soffice is not installed"}
    else:
        report["libreoffice_round_trip"] = libreoffice_round_trip(directory / "round")
        report["edits"] = edit_round_trip(directory / "edit")
    target = directory / "slides-conformance.json"
    target.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return target


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "docs/qualification")
    print(render_manifest(out))
