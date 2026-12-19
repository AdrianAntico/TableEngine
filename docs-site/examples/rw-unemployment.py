import polars as pl
import tableengine as te
from pathlib import Path


def load(name):
    path = Path(__file__).resolve().parents[1] / "real-world-gallery" / "data" / name
    return pl.read_csv(path, infer_schema_length=0)

def render(folder):
    folder = Path(folder)
    frame = load("unemployment.csv").with_columns(pl.col("rate").cast(pl.Float64))
    table = te.Table(
        frame,
        theme="journal",
        title="Unemployment rate",
        subtitle="Published percent. The latest print is 2026-11-01: 4.0.",
        ColumnStyleParams=te.ColumnStyleParams(
            column=["date", "rate"],
            header={"date": "Date", "rate": "Rate"},
            digits={"rate": 1},
        ),
        InteractionParams=te.InteractionParams(
            search=False, filtering=False, columnVisibility=False,
            pinning=False, copy=False, export=False,
        ),
    )

    dest = folder / "rw-unemployment.html"
    te.Export(table, dest)
    return [dest]

if __name__ == "__main__":
    render(Path("."))
