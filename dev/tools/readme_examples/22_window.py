import polars as pl
import tableengine as te

frame = pl.DataFrame({
    "region": ["North", "South", "West", "East"],
    "visits": [10, 20, 30, 40],
})
window = te.DataWindowParams(offset=1, limit=2, fullCount=4)
table = te.Table(frame, DataWindowParams=window)
payload = te.grid_payload(table)
print(payload["count"], payload["fullCount"], payload["ids"])
print(payload["virtualization"]["materialization"])
print(te.Inspect(table)["nrow"])
