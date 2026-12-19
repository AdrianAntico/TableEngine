import polars as pl
import tableengine as te

tree = pl.DataFrame({
    "account": ["All", "North", "Primary", "Urgent", "South", "Primary", "West"],
    "depth": [0, 1, 2, 2, 1, 2, 1],
    "visits": [45870, 21680, 18420, 3260, 15110, 15110, 9080],
})
hierarchy = te.Table(
    tree,
    theme="clinical",
    title="Supplied clinic tree",
    subtitle="Depth and parent visits were supplied. The table did not roll them up.",
    HierarchyStyleParams=te.HierarchyStyleParams(column="depth"),
    ColumnStyleParams=te.ColumnStyleParams(
        column="visits", header="Visits", grouping=True, digits=0,
    ),
)
te.Export(hierarchy, "clinic-hierarchy.html")
