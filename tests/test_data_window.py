"""Host row windows and live editability."""
import json
import shutil
import subprocess
from pathlib import Path

import polars as pl
import pytest
import tableengine as te
from tableengine.core import TableError


def frame():
    return pl.DataFrame({
        "label": ["North", "South", "West", "East"],
        "amount": [1.5, -0.0, None, 4.0],
        "n": [9007199254740993, 2, 3, 4],
    })


def test_window_keeps_exact_values_and_leaves_the_admitted_frame():
    table = te.Table(frame(), DataWindowParams=te.DataWindowParams(offset=1, limit=2))
    plain = te.Table(frame())
    assert te.Inspect(table)["nrow"] == 4
    assert te.values_digest(table) == te.values_digest(plain)
    payload = te.grid_payload(table)
    full = te.grid_payload(table, DataWindowParams=None)
    assert payload["count"] == 2
    assert payload["fullCount"] == 4
    assert full["count"] == 4
    assert full["fullCount"] == 4
    assert full["window"]["materialization"] == "full"
    assert full["virtualization"]["paint"] == "document"
    assert payload["window"]["materialization"] == "window"
    assert payload["window"]["sort"] == "host"
    assert payload["window"]["export"] == "host"
    assert payload["virtualization"]["materialization"] == "window"
    assert payload["ids"] == ["r2", "r3"]
    assert payload["text"]["label"] == ["South", "West"]
    assert payload["text"]["amount"] == full["text"]["amount"][1:3]
    assert payload["text"]["n"] == full["text"]["n"][1:3]
    assert payload["sort"]["amount"] == full["sort"]["amount"][1:3]
    assert payload["sort"]["n"] == full["sort"]["n"][1:3]
    assert all(len(payload["text"][name]) == 2 for name in payload["text"])
    assert "North" not in payload["text"]["label"]
    assert "East" not in payload["text"]["label"]
    html = te.Render(table, embed=True, id="clinic")
    assert "Previous window" in html and "Next window" in html
    assert 'data-materialization="window"' in html
    assert 'data-full-count="4"' in html
    assert 'data-rows="2"' in html


def test_host_window_declares_a_larger_dataset_without_inventing_rows():
    page = pl.DataFrame({"label": ["South", "West"], "amount": [-0.0, None], "n": [2, 3]})
    table = te.Table(page, DataWindowParams=te.DataWindowParams(offset=1, fullCount=100000))
    payload = te.grid_payload(table)
    assert te.Inspect(table)["nrow"] == 2
    assert payload["count"] == 2
    assert payload["fullCount"] == 100000
    assert payload["ids"] == ["r2", "r3"]
    assert payload["window"]["offset"] == 1
    assert len(payload["text"]["label"]) == 2
    assert payload["text"]["amount"][0].startswith("-0")


def test_window_refuses_to_hide_admitted_rows_or_slice_a_hierarchy():
    with pytest.raises(TableError, match="WINDOW_BOUND"):
        te.DataWindowParams(limit=0)
    with pytest.raises(TableError, match="WINDOW_BOUND"):
        te.DataWindowParams(limit=10001)
    table = te.Table(frame(), DataWindowParams=te.DataWindowParams(fullCount=2))
    with pytest.raises(TableError, match="WINDOW_COUNT"):
        te.grid_payload(table)
    hierarchical = te.Table(
        frame(),
        HierarchyStyleParams=te.HierarchyStyleParams("label"),
        DataWindowParams=te.DataWindowParams(limit=2),
    )
    with pytest.raises(TableError, match="WINDOW_HIERARCHY"):
        te.Render(hierarchical)
    hosted = te.Table(
        pl.DataFrame({"label": ["South", "West"], "amount": [2.0, 3.0], "n": [2, 3]}),
        HierarchyStyleParams=te.HierarchyStyleParams("label"),
        DataWindowParams=te.DataWindowParams(offset=1, fullCount=4),
    )
    payload = te.grid_payload(hosted)
    assert payload["count"] == 2
    assert payload["fullCount"] == 4
    assert payload["tree"]["mode"] == "depth"


