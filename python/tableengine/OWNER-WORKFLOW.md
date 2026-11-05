# Existing owner edit and refresh workflow

TableEngine validates the representation and edit intent. The caller's owner callback authorizes and commits data changes. ShinyCapabilities owns controls and refresh transport. Layout undo never reverses an owner transaction. An absent callback means no owner is connected; it is not a failed commit.

## Find and run the installed examples

Python: `tableengine.studio_capabilities()['owner_editing']` describes the paths. Read this guide from `importlib.resources.files('tableengine').joinpath('OWNER-WORKFLOW.md')`. Run the installed example:

```text
python -m tableengine.owner_workflow_example --adapter-root PATH_TO_AUTHENTICATED_SOURCE --output NEW_OUTPUT_DIRECTORY
```

R: `studio_capabilities()$owner_editing` and `help('edit_session', package='TableEngine')` provide the same workflow. Locate the installed example and guide:

```r
system.file('examples/owner-workflow.R', package='TableEngine')
system.file('doc/OWNER-WORKFLOW.md', package='TableEngine')
```

Run the example script with Rscript, passing the explicit authenticated adapter root, a fresh output directory, and the isolated installed R library as three arguments. The separately supplied SC adapter root is required; these are integration examples, not core-only tests. The examples import installed TableEngine, load only the explicitly selected SC refresh helper, and write `continued.json` plus `checks.json`. They use a controlled in-memory owner to teach the seam; that owner is not durable production storage or a new package service.

## Public operation map

| Step | Python | R |
|---|---|---|
| Author source and register action | `dataset`, field `cell={'kind':'editor','action':...}`, `document(..., action_spec=action_spec(...))` | `dataset`, field `cell=list(kind='editor',action=...)`, `document(..., action_spec=action_spec(...))` |
| Bind source revision and typed row identity | `EditSession(document, source_id=..., row_id=..., field=..., action_id=..., expected_source_revision=..., operation_id=...)` | `edit_session(document, source_id, row_id, field, action_id, expected_source_revision, operation_id)` |
| Validate raw value | `session.propose({'type':'decimal','raw':'0.333333333333333333'})` | `session$propose(list(type='decimal',raw='0.333333333333333333'))` |
| Cancel without owner call | `session.cancel()` | `session$cancel()` |
| Explicit owner commit | `session.commit(owner_handler)` | `session$commit(owner_handler)` |
| Inspect outcome | `session.state` | `session$state()` |
| Authoritative refresh | SC `RefreshGate.begin/accept` from `sc-owned-studio/refresh.py` | SC `sc_refresh_gate()$begin/$accept` from `sc-owned-studio/refresh.R` |
| Continue design and persist | `command`, `save`, `load` | `command`, `save`, `load` |

TableEngine's raw decimal encoding is exact text, not a formatted display value. Numeric bounds belong to the supported binary64 number contract; exact decimal business/range rules belong to the owner. Nullability and explicit choices are available in registered actions. Suppression is an explicit source annotation, not an editable missing value. Never change an identity through a measure editor.

## Owner contract and adverse outcomes

The handler receives a disposable intent containing source ID/revision, typed row identity, field, action ID, operation ID, previous value and proposed value. The example checks these against its own current source, independently validates the new representation and policy, then returns exactly the same operation ID with `status='committed'` and a nonempty authoritative new `source_revision`.

`conflict` and `rejected` are explicit outcomes. Exceptions or malformed receipts leave the session `uncertain`; they must not be blindly retried. A production owner must provide durable idempotency and a trustworthy operation-status lookup. The example illustrates lookup using an in-memory ledger after a simulated lost acknowledgement; it makes no claim of crash-safe storage. A committed session can return its retained receipt without invoking the owner again. Layout changes, cancelling a draft and receipt lookup are not external transaction rollback.

An accepted commit does not mutate the saved document. Refresh begins against a specific document/source revision. The owner echoes that request and supplies complete authoritative source snapshots with new revisions. The SC gate checks correlation, stale state, source sets and compatible layout/history before producing a new design revision. Invalid refresh preserves the prior document. The examples verify that the other typed identity (`001` versus `1`) and authored column order survive. Save/reopen then retains the refreshed values and design.

## Connect actual Studio controls

The pivot page is `sc_pivot_studio(document, save_path, adapter_root, dimensions, measure_catalog, owner_handler=..., refresh_handler=...)` in `pivot-host.R`. It authors pivots. Grouped records and source-cell edits use `sc_records_studio(document, save_path, adapter_root, owner_handler=..., refresh_handler=...)` in `sc-owned-studio/records.R`. Pass application-owned handlers for a real connection. The controlled example defines handlers suitable for illustration.

The private Python pivot host is `host.py:server(document, path, *, dimensions, measure_catalog, owner_handler=None, refresh_handler=None)`, passed through `tableengine.studio(..., adapter=server, save_path=..., owner_handler=..., refresh_handler=...)`. Its Refresh control calls `refresh_handler` through `sc-owned-studio/refresh.py` only after the chart iframe has acknowledged. The gate admits a new design revision only when the owner snapshot matches the outstanding request, document revision, source set, grain, and fields, and when each source revision changed. Layout, history, and authored presentation stay on the document. A refused refresh leaves the prior document unchanged. Headless use with no mounted chart receives `VI_TIMEOUT` and does not adopt the snapshot. The same gate is what the installed example calls directly.

Grouped records and a source-cell editor are `sc-owned-studio/records.py:server(document, path, *, owner_handler=None, refresh_handler=None)`. That host refuses a pivot document. Commit of an edit calls the owner and leaves the studio document unchanged until Refresh.

## Supported scope and explicit boundaries

- Resident records/grouped/pivot/hierarchy/property/comparison/sectioned plans and scoped details have public APIs. Renderer support and evidence remain view-specific; see the current capability ledger.
- Remote Studio supports bounded **records**, exact counts, projection, exact filters and deterministic ordering. It does not support remote pivots, hierarchies, details, edits, pins, suppression or subtotal annotation. Native sorts are synchronous; cancellation is not an interruptible query engine. Remote reopen requires a matching explicit resolver.
- Suppressed resident values have `raw=null` and a reason, distinct from missing/zero. Annotation does not erase the caller's original source or unrelated copies. Supplied subtotals retain authority/scope/qualifications separately from observations and never recompute under filters. RI bundles require every returned table, including exact/context companions; per-table observation counts exclude totals but are not a unique count across overlapping detail views.
- R archive publication and Python current-file replacement have different guarantees. Automatic schema/history migration, durable owner transactions, arbitrary backends and cross-platform recovery are not supplied by this example. These are declared boundaries, not new infrastructure gates imposed on local development.

## Reproducible source and installation identity

Use a fresh authorized task-local target. Python's established isolated form is `python -m pip install --no-cache-dir --no-deps --no-build-isolation --target NEW_TARGET SOURCE`. Use already available dependencies; do not change a denied cache or global configuration. Install R into a separate task-local library using the ordinary supported runtime. Match installed Python files and R function bodies/formals plus the shared schema to the frozen source. Record the SC helper path/hash separately: it is owner-bound source, not an installed canonical SC release. Do not copy opaque trial artifacts or hidden expected answers into an example.

Canonical private destinations remain pending. No public SC write, owner repository mutation, new engine, benchmark or readiness score is part of this documentation increment.
