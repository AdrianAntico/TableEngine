# Agent interface contract

This document is the reusable shape for a later abstraction package. The implementation that proves it is TableEngine. There is no separate factory repository.

Two kinds of rule appear below. A factory rule is the mechanism the next package copies. A TableEngine rule is a product contract that stays in this package.

## Discovery

Factory rule. One generated manifest lists capabilities. A deterministic token search answers a task sentence. The search has no model call. Query tokens drop a shared stopword list, then expand a shared synonym list. A token that appears in the capability id scores 2, except for the package prefix. Any other hit scores 1. A query whose tokens equal a published question receives an additional exact-question score, so that question's capability ranks first. Ties otherwise break by capability id. The response names the public functions, constructors, required arguments, unsupported operations, limitations, an example id, and the top short example.

TableEngine rule. `discover()` still advises a governed representation. `table_discover()` searches the interactive table. Those names are both exported. The manifest statuses are `implemented`, `implemented_with_limitations`, `advanced_workflow`, `unsupported`, `host_owned`, and `upstream_owned`.

## Signatures and typed configuration

Factory rule. A generator reads the live constructor signatures and writes `parameters.json`. An omitted sentinel is recorded as omitted, not as a fake default. Agents retrieve one constructor at a time.

TableEngine rule. The sentinel is `_UNSET` in Python and `.te_unset` in R. `None` or `NULL` resets one property. R formals use the same names. The parity test compares those names with the generated parameter list.

## Examples

Factory rule. Canonical programs stay in one directory. The generator copies their text into an example index. Agents ask for one id and one language. The skill links to a short reference instead of pasting every program into the skill entry.

TableEngine rule. The directory is `tools/readme_examples/`. README fences are generated from those files. The skill references repeat only the short catalog snippets for the workflows an agent runs first.

## Skills

Factory rule. `skills/<package>/SKILL.md` has YAML `name` and `description` frontmatter. The body is a short task router. Longer workflows live in `references/`. The skill is not required to import the package, and the package is not required to load the skill.

TableEngine rule. The skill is `skills/tableengine/SKILL.md`. R examples use data.table. Python examples use Polars.

## MCP

Factory rule. An optional stdio server imports the official MCP SDK only when the server starts. Tools call the package. They do not reimplement admission, formatting, or rendering. Resources are bounded. Prompts do not authorize writes. A language argument dispatches to that language's installed package. If the language is unavailable, the tool says so.

TableEngine rule. The module is `python/tableengine/mcp_server.py`. The extra is `tableengine[agent]` and pins `mcp==2.3.0`. Setup is [MCP.md](MCP.md). R calls `TableEngine:::agent_apply` through `inst/agent/apply.R`. The Python process writes the typed JSON. It does not translate an R result from a Python table.

## Validation

Factory rule. A typed specification is checked against an allowlist of keys, identifier names, and size bounds before any constructor runs. The constructor's own errors remain the authority. Validation returns schema, counts, and types. A preview is a separate call, truncated, and labeled as admitted values.

TableEngine rule. The runner bounds are 32 columns, 200 rows, and 500 characters in a cell. `Inspect()` is the metadata surface. File CSV is admitted values. Display currency stays in HTML.

## Errors

Factory rule. `explain_agent_error(message)` splits a `CODE: detail` message. Known codes return a class, a reason, accepted values, an alternative, and an example id. Unknown codes return `known: false` and do not invent a cause. Classes are `wrong_type`, `unknown_field`, `unsupported_capability`, `invalid_target`, `scientific_ambiguity`, `unauthorized`, `missing_dependency`, and `rendering_failure`. A transport failure stays a transport failure.

TableEngine rule. The code list is generated from strings that exist in the Python package. `FORMAT_CONFLICT`, `THEME_UNKNOWN`, and `STALE_REVISION` keep their package wording.

## Scientific ownership

Factory rule. Each capability names an owner: the caller, this package, a host, or an upstream analytical package. The manifest's unsupported list is part of the answer. The package refuses a request that would invent a measurement.

TableEngine rule. `Table()` does not aggregate, infer currency, invent units, or estimate an interval. `pivot_measure()` requires authority and a missingness rule. Hierarchy does not add a total. Missing is not zero. Suppressed is an annotation. The statements are also in the manifest field `scientific`.

## Security

Factory rule. Tools take typed data, not code. Output paths are one file name inside an explicit workspace. Overwrite is off unless requested. Results are size-bounded. Credentials are not copied into tool results. Read-only tools do not commit. A later write tool has to keep the package's revision, checksum, and identity checks.

TableEngine rule. Proposal and commit are not MCP tools. `render_table` writes a preview file only. Browser editing is not a backend write. The server does not open a network connection.

## Trials and scoring

Factory rule. A prospective task list covers the public workflows in each language, including compound tasks and a holdout set whose sentences are not copied into the skill or the catalog questions. A harness records task id, language, tools, success, duration, and refusal quality. An independent agent trial is recorded only when a separate host runs it. Otherwise the receipt says `NOT_EXECUTED`. Handler tests are not agent trials. Document size can be reported as a proxy. Model token counts are reported only when a host exposes them.

TableEngine rule. The inventory and receipts live in `validation/agent-effectiveness/`. The harness is `validation/agent-effectiveness/harness.py`. Product-Ready 10 is not awarded from this contract.

## Upgrades

Factory rule. The generator reads the installed constructors, the theme or option catalog, and the canonical examples. `--check` fails when the committed JSON, the R parameter names, or the example bodies differ. A renamed constructor, a new required argument, a changed default, or a deleted option fails that check. Both language exports must name every entry point the manifest advertises.

TableEngine rule. `python tools/build_agent_manifest.py --check` is the gate. `python tools/render_readme.py --check` remains the README gate. Package version stays the version in `DESCRIPTION` and `pyproject.toml`.

## Where the pieces live

| Piece | Path |
| --- | --- |
| Engineering instructions | [AGENTS.md](../AGENTS.md) |
| Consumption skill | [skills/tableengine/SKILL.md](../skills/tableengine/SKILL.md) |
| Catalog source | [catalog.py](../python/tableengine/agent/catalog.py) |
| Generated manifest | [capabilities.json](../inst/agent/capabilities.json) |
| MCP setup | [MCP.md](MCP.md) |
| Qualification | [validation/agent-effectiveness](../validation/agent-effectiveness) |
