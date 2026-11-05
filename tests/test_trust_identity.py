"""Recycled document identity must not borrow another document's source proof."""
import copy
import gc
import weakref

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
    core._RECEIPTS[id(two)] = (weakref.ref(one), "deadbeef", ("stale",), core._generation(two))
    assert core._identity(two) == (None, None)
    assert core.preview(two)["matched"] == 1
    te.clear_runtime_cache()
    assert core.identity_cache_info()["identity_entries"] == 0
    assert core._trust.doc is None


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
    info = core.identity_cache_info()
    assert info["identity_entries"] <= core._IDENTITY_MAX_ENTRIES
    assert info["identity_bytes"] <= core._IDENTITY_MAX_BYTES


def test_eviction_forgets_the_oldest_receipt_and_not_the_document_body():
    te.clear_runtime_cache()
    held = [_two() for _ in range(70)]
    oldest = held[0]
    newest = held[-1]
    assert core._identity(oldest) == (None, None)
    assert core._identity(newest)[0] is not None
    assert core.identity_cache_info()["identity_entries"] == core._IDENTITY_MAX_ENTRIES
    # The receipt does not own the document. Dropping the list releases it.
    refs = [weakref.ref(document) for document in held]
    del held, oldest, newest
    gc.collect()
    assert all(ref() is None for ref in refs)
    assert all(slot[0]() is None for slot in core._RECEIPTS.values())


def test_in_place_source_mutation_invalidates_the_receipt():
    document = _two()
    te.validate(document)
    core._trust_next(document)
    document["sources"][0]["rows"][0]["values"]["amount"]["raw"] = "nope"
    with pytest.raises(te.TableError, match="INTEGER_RAW"):
        te.preview(document)
    replaced = _two()
    te.validate(replaced)
    replaced["sources"][0]["rows"][0]["values"]["amount"] = {"type": "integer", "raw": "5"}
    te.validate(replaced)
    core._trust_next(replaced)
    replaced["sources"][0]["rows"][0]["values"]["amount"]["raw"] = "nope"
    with pytest.raises(te.TableError, match="INTEGER_RAW"):
        te.preview(replaced)


def test_large_document_is_not_retained_after_release():
    te.clear_runtime_cache()
    payload = "x" * (2_000_000)
    frame = pl.DataFrame({"id": ["a1"], "note": [payload]})
    document = te.document([
        te.dataset(frame, id="s", key="id", grain=["id"], lineage=["owner"], qualifications=["supplied"])
    ])
    te.validate(document)
    ref = weakref.ref(document)
    del document
    gc.collect()
    assert ref() is None
    assert core.identity_cache_info()["identity_bytes"] < 2_000_000


def test_one_source_receipt_is_two_digests_and_the_byte_cap_drops_the_oldest():
    te.clear_runtime_cache()
    solo = te.document([_source("s", "a")])
    info = core.identity_cache_info()
    assert info["identity_entries"] == 1
    assert info["identity_bytes"] == 128
    documents = [te.document([_source("s", f"m{index}")]) for index in range(4)]
    fingerprints = tuple("a" * 64 for _ in range(1100))
    key = "b" * 64
    for document in documents:
        core._remember(document, key, fingerprints)
    info = core.identity_cache_info()
    assert info["identity_entries"] == 3
    assert info["identity_bytes"] <= core._IDENTITY_MAX_BYTES
    assert core._identity(documents[0]) == (None, None)
    assert core._identity(documents[-1])[0] == key
    te.clear_runtime_cache()
    assert core.identity_cache_info()["identity_entries"] == 0
    assert core.identity_cache_info()["identity_bytes"] == 0
    del solo


def test_a_clone_cannot_inherit_or_invalidate_the_original_proof():
    te.clear_runtime_cache()
    original = te.document([_source("s", "a")])
    key, fingerprints = core._identity(original)
    clone = copy.deepcopy(original)
    assert core._identity(clone) == (None, None)
    clone["sources"][0]["rows"][0]["values"]["amount"]["raw"] = "nope"
    assert core._identity(original) == (key, fingerprints)
    assert te.preview(original)["rows"][0]["values"]["amount"]["raw"] == "1"
    with pytest.raises(te.TableError, match="INTEGER_RAW"):
        te.validate(clone)
    te.clear_runtime_cache()


def test_interleaved_documents_do_not_share_a_receipt():
    te.clear_runtime_cache()
    first = te.document([_source("s", "a")])
    second = te.document([_source("s", "b")])
    second_key = core._identity(second)[0]
    first["sources"][0]["rows"][0]["values"]["amount"]["raw"] = "4"
    assert core._identity(first) == (None, None)
    assert core._identity(second)[0] == second_key
    assert te.preview(second)["rows"][0]["id"]["raw"] == "b"
    te.clear_runtime_cache()


def test_a_released_receipt_cannot_authorize_the_next_document():
    te.clear_runtime_cache()
    document = te.document([_source("s", "gone")])
    stale = core._identity(document)[0]
    ref = weakref.ref(document)
    del document
    gc.collect()
    info = core.identity_cache_info()
    assert ref() is None
    assert info["identity_entries"] == 0
    assert info["identity_bytes"] == 0
    fresh = te.document([_source("s", "next")])
    assert core._identity(fresh)[0] not in (None, stale)
    te.clear_runtime_cache()


def test_second_source_digest_refuses_a_change_during_validation():
    te.clear_runtime_cache()
    document = te.document([_source("s", "a")])
    te.clear_runtime_cache()
    real = core._check_source_structure
    def changed(source):
        real(source)
        source["rows"][0]["values"]["amount"]["raw"] = "2"
    core._check_source_structure = changed
    try:
        with pytest.raises(te.TableError, match="INPUT_CHANGED_DURING_VALIDATION"):
            te.validate(document)
    finally:
        core._check_source_structure = real
        te.clear_runtime_cache()
