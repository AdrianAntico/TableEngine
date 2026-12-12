"""Time a windowed grid payload against a full payload.

Writes docs/qualification/window-benchmark.json. The browser measurements use
headless Chrome. Cold is the first TableEngineGrid.mount in a fresh process.
Warm is a second mount after destroy, with the library already parsed.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

import polars as pl

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "qualification" / "window-benchmark.json"
CHROME = Path("/usr/bin/google-chrome-stable")
SIZES = (10_000, 100_000, 1_000_000)
WINDOW = 100


def frame(rows: int) -> pl.DataFrame:
    return pl.DataFrame({
        "label": [f"row-{index}" for index in range(rows)],
        "amount": [index / 4 for index in range(rows)],
        "n": list(range(rows)),
    })


def engine_case(rows: int, kind: str) -> dict:
    import tableengine as te

    started = time.perf_counter()
    if kind == "host":
        data = frame(WINDOW)
        table = te.Table(data, DataWindowParams=te.DataWindowParams(offset=0, limit=WINDOW, fullCount=rows), InteractionParams=te.InteractionParams(pagination=True, pageSize=100))
    else:
        data = frame(rows)
        window = None if kind == "full" else te.DataWindowParams(offset=0, limit=WINDOW, fullCount=rows)
        table = te.Table(
            data,
            DataWindowParams=window,
            InteractionParams=te.InteractionParams(pagination=True, pageSize=100),
        )
    admit = time.perf_counter() - started
    started = time.perf_counter()
    payload = te.grid_payload(table)
    payload_seconds = time.perf_counter() - started
    encoded = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    started = time.perf_counter()
    fragment = te.Render(table, embed=True, id="g")
    render_seconds = time.perf_counter() - started
    return {
        "rows": rows,
        "kind": kind,
        "admit_seconds": round(admit, 4),
        "payload_seconds": round(payload_seconds, 4),
        "render_seconds": round(render_seconds, 4),
        "payload_bytes": len(encoded),
        "fragment_bytes": len(fragment.encode("utf-8")),
        "loaded_rows": payload["count"],
        "full_count": payload["fullCount"],
        "materialization": payload["window"]["materialization"],
        "paint": payload["virtualization"]["paint"],
        "payload": payload,
        "fragment": fragment,
    }


def page(case: dict, assets: dict) -> str:
    fragment = case["fragment"].replace('TableEngineGrid.mount("g");', "")
    script = r"""
<script>
const host = document.getElementById("g-host");
function sample(label) {
  const started = performance.now();
  const api = TableEngineGrid.mount("g");
  const apiMs = performance.now() - started;
  let nodes = 0;
  api.forEachNode(function () { nodes += 1; });
  const sortStarted = performance.now();
  api.applyColumnState({ state: [{ colId: "amount", sort: "desc" }], defaultState: { sort: null } });
  const sortMs = performance.now() - sortStarted;
  const scrollStarted = performance.now();
  const displayed = api.getDisplayedRowCount();
  if (displayed) api.ensureIndexVisible(Math.min(50, displayed - 1));
  const scrollMs = performance.now() - scrollStarted;
  const pages = api.paginationGetTotalPages ? api.paginationGetTotalPages() : 1;
  const pageStarted = performance.now();
  if (api.paginationGoToPage && pages > 1) api.paginationGoToPage(pages - 1);
  const pageMs = performance.now() - pageStarted;
  const memory = performance.memory || null;
  return {
    label: label,
    apiMs: apiMs,
    sortMs: sortMs,
    scrollMs: scrollMs,
    pageMs: pageMs,
    nodes: nodes,
    pages: pages,
    displayed: displayed,
    heap: memory ? memory.usedJSHeapSize : null,
    api: TableEngineGrid.api("g") != null
  };
}
try {
  const cold = sample("cold");
  TableEngineGrid.destroy("g");
  const warm = sample("warm");
  document.getElementById("result").textContent = JSON.stringify({ cold: cold, warm: warm });
} catch (error) {
  document.getElementById("result").textContent = JSON.stringify({ ok: false, error: String(error && error.stack || error) });
}
</script>
"""
    return (
        "<!DOCTYPE html><html><head><meta charset='utf-8'><style>"
        + Path(assets["style"]).read_text(encoding="utf-8")
        + "</style></head><body><script>"
        + Path(assets["script"]).read_text(encoding="utf-8")
        + "</script><script>"
        + Path(assets["boot"]).read_text(encoding="utf-8")
        + "</script>"
        + fragment
        + "<pre id='result'></pre>"
        + script
        + "</body></html>"
    )


def browser(html: Path, timeout: float) -> dict:
    profile = tempfile.mkdtemp(prefix="te-bench-chrome-")
    try:
        completed = subprocess.run(
            [
                str(CHROME), "--headless=new", "--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage",
                f"--user-data-dir={profile}", "--no-first-run", "--enable-precise-memory-info",
                "--virtual-time-budget=20000", f"--timeout={int(timeout * 1000)}", "--dump-dom", html.as_uri(),
            ],
            capture_output=True,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired as exc:
        return {"ok": False, "timeout": True, "seconds": timeout, "error": str(exc)}
    finally:
        shutil.rmtree(profile, ignore_errors=True)
    text = completed.stdout.decode("utf-8", errors="replace")
    marker = 'id="result">'
    start = text.find(marker)
    if start < 0:
        err = completed.stderr.decode("utf-8", errors="replace")[-400:]
        return {"ok": False, "timeout": False, "error": err or text[-400:]}
    body = text[start + len(marker):].split("</pre>", 1)[0]
    try:
        measured = json.loads(body)
    except json.JSONDecodeError:
        return {"ok": False, "timeout": False, "error": body[:400]}
    measured["ok"] = bool(measured.get("cold", {}).get("api"))
    return measured


def public(case: dict, measured: dict) -> dict:
    out = {key: value for key, value in case.items() if key not in {"payload", "fragment"}}
    out["browser"] = measured
    return out


def r_engine() -> list[dict]:
    script = r"""
