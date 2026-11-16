"""Exercise the recovered designer through the owner session contract."""

from tempfile import TemporaryDirectory
from pathlib import Path

import pytest

from tableengine import (
    PivotSession,
    TableError,
    commit_proposal,
    load_document,
    pivot_measure,
    propose_pivot,
    save_document,
    table_style,
    serve_pivot,
)
from tableengine.pivot_examples import run


@pytest.fixture()
def business():
    with TemporaryDirectory() as directory:
        path = run(Path(directory) / "examples") / "business.json"
        source = load_document(path)
        catalog = {
            m["field"]: [m] for m in source["layout"]["pivot_contract"]["measures"]
        }
        catalog["amount"].append(
            pivot_measure(
                "amount", "count", authority="Fixture count", missing="exclude"
            )
        )
        yield path, source, catalog


def test_preview_undo_progress_and_durable_ack(business):
    path, original, measures = business

    def save(candidate):
        save_document(candidate, path)
        return "host-revision"

    session = PivotSession(
        original,
        dimensions=("zone", "period"),
        measures=measures,
        save=save,
        reopen=lambda: load_document(path),
    )

    def call(action, operation, **kwargs):
        return session.command(
            {
                "action": action,
                "expected_revision": session.snapshot()["revision"],
                "operation_id": operation,
                **kwargs,
            }
        )

    def preview(operation, method="count"):
        return call(
            "preview",
            operation,
            rows=["zone"],
            columns=["period"],
            values=list(measures),
            methods={
                field: method if field == "amount" else options[0]["method"]
                for field, options in measures.items()
            },
            filters=[],
            subtotals=False,
            total=True,
            measure_axis="columns",
            row_order=[],
            style={"theme": "dark"},
        )

    first = preview("first")
    assert first["preview"] and session.dirty
    assert first["plan"]["aggregation"]["measures"][0]["method"] == "count"
    assert session.snapshot() == original == load_document(path)
    preview("next")
    with pytest.raises(TableError, match="PREVIEW_REQUIRED"):
        call("commit", "invalid-preview", preview_id="first")
    call("commit", "apply-next", preview_id="next")
    assert session.snapshot()["sources"] == original["sources"]
    assert call("undo", "undo")["document"]["layout"] == original["layout"]
    assert (
        call("redo", "redo")["document"]["layout"]["pivot_contract"]["measures"][0][
            "method"
        ]
        == "count"
    )
    with pytest.raises(TableError, match="CLEAN_SESSION"):
        call("reopen", "too-early")
    saved = call("save", "save")
    assert saved["host_revision"] == "host-revision" and not session.dirty
    assert (
        call("reopen", "reopen")["document"]["layout"] == load_document(path)["layout"]
    )
    with pytest.raises(TableError, match="MEASURE_AUTHORITY"):
        preview("invalid", "supplied")
    with pytest.raises(TableError, match="STALE_REVISION"):
        session.command(
            {
                "action": "save",
                "operation_id": "stale",
                "expected_revision": original["revision"],
            }
        )
    assert "ag-grid.js" in session.page()
    assert session.asset("ag-grid.js")[1] == "text/javascript"


def test_failed_save_keeps_dirty_draft_and_native_original(business):
    path, original, measures = business

    def fail(candidate):
        raise TableError("STALE_HOST")

    session = PivotSession(
        original, dimensions=("zone", "period"), measures=measures, save=fail
    )
    command = {
        "expected_revision": original["revision"],
        "operation_id": "columns",
        "action": "columns",
        "columns": [{"id": "member", "width": 240, "pinned": "left"}],
    }
    state = session.command(command)
    with pytest.raises(TableError, match="STALE_HOST"):
        session.command(
            {
                "action": "save",
                "operation_id": "save",
                "expected_revision": state["base_revision"],
            }
        )
    assert session.dirty and load_document(path) == original
    assert session.snapshot()["layout"]["pivot_view"]["columns"][0]["width"] == 240


def test_standalone_owns_loopback_and_serves_an_existing_document(business):
    path, _, measures = business
    with serve_pivot(path, dimensions=("zone", "period"), measures=measures) as server:
        assert server.server_address[0] == "127.0.0.1"


def test_formatting_preserves_native_subtotals_and_response_is_detached(business):
    _, original, measures = business
    scopes = [
        {"rows_depth": 1, "columns_depth": 0},
        {"rows_depth": 0, "columns_depth": 0},
    ]
    original["layout"]["presentation"] = table_style(density="spacious")
    existing = original["layout"]["pivot_contract"]["measures"]
    original = commit_proposal(
        original,
        propose_pivot(
            original,
            rows=["zone"],
            columns=["period"],
            pivot_measure=existing,
            rows_are_disjoint=True,
            expected_revision=original["revision"],
            operation_id="custom-scope",
            totals=scopes,
        ),
    )
    session = PivotSession(original, dimensions=("zone", "period"), measures=measures)
    model = session.command(
        {
            "action": "preview",
            "expected_revision": original["revision"],
            "operation_id": "theme",
            "rows": ["zone"],
            "columns": ["period"],
            "values": list(measures),
            "methods": {m["field"]: m["method"] for m in existing},
            "filters": [],
            "subtotals": True,
            "total": True,
            "measure_axis": "columns",
            "row_order": [],
            "style": {"theme": "dark"},
        }
    )
    assert model["plan"]["aggregation"]["totals"] == scopes
    assert "rows" not in model["plan"] and "sources" not in model["document"]
    model["document"]["layout"]["rows"].clear()
    model["members"]["zone"].clear()
    model["measures"]["amount"].clear()
    applied = session.command(
        {
            "action": "commit",
            "expected_revision": original["revision"],
            "operation_id": "apply-theme",
            "preview_id": "theme",
        }
    )
    assert applied["document"]["layout"]["rows"] == ["zone"]
    assert applied["members"]["zone"] and applied["measures"]["amount"]
    assert applied["document"]["layout"]["presentation"]["density"] == "spacious"
    assert applied["document"]["layout"]["presentation"]["rules"] == []
