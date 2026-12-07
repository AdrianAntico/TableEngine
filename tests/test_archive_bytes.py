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
    before = te.ArchiveBytes(table)
    table["columns"]["label"][0] = "changed"
    assert te.ArchiveBytes(table) != before
