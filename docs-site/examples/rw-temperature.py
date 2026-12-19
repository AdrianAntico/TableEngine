import polars as pl
import tableengine as te
from pathlib import Path


def load(name):
    path = Path(__file__).resolve().parents[1] / "real-world-gallery" / "data" / name
    return pl.read_csv(path, infer_schema_length=0)

def render(folder):
    folder = Path(folder)
    frame = load("gistemp_annual.csv").with_columns(
        pl.col("year").cast(pl.Int64),
        pl.col("anomaly").cast(pl.Float64),
    )
    table = te.Table(
        frame,
        theme="journal",
        title="Global temperature anomaly",
        subtitle="J-D anomaly, degrees Celsius. The last kept year is 2025: 1.19.",
        ColumnStyleParams=te.ColumnStyleParams(
            column=["year", "anomaly"],
            header={"year": "Year", "anomaly": "Anomaly"},
            digits={"anomaly": 2},
        ),
        InteractionParams=te.InteractionParams(
            search=False, filtering=False, columnVisibility=False,
            pinning=False, copy=False, export=False,
        ),
    )

    dest = folder / "rw-temperature.html"
    te.Export(table, dest)
    return [dest]

if __name__ == "__main__":
    render(Path("."))
