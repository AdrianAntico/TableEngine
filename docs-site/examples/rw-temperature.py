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
    frame = load("gistemp_annual.csv").with_columns(
        pl.col("year").cast(pl.Int64),
        pl.col("anomaly").cast(pl.Float64),
    )
    table = te.Table(
        frame,
        theme="journal",
        title="Global temperature anomaly",
        subtitle="J-D anomaly, degrees Celsius. A year marked *** in the source was omitted.",
        ColumnStyleParams=te.ColumnStyleParams(
            ["year", "anomaly"],
            header={"year": "Year", "anomaly": "Anomaly"},
            digits={"anomaly": 2},
        ),
        InteractionParams=QUIET,
    )

    dest = folder / "rw-temperature.html"
    te.Export(table, dest)
    return [dest]

if __name__ == "__main__":
    render(Path("."))
