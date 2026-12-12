"""Agent manifest, discovery, and the typed runner. Not an independent agent trial."""
import json
import subprocess
import sys
from pathlib import Path

import pytest
import tableengine as te
from tableengine.agent import parameters
from tableengine.agent.runner import apply_spec, public_inspect, resolve_output, run_spec
from tableengine.core import TableError
from tableengine.grid import _interaction
from tableengine.table import _blank_presentation

ROOT = Path(__file__).resolve().parents[1]

EXPECT = {
    "How do I create a wide table?": "table.wide",
    "How do I freeze the identifier column?": "table.pin",
    "How do I collapse quarterly columns?": "table.groups",
    "How do I display an estimate and a supplied interval?": "table.uncertainty",
    "How do I disable editing?": "table.interaction",
    "How do I export selected observations?": "table.export",
    "How do I preserve a customized view?": "table.save",
    "How do I format currency and percent?": "table.format",
    "Will Table() total these rows for me?": "unsupported.aggregation",
}

HOLDOUT = [
    "Stick the ledger name in place while the quarter columns move sideways",
    "Place the caller-provided low and high beside the point estimate",
    "Reject painting a rate and a money amount with both formats on one field",
    "Drop the grid into another page that already loaded the grid files",
    "Step through the admitted rows five at a time",
    "Write the restyled grid to disk and read that file back",
    "Leave the night palette and use the paper journal palette",
    "Indent each row from the depth column I already calculated",
    "The owner withheld the second amount; keep it distinct from a supplied zero",
    "Let a person mark more than one row",
]


