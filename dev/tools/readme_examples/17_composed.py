import polars as pl
import tableengine as te

clinic = pl.DataFrame({
    "region": ["North", "North", "South", "South", "West"],
    "service": ["Primary", "Urgent", "Primary", "Urgent", "Primary"],
    "visits": [18420, 3260, 15110, None, 9080],
    "rate": [0.184, 0.121, 0.207, 0.098, 0.156],
    "revenue": [240150.0, 81240.5, 198440.0, 22110.0, None],
})
flagship = te.Table(
    clinic,
    theme="nocturne",
    title="Regional clinic activity",
    subtitle="Blank means not supplied. A kept rate above 18% uses the caller's cutoff.",
    ColumnStyleParams=te.ColumnStyleParams(
        column=["region", "service", "visits", "rate", "revenue"],
        header=["Region", "Service", "Visits", "Kept rate", "Revenue"],
        group={
            "region": "Where",
            "service": "Where",
            "visits": "Supplied results",
            "rate": "Supplied results",
            "revenue": "Supplied results",
        },
        grouping={"visits": True, "revenue": True},
        digits={"visits": 0, "rate": 1, "revenue": 2},
        percent={"rate": True},
        currency={"revenue": "USD"},
    ),
    ConditionalStyleParams=te.ConditionalStyleParams(
        column="rate", comparison="gt", value=0.18, fill="#FF6E76",
    ),
    HeaderStyleParams=te.HeaderStyleParams(align="left"),
    FootnoteStyleParams=te.FootnoteStyleParams(
        text=["Visits and revenue were supplied.", "The 18% mark is not a test."],
        marker=[None, "a"],
    ),
    AnnotationStyleParams=te.AnnotationStyleParams(
        text="TableEngine did not rank regions or services.",
    ),
)
te.Render(flagship)