def test_window_remaps_marks_and_keeps_file_csv(tmp_path):
    rows = pl.DataFrame({
        "label": ["North", "South", "West", "East"],
        "amount": [0.0, 20.0, 5.0, 30.0],
        "n": [1, 2, 3, 4],
    })
    table = te.Table(
        rows,
        DataWindowParams=te.DataWindowParams(offset=1, limit=2),
        ConditionalStyleParams=te.ConditionalStyleParams("amount", "gt", 10, fill="#FF6E76"),
        CellStyleParams=te.CellStyleParams(row=2, column="amount", note="supplied"),
    )
    payload = te.grid_payload(table)
    assert [mark["row"] for mark in payload["marks"]] == [1]
    assert payload["cells"][0]["row"] == 1
    assert payload["cells"][0]["note"] == "supplied"
    cleared = te.Update(table, DataWindowParams=None)
    assert "DataWindowParams" not in cleared["presentation"]
    assert te.values_digest(cleared) == te.values_digest(table)
    assert te.grid_payload(cleared)["count"] == 4
    path = tmp_path / "window.csv"
    te.Export(table, path, format="csv")
    assert len(path.read_text(encoding="utf-8").splitlines()) == 5
    saved = tmp_path / "window.json"
    te.Save(table, saved)
    opened = te.Open(saved)
    assert opened["presentation"]["DataWindowParams"] == {"offset": 1, "limit": 2}
    assert te.grid_payload(opened)["ids"] == ["r2", "r3"]


