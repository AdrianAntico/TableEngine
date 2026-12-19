import polars as pl
import tableengine as te
from pathlib import Path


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
        title="Treasury yields",
        subtitle="Ten-year minus two-year, as stored for this page. Latest, 2026-12-10: 4.78, 4.93, spread 0.15.",
        HeaderPathParams=te.HeaderPathParams(column=["dgs2", "dgs10", "spread"], level="Percent"),
        ColumnStyleParams=te.ColumnStyleParams(
            column=["date", "dgs2", "dgs10", "spread"],
            header={"date": "Date", "dgs2": "2-year", "dgs10": "10-year", "spread": "Spread"},
            digits={"dgs2": 2, "dgs10": 2, "spread": 2},
            width={"date": 170, "dgs2": 220, "dgs10": 220, "spread": 220},
        ),
        InteractionParams=te.InteractionParams(
            search=False, filtering=False, columnVisibility=False,
            pinning=False, copy=False, export=False,
        ),
    )

    dest = folder / "rw-treasury.html"
    te.Export(table, dest)
    return [dest]

if __name__ == "__main__":
    render(Path("."))
