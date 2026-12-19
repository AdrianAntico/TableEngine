import polars as pl
import tableengine as te

clinic = pl.DataFrame({
    "region": ["North", "South", "West"],
    "visits": [18420, 15110, 9080],
    "rate": [0.184, 0.207, 0.156],
})
derived = te.Table(
    clinic,
    ThemeParams=te.ThemeParams(
        name="room",
        extends="nocturne",
        TitleStyleParams=te.TitleStyleParams(fontSize=34, color="#E7C27A"),
        TextStyleParams=te.TextStyleParams(fontSize=16),
    ),
    title="Nocturne, with a derived title",
    subtitle="The background stays nocturne. The title and body sizes were supplied.",
    ColumnStyleParams=te.ColumnStyleParams(
        column=["visits", "rate"],
        grouping={"visits": True},
        digits={"visits": 0, "rate": 1},
        percent={"rate": True},
    ),
)
print(te.theme_tokens("nocturne")["font_size"])
room = derived["presentation"]["theme"]
print(te.theme_tokens(room)["font_size"], te.theme_tokens(room)["title_size"])
te.Export(derived, "derived-theme.html")
