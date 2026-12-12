import polars as pl
import tableengine as te

small = te.Table(
    pl.DataFrame({"id": ["north-1", "north-2"], "amount": [5, 0]}),
    theme="clinical",
    title="A supplied zero, and a suppressed amount",
    subtitle="The zero remains a value. The owner suppressed the second amount.",
    Authoring=te.Authoring(
        "observations",
        "id",
        ["id"],
        ["Clinic owner"],
        ["Supplied counts."],
    ),
    ColumnStyleParams=te.ColumnStyleParams(
        column=["id", "amount"],
        header=["Clinic", "Visits"],
        digits={"amount": 0},
    ),
)
source = te.annotate_source(
    te.authoring_document(small)["sources"][0],
    suppressions=[{
        "field": "amount",
        "row_id": te.cell("north-2"),
        "reason": "small cell",
    }],
)
document = te.authoring_document(small)
document["sources"][0] = source
shown = te.project_authoring(te.replace_authoring(small, document))
te.Render(shown)
