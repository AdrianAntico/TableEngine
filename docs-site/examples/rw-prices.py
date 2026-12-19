import polars as pl
import tableengine as te
from pathlib import Path


def load(name):
    path = Path(__file__).resolve().parents[1] / "real-world-gallery" / "data" / name
    return pl.read_csv(path, infer_schema_length=0)

def render(folder):
    folder = Path(folder)
    frame = load("cpi.csv").with_columns(pl.col("index").cast(pl.Float64))
    table = te.Table(
        frame,
        theme="journal",
        title="Consumer price index",
        subtitle="Index level, 1982-84=100. The latest print is 2026-11-01: 337.196.",
        ColumnStyleParams=te.ColumnStyleParams(
            column=["date", "index"],
            header={"date": "Date", "index": "Index"},
            digits={"index": 3},
        ),
        InteractionParams=te.InteractionParams(
            search=False, filtering=False, columnVisibility=False,
            pinning=False, copy=False, export=False,
        ),
    )

    dest = folder / "rw-prices.html"
    te.Export(table, dest)
    return [dest]

if __name__ == "__main__":
    render(Path("."))
