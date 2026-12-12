"""Run with an installed TableEngine on PYTHONPATH; output must be a new directory.
Serve the output over loopback, open candidate.html in Chrome, then run
browser-completion.js through Playwright CLI. R pages use the same six supplied rows.
"""
from pathlib import Path
import argparse
import polars as pl
import tableengine as te

parser = argparse.ArgumentParser()
parser.add_argument("output", type=Path)
args = parser.parse_args()
out = args.output.resolve()
out.mkdir(parents=True, exist_ok=False)
rows = pl.DataFrame({
    "Airport international arrivals terminal name": [
        "North terminal", "South terminal", "West terminal", None, "", "East terminal",
    ],
    "Value": [1.0000000000000002, -0.0, None, 4.0, None, 2.0],
})
table = te.Table(rows, title="Airport activity", ColumnStyleParams=te.ColumnStyleParams(
    column=rows.columns[0], width=160,
))
te.Export(table, str(out / "candidate.html"))
te.Save(table, str(out / "saved.json"))
te.Export(te.Open(str(out / "saved.json")), str(out / "reopened.html"))
assets = te.grid_assets()
page = (
    "<!doctype html><html><head><meta charset='utf-8'>"
    + "<style>" + Path(assets["style"]).read_text(encoding="utf8") + "</style>"
    + "<script>" + Path(assets["script"]).read_text(encoding="utf8") + "</script>"
    + "<script>" + Path(assets["boot"]).read_text(encoding="utf8") + "</script>"
    + "</head><body><div class='ag-header'>Host header</div>"
    + "<div class='te-toolbar'><button id='host-button'>Host button</button></div>"
    + te.Render(table, embed=True, id="one")
    + te.Render(te.Table(rows, theme="studio"), embed=True, id="two")
    + "</body></html>"
)
(out / "host.html").write_text(page, encoding="utf8")
large = pl.DataFrame({"row": list(range(20000)), **{
    "Measure " + str(i): [float(n+i) for n in range(20000)] for i in range(14)
}})
te.Export(te.Table(large, InteractionParams=te.InteractionParams(
    selection="multiple", editable=True,
)), str(out / "large.html"))
print(out)