.libPaths(c("/tmp/te-rlib", .libPaths()))
library(TableEngine)
library(data.table)
one <- function(rows, kind) {
  page <- 100L
  if (identical(kind, "host")) {
    frame <- data.table(label = sprintf("row-%d", seq_len(page)), amount = seq_len(page) / 4, n = seq_len(page))
    started <- proc.time()[["elapsed"]]
    table <- Table(frame, DataWindowParams = DataWindowParams(offset = 0L, limit = page, fullCount = rows), InteractionParams = InteractionParams(pagination = TRUE, pageSize = page))
  } else {
    frame <- data.table(label = sprintf("row-%d", seq_len(rows)), amount = seq_len(rows) / 4, n = seq_len(rows))
    started <- proc.time()[["elapsed"]]
    window <- if (identical(kind, "full")) NULL else DataWindowParams(offset = 0L, limit = page, fullCount = rows)
    table <- Table(frame, DataWindowParams = window, InteractionParams = InteractionParams(pagination = TRUE, pageSize = page))
  }
  admit <- proc.time()[["elapsed"]] - started
  started <- proc.time()[["elapsed"]]
  payload <- grid_payload(table)
  list(rows = rows, kind = kind, admit_seconds = admit, payload_seconds = proc.time()[["elapsed"]] - started, loaded_rows = payload$count, full_count = payload$fullCount, materialization = payload$window$materialization)
}
sizes <- c(10000L, 100000L, 1000000L)
out <- list()
for (rows in sizes) for (kind in c("window", "host", "full")) {
  if (rows >= 1000000L && identical(kind, "full")) next
  out[[length(out) + 1L]] <- one(rows, kind)
}
cat(jsonlite::toJSON(out, auto_unbox = TRUE, digits = NA))
"""
    # The full one-million payload is measured in the browser section when it finishes.
    path = Path(tempfile.mkdtemp()) / "r-window.R"
    path.write_text(script, encoding="utf-8")
    completed = subprocess.run(["Rscript", str(path)], capture_output=True, text=True, timeout=300)
    if completed.returncode != 0:
        return [{"ok": False, "error": completed.stderr[-500:]}]
    return json.loads(completed.stdout)


def main() -> None:
    import tableengine as te

    assets = te.grid_assets()
    rows = []
    directory = Path(tempfile.mkdtemp(prefix="te-window-bench-"))
    try:
        for size in SIZES:
            for kind in ("window", "host", "full"):
                case = engine_case(size, kind)
                html = directory / f"{kind}-{size}.html"
                html.write_text(page(case, assets), encoding="utf-8")
                case["html_bytes"] = html.stat().st_size
                timeout = 150 if kind == "full" and size >= 1_000_000 else 90 if kind == "full" else 45
                measured = browser(html, timeout)
                rows.append(public(case, measured))
                print(kind, size, "loaded", case["loaded_rows"], "bytes", case["payload_bytes"], "browser", measured.get("ok"), flush=True)
    finally:
        shutil.rmtree(directory, ignore_errors=True)
    payload = {
        "chrome": str(CHROME),
        "window_rows": WINDOW,
        "note": "Cold is the first mount in a fresh browser process. Warm is the second mount after destroy. Heap is usedJSHeapSize when Chrome exposes performance.memory. Page time is paginationGoToPage of the last page when more than one page exists. R timings are payload construction with data.table and do not open a browser.",
        "cases": rows,
        "r_engine": r_engine(),
    }
    OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(OUT)


if __name__ == "__main__":
    main()
