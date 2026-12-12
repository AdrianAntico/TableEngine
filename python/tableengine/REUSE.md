# Content-bound runtime reuse

The public proposal, commit, preview, save and reopen contracts are unchanged.
TI keeps bounded process-local snapshots to avoid repeatedly validating and
reconstructing identical documents and recomputing unchanged scientific pivots.
No cache is serialized into a TableSpec or trusted from a caller-provided token.

Every lookup hashes the actual input content. Validation binds the complete
schema and document, with separate certificates for unchanged schema sections,
source semantics and layout semantics. Layout certificates include all sources
and action contracts. A changed revision label alone is never proof of identity.
Changing data under the same IDs/revision, qualifications, field definitions,
grain, authority, weights, denominator, filters or history invalidates the relevant
certificate. New content receives the original scientific/schema checks.

Command results bind the full base document, operation ID and request. Existing
revision, proposal fingerprint and durable idempotency checks run before reuse.
Only successful results are stored. Candidate results and plans are owned immutable
serialized snapshots; callers receive new objects. Mutating a returned preview or
proposal plan cannot change a cached candidate. Eviction or clearing can change
speed, never semantics. Cancelled UI previews remain uncommitted; the adapter's
pending-proposal guard still controls Commit.

Pivot computation identity includes complete source content, row/column/value
shelves, filters, aggregation contract, selected observations and output limit.
Presentation-only changes do not invalidate unchanged pivot cells. Formatting is
resolved for the new layout. Different analytical contracts always get a separate
result. Existing Polars/data.table reductions remain the calculation owners.

Caches are limited to 128 entries and 32 MiB of serialized values per process,
shared across certificate/result categories. Python synchronizes cache access;
R uses its ordinary single-process execution model. Inputs must not be mutated
concurrently while a public operation is executing. Reuse is an optimization,
not a sandbox against hostile runtime code or an external authorization grant.
Python exotic non-JSON object types do not inherit JSON validation certificates.

Identity receipts are separate from those snapshots. A receipt stores a
validation key and source fingerprints. It does not store the document.
Python also stores a weak reference and a write generation. R stores the
object address and a write generation. The limits are 64 receipts and 256 KiB.
The oldest receipt leaves first. A nested write or a recycled address misses.
clear_runtime_cache() drops the receipts and the one-shot trust proof.

```python
import tableengine as ti
# First use pays dev/validation/computation costs; repeated exact content may reuse.
info = ti.runtime_cache_info()
ti.clear_runtime_cache()  # useful before a cold preparation measurement
```

```r
library(TableEngine)
info <- runtime_cache_info()
clear_runtime_cache()
```

Prepare and first-computation costs must be included when measuring a complete
workflow. A warm cache result is not an uncached aggregation benchmark. Cache
state is never required for save/reopen, replay or R/Python portability.
