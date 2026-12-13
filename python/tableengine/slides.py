"""Native PowerPoint tables for the slides/1 contract.

Importing this module does not import the optional slides package. ``AddToSlide`` and
``Export(format="pptx")`` raise ``SLIDES_UNAVAILABLE`` until
``tableengine[slides]`` is installed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import platform
import re
import sys
import tempfile
from pathlib import Path

from tableengine.core import TableError, engine_capabilities
from tableengine.grid import _bands, _column_path, _hidden, _interaction, _tree
from tableengine.table import (
    _UNSET,
    _annotation_html,
    _canonical,
    _column_text,
    _column_widths,
    _effective_column,
    _effective_header,
    _resolved_tokens,
    _rule_mask,
)

_ENGINE = "TableEngine"
_SLIDE_WIDTH = 12192000
_SLIDE_HEIGHT = 6858000
_MARGIN = 457200
_EMU_PER_PX = 9525
_CONTROL = re.compile(r"[\x00-\x08\x0B\x0C\x0E-\x1F]")
_NS = "https://tableengine.dev/ns/slides/1"
_CUSTOM_XML = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/customXml"

_DROPPED = (
    ("sorting", "sorting"),
    ("filtering", "filtering"),
    ("search", "search"),
    ("selection", "selection"),
    ("pinning", "pinning"),
    ("resizing", "resizing"),
    ("reordering", "column reordering"),
    ("columnVisibility", "column visibility"),
    ("pagination", "pagination"),
    ("copy", "copy"),
    ("keyboard", "keyboard navigation"),
    ("editable", "browser editing"),
    ("export", "csv export"),
)


def _fail(code, component_id, part, detail):
    raise TableError(f"{code}: {component_id} {part}: {detail}", code)


def _control(value):
    return isinstance(value, str) and _CONTROL.search(value) is not None


def _check_text(value, component_id, part):
    if _control(value):
        _fail("SLIDES_TEXT_XML", component_id, part, "control character")


def _emu_int(value, name, component_id="frame"):
    if isinstance(value, bool) or not isinstance(value, int):
        _fail("SLIDES_FRAME", component_id, "frame", f"{name} must be an integer EMU")
    return value


def PptxFrameParams(left, top, width, height):
    """Component box in English Metric Units.

    914400 EMU is one inch. ``width`` and ``height`` are greater than zero.
    ``left`` and ``top`` are zero or greater. Floats, booleans, and ``None``
    raise ``SLIDES_FRAME``.
    """
    left = _emu_int(left, "left")
    top = _emu_int(top, "top")
    width = _emu_int(width, "width")
    height = _emu_int(height, "height")
    if left < 0 or top < 0:
        _fail("SLIDES_FRAME", "frame", "frame", "left and top must be zero or positive")
    if width <= 0 or height <= 0:
        _fail("SLIDES_FRAME", "frame", "frame", "width and height must be positive")
    return {"constructor": "PptxFrameParams", "left": left, "top": top, "width": width, "height": height}


def SlideExportParams(fallback="picture", picture=None, title=False, caption=False, alt_text=None, values="display", sidecar=True):
    """How one table is placed on a slide.

    ``fallback`` is ``picture`` or ``refuse``. ``values`` is ``display`` or
    ``exact``. ``title`` and ``caption`` draw the table's own title and caption
    inside the frame. ``alt_text`` overrides the accessible description.
    ``sidecar`` embeds the native table document on the package. Omitted
    arguments keep these defaults. Unknown arguments are refused.
    """
    if fallback not in ("picture", "refuse"):
        _fail("SLIDES_UNSUPPORTED", "options", "fallback", "must be picture or refuse")
    if values not in ("display", "exact"):
        _fail("SLIDES_UNSUPPORTED", "options", "values", "must be display or exact")
    for name, flag in (("title", title), ("caption", caption), ("sidecar", sidecar)):
        if not isinstance(flag, bool):
            _fail("SLIDES_UNSUPPORTED", "options", name, "must be true or false")
    if picture is not None and (not isinstance(picture, str) or not picture):
        _fail("SLIDES_PICTURE_REQUIRED", "options", "picture", "path must be a non-empty string")
    if alt_text is not None and not isinstance(alt_text, str):
        _fail("SLIDES_TEXT_XML", "options", "alt_text", "must be a string")
    _check_text(alt_text, "options", "alt_text")
    return {
        "constructor": "SlideExportParams",
        "fallback": fallback,
        "picture": picture,
        "title": title,
        "caption": caption,
        "alt_text": alt_text,
        "values": values,
        "sidecar": sidecar,
    }


def SlideTargetParams(path, index):
    """An existing ``.pptx`` file and a 0-based slide index.

    ``AddToSlide`` opens that deck, writes into the slide, and saves it
    atomically. It does not add a slide.
    """
    if not isinstance(path, str) or not path:
        _fail("SLIDES_TARGET", "slide", "path", "must be a file path")
    if isinstance(index, bool) or not isinstance(index, int) or index < 0:
        _fail("SLIDES_TARGET", "slide", "index", "must be a 0-based integer")
    return {"constructor": "SlideTargetParams", "path": path, "index": index}


def _require_frame(value):
    if not isinstance(value, dict) or value.get("constructor") != "PptxFrameParams":
        _fail("SLIDES_FRAME", "frame", "frame", "pass PptxFrameParams")
    return PptxFrameParams(value.get("left"), value.get("top"), value.get("width"), value.get("height"))


def _require_options(value):
    if value is None:
        return SlideExportParams()
    if not isinstance(value, dict) or value.get("constructor") != "SlideExportParams":
        _fail("SLIDES_UNSUPPORTED", "options", "SlideExportParams", "pass SlideExportParams")
    allowed = {"constructor", "fallback", "picture", "title", "caption", "alt_text", "values", "sidecar"}
    unknown = set(value) - allowed
    if unknown:
        _fail("SLIDES_UNSUPPORTED", "options", "SlideExportParams", "unknown field " + ", ".join(sorted(unknown)))
    return SlideExportParams(
        fallback=value.get("fallback", "picture"),
        picture=value.get("picture"),
        title=value.get("title", False),
        caption=value.get("caption", False),
        alt_text=value.get("alt_text"),
        values=value.get("values", "display"),
        sidecar=value.get("sidecar", True),
    )


def _require_target(value):
    if not isinstance(value, dict) or value.get("constructor") != "SlideTargetParams":
        _fail("SLIDES_TARGET", "slide", "slide", "pass SlideTargetParams")
    return SlideTargetParams(value.get("path"), value.get("index"))


def _require_table(table):
    if not isinstance(table, dict) or table.get("constructor") != "Table":
        raise TableError("UPDATE_OBJECT")
    if not table.get("order"):
        raise TableError("TABLE_COLUMNS")
    return table


def _component_id(table):
    found = []
    if isinstance(table.get("id"), str):
        found.append(table["id"])
    authoring = table.get("authoring") or {}
    supplied = authoring.get("supplied") if isinstance(authoring, dict) else None
    if isinstance(supplied, dict) and isinstance(supplied.get("id"), str):
        found.append(supplied["id"])
    title = (table.get("presentation") or {}).get("title")
    if isinstance(title, str) and title.strip():
        found.append(title.strip())
    for item in found:
        cleaned = "".join(ch if ch.isalnum() or ch in "-_." else "-" for ch in item).strip("-")
        if cleaned:
            return cleaned[:80]
    digest = table.get("values_digest")
    if isinstance(digest, str) and len(digest) >= 12:
        return "table-" + digest[:12]
    return "table"


def _pptx():
    try:
        import pptx
        from pptx.oxml.ns import qn
    except ImportError as exc:
        raise TableError("SLIDES_UNAVAILABLE: install tableengine[slides]") from exc
    return pptx, qn


_COMMIT_CACHE = {}


def _engine_commit():
    """Checkout SHA. ``TABLEENGINE_COMMIT`` wins on every call and is not cached.

    The discovered SHA does not change during a process. Walking parents on
    every table was a repeated stat of the same files.
    """
    env = os.environ.get("TABLEENGINE_COMMIT", "").strip()
    if env:
        return env
    if "sha" in _COMMIT_CACHE:
        return _COMMIT_CACHE["sha"]
    _COMMIT_CACHE["sha"] = _find_engine_commit()
    return _COMMIT_CACHE["sha"]


def _find_engine_commit():
    here = Path(__file__).resolve()
    for parent in here.parents:
        git = parent / ".git"
        if git.is_dir():
            head = (git / "HEAD").read_text(encoding="utf-8").strip()
            if head.startswith("ref:"):
                ref = git / head.split(" ", 1)[1].strip()
                if ref.is_file():
                    return ref.read_text(encoding="utf-8").strip()
            return head or None
        if git.is_file():
            text = git.read_text(encoding="utf-8").strip()
            if text.startswith("gitdir:"):
                real = Path(text.split(":", 1)[1].strip())
                if not real.is_absolute():
                    real = (parent / real).resolve()
                head = real / "HEAD"
                if head.is_file():
                    value = head.read_text(encoding="utf-8").strip()
                    if value.startswith("ref:"):
                        ref = real / value.split(" ", 1)[1].strip()
                        if ref.is_file():
                            return ref.read_text(encoding="utf-8").strip()
                    return value or None
    return None


_VERSIONS = None


def _versions():
    """Python and python-pptx versions for this process.

    ``pptx.__version__`` is the module that paints the slide.
    ``importlib.metadata.version`` lists every installed distribution on its
    first call, which this manifest does not need.
    """
    global _VERSIONS
    if _VERSIONS is None:
        import pptx
        _VERSIONS = (platform.python_version(), getattr(pptx, "__version__", None))
    return _VERSIONS


def _hex(value):
    if not isinstance(value, str):
        return None
    text = value.strip().lstrip("#")
    if len(text) == 3 and all(ch in "0123456789abcdefABCDEF" for ch in text):
        text = "".join(ch * 2 for ch in text)
    if len(text) != 6 or any(ch not in "0123456789abcdefABCDEF" for ch in text):
        return None
    return text.upper()


def _blend(left, right, amount):
    left, right = _hex(left), _hex(right)
    if not left or not right:
        return left or right or "FFFFFF"

    def channel(text, index):
        return int(text[index:index + 2], 16)

    mixed = []
    for index in (0, 2, 4):
        mixed.append(round(channel(left, index) * (1 - amount) + channel(right, index) * amount))
    return "".join(f"{part:02X}" for part in mixed)


def _family(value):
    if not isinstance(value, str) or not value.strip():
        return None
    first = value.split(",")[0].strip().strip("'\"")
    return first or None


def _row_px(font_px, density, header=False):
    pad = 14 if density != "compact" else 8
    if header:
        pad += 4
    return max(24 if header else 22, int(round(float(font_px) * 1.4)) + pad)


def _signed_zero(value):
    return isinstance(value, float) and value == 0.0 and math.copysign(1.0, value) < 0


def _exact_text(value, kind):
    if value is None:
        return None
    if kind == "logical":
        return "TRUE" if value else "FALSE"
    if kind == "integer":
        if isinstance(value, bool):
            raise TableError("INTEGER_RANGE")
        if isinstance(value, str):
            return value
        return str(int(value))
    if kind == "number":
        return repr(float(value))
    if isinstance(value, str):
        return value
    return str(value)


def _document_bytes(table):
    body = _canonical(table).replace("\r\n", "\n").rstrip("\n") + "\n"
    encoded = body.encode("utf-8")
    return encoded, hashlib.sha256(encoded).hexdigest()


def _view(table):
    from tableengine.data_window import prepare_window

    view, spec = prepare_window(table, _UNSET)
    if view is table:
        return table, spec
    carried = dict(view)
    carried["constructor"] = "Table"
    carried["authoring"] = table.get("authoring")
    carried["values_digest"] = table.get("values_digest")
    carried["id"] = table.get("id")
    return carried, spec


def _not_represented(presentation, values):
    interaction = _interaction(presentation)
    dropped = []
    for key, label in _DROPPED:
        if interaction.get(key):
            dropped.append(label)
    if presentation.get("HierarchyStyleParams"):
        dropped.append("hierarchy expand and collapse")
    if values == "exact" and presentation.get("UncertaintyStyleParams"):
        dropped.append("uncertainty interval composition")
    return dropped


def _lines(text, width_px):
    if not text:
        return 1
    width = max(16, width_px // 8)
    return max(1, sum(max(1, math.ceil(len(part) / width)) for part in str(text).splitlines()))


def _notes(table, options):
    presentation = table["presentation"]
    lines = []
    if options["caption"]:
        caption = presentation.get("caption")
        if isinstance(caption, str) and caption:
            lines.append(caption)
    for note in presentation.get("FootnoteStyleParams") or []:
        text = note.get("text") or ""
        marker = note.get("marker")
        lines.append(f"{marker} {text}".strip() if marker else text)
    for note in presentation.get("AnnotationStyleParams") or []:
        text = note.get("text") or ""
        column = note.get("column")
        lines.append(f"{column}: {text}" if column else text)
    return [line for line in lines if line]


def _title_lines(table, options):
    if not options["title"]:
        return []
    presentation = table["presentation"]
    lines = []
    title = presentation.get("title")
    subtitle = presentation.get("subtitle")
    if isinstance(title, str) and title:
        lines.append(title)
    if isinstance(subtitle, str) and subtitle:
        lines.append(subtitle)
    return lines


def _model(table, options):
    presentation = table["presentation"]
    order = list(table["order"])
    count = len(table["columns"][order[0]]) if order else 0
    tokens = _resolved_tokens(presentation)
    _, marks = _annotation_html(presentation.get("AnnotationStyleParams") or [])
    paths = []
    columns = []
    for column in order:
        style = _effective_column(presentation, column)
        header_style = _effective_header(presentation, column)
        kind = table["types"][column]
        numeric = kind in ("integer", "number")
        label = str(style.get("header") or column)
        mark = marks.get(column) or []
        if mark:
            label = label + " " + ",".join(mark)
        path = _column_path(style)
        paths.append(path)
        width, min_width, max_width = _column_widths(label, numeric, style, column)
        columns.append({
            "id": column,
            "kind": kind,
            "numeric": numeric,
            "label": label,
            "style": style,
            "header": header_style,
            "width": width if width is not None else min_width,
            "min": min_width,
            "max": max_width,
            "align": style.get("align") or ("right" if numeric else "left"),
        })
    hidden = {column: _hidden(table, column, count) for column in order}
    shown = {}
    exact = {}
    for column in order:
        kind = table["types"][column]
        if options["values"] == "exact":
            text = [_exact_text(value, kind) for value in table["columns"][column]]
        else:
            text = list(_column_text(table, column, table["columns"]))
        for row, flag in enumerate(hidden[column]):
            if flag:
                text[row] = "suppressed"
        shown[column] = text
        exact[column] = list(table["columns"][column])
    tree = _tree(table, order, count)
    depth = list(tree["depth"]) if tree else [0] * count
    parent = list(tree["expand"]) if tree else [False] * count
    fills = {column: [None] * count for column in order}
    colors = {column: [None] * count for column in order}
    for column in order:
        kind = table["types"][column]
        values = table["columns"][column]
        for rule in presentation.get("ConditionalStyleParams") or []:
            if rule.get("column") != column:
                continue
            mask = _rule_mask(table, column, values, kind, rule["comparison"], rule["value"])
            for row, hit in enumerate(mask):
                if hit and not hidden[column][row]:
                    if rule.get("fill"):
                        fills[column][row] = rule.get("fill")
                    if rule.get("color"):
                        colors[column][row] = rule.get("color")
        for cell in (presentation.get("CellStyleParams") or {}).values():
            if cell.get("column") != column:
                continue
            row = cell.get("row")
            if isinstance(row, bool) or not isinstance(row, int) or not 1 <= row <= count:
                continue
            index = row - 1
            if hidden[column][index]:
                continue
            if cell.get("fill"):
                fills[column][index] = cell.get("fill")
            if cell.get("color"):
                colors[column][index] = cell.get("color")
    bands = _bands(paths)
    band_depth = max((len(path) for path in paths), default=0)
    return {
        "bands": bands,
        "band_depth": band_depth,
        "colors": colors,
        "columns": columns,
        "count": count,
        "depth": depth,
        "fills": fills,
        "hidden": hidden,
        "order": order,
        "parent": parent,
        "shown": shown,
        "exact": exact,
        "tokens": tokens,
    }


def _layout(table, frame, options, model):
    cid = _component_id(table)
    tokens = model["tokens"]
    density = table["presentation"].get("density") or "comfortable"
    body_px = int(( _effective_column(table["presentation"], model["order"][0]).get("fontSize") or tokens.get("font_size") or 14))
    header_px = int(tokens.get("font_size") or body_px)
    for column in model["columns"]:
        if column["header"].get("fontSize"):
            header_px = max(header_px, int(column["header"]["fontSize"]))
    width_px = max(1, frame["width"] // _EMU_PER_PX)
    title = _title_lines(table, options)
    notes = _notes(table, options)
    for line in title + notes:
        _check_text(line, cid, "text")
    title_px = sum(_lines(line, width_px) for line in title) * _row_px(tokens.get("title_size") or header_px, density, header=True)
    notes_px = sum(_lines(line, width_px) for line in notes) * _row_px(body_px, density)
    title_h = title_px * _EMU_PER_PX
    notes_h = notes_px * _EMU_PER_PX
    if title_h + notes_h >= frame["height"]:
        _fail("SLIDES_TEXT_OVERFLOW", cid, "text", f"title and notes need {title_h + notes_h} EMU; frame has {frame['height']}")
    header_rows = model["band_depth"] + 1
    header_h = _row_px(header_px, density, header=True) * _EMU_PER_PX
    body_h = _row_px(body_px, density) * _EMU_PER_PX
    needed = header_rows * header_h + model["count"] * body_h
    available = frame["height"] - title_h - notes_h
    if needed > available:
        _fail(
            "SLIDES_TABLE_OVERFLOW",
            cid,
            "table",
            f"{model['count']} rows need {needed} EMU; frame has {frame['height']}",
        )
    return {
        "body_h": body_h,
        "body_px": body_px,
        "header_h": header_h,
        "header_px": header_px,
        "header_rows": header_rows,
        "needed": needed,
        "notes": notes,
        "notes_h": notes_h,
        "title": title,
        "title_h": title_h,
    }


def _scaled_widths(model, width):
    preferred = [max(1, int(column["width"])) for column in model["columns"]]
    minimums = [max(1, int(column["min"])) for column in model["columns"]]
    maximums = [max(minimums[index], int(column["max"])) for index, column in enumerate(model["columns"])]
    total = sum(preferred) or 1
    scale = width / (total * _EMU_PER_PX)
    raw = [value * _EMU_PER_PX * scale for value in preferred]
    assigned = [max(1, int(round(value))) for value in raw]
    assigned[-1] += width - sum(assigned)
    if assigned[-1] < 1:
        assigned[-1] = 1
    return assigned, scale


def _rgb(pptx, text):
    return pptx.dml.color.RGBColor.from_string(_hex(text) or "000000")


def _fill_cell(cell, color):
    from pptx.dml.color import RGBColor

    paint = _hex(color)
    if not paint:
        return
    cell.fill.solid()
    cell.fill.fore_color.rgb = RGBColor.from_string(paint)


def _border(qn, cell, color, edges=("lnL", "lnR", "lnT", "lnB"), width=6350):
    from lxml import etree

    paint = _hex(color) or "888888"
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    for edge in edges:
        line = tcPr.find(qn(f"a:{edge}"))
        if line is not None:
            tcPr.remove(line)
        line = etree.SubElement(tcPr, qn(f"a:{edge}"))
        line.set("w", str(width))
        fill = etree.SubElement(line, qn("a:solidFill"))
        solid = etree.SubElement(fill, qn("a:srgbClr"))
        solid.set("val", paint)


def _write_run(paragraph, text, family, size_px, color, bold, pptx):
    from pptx.util import Pt

    run = paragraph.add_run()
    run.text = "" if text is None else str(text)
    if family:
        run.font.name = family
    if size_px:
        run.font.size = Pt(round(float(size_px) * 0.75, 2))
    if color and _hex(color):
        run.font.color.rgb = _rgb(pptx, color)
    if bold is not None:
        run.font.bold = bool(bold)
    return run


def _align(pptx, paragraph, name):
    from pptx.enum.text import PP_ALIGN

    paragraph.alignment = {"left": PP_ALIGN.LEFT, "right": PP_ALIGN.RIGHT, "center": PP_ALIGN.CENTER}.get(name, PP_ALIGN.LEFT)


def _paint_cell(cell, text, align_name, family, size_px, color, bold, fill, border, missing, indent, pptx, qn):
    _check_text(text, "cell", "cell")
    cell.text = ""
    paragraph = cell.text_frame.paragraphs[0]
    _align(pptx, paragraph, align_name)
    if indent:
        paragraph._p.get_or_add_pPr().set("marL", str(int(indent)))
    if text:
        _write_run(paragraph, text, family, size_px, color, bold, pptx)
    if fill:
        _fill_cell(cell, fill)
    _border(qn, cell, border)
    if missing:
        _border(qn, cell, color or border, edges=("lnB",), width=12700)
    cell.text_frame.word_wrap = True


def _textbox(slide, left, top, width, height, lines, family, size_px, color, name, descr, pptx):
    shape = slide.shapes.add_textbox(left, top, width, height)
    shape.name = name
    _describe(shape, descr)
    frame = shape.text_frame
    frame.word_wrap = True
    frame.auto_size = None
    for index, line in enumerate(lines):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        _write_run(paragraph, line, family, size_px, color, None, pptx)
    return shape


def _describe(shape, descr):
    if not descr:
        return
    element = shape._element
    for node in element.iter():
        if node.tag.endswith("cNvPr"):
            node.set("descr", descr)
            return


def _shape_id(element):
    for node in element.iter():
        if node.tag.endswith("cNvPr") and node.get("id"):
            try:
                return int(node.get("id"))
            except ValueError:
                return None
    return None


def _max_shape_id(slide):
    best = 0
    for node in slide.shapes._spTree.iter():
        if node.tag.endswith("cNvPr") and node.get("id"):
            try:
                best = max(best, int(node.get("id")))
            except ValueError:
                continue
    return best


def _group(slide, elements, name, frame, descr, qn):
    from lxml import etree

    shape_id = _max_shape_id(slide) + 1
    group = etree.Element(qn("p:grpSp"))
    nv = etree.SubElement(group, qn("p:nvGrpSpPr"))
    identity = etree.SubElement(nv, qn("p:cNvPr"))
    identity.set("id", str(shape_id))
    identity.set("name", name)
    if descr:
        identity.set("descr", descr)
    etree.SubElement(nv, qn("p:cNvGrpSpPr"))
    etree.SubElement(nv, qn("p:nvPr"))
    props = etree.SubElement(group, qn("p:grpSpPr"))
    xfrm = etree.SubElement(props, qn("a:xfrm"))
    off = etree.SubElement(xfrm, qn("a:off"))
    off.set("x", str(frame["left"]))
    off.set("y", str(frame["top"]))
    ext = etree.SubElement(xfrm, qn("a:ext"))
    ext.set("cx", str(frame["width"]))
    ext.set("cy", str(frame["height"]))
    child_off = etree.SubElement(xfrm, qn("a:chOff"))
    child_off.set("x", str(frame["left"]))
    child_off.set("y", str(frame["top"]))
    child_ext = etree.SubElement(xfrm, qn("a:chExt"))
    child_ext.set("cx", str(frame["width"]))
    child_ext.set("cy", str(frame["height"]))
    tree = slide.shapes._spTree
    for element in elements:
        tree.remove(element)
        group.append(element)
    tree.append(group)
    return shape_id


def _embed_sidecar(package, payload, qn):
    from lxml import etree
    from pptx.opc.constants import RELATIONSHIP_TYPE as RT
    from pptx.opc.package import Part
    from pptx.opc.packuri import PackURI

    names = {str(part.partname) for part in package.iter_parts()}
    index = 1
    while f"/customXml/item{index}.xml" in names:
        index += 1
    partname = f"/customXml/item{index}.xml"
    root = etree.Element(f"{{{_NS}}}sidecar", nsmap={"tableengine": _NS})
    root.set("contract", "slides/1")
    document = etree.SubElement(root, f"{{{_NS}}}document")
    document.text = payload.decode("utf-8")
    blob = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
    part = Part(PackURI(partname), "application/xml", package, blob)
    package.presentation_part.relate_to(part, RT.CUSTOM_XML if hasattr(RT, "CUSTOM_XML") else _CUSTOM_XML)
    return partname


def _atomic_path(path, writer):
    path = Path(path)
    if path.is_dir() or not path.parent.is_dir():
        raise TableError("SAVE_DIRECTORY")
    fd, temporary = tempfile.mkstemp(prefix=".te-slide-", dir=path.parent)
    os.close(fd)
    try:
        writer(temporary)
        os.replace(temporary, path)
    except Exception:
        if os.path.exists(temporary):
            os.remove(temporary)
        raise
    return str(path)


def _share_key(family, size_px, color, bold, fill, border, missing, indent):
    return (
        family,
        None if size_px is None else float(size_px),
        color,
        None if bold is None else bool(bold),
        fill,
        border,
        bool(missing),
        int(indent or 0),
    )


_ALIGN_XML = {"left": "l", "right": "r", "center": "ctr"}
# The first painted cell of a style. Continuation pages reuse it instead of
# walking the python-pptx setters again. The key has no text and no alignment.
_STYLE_PROTOTYPE = {}


def _styled_paragraph(clone):
    try:
        paragraph = clone[0][-1]
    except (IndexError, TypeError):
        return None
    if not paragraph.tag.endswith("}p") or not len(paragraph) or not paragraph[0].tag.endswith("}pPr"):
        return None
    return paragraph


def _retarget_existing(clone, shown, align, qn):
    nodes = clone.findall(".//" + qn("a:t"))
    if shown and not nodes:
        return None
    # An empty painted cell has no run. Leaving the prototype run would
    # write an empty a:t that _paint_cell never writes.
    if not shown:
        for run in list(clone.findall(".//" + qn("a:r"))):
            parent = run.getparent()
            if parent is not None:
                parent.remove(run)
    else:
        nodes[0].text = shown
        for extra in nodes[1:]:
            parent = extra.getparent()
            if parent is not None:
                parent.remove(extra)
    paragraph = clone.find(".//" + qn("a:pPr"))
    if paragraph is not None:
        paragraph.set("algn", align)
    return clone


def _retarget_clone(prototype, text, align_name, qn):
    from copy import copy

    clone = copy(prototype)
    shown = "" if text is None else str(text)
    align = _ALIGN_XML.get(align_name, "l")
    paragraph = _styled_paragraph(clone)
    direct = paragraph is not None and (not shown or (len(paragraph) >= 2 and paragraph[1][-1].tag.endswith("}t")))
    if not direct:
        return _retarget_existing(clone, shown, align, qn)
    paragraph[0].set("algn", align)
    if not shown:
        for run in list(paragraph)[1:]:
            paragraph.remove(run)
        return clone
    paragraph[1][-1].text = shown
    return clone


def _paint_shared(cell, text, align_name, family, size_px, color, bold, fill, border, missing, indent, pptx, qn, role, prototypes):
    """Reuse one painted cell for a matching fill, font, and border.

    The prototype is the first plain cell of that style in this process, so
    later tables and continuation pages copy it. Alignment and text are
    written onto the copy. Indent, a missing-value border, a bold body cell,
    and a cell with no role still go through _paint_cell. Row heights are
    unchanged. ``prototypes`` still records the first plain cell of each role
    for this table.
    """
    from copy import deepcopy

    if role is None:
        _paint_cell(cell, text, align_name, family, size_px, color, bold, fill, border, missing, indent, pptx, qn)
        return
    key = _share_key(family, size_px, color, bold, fill, border, missing, indent)
    plain = (not missing) and int(indent or 0) == 0 and (role == "header" or not bold)
    stored = _STYLE_PROTOTYPE.get(key) if plain else None
    if stored is None and plain:
        local = prototypes.get(role)
        if local is not None and local["key"] == key:
            stored = local["tc"]
    if stored is not None:
        # The clone replaces the cell before _paint_cell. The text check is the
        # same function the painted cell uses, and a refusal does not fall through.
        _check_text(text, "cell", "cell")
        clone = _retarget_clone(stored, text, align_name, qn)
        if clone is not None:
            cell._tc.getparent().replace(cell._tc, clone)
            return
    _paint_cell(cell, text, align_name, family, size_px, color, bold, fill, border, missing, indent, pptx, qn)
    if plain and text:
        tc = deepcopy(cell._tc)
        _STYLE_PROTOTYPE.setdefault(key, tc)
        if prototypes.get(role) is None:
            prototypes[role] = {"key": key, "tc": tc}


def _write_table(slide, table_model, layout, frame, name, descr, pptx, qn):
    rows = layout["header_rows"] + table_model["count"]
    cols = len(table_model["columns"])
    top = frame["top"] + layout["title_h"]
    shape = slide.shapes.add_table(rows, cols, frame["left"], top, frame["width"], layout["needed"])
    shape.name = name
    _describe(shape, descr)
    table = shape.table
    tblPr = table._tbl.find(qn("a:tblPr"))
    if tblPr is None:
        from lxml import etree

        tblPr = etree.Element(qn("a:tblPr"))
        table._tbl.insert(0, tblPr)
    tblPr.set("firstRow", "1")
    tblPr.set("bandRow", "1")
    widths, scale = _scaled_widths(table_model, frame["width"])
    # The column and row setters notify the frame by summing every column or
    # row on each assignment. The saved size is that sum, so write it once.
    for index, width in enumerate(widths):
        table.columns[index]._gridCol.w = width
    for index in range(layout["header_rows"]):
        table.rows[index]._tr.h = layout["header_h"]
    for index in range(table_model["count"]):
        table.rows[layout["header_rows"] + index]._tr.h = layout["body_h"]
    shape.width = sum(int(table.columns[index].width) for index in range(cols))
    shape.height = sum(int(table.rows[index].height) for index in range(rows))
    tokens = table_model["tokens"]
    border = tokens.get("grid") or tokens.get("border") or "#888888"
    header_fill = tokens.get("surface") or tokens.get("background") or "#FFFFFF"
    body_fill = tokens.get("background") or "#FFFFFF"
    band_fill = _blend(body_fill, tokens.get("foreground") or "#000000", 0.08)
    family = _family(tokens.get("font_family"))
    header_rows = layout["header_rows"]
    prototypes = {}
    for band in table_model["bands"]:
        row = band["level"]
        start = band["start"]
        span = band["span"]
        label = band["label"] or ""
        _check_text(label, "header", "header")
        origin = table.cell(row, start)
        if span > 1:
            origin.merge(table.cell(row, start + span - 1))
        column = table_model["columns"][start]
        _paint_cell(
            origin, label, column["header"].get("align") or column["align"], family,
            column["header"].get("fontSize") or layout["header_px"],
            column["header"].get("color") or tokens.get("label") or tokens.get("foreground"),
            (column["header"].get("fontWeight") or 0) >= 600,
            column["header"].get("fill") or header_fill, border, False, 0, pptx, qn,
        )
    for index, column in enumerate(table_model["columns"]):
        _check_text(column["label"], "header", "header")
        cell = table.cell(header_rows - 1, index)
        weight = column["header"].get("fontWeight")
        _paint_shared(
            cell, column["label"], column["header"].get("align") or column["align"],
            _family(column["style"].get("fontFamily")) or family,
            column["header"].get("fontSize") or layout["header_px"],
            column["header"].get("color") or tokens.get("label") or tokens.get("foreground"),
            None if weight is None else weight >= 600,
            column["header"].get("fill") or header_fill, border, False, 0, pptx, qn,
            "header", prototypes,
        )
    for row in range(table_model["count"]):
        for index, column in enumerate(table_model["columns"]):
            name_id = column["id"]
            text = table_model["shown"][name_id][row]
            missing = text is None
            if missing:
                text = ""
            indent = 0
            if index == 0 and table_model["depth"][row]:
                indent = (12 + int(table_model["depth"][row]) * 20) * _EMU_PER_PX
            fill = table_model["fills"][name_id][row]
            if not fill:
                fill = band_fill if row % 2 else body_fill
            color = table_model["colors"][name_id][row] or column["style"].get("color") or tokens.get("foreground")
            if table_model["hidden"][name_id][row] or missing:
                color = tokens.get("muted") or color
            bold = bool(table_model["parent"][row] and index == 0)
            if fill == band_fill:
                role = "band"
            elif fill == body_fill:
                role = "body"
            else:
                role = None
            _paint_shared(
                table.cell(header_rows + row, index), text, column["align"],
                _family(column["style"].get("fontFamily")) or family,
                column["style"].get("fontSize") or layout["body_px"],
                color, bold, fill, border, missing, indent, pptx, qn,
                role, prototypes,
            )
    return shape, scale


def _counts(model):
    exact_values = 0
    signed_zero = 0
    missing = 0
    for column in model["columns"]:
        kind = column["kind"]
        for row, value in enumerate(model["exact"][column["id"]]):
            if model["hidden"][column["id"]][row]:
                continue
            if value is None:
                missing += 1
                continue
            if kind not in ("integer", "number"):
                continue
            exact_values += 1
            if kind == "number" and _signed_zero(value):
                signed_zero += 1
    return exact_values, signed_zero, missing


def _inside(shape, frame):
    box = shape._element
    off = None
    ext = None
    for node in box.iter():
        if node.tag.endswith("off") and off is None:
            off = node
        elif node.tag.endswith("ext") and ext is None:
            ext = node
        if off is not None and ext is not None:
            break
    if off is None or ext is None:
        return
    left = int(off.get("x") or 0)
    top = int(off.get("y") or 0)
    width = int(ext.get("cx") or 0)
    height = int(ext.get("cy") or 0)
    if left < frame["left"] or top < frame["top"] or left + width > frame["left"] + frame["width"] or top + height > frame["top"] + frame["height"]:
        _fail("SLIDES_FRAME", "frame", "geometry", "a shape extends outside the frame")


def _add(table, slide, frame, options, slide_index):
    pptx, qn = _pptx()
    table = _require_table(table)
    cid = _component_id(table)
    view, spec = _view(table)
    model = _model(view, options)
    layout = _layout(view, frame, options, model)
    for column in model["columns"]:
        for text in model["shown"][column["id"]]:
            if text is not None:
                _check_text(text, cid, column["id"])
    before = _max_shape_id(slide)
    tokens = model["tokens"]
    descr = options["alt_text"] or view["presentation"].get("caption") or view["presentation"].get("title") or f"Table {cid}"
    _check_text(descr, cid, "alt_text")
    family = _family(tokens.get("font_family"))
    color = tokens.get("foreground")
    made = []
    if layout["title"]:
        title = _textbox(
            slide, frame["left"], frame["top"], frame["width"], layout["title_h"], layout["title"],
            family, tokens.get("title_size") or layout["header_px"], tokens.get("title_color") or color,
            f"{_ENGINE}:{cid}:title", descr, pptx,
        )
        made.append(("title", "text", title, None))
    table_shape, scale = _write_table(slide, model, layout, frame, f"{_ENGINE}:{cid}:table", descr, pptx, qn)
    made.append(("table", "table", table_shape, None))
    if layout["notes"]:
        notes = _textbox(
            slide, frame["left"], frame["top"] + frame["height"] - layout["notes_h"], frame["width"], layout["notes_h"],
            layout["notes"], family, layout["body_px"], tokens.get("muted") or color,
            f"{_ENGINE}:{cid}:notes", descr, pptx,
        )
        made.append(("notes", "text", notes, None))
    for _kind, _pptx_type, shape, _reason in made:
        _inside(shape, frame)
    elements = [shape._element for _kind, _pptx_type, shape, _reason in made]
    group_id = None
    if len(elements) > 1:
        group_id = _group(slide, elements, f"{_ENGINE}:{cid}:component", frame, descr, qn)
    ids = []
    for kind, pptx_type, shape, reason in made:
        found = _shape_id(shape._element)
        if found is None or found <= before:
            _fail("SLIDES_TARGET", cid, "shape", "shape id did not advance")
        ids.append(found)
        if found in ids[:-1]:
            _fail("SLIDES_TARGET", cid, "shape", "duplicate shape id")
    objects = []
    for (kind, pptx_type, shape, reason), shape_id in zip(made, ids):
        record = {
            "shape_id": shape_id,
            "name": shape.name,
            "kind": "table" if kind == "table" else "text",
            "pptx_type": "table" if kind == "table" else "text",
            "editability": "native",
            "fallback_reason": reason,
        }
        if kind == "table":
            record["rows"] = layout["header_rows"] + model["count"]
            record["columns"] = len(model["columns"])
            record["column_scale"] = scale
        objects.append(record)
    if group_id is not None:
        objects.append({
            "shape_id": group_id,
            "name": f"{_ENGINE}:{cid}:component",
            "kind": "group",
            "pptx_type": "group",
            "editability": "native",
            "fallback_reason": None,
        })
    document, digest = _document_bytes(table)
    part = None
    if options["sidecar"]:
        part = _embed_sidecar(slide.part.package, document, qn)
    exact_values, signed_zero, missing = _counts(model)
    python_version, pptx_version = _versions()
    return {
        "contract": "slides/1",
        "engine": _ENGINE,
        "engine_version": engine_capabilities()["package_version"],
        "engine_commit": _engine_commit(),
        "executor": "python",
        "python": python_version,
        "python_pptx": pptx_version,
        "component_id": cid,
        "component_kind": "Table",
        "slide_index": slide_index,
        "frame": {"left": frame["left"], "top": frame["top"], "width": frame["width"], "height": frame["height"]},
        "objects": objects,
        "editability": "native",
        "numeric": {
            "exact_values": exact_values,
            "signed_zero": signed_zero,
            "missing": missing,
            "workbook_exact": True,
        },
        "not_represented": _not_represented(view["presentation"], options["values"]),
        "row_window": {
            "offset": spec["offset"],
            "limit": spec["limit"],
            "fullCount": spec["fullCount"],
            "materialization": spec["materialization"],
            "rows_written": model["count"],
        },
        "sidecar": {"part": part, "document_sha256": digest},
    }


def _slide_index(slide):
    slides = getattr(slide, "_parent", None)
    if slides is None:
        return 0
    for index, item in enumerate(slides):
        if getattr(item, "part", None) is slide.part:
            return index
    return 0


def _live_slide(value):
    return not isinstance(value, dict) and hasattr(value, "shapes") and hasattr(value, "part")


def AddToSlide(component, slide, PptxFrameParams, SlideExportParams=None):
    """Write one native editable table into an existing slide.

    ``slide`` is a live Slide from the slides extra, or a ``SlideTargetParams``. The frame is
    required. The call does not add slides and does not change slide size.
    """
    table = _require_table(component)
    frame = _require_frame(PptxFrameParams)
    options = _require_options(SlideExportParams)
    if isinstance(slide, dict):
        target = _require_target(slide)
        pptx, _qn = _pptx()
        path = Path(target["path"])
        if not path.is_file():
            _fail("SLIDES_TARGET", _component_id(table), "slide", "the pptx file does not exist")
        presentation = pptx.Presentation(str(path))
        if target["index"] >= len(presentation.slides):
            _fail("SLIDES_TARGET", _component_id(table), "slide", f"index {target['index']} is outside this deck")
        manifest = _add(table, presentation.slides[target["index"]], frame, options, target["index"])
        _atomic_path(path, presentation.save)
        return manifest
    if _live_slide(slide):
        return _add(table, slide, frame, options, _slide_index(slide))
    _fail("SLIDES_TARGET", _component_id(table), "slide", "pass a live Slide from the slides extra, or SlideTargetParams")


def _blank_layout(presentation):
    for layout in presentation.slide_layouts:
        if str(getattr(layout, "name", "")).lower() == "blank":
            return layout
    return presentation.slide_layouts[len(presentation.slide_layouts) - 1]


def _default_frame():
    return PptxFrameParams(_MARGIN, _MARGIN, _SLIDE_WIDTH - 2 * _MARGIN, _SLIDE_HEIGHT - 2 * _MARGIN)


def export_pptx(table, path, frame, options):
    """Write a one-slide 16:9 deck and ``<name>.slides.json`` beside it."""
    table = _require_table(table)
    options = _require_options(options)
    frame = _default_frame() if frame is None else _require_frame(frame)
    pptx, _qn = _pptx()
    presentation = pptx.Presentation()
    presentation.slide_width = _SLIDE_WIDTH
    presentation.slide_height = _SLIDE_HEIGHT
    slide = presentation.slides.add_slide(_blank_layout(presentation))
    manifest = _add(table, slide, frame, options, 0)
    _atomic_path(path, presentation.save)
    sidecar = str(Path(path).with_suffix(".slides.json"))
    text = json.dumps(manifest, indent=2, ensure_ascii=False) + "\n"
    _atomic_path(sidecar, lambda temporary: Path(temporary).write_text(text, encoding="utf-8"))
    return manifest


def _json_object(text, code, part):
    try:
        value = json.loads(text)
    except json.JSONDecodeError as exc:
        _fail(code, "options", part, "JSON object required")
    if not isinstance(value, dict):
        _fail(code, "options", part, "JSON object required")
    return value


def _frame_json(text):
    value = _json_object(text, "SLIDES_FRAME", "frame")
    unknown = set(value) - {"constructor", "left", "top", "width", "height"}
    if unknown:
        _fail("SLIDES_FRAME", "frame", "frame", "unknown field " + ", ".join(sorted(unknown)))
    return PptxFrameParams(value.get("left"), value.get("top"), value.get("width"), value.get("height"))


def _options_json(text):
    if text is None:
        return SlideExportParams()
    value = _json_object(text, "SLIDES_UNSUPPORTED", "SlideExportParams")
    value["constructor"] = "SlideExportParams"
    return _require_options(value)


def main(argv=None):
    """``python -m tableengine.slides add|export``. The manifest is JSON on stdout."""
    parser = argparse.ArgumentParser(prog="python -m tableengine.slides")
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("add")
    add.add_argument("--component", required=True)
    add.add_argument("--target", required=True)
    add.add_argument("--index", required=True, type=int)
    add.add_argument("--frame", required=True)
    add.add_argument("--options")
    export = commands.add_parser("export")
    export.add_argument("--component", required=True)
    export.add_argument("--target", required=True)
    export.add_argument("--frame")
    export.add_argument("--options")
    args = parser.parse_args(argv)
    try:
        from tableengine.table import Open

        table = Open(args.component)
        if table.get("constructor") != "Table":
            raise TableError("UPDATE_OBJECT")
        frame = _frame_json(args.frame) if args.frame else None
        options = _options_json(args.options)
        if args.command == "add":
            if frame is None:
                _fail("SLIDES_FRAME", _component_id(table), "frame", "pass PptxFrameParams")
            manifest = AddToSlide(table, SlideTargetParams(args.target, args.index), frame, options)
        else:
            manifest = export_pptx(table, args.target, frame, options)
    except TableError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(json.dumps(manifest, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
