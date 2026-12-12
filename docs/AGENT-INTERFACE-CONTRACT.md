# Agent interface contract

This document is the reusable shape for a later abstraction package. The implementation that proves it is TableEngine. There is no separate factory repository.

Two kinds of rule appear below. A factory rule is the mechanism the next package copies. A TableEngine rule is a product contract that stays in this package.

## Discovery

Factory rule. One generated manifest lists capabilities. A deterministic search answers a task sentence. The search has no model call. Query tokens drop a shared stopword list, then expand a shared synonym list. A token that appears in the capability id scores 2, except for the package prefix. Any other hit scores 1. A contiguous phrase listed on a capability adds a bounded bonus. Shared contrast rules add or subtract a small score when a request expresses two intents that are easy to confuse, such as paging versus the visible-row window. A query whose tokens equal a published question receives an additional exact-question score, so that question's capability ranks first. Ties otherwise break by capability id. If the top two scores differ by 2 or less, the response sets `ambiguous` to true and still returns the ranked list. The response names the public functions, constructors, required arguments, unsupported operations, limitations, an example id, and the top short example.

TableEngine rule. `discover()` still advises a governed representation. `table_discover()` searches the interactive table. Those names are both exported. The manifest statuses are `implemented`, `implemented_with_limitations`, `advanced_workflow`, `unsupported`, `host_owned`, and `upstream_owned`.

## Signatures and typed configuration

Factory rule. A generator reads the live constructor signatures and writes `parameters.json`. An omitted sentinel is recorded as omitted, not as a fake default. Agents retrieve one constructor at a time.

TableEngine rule. The sentinel is `_UNSET` in Python and `.te_unset` in R. `None` or `NULL` resets one property. R formals use the same names. The parity test compares those names with the generated parameter list.

## Examples

Factory rule. Canonical programs stay in one directory. The generator copies their text into an example index. Agents ask for one id and one language. MCP `get_example` resolves both indexed program IDs and the maintained inline capability IDs returned by discovery; host-owned and unsupported routes return their explanatory examples, not fabricated implementations. The skill links to a short reference instead of pasting every program into the skill entry.

TableEngine rule. The directory is `dev/tools/readme_examples/`. README fences are generated from those files. The skill references repeat only the short catalog snippets for the workflows an agent runs first.

## Skills

Factory rule. `skills/<package>/SKILL.md` has YAML `name` and `description` frontmatter. The body is a short task router. Longer workflows live in `references/`. The skill is not required to import the package, and the package is not required to load the skill.

TableEngine rule. The skill is `skills/tableengine/SKILL.md`. R examples use data.table. Python examples use Polars.

## MCP

Factory rule. An optional stdio server imports the official MCP SDK only when the server starts. Tools call the package. They do not reimplement admission, formatting, or rendering. Resources are bounded. Prompts do not authorize writes. A language argument dispatches to that language's installed package. If the language is unavailable, the tool says so.

TableEngine rule. The module is `python/tableengine/mcp_server.py`. The extra is `tableengine[agent]` and pins `mcp==2.3.0`. Setup is [MCP.md](MCP.md). R calls `TableEngine:::agent_apply` through `inst/agent/apply.R`. The Python process writes the typed JSON. It does not translate an R result from a Python table.

## Validation

Factory rule. A typed specification is checked against an allowlist of keys, identifier names, and size bounds before any constructor runs. The constructor's own errors remain the authority. Validation returns schema, counts, and types. A preview is a separate call, truncated, and labeled as admitted values.

TableEngine rule. The runner bounds are 32 columns, 200 rows, and 500 characters in a cell. A preview returns at most five rows and preserves every admitted cell in those rows; `truncated` reports omitted rows, not shortened text. Declared integer, number, logical, and character types survive empty and all-null columns. Numeric strings are not admitted as numbers. Exact integer strings are range-checked by the selected language adapter. `Inspect()` is the metadata surface. File CSV is admitted values. Display currency stays in HTML.

## Errors

Factory rule. `explain_agent_error(message)` splits a `CODE: detail` message. Known codes return a class, a reason, accepted values, an alternative, and an example id. Unknown codes return `known: false` and do not invent a cause. Classes are `wrong_type`, `unknown_field`, `unsupported_capability`, `invalid_target`, `scientific_ambiguity`, `unauthorized`, `missing_dependency`, and `rendering_failure`. A transport failure stays a transport failure.

TableEngine rule. The code list is generated from strings that exist in the Python package. `FORMAT_CONFLICT`, `THEME_UNKNOWN`, and `STALE_REVISION` keep their package wording.

## Scientific ownership