def test_manifest_matches_the_catalog():
    completed = subprocess.run(
        [sys.executable, str(ROOT / "dev" / "tools" / "build_agent_manifest.py"), "--check"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert completed.returncode == 0, completed.stdout + completed.stderr


DEVELOPMENT = {
    "Keep the account name fixed on the left while I scroll the monthly amounts": "table.pin",
    "Put the caller confidence bounds on either side of the reported figure": "table.uncertainty",
    "Do not allow a percent sign and a dollar sign on the same column": "table.refusal",
    "Move between groups of five records using page navigation": "table.pagination",
    "Store this presentation on disk so I can open the same file tomorrow": "table.save",
    "Allow the reader to tick several records": "table.selection",
    "Collapse the quarter band but leave the supplied total visible": "table.groups",
    "Change how many records fit in the scrolling window": "table.visible_rows",
    "Insert only the table fragment into a host document that already has the grid scripts": "table.embed",
    "The second count was withheld by the owner and must not become zero": "table.suppressed",
}


def test_discovery_answers_the_ordinary_tasks():
    for query, expected in EXPECT.items():
        found = te.table_discover(query, limit=3)
        assert found["matches"], query
        assert found["matches"][0]["id"] == expected, query
        assert found["example"]["python"]
        assert found["example"]["r"]
        assert "ambiguous" in found


def test_development_paraphrases_rank_the_intended_capability():
    for query, expected in DEVELOPMENT.items():
        found = te.table_discover(query, limit=3)
        assert found["matches"][0]["id"] == expected, query


def test_holdout_sentences_are_not_in_the_skill_or_catalog_questions():
    skill = "\n".join(path.read_text(encoding="utf-8") for path in (ROOT / "skills").rglob("*.md"))
    questions = "\n".join(question for item in te.agent_manifest()["capabilities"] for question in item["questions"])
    for sentence in HOLDOUT:
        assert sentence not in skill
        assert sentence not in questions


def test_manifest_matches_live_exports_and_defaults():
    manifest = te.agent_manifest()
    assert manifest["themes"] == list(te.theme_names())
    assert manifest["interaction_defaults"] == _interaction(_blank_presentation("nocturne"))
    assert manifest["defaults"]["theme"] == "nocturne"
    assert "aggregation authority" in manifest["defaults"]["never_inferred"]
    namespace = (ROOT / "NAMESPACE").read_text(encoding="utf-8")
    for item in manifest["capabilities"]:
        for name in item["python_entry"]:
            assert name in te.__all__
        for name in item["r_entry"]:
            assert f"export({name})" in namespace
    assert "table_discover" in te.engine_capabilities()["discoverability"]
    assert "compare" in te.discover.__code__.co_varnames


def test_parameter_names_come_from_the_live_signature():
    column = parameters()["constructors"]["ColumnStyleParams"]["parameters"]
    import inspect
    assert [item["name"] for item in column] == list(inspect.signature(te.ColumnStyleParams).parameters)


def test_explain_uses_real_codes_and_leaves_unknown_codes_unknown():
    try:
        apply_spec({
            "columns": {"amount": [1.5]},
            "column_style": [{"column": "amount", "currency": "USD", "percent": True}],
        })
    except TableError as error:
        message = str(error)
    explained = te.explain_agent_error(message)
    assert explained["known"] is True
    assert explained["code"] == "FORMAT_CONFLICT"
    assert explained["alternative"]
    unknown = te.explain_agent_error("NOT_A_REAL_CODE")
    assert unknown["known"] is False
    assert unknown["error_class"] == "unknown"


def test_runner_preserves_missing_values_and_exact_integers(tmp_path):
    missing = apply_spec({"columns": {"amount": [12.5, None]}, "column_kinds": {"amount": "number"}})
    assert missing["columns"]["amount"][1] is None
    exact = apply_spec({
        "columns": {"n": ["9007199254740993", "0", None]},
        "column_kinds": {"n": "integer"},
    })
    assert exact["columns"]["n"][0] == 9007199254740993
    tree = apply_spec({
        "columns": {"account": ["All", "North"], "depth": [0, 1], "visits": [30, 12]},
        "column_kinds": {"account": "character", "depth": "integer", "visits": "integer"},
        "hierarchy": {"column": "depth"},
    })
    assert public_inspect(tree)["nrow"] == 2


def test_runner_refuses_traversal_and_unknown_fields(tmp_path):
    with pytest.raises(TableError, match="SPEC_FIELD"):
        apply_spec({"columns": {"amount": [1]}, "aggregate": "sum"})
    with pytest.raises(TableError, match="SPEC_SHAPE: columns"):
        apply_spec({"columns": {"amount": "12.5"}})
    guidance = te.explain_agent_error("SPEC_SHAPE: columns")
    assert guidance["known"] is True
    assert guidance["error_class"] == "invalid_shape"
    with pytest.raises(TableError, match="PATH_REFUSED"):
        resolve_output(tmp_path, "../out.html")
    target = tmp_path / "kept.csv"
    run_spec(
        {"columns": {"amount": [12.5]}, "column_style": [{"column": "amount", "currency": "USD", "digits": 2}]},
        "python",
        mode="render",
        workspace=tmp_path,
        filename="kept.csv",
    )
    text = target.read_text(encoding="utf-8")
    assert "USD" not in text
    assert "$" not in text
    with pytest.raises(TableError, match="FILE_EXISTS"):
        run_spec({"columns": {"amount": [12.5]}}, "python", mode="render", workspace=tmp_path, filename="kept.csv")


def test_catalog_snippets_execute(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    for item in te.agent_manifest()["capabilities"]:
        code = item.get("python") or ""
        if code.strip():
            exec(compile(code, item["id"], "exec"), {"__name__": item["id"]})


def test_importing_the_package_does_not_import_the_mcp_server():
    completed = subprocess.run(
        [sys.executable, "-c", "import sys; import tableengine; assert 'tableengine.mcp_server' not in sys.modules; assert 'mcp' not in sys.modules"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        env={**dict(**{key: value for key, value in __import__("os").environ.items()}), "PYTHONPATH": str(Path(te.__file__).resolve().parent.parent)},
    )
    assert completed.returncode == 0, completed.stderr


def test_skill_points_at_discovery_and_has_frontmatter():
    text = (ROOT / "skills" / "tableengine" / "SKILL.md").read_text(encoding="utf-8")
    assert text.startswith("---\nname: tableengine\n")
    assert "description:" in text.split("---", 2)[1]
    assert "table_discover" in text
    assert "data.table" in text
    assert "Polars" in text
    for name in (
        "getting-started.md", "scientific.md", "formatting.md", "hierarchy-groups.md",
        "interaction.md", "themes.md", "persistence.md", "governed.md", "errors.md", "boundaries.md",
    ):
        assert (ROOT / "skills" / "tableengine" / "references" / name).is_file()
    assert "eval(" not in (ROOT / "python" / "tableengine" / "mcp_server.py").read_text(encoding="utf-8")


def test_one_pivot_measure_refuses_a_blank_authority():
    refused = None
    try:
        te.pivot_measure("amount", "sum", authority=" ", missing="exclude")
    except TableError as error:
        refused = str(error)
    assert refused and "PIVOT_AUTHORITY_REQUIRED" in refused
    measure = te.pivot_measure("amount", "sum", authority="Owner authorized an additive sum", missing="exclude")
    assert measure["authority"] == "Owner authorized an additive sum"
    assert measure["missing"] == "exclude"


def test_each_published_question_retrieves_its_capability():
    for item in te.agent_manifest()["capabilities"]:
        for question in item["questions"]:
            found = te.table_discover(question, limit=1)["matches"][0]["id"]
            assert found == item["id"]
