"""Write the agent manifest from the installed constructors and catalog.py.

    python dev/tools/build_agent_manifest.py
    python dev/tools/build_agent_manifest.py --check
"""
from __future__ import annotations

import inspect
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "python"))

import tableengine as te
from tableengine.agent import catalog
from tableengine.grid import _interaction
from tableengine.table import _UNSET, _blank_presentation


def _json(value) -> str:
    return json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def _default(value):
    if value is inspect.Parameter.empty or value is _UNSET:
        return None
    if value is None or isinstance(value, (bool, int, str)):
        return value
    if isinstance(value, (list, tuple)):
        return list(value)
    return None


def _parameters() -> dict:
    functions = {}
    for name in catalog.PARAMETER_FUNCTIONS:
        fn = getattr(te, name)
        signature = inspect.signature(fn)
        parameters = []
        for parameter in signature.parameters.values():
            omitted = parameter.default is _UNSET
            required = parameter.default is inspect.Parameter.empty
            parameters.append({
                "name": parameter.name,
                "required": required,
                "omitted": omitted,
                "default": None if omitted or required else _default(parameter.default),
            })
        doc = inspect.getdoc(fn) or ""
        summary = " ".join(doc.split("\n\n", 1)[0].split())
        if len(summary) > 420:
            summary = summary[:417] + "..."
        functions[name] = {"summary": summary, "parameters": parameters}
    return {
        "contract": "tableengine.agent.parameters",
        "package_version": te.engine_capabilities()["package_version"],
        "constructors": functions,
    }


def _examples() -> dict:
    folder = ROOT / "dev" / "tools" / "readme_examples"
    found = {}
    for path in sorted(folder.glob("*")):
        if path.suffix not in {".py", ".R"}:
            continue
        found.setdefault(path.stem, {})["python" if path.suffix == ".py" else "r"] = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    missing = [key for key, value in found.items() if "python" not in value or "r" not in value]
    if missing:
        raise SystemExit("example pairs are incomplete: " + ", ".join(missing))
    referenced = {example for item in catalog.CAPABILITIES for example in item["examples"]}
    unknown = sorted(referenced - set(found))
    if unknown:
        raise SystemExit("catalog examples are missing: " + ", ".join(unknown))
    return {"contract": "tableengine.agent.examples", "examples": found}


def _capabilities() -> dict:
    names = list(te.theme_names())
    if len(names) != 32:
        raise SystemExit("theme catalog changed")
    exported = set(te.__all__)
    for item in catalog.CAPABILITIES:
        for name in item["python_entry"]:
            if name not in exported:
                raise SystemExit(f"{item['id']} names unknown Python export {name}")
        for name in item["constructors"]:
            if name not in exported:
                raise SystemExit(f"{item['id']} names unknown constructor {name}")
    namespace = (ROOT / "NAMESPACE").read_text(encoding="utf-8")
    for item in catalog.CAPABILITIES:
        for name in item["r_entry"]:
            if f"export({name})" not in namespace:
                raise SystemExit(f"{item['id']} names unknown R export {name}")
    source = "\n".join(path.read_text(encoding="utf-8") for path in (ROOT / "python" / "tableengine").rglob("*.py"))
    for code in catalog.ERRORS:
        if code not in source:
            raise SystemExit(f"error code {code} is not in the Python package")
    defaults = _interaction(_blank_presentation("nocturne"))
    return {
        "contract": "tableengine.agent.capabilities",
        "contract_version": 2,
        "package_version": te.engine_capabilities()["package_version"],
        "generated_from": "python/tableengine/agent/catalog.py",
        "id_prefixes": list(catalog.ID_PREFIXES),
        "stopwords": list(catalog.STOPWORDS),
        "themes": names,
        "defaults": te.table_defaults(),
        "interaction_defaults": defaults,
        "scientific": list(catalog.SCIENTIFIC),
        "limitations": list(catalog.LIMITATIONS),
        "synonyms": {key: list(value) for key, value in catalog.SYNONYMS.items()},
        "contrast_rules": catalog.CONTRAST_RULES,
        "errors": catalog.ERRORS,
        "capabilities": catalog.CAPABILITIES,
    }


def payloads() -> dict[str, str]:
    return {
        "capabilities.json": _json(_capabilities()),
        "parameters.json": _json(_parameters()),
        "examples.json": _json(_examples()),
    }


def destinations() -> list[Path]:
    return [ROOT / "inst" / "agent", ROOT / "python" / "tableengine" / "agent"]


def main() -> None:
    check = "--check" in sys.argv
    script = (ROOT / "dev" / "tools" / "agent_apply.R").read_text(encoding="utf-8").replace("\r\n", "\n")
    if not script.endswith("\n"):
        script += "\n"
    written = payloads()
    if check:
        for folder in destinations():
            for name, body in written.items():
                current = (folder / name).read_text(encoding="utf-8").replace("\r\n", "\n")
                if current != body:
                    raise SystemExit(f"stale agent metadata: {folder.name}/{name}")
            current = (folder / "apply.R").read_text(encoding="utf-8").replace("\r\n", "\n")
            if current != script:
                raise SystemExit(f"stale agent apply script: {folder}")
        print("agent metadata matches the catalog")
        return
    for folder in destinations():
        folder.mkdir(parents=True, exist_ok=True)
        for name, body in written.items():
            (folder / name).write_text(body, encoding="utf-8", newline="\n")
        (folder / "apply.R").write_text(script, encoding="utf-8", newline="\n")
    print("wrote agent metadata")


if __name__ == "__main__":
    main()