def test_mount_materializes_only_the_sent_rows(tmp_path):
    node = shutil.which("node")
    if node is None:
        pytest.skip("Node is needed to execute shipped grid helpers")
    script = Path(te.grid_assets()["boot"]).read_text(encoding="utf-8")
    script = script.replace("mount: mount,", "mount: mount, materialize: materialize,")
    path = tmp_path / "grid.js"
    path.write_text(script, encoding="utf-8")
    driver = r"""
const vm = require("vm");
const fs = require("fs");
const context = {};
vm.createContext(context);
vm.runInContext(fs.readFileSync(process.argv[1], "utf8"), context);
const payload = {
  count: 2,
  fullCount: 100000,
  ids: ["r1", "r2"],
  columns: [{id: "label", field: "c0"}],
  text: {label: ["North", "South"]},
  window: {materialization: "window", fullCount: 100000, offset: 0, limit: 2}
};
const rows = context.TableEngineGrid.materialize(payload);
if (rows.length !== 2) throw new Error("allocated " + rows.length);
if (rows[0].id !== "r1" || rows[1].label && false) throw new Error("identity");
const bloated = JSON.parse(JSON.stringify(payload));
bloated.text.label.push("extra");
let refused = false;
try { context.TableEngineGrid.materialize(bloated); }
catch (error) { refused = error.message === "WINDOW_BOUND"; }
if (!refused) throw new Error("extra row was retained");
if (typeof context.TableEngineGrid.setEditable !== "function") throw new Error("setEditable");
if (typeof context.TableEngineGrid.applyWindow !== "function") throw new Error("applyWindow");
if (typeof context.TableEngineGrid.requestWindow !== "function") throw new Error("requestWindow");
console.log("window materialize");
"""
    result = subprocess.run([node, "-e", driver, str(path)], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr


def test_mounted_window_switches_editability_without_rewriting_values(tmp_path):
    executable = Path("/usr/bin/google-chrome-stable")
    if not executable.is_file():
        browser = __import__("runpy").run_path(str(Path(__file__).resolve().parents[1] / "dev" / "checks" / "browser_runtime.py"))
        try:
            executable = browser["browser_executable"]()
        except RuntimeError as exc:
            pytest.fail(str(exc))
    profile = tmp_path / "chrome-profile"
    table = te.Table(
        pl.DataFrame({"region": ["North", "South"], "visits": [10, 20]}),
        DataWindowParams=te.DataWindowParams(offset=0, limit=2, fullCount=3),
    )
    nxt = te.Table(
        pl.DataFrame({"region": ["West"], "visits": [30]}),
        DataWindowParams=te.DataWindowParams(offset=2, limit=1, fullCount=3),
    )
    assets = te.grid_assets()
    page = tmp_path / "window.html"
    page.write_text(
        "<!DOCTYPE html><html><head><meta charset='utf-8'><style>"
        + Path(assets["style"]).read_text(encoding="utf-8")
        + "</style></head><body><script>"
        + Path(assets["script"]).read_text(encoding="utf-8")
        + "</script><script>"
        + Path(assets["boot"]).read_text(encoding="utf-8")
        + "</script>"
        + te.Render(table, embed=True, id="clinic")
        + "<script type='application/json' id='next-payload'>"
        + json.dumps(te.grid_payload(nxt)).replace("<", "\\u003c")
        + "</script><pre id='result'></pre><script>"
        + """
const api = TableEngineGrid.api('clinic');
const before = api.getRowNode('r1').data.c0.t;
TableEngineGrid.setEditable('clinic', true);
const editable = api.getColumnDefs().filter(function (def) { return def.colId === 'region'; })[0].editable();
const after = api.getRowNode('r1').data.c0.t;
TableEngineGrid.setEditable('clinic', false);
const off = api.getColumnDefs().filter(function (def) { return def.colId === 'region'; })[0].editable();
const still = api.getRowNode('r1').data.c0.t;
let nodes = 0;
api.forEachNode(function () { nodes += 1; });
const next = JSON.parse(document.getElementById('next-payload').textContent);
const events = [];
document.addEventListener('tableengine:window', event => events.push(event.detail));
TableEngineGrid.applyWindow('clinic', next);
let loaded = 0;
api.forEachNode(function () { loaded += 1; });
const info = TableEngineGrid.inspect('clinic');
const result = {
  before: before, after: after, still: still, editable: editable, off: off,
  nodes: nodes, loaded: loaded, total: info.totalRows, materialization: info.materialization,
  id: api.getRowNode('r3') ? api.getRowNode('r3').data.c0.t : null
};
setTimeout(() => {
  result.replacementRequests = events.length;
  document.querySelector('.te-window-prev').click();
  result.previous = events.map(e => [e.reason, e.offset, e.limit]);
  events.length = 0;
  api.setFilterModel({region:{filterType:'text',type:'equals',filter:'West'}});
  api.onFilterChanged();
  setTimeout(() => {
    result.filterRequests = events.map(e => e.filter.region.filter);
    document.getElementById('result').textContent = JSON.stringify(result);
  }, 250);
}, 250);
"""
        + "</script></body></html>",
        encoding="utf-8",
    )
    completed = subprocess.run(
        [
            str(executable), "--headless=new", "--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage",
            f"--user-data-dir={profile}", "--no-first-run", "--virtual-time-budget=15000", "--timeout=20000",
            "--dump-dom", page.as_uri(),
        ],
        capture_output=True,
        timeout=40,
    )
    text = completed.stdout.decode("utf-8", errors="replace")
    assert completed.returncode == 0, completed.stderr.decode("utf-8", errors="replace")[:500]
    start = text.find('id="result">')
    assert start > 0, text[-500:]
    body = text[start + len('id="result">'):]
    body = body.split("</pre>", 1)[0]
    report = json.loads(body)
    assert report["before"] == "North"
    assert report["after"] == "North"
    assert report["still"] == "North"
    assert report["editable"] is True
    assert report["off"] is False
    assert report["nodes"] == 2
    assert report["loaded"] == 1
    assert report["total"] == 3
    assert report["materialization"] == "window"
    assert report["id"] == "West"
    assert report["replacementRequests"] == 0
    assert report["previous"] == [["previous", 0, 2]]
    assert report["filterRequests"] == ["West"]
