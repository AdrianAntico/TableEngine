import polars as pl
import tableengine as te
from pathlib import Path

def load(name):
    path = Path(__file__).resolve().parents[1] / "real-world-gallery" / "data" / name
    return pl.read_csv(path, infer_schema_length=0)

def render(folder):
    folder = Path(folder)
    frame = load("earthquakes.csv").with_columns(
        pl.col("magnitude").cast(pl.Float64),
        pl.col("depth_km").cast(pl.Float64),
    ).sort("magnitude", descending=True)
    table = te.Table(
        frame,
        theme="nocturne",
        title="Earthquakes of magnitude 6 and above",
        subtitle="Sorted by magnitude while this snapshot was built. 1 June through 30 November 2026.",
        ColumnStyleParams=te.ColumnStyleParams(
            column=["time", "place", "magnitude", "depth_km"],
            header={"time": "Time", "place": "Place", "magnitude": "Magnitude", "depth_km": "Depth, km"},
            digits={"magnitude": 1, "depth_km": 0},
        ),
    )
    dest = folder / "rw-earthquakes.html"
    te.Export(table, dest)
    return [dest]

if __name__ == "__main__":
    render(Path("."))