Factory rule. Each capability names an owner: the caller, this package, a host, or an upstream analytical package. The manifest's unsupported list is part of the answer. The package refuses a request that would invent a measurement.

TableEngine rule. `Table()` does not aggregate, infer currency, invent units, or estimate an interval. `pivot_measure()` requires authority and a missingness rule. Hierarchy does not add a total. Missing is not zero. Suppressed is an annotation. The statements are also in the manifest field `scientific`.

## Security

Factory rule. Tools take typed data, not code. Output paths are one file name inside an explicit workspace. Overwrite is off unless requested. Results are size-bounded. Credentials are not copied into tool results. Read-only tools do not commit. A later write tool has to keep the package's revision, checksum, and identity checks.

TableEngine rule. Proposal and commit are not MCP tools. `render_table`, `save_table`, and `embed_table` write one named file in the explicit workspace. `open_table` reads one named JSON file there. Browser editing is not a backend write. The server does not open a network connection.

## Trials and scoring

Factory rule. A prospective task list covers the public workflows in each language, including compound tasks and a holdout set whose sentences are not copied into the skill or the catalog questions. A harness records task id, language, tools, success, duration, and refusal quality. An independent agent trial is recorded only when a separate host runs it. Otherwise the receipt says `NOT_EXECUTED`. Handler tests are not agent trials. Document size can be reported as a proxy. Model token counts are reported only when a host exposes them. A cell that was not run stays `NOT_EXECUTED`. A metric the host does not return stays `NOT_OBSERVED`. Token counts are copied from the host, not estimated from characters.

TableEngine rule. The deterministic inventory and receipts live in `dev/validation/agent-effectiveness/`. The specification harness is `dev/validation/agent-effectiveness/harness.py`. The Ollama qualification runner is `dev/validation/agent-effectiveness/ollama/runner.py`. Product-Ready 10 is not awarded from this contract.

## Agent qualification

Factory rule. The same tasks, data, deliverable, model, generation settings, and budgets are run under isolated conditions. Each trial starts a fresh conversation. The runner executes native tool calls only. It does not parse prose into a tool request. Models whose server does not return `tool_calls` are classified as not tool-capable, and tool conditions for those models stay `NOT_EXECUTED`. A coding condition gets a workspace-jailed write, read, and run interface. A documentation condition searches or reads the mounted text on demand and does not receive the whole document in the prompt. An MCP condition converts the server's published tool schemas and calls that server with the model's arguments. Resources and prompts are reached through the MCP client, not a second implementation of the package. The evaluator reads the artifact. A model saying it finished is not a success. Cold-start load time is stored separately from inference time. Condition order is rotated. Answer keys and other conditions' instructions are not mounted in the workspace.

TableEngine rule. The six conditions are unguided, installed package only, package plus README search, package plus the portable skill, MCP, and skill plus MCP. Condition A cannot import TableEngine. Scientific checks reject a missing value stored as zero, a suppressed value stored as zero, a rounded wide integer, an invented interval, an invented total, and currency mixed with percent on one column. Interactive checks read the grid payload the page mounts. A live browser pass is recorded only when a browser actually renders the file. The historical unseen-question result was 4 of 10 and is not rewritten. Later retrieval numbers are separate measurements. R and Python discovery stay on the same manifest rules. Autonomous trials in this harness are Python. An unrun R agent matrix stays `NOT_EXECUTED`.

Factory rule. Measured scores live in a report next to the receipts. The contract describes the mechanism. It does not restate a campaign.

TableEngine rule. The measured Ollama campaign is `dev/validation/agent-effectiveness/ollama/REPORT.md`. That report does not award Product-Ready 10.

## Upgrades

Factory rule. The generator reads the installed constructors, the theme or option catalog, and the canonical examples. `--check` fails when the committed JSON, the R parameter names, or the example bodies differ. A renamed constructor, a new required argument, a changed default, or a deleted option fails that check. Both language exports must name every entry point the manifest advertises.

TableEngine rule. `python dev/tools/build_agent_manifest.py --check` is the gate. `python -m pytest tests/test_readme_launch.py -q` checks the launch README. Package version stays the version in `DESCRIPTION` and `pyproject.toml`.

## Where the pieces live

| Piece | Path |
| --- | --- |
| Engineering instructions | [CONTRIBUTING.md](../CONTRIBUTING.md) |
| Consumption skill | [skills/tableengine/SKILL.md](../skills/tableengine/SKILL.md) |
| Catalog source | [catalog.py](../python/tableengine/agent/catalog.py) |
| Generated manifest | [capabilities.json](../inst/agent/capabilities.json) |
| MCP setup | [MCP.md](MCP.md) |
| Qualification | [dev/validation/agent-effectiveness](../dev/validation/agent-effectiveness) |
