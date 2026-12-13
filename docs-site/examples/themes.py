import polars as pl
import tableengine as te
from pathlib import Path

def render(folder):
    folder = Path(folder)
    clinic = pl.DataFrame({"region": ["North", "South", "West"], "visits": [18420, 15110, 9080]})
    quiet = te.InteractionParams(
        search=False, filtering=False, columnVisibility=False, pinning=False, copy=False, export=False,
    )
    written = []
    for name in te.theme_names():
        table = te.Table(clinic, theme=name, title=name, InteractionParams=quiet)
        dest = folder / f"theme-{name}.html"
        te.Export(table, dest)
        written.append(dest)
    return written

if __name__ == "__main__":
    render(Path("."))
