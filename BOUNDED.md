# Bounded records and explicit scientific annotations

This successor adds a generic SC-owned bounded-record Studio in both languages. It uses the same saved TableSpec, shared browser controls and public TI commands. Native data.table/Polars providers retain the data; the archive contains an opaque resolver ID, source revision, key/grain, field types, full count and authored query. Nothing evaluates the resolver ID. Reopen requires the caller to supply a matching provider registry. Missing or changed bindings refuse explicitly.

## Public Python path

```python
import tableintelligence as ti
import polars as pl
provider = ti.WindowSource(
    pl.DataFrame({'specimen': ['a', 'b'], 'estimate': [0.0, 1.25]}),
    source_id='assay', revision='v1', key='specimen', grain=['specimen'],
    qualifications=['Supplied estimates; no causal inference'], max_window=25)
doc = ti.window_document(provider, resolver_id='assay_owner', lineage=['Assay owner v1'])
doc = ti.command(doc, expected_revision=0, operation_id='page-design', changes={
    'window': {'limit': 10, 'columns': ['specimen', 'estimate'],
               'order': [{'field': 'estimate', 'descending': False}]}})
response = ti.window_fetch(doc, resolvers={'assay_owner': provider}, request_id='1')
ti.save(doc, 'assay.json')
doc = ti.load('assay.json')
```

Import `server` from the explicitly selected local SC adapter `sc-owned-studio/bounded_host.py`, then call `ti.window_studio(doc, adapter=server, save_path=path, resolvers=registry)` and serve the returned HTTP server. This adapter is local pending canonical SC packaging. The SC adapter is a separately supplied integration prerequisite; see [TESTING.md](TESTING.md).

## Public R path

```r
library(tableintelligence)
provider <- ti_window_source(
  data.table::data.table(specimen=c('a','b'), estimate=c(0,1.25)),
  source_id='assay', revision='v1', key='specimen', grain='specimen',
  qualifications='Supplied estimates; no causal inference', max_window=25L)
document <- ti_window_document(provider, 'assay_owner', 'Assay owner v1')
response <- ti_window_fetch(document, list(assay_owner=provider), '1')
source(file.path(adapter_root, 'sc-owned-studio/bounded-host.R'))
app <- sc_window_studio(document, save_path, list(assay_owner=provider), adapter_root)
shiny::runApp(app)
```

The neutral entry is `ti_window_studio(document, adapter, save_path, resolvers, ...)`. The real native Shiny example is `demos/bounded.R`. No Python host or full row payload is used by that R application. Save uses the existing immutable revision archives; R deliberately does not overwrite a shared current-file pointer. Reopen an exact archive through `ti_load`/`load` and pass its resolver registry to Studio. Current-page selection is transient, stays typed across page changes and is never a saved default.

Both interfaces expose projection, one sort key plus automatic identity tie-break, exact typed filter, page size, previous/next, selection, design undo/redo and save. Public commands support multiple sort keys and filters. Raw integer filter text is preserved until native decoding; R integer filters currently require native 32-bit integer range. Empty results retain honest full/filtered counts. Non-record remote layouts refuse rather than pretending a partial page is a full pivot/tree.

## Scientific annotations

`suppressed(reason)` / `ti_suppressed(reason)` encode `{type: 'suppressed', raw: null, reason: ...}`. They are distinct from missing and zero; the suppressed raw value is not retained in the annotated source. Use `annotate_source` / `ti_annotate_source` with typed row identity, field and reason. Identity suppression refuses. This is an explicit caller decision, never an inferred privacy rule.

Supply `subtotals` on that same operation as records with `id`, `label`, `authority`, `scope`, `qualifications` and a `values` map of typed scalars. They are not observations, never participate in grouping/pivots/counts, and retain original scope under filters. Native R and Python Studio display them separately with an explicit “not recomputed” disclosure. The consumer must supply valid scientific totals; TI calculates none.

Use a normal revision-guarded command with `pinned_rows=[typed identities]` (R list equivalent). These pins apply to resident records/grouped/sectioned views. Filtered or unloaded rows are not resurrected; pins do not add observations or modify total scope. The UI renders supplied pinned rows once with sticky positioning. Remote pins and remote annotations refuse until an authoritative owner-window contract supports them. Existing column pins remain independent.

## Guarantees and limits

- Page transfer is bounded; native query filtering/sorting may still scan and allocate the full source. This is not a memory or performance claim. No latency or memory budget is guaranteed.
- Provider window sessions reject stale/cancelled responses. Browser requests use latest-request gating; cancellation suppresses display but does not interrupt native sorting or roll back an already committed design. A following stale design revision refuses and requires reopening/resynchronization. No external transaction is undone.
- Python serializes native provider query/window/release across clients. Request-created queries are released; existing caller queries are retained. R native Shiny callbacks execute synchronously per worker. Multi-process query sharing is not supplied.
- No SQL/cloud connector, automatic aggregation, remote pivot/tree/subtotal computation, or automatic source migration is claimed. Resolvers must honor their declared immutable revision.
- Browser checks cover visible values, controls, counts and basic sticky style. Full assistive-technology and pinned geometry qualification remain separate.
- Private TI/SC integration remains pending. No public SC repository or RI publication code was changed.
