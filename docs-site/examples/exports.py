import polars as pl
import tableengine as te
from pathlib import Path

def render(folder):
    folder = Path(folder)
    clinic = pl.DataFrame({"region": ["North", "South", "West"], "visits": [18420, 15110, 9080]})
    table = te.Table(clinic, title="Clinic visits")
    html = folder / "exports.html"
    te.Export(table, html)
    te.Export(table, folder / "exports.csv", format="csv")
    return [html]

if __name__ == "__main__":
    render(Path("."))
