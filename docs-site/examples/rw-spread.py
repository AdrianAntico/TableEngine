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
    frame = load("treasury.csv").with_columns(
        pl.col("dgs2").cast(pl.Float64),
        pl.col("dgs10").cast(pl.Float64),
        pl.col("spread").cast(pl.Float64),
    )
    table = te.Table(
        frame,
        theme="journal",
        title="Treasury spread",
        subtitle="A cell is marked when the stored spread is below zero. Every spread in this window is positive.",
        ColumnStyleParams=te.ColumnStyleParams(
            ["date", "dgs2", "dgs10", "spread"],
            header={"date": "Date", "dgs2": "2-year", "dgs10": "10-year", "spread": "Spread"},
            digits={"dgs2": 2, "dgs10": 2, "spread": 2},
        ),
        ConditionalStyleParams=te.ConditionalStyleParams("spread", "lt", 0, fill="#7a3040", color="#fff6f7"),
        InteractionParams=QUIET,
    )

    dest = folder / "rw-spread.html"
    te.Export(table, dest)
    return [dest]

if __name__ == "__main__":
    render(Path("."))
