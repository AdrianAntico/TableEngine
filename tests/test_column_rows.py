"""Large resident sources stay columnar and still round-trip canonical JSON."""
import json
from pathlib import Path

import polars as pl
import pytest

from tableengine import cell, dataset, document, load_document, save_document
from tableengine.core import canonical
from tableengine.columns import ColumnRows


def _frame(n=4001):
    period = ["Q1", "Q2"] * ((n + 1) // 2)
    period = period[:n]
    period[1] = 'say "hi"\nnext'
    period[2] = "a\\b"
    period[3] = "caf\u00e9"
    period[4] = "\u0001"
    amount = list(range(1, n + 1))
    amount[0] = 0
    amount[16] = None
    rate = [0.1] * n
    rate[1] = None
    rate[2] = 1 / 3
    rate[3] = -0.0
    rate[4] = 1e-20
    flag = [True] * n
    flag[1] = None
    flag[2] = False
    return pl.DataFrame({
        "period": period,
        "id": [f"r{i:04d}" for i in range(1, n + 1)],
        "amount": pl.Series(amount, dtype=pl.Int64),
        "rate": rate,
        "flag": flag,
    })


def test_column_rows_match_materialized_canonical_json(tmp_path):
    frame = _frame()
    src = dataset(frame, id="observations", key="id", grain=["id"], lineage=["probe"], qualifications=["q"])
    assert isinstance(src["rows"], ColumnRows)
    plain = src["rows"].materialize()
    assert src["rows"].json_array() == json.dumps(plain, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    notes = dataset(
        pl.DataFrame({"parent_id": ["r0001"], "text": ['a\\b"c']}),
        id="notes", key="parent_id", grain=["parent_id"], lineage=["probe"], qualifications=["n"],
    )
    doc = document([src, notes], id="wide")
    text = canonical(doc)
    again = json.dumps(json.loads(text), sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    assert again == text
    assert doc["sources"][0]["rows"][0]["values"]["amount"] == cell(0)
    assert doc["sources"][0]["rows"][16]["values"]["amount"] == {"raw": None, "type": "missing"}
    path = Path(tmp_path) / "wide.json"
    save_document(doc, path)
    reopened = load_document(path)
    assert isinstance(reopened["sources"][0]["rows"], ColumnRows)
    assert not isinstance(reopened["sources"][1]["rows"], ColumnRows)
    assert reopened["sources"][0]["rows"][0]["values"]["amount"] == {"raw": "0", "type": "integer"}
    assert reopened["sources"][0]["rows"][16]["values"]["amount"] == {"raw": None, "type": "missing"}
    assert reopened["sources"][0]["rows"][1]["values"]["period"]["raw"] == 'say "hi"\nnext'
    assert reopened["sources"][1]["rows"][0]["values"]["text"]["raw"] == 'a\\b"c'
    doc["sources"][0]["rows"][0]["values"]["amount"]["raw"] = "mutated-value"
    assert '"raw":"mutated-value"' in canonical(doc)


def test_columnar_proposal_uses_the_validation_key_and_rejects_an_edit():
    import tableengine as ti
    from tableengine.core import _identity
    frame = pl.DataFrame({
        "id": [f"r{i:04d}" for i in range(4001)],
        "region": (["North", "South"] * 2001)[:4001],
        "amount": pl.Series(list(range(4001)), dtype=pl.Int64),
    })
    doc = document([dataset(frame, id="observations", key="id", grain=["id"], lineage=["probe"], qualifications=["q"])], id="wide")
    assert _identity(doc)[0] is not None
    proposal = ti.propose(doc, expected_revision=0, operation_id="group", changes={"mode": "grouped", "rows": ["region"]})
    assert _identity(doc)[0] == proposal["binding"]["base_fingerprint"]
    committed = ti.commit_proposal(doc, proposal)
    assert committed["layout"]["mode"] == "grouped" and committed["revision"] == 1 and doc["revision"] == 0
    doc["sources"][0]["rows"][0]["values"]["amount"] = {"raw": "9", "type": "integer"}
    with pytest.raises(ti.TableError, match="PROPOSAL_BASE_CHANGED"):
        ti.commit_proposal(doc, proposal)
