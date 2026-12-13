import polars as pl
import tableengine as te
from pathlib import Path

QUIET = te.InteractionParams(
    search=False, filtering=False, columnVisibility=False, pinning=False, copy=False, export=False,
)

def load(name):
    path = Path(__file__).resolve().parents[1] / "real-world-gallery" / "data" / name
    return pl.read_csv(path, infer_schema_length=0)

def render(folder):
    folder = Path(folder)
    frame = load("population.csv").with_columns(pl.col("depth").cast(pl.Int64))
    table = te.Table(
        frame,
        theme="journal",
        title="Population, 2024",
        subtitle="Countries under their regions. United States, 2024: 340003797.",
        HierarchyStyleParams=te.HierarchyStyleParams("depth"),
        ColumnStyleParams=te.ColumnStyleParams(
            ["region", "name", "depth", "population"],
            header={"region": "Region", "name": "Name", "depth": "Depth", "population": "Population"},
            width={"region": 400, "name": 320, "depth": 100, "population": 180},
        ),
        InteractionParams=QUIET,
    )

    dest = folder / "rw-population.html"
    te.Export(table, dest)
    return [dest]

if __name__ == "__main__":
    render(Path("."))
