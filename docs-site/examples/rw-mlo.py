import polars as pl
import tableengine as te
from pathlib import Path


def load(name):
    path = Path(__file__).resolve().parents[1] / "real-world-gallery" / "data" / name
    return pl.read_csv(path, infer_schema_length=0)

def render(folder):
    folder = Path(folder)
    frame = load("co2_monthly.csv").with_columns(
        pl.col("year").cast(pl.Int64),
        pl.col("month").cast(pl.Int64),
        pl.col("average").cast(pl.Float64),
    ).select(["year", "month", "average"])
    table = te.Table(
        frame,
        theme="journal",
        title="Mauna Loa monthly mean",
        subtitle="Monthly average, ppm. The last 24 months run from 2024-11 through 2026-10.",
        ColumnStyleParams=te.ColumnStyleParams(
            column=["year", "month", "average"],
            header={"year": "Year", "month": "Month", "average": "Average"},
            digits={"average": 2},
        ),
        InteractionParams=te.InteractionParams(
            search=False, filtering=False, columnVisibility=False,
            pinning=False, copy=False, export=False,
        ),
    )

    dest = folder / "rw-mlo.html"
    te.Export(table, dest)
    return [dest]

if __name__ == "__main__":
    render(Path("."))
