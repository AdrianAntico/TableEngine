import polars as pl
import tableengine as te
from pathlib import Path

def render(folder):
    folder = Path(folder)
    frame = pl.DataFrame({
        "label": ["Witness"],
        "value": pl.Series([9007199254740993], dtype=pl.Int64),
    })
    table = te.Table(
        frame,
        theme="studio",
        title="Integer past 2^53",
        subtitle="The value was supplied. It is not a measurement.",
        ColumnStyleParams=te.ColumnStyleParams(
            ["label", "value"],
            header={"label": "Label", "value": "Value"},
            digits={"value": 0},
        ),
        InteractionParams=te.InteractionParams(
            search=False, filtering=False, columnVisibility=False, pinning=False, copy=False, export=False,
        ),
    )
    dest = folder / "witness.html"
    te.Export(table, dest)
    return [dest]

if __name__ == "__main__":
    render(Path("."))
