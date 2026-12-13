import polars as pl
import tableengine as te
from pathlib import Path

def render(folder):
    folder = Path(folder)
    clinic = pl.DataFrame({"region": ["North", "South", "West"], "visits": [18420, 15110, 9080]})
    table = te.Table(clinic, title="Clinic visits")
    dest = folder / "clinic.html"
    te.Export(table, dest)
    return [dest]

if __name__ == "__main__":
    render(Path("."))
