import polars as pl
import tableengine as te

clinic = pl.DataFrame({"region": ["North"], "visits": [18420]})
plain = te.Table(clinic, title="Regional clinic activity")
kept = te.values_digest(plain)
restyled = te.Update(plain, theme="journal", density="compact")
te.Save(restyled, "clinic-restyled.json")
reopened = te.Open("clinic-restyled.json")
te.Export(reopened, "clinic-restyled.html")
te.Export(reopened, "clinic-restyled.csv", format="csv")
print(te.values_digest(reopened) == kept)
print(te.Inspect(reopened)["theme"])
fragment = te.Render(reopened, embed=True, id="clinic")
with open("clinic-embed.html", "w", encoding="utf-8") as handle:
    handle.write(fragment)
assets = te.grid_assets()
print(assets["version"], assets["license"], assets["enterprise"])
replaced = te.Update(plain, data=clinic.with_columns(pl.col("visits") + 1))
te.Export(replaced, "clinic-replaced.html")
