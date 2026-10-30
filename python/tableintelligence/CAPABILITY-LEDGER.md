# Current capability and ownership ledger

This ledger distinguishes TI core capabilities from separately supplied SC/RI integrations. External owner paths are prerequisites, not files included in this core package.

| Capability | Public path and current behavior | Precise boundary |
|---|---|---|
| Resident views | R/Python document/preview/command; SC record, grouped, sectioned, property, comparison, supplied pivot and hierarchy adapters | No automatic aggregation or inferred uncertainty; view-specific independent rendered coverage remains incomplete |
| Human design | Shared saved layout; shelves, headers, ordering, resizing, branches, preview/apply, undo/redo | R/Python controls differ; do not infer every control is shared or independently browser-qualified |
| Details/navigation | Typed parent/member binding, different child schema/grain, native drill/back and linked selection | No arbitrary cross-application selection bus or persisted transient navigation stack |
| Data editing | EditSession / ti_edit_session, registered field/action, propose/cancel/commit and correlated receipt | Owner callbacks are explicit. Absent callback is unconnected functionality, not a product commit failure. No durable owner transaction engine is supplied |
| Source refresh | Existing SC RefreshGate / sc_refresh_gate validates owner snapshots and preserves compatible authored state | R-native host accepts edit and refresh callbacks; Python resident host accepts edit callback only and uses programmatic refresh/reopen. Automatic schema/history migration refuses |
| Bounded sources | window_document/fetch/studio and R equivalents; native Polars/data.table, saved resolver binding, generic Python and native Shiny record UIs | Records/exact counts only; remote pivots/tree/details/editing/pins/suppression/subtotals unsupported. Native query work can scan/copy full source; no interruptible sort or byte-budget engine |
| Scientific annotations | Exact raw scalars, distinct missing/zero/suppression, supplied non-observation subtotals with authority/scope/qualifications | Explicit authorized pivot reductions are separate from supplied annotations; no automatic scientific validation. Original caller copies are not scrubbed by suppression. Subtotals do not recompute with filters |
| Pins | Typed resident pinned-row identities and column state in records/grouped/sectioned | Filtered/unloaded rows are not resurrected; remote row pins refuse; broad pointer/sticky geometry and assistive technology remain unqualified |
| Reporting | Separate RI-owned report_tables/numeric_report_tables, mandatory exact/context companions; subtotal-aware tagged/numeric exports | All returned tables must be placed. Python RI boundary is tested; no R-native RI adapter or universal composition claim. Excel-engine/GUI layout not qualified |
| Persistence | Shared R/Python documents and immutable SC revision archives; guarded continuation | Transient focus/selection/scroll not saved defaults. R archives and Python current-file replacement differ. Cross-version automatic migration and operational durability are not established |
| Discovery/documentation | studio_capabilities / ti_studio_capabilities; installed OWNER-WORKFLOW guide, executable examples and R help | Explicit source adapter root is still required; local owner examples are instructional, not production integration |
| Integration | TI core, SC UI/transport, RI exports, TI authorized pivot transformations and upstream scientific estimates remain separate | Private SC destination pending; TI core is published; no public SC edits or infrastructure-based new gate |


Computational pivot API: `pivot_measure` / `ti_pivot_measure`, `propose_pivot` / `ti_propose_pivot`, `pivot_discover` / `ti_pivot_discover`. See [PIVOT.md](PIVOT.md) for explicit authority, missingness, binary64 precision and supplied-aggregate limits. SC designer currently renders flat composite Community-grid headers; grouped-column transport and hierarchy expansion remain work in progress.
