"""Byte-compare installed R and Python Table() tokens, one archive, and the theme gallery."""
import json
import os
import subprocess
import sys
from pathlib import Path

import tableengine as te


def _write(path, text):
    path.write_bytes(text.replace("\r\n", "\n").rstrip("\n").encode("utf-8") + b"\n")


def python_side(output):
    output.mkdir()
    tokens = {name: te.theme_tokens(name) for name in te.theme_names()}
    _write(output / "tokens.json", json.dumps(tokens, sort_keys=True, separators=(",", ":"), ensure_ascii=False))
    table = te.Table(
        __import__("polars").DataFrame({"model": ["ridge", "forest"], "n": [240, None]}),
        title="Model Performance",
        ColumnStyleParams=te.ColumnStyleParams("n", digits=0, header="Rows"),
        footnotes=["Supplied."],
    )
    te.Save(table, output / "archive.json")
    te.Export(table, output / "archive.html")
    _write(output / "digest.txt", te.values_digest(table))
    te.presentation_gallery(output / "gallery")


def r_side(library, output, rscript):
    script = output.parent / "presentation-parity.R"
    lib = library.as_posix()
    dest = output.as_posix()
    script.write_text(
        "\n".join([
            f".libPaths(c({lib!r}, .libPaths()))",
            "library(TableEngine)",
            f"stopifnot(startsWith(normalizePath(find.package('TableEngine'), winslash='/'), {lib!r}))",
            f"dest <- {dest!r}",
            "dir.create(dest, recursive=TRUE)",
            "tokens <- stats::setNames(lapply(theme_names(), theme_tokens), theme_names())",
            "TableEngine:::.ti_replace_file(file.path(dest, 'tokens.json'), TableEngine:::.te_json(tokens))",
            "table <- Table(data.table::data.table(model=c('ridge', 'forest'), n=c(240L, NA_integer_)), title='Model Performance', ColumnStyleParams=ColumnStyleParams('n', digits=0L, header='Rows'), footnotes='Supplied.')",
            "Save(table, file.path(dest, 'archive.json'))",
            "Export(table, file.path(dest, 'archive.html'))",
            "TableEngine:::.ti_replace_file(file.path(dest, 'digest.txt'), values_digest(table))",
            "presentation_gallery(file.path(dest, 'gallery'))",
            "",
        ]),
        encoding="utf-8",
        newline="\n",
    )
    subprocess.run([rscript, str(script)], check=True)


def compare(python_output, r_output):
    left = {path.relative_to(python_output).as_posix(): path.read_bytes() for path in python_output.rglob("*") if path.is_file()}
    right = {path.relative_to(r_output).as_posix(): path.read_bytes() for path in r_output.rglob("*") if path.is_file()}
    if set(left) != set(right):
        raise SystemExit(f"file sets differ: {sorted(set(left) ^ set(right))}")
    differing = [name for name in sorted(left) if left[name] != right[name]]
    if differing:
        raise SystemExit(f"byte mismatch: {differing}")
    carriage = [name for name, payload in left.items() if b"\r" in payload]
    if carriage:
        raise SystemExit(f"carriage return: {carriage}")
    return {
        "files": len(left),
        "tokens_bytes": len(left["tokens.json"]),
        "archive_bytes": len(left["archive.json"]),
        "html_bytes": len(left["archive.html"]),
        "values_digest": left["digest.txt"].decode("utf-8").strip(),
        "gallery_html": sum(1 for name in left if name.startswith("gallery/") and name.endswith(".html")),
    }


def main():
    library = Path(sys.argv[1]).resolve()
    output = Path(sys.argv[2]).resolve()
    rscript = sys.argv[3] if len(sys.argv) > 3 else "Rscript"
    if output.exists():
        raise SystemExit(f"exists: {output}")
    output.mkdir(parents=True)
    os.chdir(output)
    python_side(output / "python")
    r_side(library, output / "r", rscript)
    receipt = compare(output / "python", output / "r")
    receipt["package_version"] = te.engine_capabilities()["package_version"]
    receipt["design_commit"] = te.theme_tokens("nocturne")["design_commit"]
    print(json.dumps(receipt, sort_keys=True))


if __name__ == "__main__":
    main()
