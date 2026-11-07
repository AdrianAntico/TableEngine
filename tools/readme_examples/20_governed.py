import polars as pl
import tableengine as te

observations = te.dataset(
    pl.DataFrame({
        "id": ["a1", "a2", "b1"],
        "region": ["North", "North", "South"],
        "period": ["2024", "2025", "2024"],
        "amount": [10, None, 0],
        "parent": [None, "a1", None],
    }),
    id="observations",
    key="id",
    grain=["id"],
    lineage=["Clinic owner r1"],
    qualifications=["Supplied observations. Missing amount is not zero."],
    field={"amount": te.field(unit="visits", definition="Supplied visit count.")},
)
governed = te.document([observations], id="clinic")
choices = te.recommend(
    governed, "compare", rows=["region"], columns=["period"], measures=["amount"],
)
designed = te.commit_proposal(governed, te.propose(
    governed,
    expected_revision=0,
    operation_id="design",
    column_state=te.column_state(
        order=["region", "period", "amount", "id", "parent"],
        widths={"amount": 160},
    ),
    header=te.header("where", "Where", ["region", "period"]),
))
measure = te.pivot_measure(
    "amount",
    "sum",
    authority="Clinic owner authorized an additive visit sum",
    missing="exclude",
)
pivoted = te.commit_proposal(designed, te.propose_pivot(
    designed,
    rows=["region"],
    columns=["period"],
    pivot_measure=measure,
    expected_revision=designed["revision"],
    operation_id="pivot",
    rows_are_disjoint=True,
    totals=[{"rows_depth": 0, "columns_depth": 0}],
))
styled = te.style_table(
    pivoted,
    expected_revision=pivoted["revision"],
    operation_id="style",
    theme="dark",
    density="compact",
    units="header",
    title="Clinic visits",
)
te.save_document(styled, "clinic-governed.json")
te.load_document("clinic-governed.json")
print(choices["goal"])
sectioned = te.command(
    governed,
    expected_revision=governed["revision"],
    operation_id="sections",
    changes={"mode": "sectioned", "rows": ["period"]},
)
print(len(te.preview(sectioned)["sections"]))
