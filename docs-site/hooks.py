"""Build live HTML and the R reference into the site without copying them into Git."""
from pathlib import Path
import os
import subprocess
import tempfile

import yaml
from mkdocs.structure.files import File

SITE = Path(__file__).resolve().parent
ROOT = SITE.parent


def on_config(config):
    config.nav = yaml.safe_load((SITE / "nav.yml").read_text(encoding="utf-8"))
    return config


def on_files(files, config):
    global _temp, render, render_tables
    _temp = tempfile.TemporaryDirectory()
    output = Path(_temp.name)
    import sys
    sys.path.insert(0, str(SITE))
    try:
        from code_display import render
        from doc_tables import render_tables
        from snapshots import export_live
        export_live(output / "live")
    finally:
        sys.path.pop(0)
    rd = output / "rd"
    rd.mkdir()
    rscript = os.environ.get("RSCRIPT", "Rscript")
    subprocess.run([rscript, str(SITE / "reference.R"), str(ROOT / "man"), str(rd)], check=True)
    for path in sorted(output.rglob("*")):
        if path.is_file():
            files.append(File(path.relative_to(output).as_posix(), str(output), config.site_dir, False))
    return files


def on_post_build(config):
    render(Path(config.site_dir))
    render_tables(Path(config.site_dir))
    _temp.cleanup()
