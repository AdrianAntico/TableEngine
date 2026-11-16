# Python Pivot Studio

TableEngine owns the governed pivot document, Polars calculation, hierarchy and
presentation, and preview/apply history. The browser runs the recovered
ShinyCapabilitiesPrivate field designer on TableEngine's installed AG Grid
Community assets. No R, Shiny, chart package or Enterprise grid module is required.

```bash
python -m tableengine.pivot_studio_examples new-examples
python -m tableengine.pivot_studio_examples new-examples --example scientific
```

Open the printed loopback URL. Use **Arrange with keyboard controls** or drag a
declared field to Rows, Columns, Values, or Filters. Preview before applying.
Undo and Redo operate on committed local pivot edits. **Save** requests durable
persistence. **Reopen** checks the saved revision from a clean session. Expand
hierarchy with the row buttons. Select and keep column widths or pins in
**Column width and pinning**.

Analytical filters recompute authorized measures and totals over filtered
observations. The grid's text filters only affect the display. The dimension and
measure catalogs come from the host. Only the supplied methods with explicit
authority and missing policies are selectable. The scientific example retains
estimate, lower and upper bounds, and sample size as separate supplied measures.
Nonrepresentable subtotal scopes are kept for formatting-only edits and must be
disabled explicitly before changing the dimensions.

## Standalone and embedded

`serve_pivot(path, dimensions=..., measures=...)` opens one existing native
TableSpec in a trusted-local loopback session. The standalone process owns its
file. The host checks for external changes, but does not coordinate concurrent
file writers. It atomically replaces the document using TableEngine's existing
`save_document` function. Use a durable revisioned host for multiple editors.

A host can create `PivotSession(document, dimensions=..., measures=..., save=...,
reopen=...)` and expose `page()` and `asset(path)` plus its guarded command
endpoint. The session owns native preview, apply, snapshot, dirty state and
history. The host checks permissions and project revisions. The save callback
receives a native document copy and returns a durable host revision only after
committing; the reopen callback resolves that saved artifact. Mutating browser
requests carry the native revision and applying a preview also identifies the
specific preview. Serialize commands within one editor session.

This recovered workflow handles at most 1,000 resident observations, 20,000
source cells, 1,500 result entries, 1,000 hierarchy nodes, 60 generated columns,
20,000 grid cells and four column dimensions. Grid-only filters are transient.
Standalone serves one document and trusted user. No cloud collaboration,
source-data editing, or source-row inference is provided.

[Computational pivot contract](PIVOT.md) · [Historical native Shiny screenshots](../PIVOT-STUDIO.md)
