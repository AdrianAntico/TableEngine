---
name: tableengine
description: Build, format, and validate TableEngine tables in R with data.table and Python with Polars. Use for an interactive table, AG Grid view, currency or percent columns, hierarchy, column groups, a theme, CSV export, embedding, or a governed TableEngine proposal.
---

# TableEngine

Use the installed package. R code uses data.table. Python code uses Polars. Do not invent a second API.

`table_discover("freeze the identifier column")` returns the public functions, constructors, constraints, and a short example. `discover()` is only for a governed document representation. `explain_agent_error()` explains a real package error. Unknown codes stay unknown.

The optional MCP tools `discover_capabilities`, `get_parameters`, `get_example`, `validate_table`, `inspect_table`, `render_table`, `save_table`, `open_table`, `embed_table`, and `explain_error` call the same package. They are not required. A Python result is not an R result. `save_table` calls `Save`. `open_table` calls `Open`. `embed_table` calls `Render` with embed true. `render_table` calls `Export`.

When this repository is checked out, `docs/TABLEENGINE-AGENT-CHEATSHEET.md` is the generated execution reference and `docs/AGENT-CAPABILITY-ROUTES.md` is the topic index. Read the topic that matches the request. This skill does not restate those signatures. `docs/AGENT-COVERAGE-MATRIX.json` records the execution route for every catalog capability.

## First call

1. Search the task with `table_discover()`.
2. Read the named reference below only if that task needs it.
3. Prepare the frame yourself. `Table()` does not sum, pivot, or estimate.
4. Pass `ColumnStyleParams = ColumnStyleParams(...)`, and the same form for the other constructors.
5. `Inspect()` checks counts and theme. It does not return the cells.
6. `Export()` or `Render()` only when the user asked for a file. File CSV is the admitted values, not display currency.

An omitted argument inherits. `None` in Python and `NULL` in R reset that one property.

## References

- [Getting started](references/getting-started.md)
- [Scientific values](references/scientific.md)
- [Formatting](references/formatting.md)
- [Hierarchy and groups](references/hierarchy-groups.md)
- [Interaction](references/interaction.md)
- [Themes](references/themes.md)
- [Update, save, export, embed](references/persistence.md)
- [Governed proposals](references/governed.md)
- [Errors](references/errors.md)
- [Package boundaries](references/boundaries.md)

## Contracts that do not move

Missing is not zero. Suppressed is an owner annotation. Wide integers stay exact. Currency, units, and intervals are supplied. Hierarchy does not roll children up. A remote page is not the whole dataset. Browser editing does not write admitted values back. A refusal is the correct result when the package cannot do the thing.

The first column pins only at 8 or more columns. `Save()` does not store browser sort, filter, or scroll. `propose()` and `commit_proposal()` are separate, and a stale revision is refused.
