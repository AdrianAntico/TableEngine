import polars as pl
import tableengine as te


def test_archive_bytes_follow_save_and_edits(tmp_path):
    path = tmp_path / "archive.json"
    table = te.Table(pl.DataFrame({"value": [-0.0, 0.12345678901234567], "label": ["a\nb", "é"]}))
    for obj in (table, te.ThemeParams(name="journal")):
        te.Save(obj, path)
        wire = te.ArchiveBytes(obj)
        assert wire == path.read_bytes()
        assert wire.endswith(b"\n")
        assert te.ArchiveBytes(te.Open(path)) == wire
        assert te.ArchiveBytes(te.OpenBytes(wire)) == wire
    before = te.ArchiveBytes(table)
    table["columns"]["label"][0] = "changed"
    assert te.ArchiveBytes(table) != before


def test_bytes_match_file_for_precision_and_invalid_archives(tmp_path):
    import pytest
    path = tmp_path / "table.json"
    table = te.Table(pl.DataFrame({"id": [2**60+1, 3, 4], "x": [-0.0, None, 1/3]}))
    wire = te.ArchiveBytes(table)
    restored = te.OpenBytes(wire)
    assert restored["values_digest"] == table["values_digest"]
    assert te.ArchiveBytes(restored) == wire
    with pytest.raises(TypeError, match="bytes"):
        te.OpenBytes(str(path))
    for invalid in (b"\xff", b"{}", b'{"x":1,"x":2}', b'{"x":NaN}', wire[:-2], wire+b"\0"):
        path.write_bytes(invalid)
        with pytest.raises(te.TableError) as file_error:
            te.Open(path)
        with pytest.raises(te.TableError) as memory_error:
            te.OpenBytes(invalid)
        assert file_error.value.code == memory_error.value.code
