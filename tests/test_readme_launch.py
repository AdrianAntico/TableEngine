"""The launch README points at real pictures and a runnable example."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PICTURES = (
    "hero", "themes", "ledger", "intervals", "hierarchy", "currency",
    "months", "integer", "threshold", "ink", "quality", "example",
)


def test_launch_readme_links_real_pictures_and_the_example():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    pypi = (ROOT / "python" / "README.md").read_text(encoding="utf-8")
    for target in re.findall(r"\]\(([^)]+)\)", readme):
        if target.startswith(("https:", "http:", "#")):
            continue
        path = ROOT / target.split("#")[0]
        assert path.is_file(), target
        if path.suffix == ".png":
            assert path.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
    for name in PICTURES:
        assert f"docs/images/readme/launch/{name}.png" in readme
        raw = "https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/" + name + ".png"
        assert raw in pypi
    assert "dev/examples/readme_gallery.py" in readme
    assert 'Export(table, "clinic.html")' in readme
    assert 'te.Export(table, "clinic.html")' in pypi
    assert "2.0.2" in readme and "2.0.2" in pypi
    assert (ROOT / "CHANGELOG.md").is_file()
    assert (ROOT / "SECURITY.md").is_file()
    assert "Placeholder(" not in readme + pypi
