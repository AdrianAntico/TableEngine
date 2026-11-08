"""Independent installed-package audit, not a model-effectiveness benchmark.

Run with the pinned TableEngine and MCP dependencies on PYTHONPATH.
Writes observations, schemas and reproducible artifacts beside this script.
"""
from __future__ import annotations

import asyncio
import inspect
import json
import os
from pathlib import Path
import re
import sys
import tempfile

import polars as pl
import tableengine as te
from tableengine.agent.runner import run_spec
from tableengine.agent.search import examples, parameters
from tableengine.mcp_server import build_server
from mcp import Client
from mcp.client.stdio import StdioServerParameters

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "results"
OUT.mkdir(exist_ok=True)


def payload(result):
    if result.structured_content:
        return result.structured_content
    text = result.content[0].text
    return json.loads(text[text.find("{"):])


def serial(result):
    return result.model_dump(mode="json", by_alias=True)


def split_formals(text):
    parts, start, depth, quote = [], 0, 0, None
    escape = False
    for i, c in enumerate(text):
        if quote:
            if escape:
                escape = False
            elif c == "\\":
                escape = True
            elif c == quote:
                quote = None
        elif c in "\"'`":
            quote = c
        elif c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        elif c == "," and depth == 0:
            parts.append(text[start:i]); start = i + 1
    parts.append(text[start:])
    return [p.split("=", 1)[0].strip() for p in parts if p.strip()]


def r_formals():
    found = {}
    for path in (ROOT / "R").glob("*.R"):
        text = path.read_text()
        for m in re.finditer(r"(?m)^([A-Za-z_.][A-Za-z0-9_.]*)\s*<-\s*function\s*\(", text):
            start = m.end(); depth = 1; quote = None; escape = False
            for i in range(start, len(text)):
                c = text[i]
                if quote:
                    if escape: escape = False
                    elif c == "\\": escape = True
                    elif c == quote: quote = None
                elif c in "\"'`": quote = c
                elif c == "(": depth += 1
                elif c == ")":
                    depth -= 1
                    if depth == 0:
                        found[m.group(1)] = {"parameters": split_formals(text[start:i]), "source": str(path.relative_to(ROOT))}
                        break
    return found


def architecture():
    r = r_formals()
    public_r = re.findall(r"export\(([^)]+)\)", (ROOT / "NAMESPACE").read_text())
    signatures = {}
    for name in te.__all__:
        item = getattr(te, name)
        try:
            sig = inspect.signature(item)
            signatures[name] = {
                "signature": str(sig),
                "parameters": list(sig.parameters),
                "variadic": [p.name for p in sig.parameters.values() if p.kind in (p.VAR_POSITIONAL, p.VAR_KEYWORD)],
                "has_docstring": bool(inspect.getdoc(item)),
            }
        except (TypeError, ValueError) as error:
            signatures[name] = {"signature_error": str(error)}
    shared = set(te.__all__) & set(public_r)
    differences = []
    for name in sorted(shared):
        if name in r and "parameters" in signatures[name]:
            py = signatures[name]["parameters"]
            rp = r[name]["parameters"]
            if py != rp:
                differences.append({"name": name, "python": py, "r": rp})
    matrix = json.loads((ROOT / "docs/AGENT-COVERAGE-MATRIX.json").read_text())
    manifest = te.agent_manifest()
    mapped = set()
    missing_paths = []
    for item in matrix["capabilities"]:
        mapped.update(item["public_api"]["python"])
        mapped.update(item["public_api"]["constructors"])
        for path in item["documentation"] + item["deterministic_test"]:
            if not (ROOT / path).exists(): missing_paths.append(path)
    parameter_drift = []
    for name, info in parameters()["constructors"].items():
        expected = list(inspect.signature(getattr(te, name)).parameters)
        got = [x["name"] for x in info["parameters"]]
        if expected != got: parameter_drift.append({"name": name, "live": expected, "manifest": got})
    typed_names = [n for n in te.__all__ if n.endswith("Params")]
    typed_checks = {}
    for owner in ("Table", "Update", "ThemeParams"):
        kwargs = set(inspect.signature(getattr(te, owner)).parameters)
        typed_checks[owner] = sorted(kwargs & set(typed_names))
    return {
        "installed_path": te.__file__, "python_public_count": len(te.__all__),
        "r_public_count": len(public_r), "python_signatures": signatures,
        "r_signatures": {n:r.get(n) for n in public_r},
        "python_only": sorted(set(te.__all__) - set(public_r)),
        "r_only": sorted(set(public_r) - set(te.__all__)),
        "shared_signature_differences": differences,
        "typed_nested_parameter_names": typed_checks,
        "parameter_manifest_drift": parameter_drift,
        "capability_count": len(manifest["capabilities"]),
        "matrix_capability_ids_match": {c["id"] for c in manifest["capabilities"]} == {c["capability_id"] for c in matrix["capabilities"]},
        "missing_matrix_paths": sorted(set(missing_paths)),
        "exports_not_named_in_capability_rows": sorted(set(te.__all__) - mapped),
        "note": "An unlisted helper is not automatically a missing capability. Signature differences need semantic interpretation; classes and language-native arguments need not match."
    }


