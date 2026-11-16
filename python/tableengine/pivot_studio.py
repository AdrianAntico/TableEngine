"""Python-native host for the recovered Pivot Studio field designer."""

from copy import deepcopy
from importlib.resources import files
import json

from . import core, presentation
from .authoring import commit_proposal, propose
from .grid import grid_assets
from .pivot import pivot_contract, propose_pivot_view
from ._pivot_grid import grid_plan


def _source(document):
    return next(
        item
        for item in document["sources"]
        if item["id"] == document["layout"]["source"]
    )


def _asset(name):
    return files("tableengine").joinpath("assets", name).read_bytes()


def _leaf_columns(columns):
    for column in columns:
        if "children" in column:
            yield from _leaf_columns(column["children"])
        else:
            yield column["field"]


class PivotSession:
    """Own one bounded TableSpec editing session with optional host-managed persistence.

    Supply the authorized dimension names and measure contracts. The browser can
    choose among them but cannot supply new source rows, authority, or aggregates.
    Save receives a copy of the current native document and must acknowledge
    durable success with a host revision. Reopen resolves the host's saved document.
    Call methods serially per session.
    """

    def __init__(self, document, *, dimensions, measures, save=None, reopen=None):
        self._dimensions = tuple(dict.fromkeys(dimensions))
        self._measures = {
            name: deepcopy(value if isinstance(value, list) else [value])
            for name, value in measures.items()
        }
        self._save = save
        self._reopen = reopen
        self._document = deepcopy(document)
        self._pending = None
        self._members = self._validate(self._document)
        self._dirty = False
        self._model(self._document)

    def _validate(self, document):
        core.validate(document)
        layout = document["layout"]
        source = _source(document)
        contract = layout.get("pivot_contract")
        fields = {field["id"] for field in source["fields"]}
        if (
            layout["mode"] != "pivot"
            or not contract
            or contract["rows_are_disjoint"] is not True
        ):
            raise core.TableError("PIVOT_CONTRACT_REQUIRED")
        if not set(self._dimensions) <= fields or not set(self._measures) <= fields:
            raise core.TableError("PIVOT_CATALOG_INVALID")
        if any(
            not options
            or any(option.get("field") != field for option in options)
            or len({option["method"] for option in options}) != len(options)
            for field, options in self._measures.items()
        ):
            raise core.TableError("PIVOT_CATALOG_INVALID")
        if not set(
            layout["rows"] + layout["columns"] + [f["field"] for f in layout["filters"]]
        ) <= set(self._dimensions):
            raise core.TableError("DIMENSION_AUTHORITY")
        if any(
            item not in self._measures.get(item["field"], ())
            for item in contract["measures"]
        ):
            raise core.TableError("MEASURE_AUTHORITY")
        sources = document["sources"]
        if (
            sum(len(s["rows"]) for s in sources) > 1000
            or sum(len(s["rows"]) * len(s["fields"]) for s in sources) > 20000
        ):
            raise core.TableError("PIVOT_DESIGNER_SOURCE_BOUND")
        members = {field: {} for field in self._dimensions}
        for row in source["rows"]:
            for field, values in members.items():
                value = row["values"][field]
                if value["type"] != "suppressed":
                    values.setdefault(core.canonical(value), value)
        if any(
            core.canonical(item["value"]) not in members[item["field"]]
            for item in layout["filters"]
        ):
            raise core.TableError("PIVOT_FILTER_AUTHORITY")
        return {field: list(values.values()) for field, values in members.items()}

    @property
    def dirty(self):
        return self._dirty or self._pending is not None

    def snapshot(self):
        return deepcopy(self._document)

    def _model(self, document, *, preview_id=None, diff=None):
        grid, plan = grid_plan(document)
        plan = {
            key: plan[key]
            for key in (
                "aggregation",
                "source_identity",
                "qualifications",
                "hierarchy",
                "presentation",
                "measure_semantics",
                "source_field_metadata",
            )
            if key in plan
        }
        visible = set(self._dimensions) | set(self._measures)
        plan["source_field_metadata"] = [
            field for field in plan["source_field_metadata"] if field["id"] in visible
        ]
        return deepcopy(
            {
                "document": {key: document[key] for key in ("layout", "revision")},
                "grid": grid,
                "plan": plan,
                "preview": preview_id is not None,
                "preview_id": preview_id,
                "base_revision": self._document["revision"],
                "diff": diff,
                "dimensions": self._dimensions,
                "measures": self._measures,
                "members": self._members,
                "dirty": self._dirty,
                "can_save": self._save is not None,
                "can_reopen": self._reopen is not None,
            }
        )

    def page(self):
        model = self._model(self._document)
        state = json.dumps(model, ensure_ascii=True, allow_nan=False).replace(
            "<", "\\u003c"
        )
        html = (
            files("tableengine")
            .joinpath("pivot-studio.html")
            .read_text(encoding="utf-8")
        )
        return html.replace(
            '<script src="ag-grid.js">',
            '<script type="application/json" id="pivot-state">'
            + state
            + '</script><script src="ag-grid.js">',
            1,
        )

    @staticmethod
    def asset(path):
        if path == "ag-grid.js":
            with open(grid_assets()["script"], "rb") as stream:
                return stream.read(), "text/javascript"
        if path == "pivot.js":
            return (
                _asset("pivot-runtime.js") + b"\n" + _asset("pivot-designer.js"),
                "text/javascript",
            )
        if path == "pivot.css":
            return _asset("pivot-studio.css"), "text/css"
        return None

    @staticmethod
    def _scopes(layout, rows, columns, subtotals, grand):
        if type(subtotals) is not bool or type(grand) is not bool:
            raise core.TableError("PIVOT_TOTAL_SCOPE")
        old = layout["pivot_contract"]["totals"]
        grand_total = {"rows_depth": 0, "columns_depth": 0}
        has_grand = grand_total in old
        has_subtotals = any(scope != grand_total for scope in old)
        same_axes = rows == layout["rows"] and columns == layout["columns"]
        if same_axes and has_grand == grand and has_subtotals == subtotals:
            return old
        if same_axes and has_subtotals == subtotals:
            totals = [scope for scope in old if scope != grand_total]
        else:
            regular = [
                {"rows_depth": depth, "columns_depth": len(layout["columns"])}
                for depth in range(1, len(layout["rows"]))
            ]
            if (
                not same_axes
                and subtotals
                and has_subtotals
                and [s for s in old if s != grand_total] != regular
            ):
                raise core.TableError(
                    "PIVOT_CHANGE_CUSTOM_TOTALS: disable custom subtotals before rearranging"
                )
            totals = (
                [
                    {"rows_depth": depth, "columns_depth": len(columns)}
                    for depth in range(1, len(rows))
                ]
                if subtotals
                else []
            )
        if grand and (rows or columns):
            totals.append(grand_total)
        return totals

    def _preview(self, request, expected, operation):
        document = self._document
        layout = document["layout"]
        rows, columns, fields = (request[key] for key in ("rows", "columns", "values"))
        if not all(
            isinstance(items, list) and all(isinstance(x, str) for x in items)
            for items in (rows, columns, fields)
        ):
            raise core.TableError("PIVOT_FIELDS")
        if len(columns) > 4:
            raise core.TableError("PIVOT_COLUMN_DEPTH")
        if not set(rows + columns) <= set(self._dimensions):
            raise core.TableError("DIMENSION_AUTHORITY")
        methods = request["methods"]
        if not isinstance(methods, dict):
            raise core.TableError("PIVOT_METHODS")
        measures = []
        for field in fields:
            item = next(
                (
                    m
                    for m in self._measures.get(field, ())
                    if m["method"] == methods.get(field)
                ),
                None,
            )
            if item is None:
                raise core.TableError("MEASURE_AUTHORITY")
            measures.append(item)
        filters = request["filters"]
        if not isinstance(filters, list) or any(
            not isinstance(item, dict) or set(item) != {"field", "value"}
            for item in filters
        ):
            raise core.TableError("PIVOT_FILTERS")
        for item in filters:
            if item["value"] not in self._members.get(item["field"], ()):
                raise core.TableError("FILTER_AUTHORITY")
        totals = self._scopes(
            layout, rows, columns, request["subtotals"], request["total"]
        )
        style = request["style"]
        if set(style) - {"theme", "accent", "density"}:
            raise core.TableError("PIVOT_STYLE")
        view = deepcopy(layout.get("pivot_view", {}))
        view["row_order"] = request["row_order"]
        changes = {
            "mode": "pivot",
            "rows": rows,
            "columns": columns,
            "values": fields,
            "filters": filters,
            "pivot_view": view,
            "presentation": presentation.table_style(
                **(layout.get("presentation", {}) | style)
            ),
            "pivot_contract": pivot_contract(
                grain=_source(document)["grain"],
                pivot_measure=measures,
                rows_are_disjoint=True,
                totals=totals,
                measure_axis=request["measure_axis"],
            ),
        }
        prepared = propose(
            document,
            expected_revision=expected,
            operation_id=operation,
            changes=changes,
        )
        candidate = commit_proposal(document, prepared)
        model = self._model(candidate, preview_id=operation, diff=prepared["diff"])
        self._pending = (operation, candidate)
        return model

    def command(self, request):
        """Apply one guarded designer operation and return the bounded current view."""
        if not isinstance(request, dict):
            raise core.TableError("PIVOT_REQUEST")
        action = request.get("action")
        expected, operation = request.get("expected_revision"), request.get(
            "operation_id"
        )
        document = self._document
        if not isinstance(action, str):
            raise core.TableError("PIVOT_ACTION")
        if type(expected) is not int or expected != document["revision"]:
            raise core.TableError("STALE_REVISION")
        if not isinstance(operation, str) or not operation or len(operation) > 128:
            raise core.TableError("PIVOT_OPERATION_ID")
        if action == "preview":
            self._pending = None
            return self._preview(request, expected, operation)
        if action == "commit":
            if self._pending is None or request.get("preview_id") != self._pending[0]:
                raise core.TableError("PREVIEW_REQUIRED")
            candidate = self._pending[1]
        elif action in {"undo", "redo"}:
            candidate = core.command(
                document,
                expected_revision=expected,
                operation_id=operation,
                action=action,
            )
        elif action in {"toggle", "columns"}:
            grid, _ = grid_plan(document)
            if action == "toggle":
                identity = request["id"]
                if not any(
                    row[".sc_row_id"] == identity and row["__can_expand"]
                    for row in grid["rows"]
                ):
                    raise core.TableError("PIVOT_NODE_UNKNOWN")
                collapsed = list(
                    document["layout"].get("pivot_view", {}).get("collapsed", ())
                )
                (
                    collapsed.remove(identity)
                    if identity in collapsed
                    else collapsed.append(identity)
                )
                settings = {"collapsed": collapsed}
            else:
                columns = request["columns"]
                if not {column["id"] for column in columns} <= set(
                    _leaf_columns(grid["columns"])
                ):
                    raise core.TableError("PIVOT_COLUMN_UNKNOWN")
                settings = {"columns": columns}
            proposal = propose_pivot_view(
                document, expected_revision=expected, operation_id=operation, **settings
            )
            candidate = commit_proposal(document, proposal)
        elif action in {"cancel", "save", "reopen"}:
            candidate = document
        else:
            raise core.TableError("PIVOT_ACTION")
        if action == "reopen":
            if self._reopen is None or self.dirty:
                raise core.TableError("PIVOT_REOPEN_REQUIRES_CLEAN_SESSION")
            candidate = deepcopy(self._reopen())
            members = self._validate(candidate)
        else:
            members = self._members
        model = self._model(candidate)
        if action == "save":
            if self._save is None or self._pending is not None:
                raise core.TableError("PIVOT_SAVE_REQUIRES_APPLIED_PREVIEW")
            acknowledgment = self._save(deepcopy(candidate))
            if not isinstance(acknowledgment, str) or not acknowledgment:
                raise core.TableError("PIVOT_SAVE_ACK_REQUIRED")
            model["host_revision"] = acknowledgment
            self._dirty = False
        elif action not in {"cancel", "reopen"}:
            self._dirty = self._dirty or candidate != document
        self._document, self._members, self._pending = candidate, members, None
        model.update(
            base_revision=candidate["revision"],
            dirty=self._dirty,
            members=deepcopy(members),
        )
        return model
