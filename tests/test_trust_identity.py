"""Recycled document identity must not borrow another document's source proof."""
import gc

import polars as pl
import pytest

import tableengine as te
from tableengine import core
from tableengine.flagship_examples import run


def _source(name, marker):
    frame = pl.DataFrame({"id": [marker], "amount": [1]})
    return te.dataset(frame, id=name, key="id", grain=["id"], lineage=["owner"], qualifications=["supplied"])


def _two():
    return te.document([_source("s", "a"), _source("t", "b")])


def test_foreign_source_proof_is_recomputed():
    one = te.document([_source("s", "a")])
    two = _two()
    core._trust.doc = two
    core._trust.fps = ("stale-only",)
    assert core.preview(two)["matched"] == 1
    core._trust.doc = one
    core._trust.fps = ("stale-a", "stale-b")
    assert core.preview(two)["matched"] == 1
    core._FINGERPRINTS[id(two)] = "deadbeef"
    core._SOURCE_FPS[id(two)] = ("stale",)
    core._LIVE.pop(id(two), None)
    assert core._identity(two) == (None, None)
    assert core.preview(two)["matched"] == 1


def test_flagship_repeats_do_not_reuse_a_source_proof(tmp_path):
    for index in range(8):
        run(tmp_path / f"run-{index}")
        gc.collect()


def test_identity_cache_drops_a_recycled_slot():
    held = [_two() for _ in range(70)]
    for document in held:
        te.validate(document)
    del held
    gc.collect()
    fresh = te.document([_source("s", "fresh")])
    assert te.preview(fresh)["matched"] == 1
    with pytest.raises(te.TableError, match="SCHEMA: sources"):
        te.validate({"sources": {}})
