"""Pivot grid projection ported from ShinyCapabilitiesPrivate b10030ab."""

import hashlib, copy
from decimal import Decimal
from . import core
from .presentation import resolve_style


def identity(x):
    return hashlib.sha256(core.canonical(x).encode()).hexdigest()


def label(cell):
    if cell["type"] == "missing":
        return "Missing"
    if cell["type"] == "suppressed":
        return "Suppressed"
    return cell["raw"]


def _ordered(cell):
    kind = cell["type"]
    if kind in ("number", "integer", "decimal"):
        return ("numeric", Decimal(cell["raw"]))
    if kind == "missing":
        return ("missing", "")
    return (kind, str(cell.get("raw", "")))


def grid_plan(d):
    p = core.preview(d, limit=10000)
    l = d["layout"]
    view = l.get("pivot_view", {})
    source = next(s for s in d["sources"] if s["id"] == l["source"])
    metadata = {f["id"]: f for f in source["fields"]}
    presentation = resolve_style(d)
    semantics = {}
    for contract in l["pivot_contract"]["measures"]:
        field = contract["field"]
        method = contract["method"]
        source_unit = metadata[field].get("unit")
        output_unit = (
            source_unit if method in ("sum", "weighted_mean", "supplied") else None
        )
        item = dict(
            field=field,
            method=method,
            source_unit=source_unit,
            output_unit=output_unit,
            unit_basis=(
                "preserved measure unit"
                if method in ("sum", "weighted_mean", "supplied")
                else (
                    "count of records or distinct values"
                    if method in ("count", "distinct_count")
                    else "ratio: source-field units are not output units"
                )
            ),
            authority=contract["authority"],
        )
        if method == "ratio":
            item["numerator"] = contract["numerator"]
            item["denominator"] = contract["denominator"]
            item["numerator_unit"] = metadata[contract["numerator"]].get("unit")
            item["denominator_unit"] = metadata[contract["denominator"]].get("unit")
        semantics[field] = item

    def measure_label(field):
        if field is None:
            return "Value"
        unit = semantics[field]["output_unit"]
        return metadata[field].get("label", field) + (
            (" [" + unit + "]") if unit and presentation["units"] == "header" else ""
        )

    p["measure_semantics"] = list(semantics.values())
    p["source_field_metadata"] = source["fields"]
    if p.get("pivot_matched", 0) > 1500:
        raise ValueError("PIVOT_RESULT_BOUND: reduce dimensions or analytical scope")
    axis = l["pivot_contract"]["measure_axis"]
    nodes = {}
    roots = []
    leaves = {}
    groups = []
    column_ids = []

    def node(path, measure=None):
        key = identity([source["id"], l["rows"][: len(path)], path, measure])
        parent = node(path[:-1], measure) if len(path) > 1 else None
        if key not in nodes:
            name = label(path[-1]) if path else "Grand total"
            name += (" - " + measure_label(measure)) if measure else ""
            nodes[key] = {
                "record": {
                    ".sc_row_id": key,
                    "member": name,
                    "__depth": max(0, len(path) - 1),
                    "scope": "dimension" if len(path) < len(l["rows"]) else "detail",
                },
                "children": [],
                "path": path,
            }
            if parent:
                nodes[parent]["children"].append(key)
            else:
                roots.append(key)
        return key

    def column(path, measure):
        key = "c_" + identity([l["columns"][: len(path)], path, measure])[:24]
        if key in leaves:
            return key
        name = measure_label(measure)
        if len(leaves) >= 60:
            raise ValueError("PIVOT_COLUMN_BOUND: maximum 60 generated columns")
        dest = groups
        if not path:
            path = [{"type": "string", "raw": "All columns"}]
        for depth, c in enumerate(path):
            gid = "g_" + identity([l["columns"][: depth + 1], path[: depth + 1]])[:24]
            g = next((x for x in dest if x.get("groupId") == gid), None)
            if not g:
                g = {"groupId": gid, "headerName": label(c), "children": []}
                dest.append(g)
            dest = g["children"]
        leaf = dict(
            field=key,
            colId=key,
            headerName=name,
            scType="text",
            format="raw",
            scNumeric=True,
            width=150,
            sortable=False,
        )
        state = next((c for c in view.get("columns", []) if c["id"] == key), {})
        for prop in ("width", "pinned"):
            if prop in state:
                leaf[prop] = state[prop]
        dest.append(leaf)
        leaves[key] = leaf
        column_ids.append(key)
        return key

    for item in sorted(p["pivot"], key=lambda x: x["kind"] == "total"):
        coord = item["coordinates"]
        rp = [coord[f] for f in l["rows"] if f in coord]
        cp = [coord[f] for f in l["columns"] if f in coord]
        for m in l["pivot_contract"]["measures"]:
            nid = node(rp, m["field"] if axis == "rows" else None)
            cid = column(cp, m["field"] if axis == "columns" else None)
            value = item["values"][m["field"]]
            r = nodes[nid]["record"]
            r[cid] = label(value)
            r["scope"] = (
                "supplied/computed subtotal" if len(rp) < len(l["rows"]) else "detail"
            )
            r["__observation_count"] = item["observation_count"]
    if len(nodes) > 1000 or len(nodes) * (len(leaves) + 2) > 20000:
        raise ValueError("PIVOT_CELL_BOUND: maximum 1000 nodes and 20000 cells")
    order = view.get("row_order", [])

    def sorted_ids(ids):
        ids = sorted(ids, key=lambda k: core.canonical(nodes[k]["path"]))
        if order:
            depth = l["rows"].index(order[0]["field"])
            ids.sort(
                key=lambda k: (
                    _ordered(nodes[k]["path"][depth])
                    if len(nodes[k]["path"]) > depth
                    else ("", "")
                ),
                reverse=order[0]["descending"],
            )
        return ids

    visible = []
    collapsed = set(view.get("collapsed", []))

    def visit(nid):
        n = nodes[nid]
        r = copy.deepcopy(n["record"])
        r["__can_expand"] = bool(n["children"])
        r["__expanded"] = nid not in collapsed
        visible.append(r)
        if r["__expanded"]:
            for child in sorted_ids(n["children"]):
                visit(child)

    for nid in sorted_ids(roots):
        visit(nid)
    if len(l["columns"]) > 4:
        raise ValueError("PIVOT_COLUMN_DEPTH: maximum four column dimensions")
    columns = [
        dict(
            field="member",
            colId="member",
            headerName="Rows",
            scType="text",
            scTree=True,
            pinned="left",
            width=260,
            sortable=False,
        ),
        dict(
            field="scope",
            colId="scope",
            headerName="Scope",
            scType="text",
            width=150,
            sortable=False,
        ),
    ] + groups
    for c in columns[:2]:
        st = next((x for x in view.get("columns", []) if x["id"] == c["field"]), {})
        for prop in ("width", "pinned"):
            if prop in st:
                c[prop] = st[prop]
    p["hierarchy"] = {
        "visible": len(visible),
        "nodes": len(nodes),
        "columns": len(leaves),
        "cell_bound": 20000,
    }
    p["presentation"] = resolve_style(d)
    return (
        dict(
            rows=visible,
            columns=columns,
            columnState=[
                dict(colId=c["id"], **{k: v for k, v in c.items() if k != "id"})
                for c in view.get("columns", [])
            ],
            options=dict(
                selection="single",
                quick_filter=True,
                column_controls=False,
                copy_selected=False,
                density=(
                    p["presentation"]["density"]
                    if p["presentation"]["density"] in ("compact", "comfortable")
                    else "comfortable"
                ),
                publish_state=True,
                accessibility_mode="paginated",
                empty_message="No matching coordinates",
                loading_message="Loading pivot",
                animate_rows=False,
            ),
        ),
        p,
    )
