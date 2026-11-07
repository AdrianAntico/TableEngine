# Governed authoring

`discover()` suggests a representation for a governed document. It does not search `Table()`.

`dataset()` and `document()` build the document. `propose(document, expected_revision=, operation_id=)` records a change. `commit_proposal(document, proposal)` applies that proposal. Do not commit a proposal the user did not accept. A second propose with the old revision raises `STALE_REVISION`.

`pivot_measure(field, method, authority=, missing=)` is the authorized reduction. `Table()` will not sum the column. `missing` is explicit, for example `exclude`. The authority string is the owner's statement, not a default.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"id": ["a1"], "amount": [1]})
source = te.dataset(frame, id="observations", key="id", grain=["id"], lineage=["Owner"], qualifications=["Supplied."])
document = te.document([source], id="clinic")
proposal = te.propose(document, expected_revision=0, operation_id="keep", mode="records")
committed = te.commit_proposal(document, proposal)
committed["revision"]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(id = "a1", amount = 1)
source <- dataset(frame, id = "observations", key = "id", grain = "id", lineage = "Owner", qualifications = "Supplied.")
document <- document(list(source), id = "clinic")
proposal <- propose(document, expected_revision = 0L, operation_id = "keep", mode = "records")
committed <- commit_proposal(document, proposal)
committed$revision
```

Example `20_governed` is the longer clinic pivot. Read it before proposing a measure. Suppression uses `annotate_source` and is described in [Scientific values](scientific.md).
