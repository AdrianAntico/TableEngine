import polars as pl
import tableengine as te

painted = te.Table(
    pl.DataFrame({"account": ["Cash"], "amount": [19.5]}),
    theme="journal",
    title="Painted chrome",
    subtitle="Background, grid, radius, padding, and palette were supplied.",
    TitleStyleParams=te.TitleStyleParams(color="#F4EFE4", fontSize=28),
    TextStyleParams=te.TextStyleParams(color="#F4EFE4"),
    ChromeParams=te.ChromeParams(
        background="#102030",
        surface="#1C3148",
        foreground="#F4EFE4",
        muted="#D5CBB8",
        label="#F4EFE4",
        border="#E7C27A",
        grid="#E7C27A",
        gridStyle="dashed",
        radius=16,
        padding=22,
        palette=["#E7C27A", "#7EB6FF", "#7DCEA0"],
    ),
    ColumnStyleParams=te.ColumnStyleParams(column="amount", digits=2, header="Amount"),
)
te.Export(painted, "painted-chrome.html")
