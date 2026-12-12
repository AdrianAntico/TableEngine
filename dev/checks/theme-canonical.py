"""Theme integrity from git blobs, checkout attributes, and optional installs.

The identity is the LF byte image of the PlotEngine catalog. CRLF is transport.
A changed payload byte fails. Editing only the pin JSON cannot authorize a new catalog.

Usage:
  python dev/checks/theme-canonical.py <repo> [--rlib LIB] [--python-target DIR]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

SHA = "bc6244635defa88eea3d2211d92e3f1ed13251b6f1ffef61999c389b2d8a45a6"
CRLF_SHA = "ad9a548ea4a24b66cc23744bd55e389e2c4220e6557d0915c7b648992063eabe"
BYTES = 517857
COMMIT = "a44d2988333ed5a86762453b75086a9eb6221be2"
CATALOGS = (
    "inst/designs/plotengine-curated-1.0.json",
    "python/tableengine/plotengine-curated-1.0.json",
)
PINS = (
    "inst/designs/PLOTENGINE-PIN.json",
    "python/tableengine/PLOTENGINE-PIN.json",
)


def canonical(raw: bytes) -> bytes:
    if b"\x00" in raw or raw.startswith(b"\xef\xbb\xbf"):
        raise SystemExit("DESIGN_PIN nul or BOM")
    return raw.replace(b"\r\n", b"\n").replace(b"\r", b"\n")


def git_blob(repo: Path, spec: str) -> bytes:
    return subprocess.check_output(["git", "-C", str(repo), "cat-file", "blob", spec])


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("repo")
    parser.add_argument("--rlib")
    parser.add_argument("--python-target")
    parser.add_argument("--rscript", default=r"C:\Program Files\R\R-4.5.2\bin\Rscript.exe")
    args = parser.parse_args()
    repo = Path(args.repo)
    blobs = [git_blob(repo, f"HEAD:{path}") for path in CATALOGS]
    if blobs[0] != blobs[1]:
        raise SystemExit("catalog blobs differ")
    blob = blobs[0]
    if b"\r" in blob or len(blob) != BYTES or hashlib.sha256(blob).hexdigest() != SHA:
        raise SystemExit(f"HEAD catalog is not the LF identity len={len(blob)}")
    crlf = blob.replace(b"\n", b"\r\n")
    if len(crlf) != 538465 or hashlib.sha256(crlf).hexdigest() != CRLF_SHA:
        raise SystemExit("CRLF transport hash drifted")
    attributes = (repo / ".gitattributes").read_text(encoding="utf-8")
    for path in CATALOGS + PINS:
        if f"{path} text eol=lf" not in attributes:
            raise SystemExit(f"missing eol=lf for {path}")
    pins = []
    for path in PINS:
        text = canonical((repo / path).read_bytes())
        if pins and text != pins[0]:
            raise SystemExit("pin copies differ")
        pins.append(text)
        pin = json.loads(text)
        if pin.get("sha256") != SHA or pin.get("bytes") != BYTES or pin.get("canonical") != "lf":
            raise SystemExit("pin does not name the LF identity")
        if pin.get("commit") != COMMIT or pin.get("themes") != 32 or pin.get("contract") != "plotengine.designs":
            raise SystemExit("pin provenance drifted")
    for path in CATALOGS:
        work = canonical((repo / path).read_bytes())
        if work != blob:
            raise SystemExit(f"worktree {path} does not canonicalize to the git blob")
    sys.path.insert(0, str(repo / "python"))
    from tableengine.table import _catalog_from_bytes

    catalog = _catalog_from_bytes(blob)
    if _catalog_from_bytes(crlf)["entries"]["nocturne"]["native"]["backgroundColor"] != "#100C2A":
        raise SystemExit("CRLF catalog did not load nocturne")
    if len(catalog["entries"]) != 32:
        raise SystemExit("theme count")
    flipped = bytearray(blob)
    flipped[80] ^= 1
    try:
        _catalog_from_bytes(bytes(flipped))
    except Exception as exc:
        if "DESIGN_PIN" not in str(exc):
            raise
    else:
        raise SystemExit("modified catalog was accepted")
    receipt = {
        "canonical_sha256": SHA,
        "canonical_bytes": BYTES,
        "crlf_sha256": CRLF_SHA,
        "crlf_bytes": 538465,
        "themes": 32,
        "commit": COMMIT,
        "worktree_catalogs_canonical": True,
    }
    if args.python_target:
        target = str(Path(args.python_target))
        probe = subprocess.check_output(
            [sys.executable, "-c",
             "import os,sys,hashlib,json\n"
             "sys.path.insert(0, sys.argv[1])\n"
             "import tableengine as te\n"
             "from tableengine import table as t\n"
             "from importlib.resources import files\n"
             "raw = files('tableengine').joinpath('plotengine-curated-1.0.json').read_bytes()\n"
             "canon = t._canonical_newlines(raw)\n"
             "crlf = canon.replace(b'\\n', b'\\r\\n')\n"
             "loaded = t._catalog_from_bytes(crlf)\n"
             "print(json.dumps({\n"
             " 'version': te.engine_capabilities()['package_version'],\n"
             " 'sha': te.table_defaults()['design_sha256'],\n"
             " 'themes': len(te.theme_names()),\n"
             " 'installed_len': len(raw),\n"
             " 'canonical_len': len(canon),\n"
             " 'canonical_sha': hashlib.sha256(canon).hexdigest(),\n"
             " 'background': loaded['entries']['nocturne']['native']['backgroundColor'],\n"
             "}))\n",
             target],
            text=True,
        )
        receipt["python_install"] = json.loads(probe.strip().splitlines()[-1])
    if args.rlib:
        rcode = (
            ".libPaths(c(commandArgs(TRUE)[[1]], .libPaths()));"
            "suppressPackageStartupMessages(library(TableEngine));"
            "stopifnot(normalizePath(find.package('TableEngine')) == normalizePath(file.path(commandArgs(TRUE)[[1]], 'TableEngine')));"
            "d <- table_defaults();"
            "cat(sprintf('R %s %s %d\\n', d$design_sha256, as.character(packageVersion('TableEngine')), length(theme_names())))"
        )
        r = subprocess.check_output(
            [args.rscript, "-e", rcode, args.rlib],
            text=True,
        )
        receipt["r_install"] = r.strip()
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