async def run():
    records = {"audited_commit": "3352daf21e4acda725705d6ca8faa0309c43c044", "architecture": architecture(), "mcp": {}}
    workspace = OUT / "artifacts"
    workspace.mkdir(exist_ok=True)
    records["mcp"]["transport"] = "official MCP Client over stdio subprocess"
    server = StdioServerParameters(command=sys.executable, args=["-m", "tableengine.mcp_server"], env=os.environ.copy(), cwd=str(workspace))
    async with Client(server) as client:
        listed = await client.list_tools()
        records["mcp"]["tool_schemas"] = serial(listed)
        resources = await client.list_resources()
        records["mcp"]["resources"] = serial(resources)
        records["mcp"]["prompts"] = serial(await client.list_prompts())
        calls = []
        async def call(name, args):
            result = await client.call_tool(name, args)
            calls.append({"tool":name,"arguments":args,"result":serial(result)})
            return result
        records["mcp"]["discovery_chains"] = []
        for cap in te.agent_manifest()["capabilities"]:
            query = cap["questions"][0]
            result = payload(await call("discover_capabilities", {"task":query}))
            key = result["example_id"]
            chained = await call("get_example", {"example_id":key}) if key else None
            records["mcp"]["discovery_chains"].append({"capability":cap["id"],"query":query,"top_match":result["matches"][0]["id"],"returned_example_id":key,"get_example_error":None if chained is None else chained.is_error})
        for name in parameters()["constructors"]:
            await call("get_parameters", {"constructor":name})
        for language in ("python", "r"):
            for key in examples()["examples"]:
                await call("get_example", {"example_id":key,"language":language})
        # Independent lifecycle values include a wide integer, negative zero, Unicode and missing cells.
        spec = {"columns":{"id":["9007199254740993",None],"value":[-0.0,0.125],"label":["Δ café",None]},"column_kinds":{"id":"integer","value":"number","label":"character"},"theme":"journal","title":"Independent MCP audit","column_style":[{"column":"value","digits":3}],"conditional":{"column":"value","comparison":"gt","value":0.1,"fill":"#FF0000"},"annotation":{"text":"Caller supplied values"}}
        await call("validate_table", {"spec":spec})
        await call("inspect_table", {"spec":spec})
        for tool, filename in (("save_table","roundtrip.json"),("render_table","rendered.html"),("render_table","exported.csv"),("embed_table","fragment.html")):
            args = {"spec":spec,"workspace":str(workspace),"filename":filename,"overwrite":True}
            if tool == "embed_table": args["element_id"] = "independent"
            await call(tool,args)
        await call("open_table", {"workspace":str(workspace),"filename":"roundtrip.json"})
        opened = te.Open(workspace / "roundtrip.json")
        records["mcp"]["artifact_checks"] = {
            "wide_integer": opened["columns"]["id"][0] == 9007199254740993,
            "negative_zero": __import__('struct').pack('>d',opened["columns"]["value"][0]).hex() == "8000000000000000",
            "unicode": opened["columns"]["label"][0] == "Δ café",
            "null": opened["columns"]["id"][1] is None,
            "html_has_grid": "ag-grid" in (workspace / "rendered.html").read_text(),
            "embed_not_standalone": not (workspace / "fragment.html").read_text().startswith("<!DOCTYPE"),
        }
        records["mcp"]["declared_null_types"] = []
        for values in ([None,None], []):
            for kind in ("integer","number","logical","character"):
                result = await call("validate_table", {"spec":{"columns":{"x":values},"column_kinds":{"x":kind}}})
                p = payload(result)
                records["mcp"]["declared_null_types"].append({"kind":kind,"values":values,"result":p,"is_error":result.is_error})
        records["mcp"]["falsy_style_values"] = []
        for key in ("column_style","interaction","hierarchy","uncertainty","header_path","chrome","title_style","text_style","header_style","cell_style","conditional","footnote_style","annotation"):
            for value in (False,0,"",[],{}):
                result = await call("validate_table", {"spec":{"columns":{"x":[1]},key:value}})
                records["mcp"]["falsy_style_values"].append({"field":key,"supplied":value,"is_error":result.is_error,"ok":payload(result).get("ok")})
        await call("inspect_table", {"spec":{"columns":{"x":["x"*90]}}})
        for bad in (
            {"columns":{"x":[1]},"aggregate":"sum"},
            {"columns":{"x":[1]},"interaction":{"sortng":True}},
            {"columns":{"x":list(range(201))}},
            {"columns":{"x":["x"*501]}},
            {"columns":{"x":[1]},"column_style":[{"column":"x","currency":"USD","percent":True}]},
        ):
            await call("validate_table", {"spec":bad})
        await call("save_table", {"spec":spec,"workspace":str(workspace),"filename":"roundtrip.json"})
        await call("save_table", {"spec":spec,"workspace":str(workspace),"filename":"../outside.json"})
        await call("open_table", {"workspace":str(workspace),"filename":"missing.json"})
        await call("explain_error", {"message":"UNRECOGNIZED_AUDIT_CODE"})
        records["mcp"]["calls"] = calls
    # Public API values keep explicit null dtypes; this separates adapter loss from package behavior.
    records["native_null_types"] = {kind:te.Table(pl.DataFrame({"x":pl.Series([None,None], dtype=dtype)}))["types"]["x"] for kind,dtype in (("integer",pl.Int64),("number",pl.Float64),("logical",pl.Boolean),("character",pl.String))}
    (OUT / "observations.json").write_text(json.dumps(records,indent=2,ensure_ascii=False,default=str)+"\n")
    print(json.dumps({"calls":len(records["mcp"]["calls"]),"chains":len(records["mcp"]["discovery_chains"]),"broken_chains":sum(x["get_example_error"] is True for x in records["mcp"]["discovery_chains"]),"artifact_checks":records["mcp"]["artifact_checks"],"output":str(OUT / "observations.json")}))


if __name__ == "__main__":
    asyncio.run(run())
