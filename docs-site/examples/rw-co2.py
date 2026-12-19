import polars as pl
import tableengine as te
from pathlib import Path


def load(name):
    path = Path(__file__).resolve().parents[1] / "real-world-gallery" / "data" / name
    return pl.read_csv(path, infer_schema_length=0)

def render(folder):
    folder = Path(folder)
    frame = load("co2_annual.csv").with_columns(
        pl.col("year").cast(pl.Int64),
        pl.col("mean").cast(pl.Float64),
        pl.col("unc").cast(pl.Float64),
    )
    table = te.Table(
        frame,
        theme="journal",
        title="Global annual mean CO2",
        subtitle="2025 mean 425.63 ppm. Supplied uncertainty 0.05 ppm.",
        ColumnStyleParams=te.ColumnStyleParams(
            column=["year", "mean", "unc"],
            header={"year": "Year", "mean": "Mean", "unc": "Uncertainty"},
            digits={"mean": 2, "unc": 2},
        ),
        footnotes=["Supplied uncertainty is the published figure, in ppm. Not a confidence interval."],
        InteractionParams=te.InteractionParams(
            search=False, filtering=False, columnVisibility=False,
            pinning=False, copy=False, export=False,
        ),
    )

    dest = folder / "rw-co2.html"
    te.Export(table, dest)
    return [dest]

if __name__ == "__main__":
    render(Path("."))
