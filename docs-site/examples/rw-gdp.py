import polars as pl
import tableengine as te
from pathlib import Path


def load(name):
    path = Path(__file__).resolve().parents[1] / "real-world-gallery" / "data" / name
    return pl.read_csv(path, infer_schema_length=0)

def render(folder):
    folder = Path(folder)
    frame = load("gdp.csv").with_columns(pl.col("gdp").cast(pl.Float64))
    table = te.Table(
        frame,
        theme="editorial",
        title="Gross domestic product, 2024",
        subtitle="United States, 2024: 29298013000000 current US dollars.",
        ColumnStyleParams=te.ColumnStyleParams(
            column=["country", "gdp"],
            header={"country": "Country", "gdp": "GDP"},
            currency={"gdp": "USD"},
            digits={"gdp": 2},
            grouping={"gdp": True},
        ),
        InteractionParams=te.InteractionParams(
            search=False, filtering=False, columnVisibility=False,
            pinning=False, copy=False, export=False,
        ),
    )

    dest = folder / "rw-gdp.html"
    te.Export(table, dest)
    return [dest]

if __name__ == "__main__":
    render(Path("."))
