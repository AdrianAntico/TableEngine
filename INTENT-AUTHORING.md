# Intent, field semantics and scoped continuation

`recommend(document, goal, field_roles)` / `ti_recommend(document, goal, field_roles)` accepts `inspect`, `compare` or `explore` and an explicit mapping from existing field IDs to `dimension`, `row`, `column`, `measure` or `parent`. Roles are caller declarations, never inferred from names or observed values. Source order supplies a disclosed layout convention for generic dimensions. Existing units, grain, qualifications, source revision and denominator/authority scope are returned alongside alternatives. Recommendations explain field use, missing information and whether the existing public command can execute. Missing roles do not become guessed analytical rules. Duplicate pivot coordinates still refuse; grouped layouts do not calculate summaries. Remote shape restrictions remain unchanged.

```python
choices = ti.recommend(doc, 'compare', {
    'entity': 'row', 'period': 'column',
    'estimate': 'measure', 'sample_n': 'measure'})
choice = next(x for x in choices['recommendations']
              if x['representation'] == 'comparison' and x['executable'])
proposal = ti.propose(doc, **choice['command'])
# Read proposal['diff'] and proposal['plan']; doc is still unchanged.
continued = ti.commit_proposal(doc, proposal)
```

R uses `ti_propose(document, expected_revision, operation_id, changes, action)` and `ti_commit_proposal(document, proposal)`. `do.call(ti_propose, c(list(document=doc), choice$command))` applies the same recommendation. Save the resulting document with public save/load; a proposal itself is ordinary JSON and may cross languages before commit.

`propose_branch(document, branch_id, changes, expected_revision=..., operation_id=...)` / `ti_propose_branch` edits one existing named relation. It preserves all other branches, filters, formatting and source data. Allowed branch fields are source, parent_field, member, child_field, fields and column_state; the branch ID is stable. Creating a new relation still uses the existing guarded command and its complete explicit relation. Validation refuses missing members or incompatible child fields.

Proposals bind document ID, revision, complete base fingerprint and exact command. Commit refuses stale revisions or changed base contents; it does not silently rebase across human work. Reopen the current document and propose again after inspecting the conflict. Identical committed operation IDs reuse the existing durable command ledger. `action='undo'` and `action='redo'` use existing history; new design changes invalidate the redo branch as before.

The checksum detects accidental proposal mutation; it is not a signature, authorization service or callback sandbox. The diff and preview are review material, not commit authority: commit recomputes through the guarded command engine. Owners retain all data-write authorization. Layout undo never reverses an external transaction.


## Scoped detail widths

Branch presentation is saved in `branch.column_state.widths`. Keys must be fields displayed by that branch; values are integer CSS pixels from 40 through 1200. Identical field IDs in other branches are independent. Supply the complete desired branch column state when replacing it; use an empty `column_state` object/list to clear custom widths. An empty `widths` map refuses. Layout commands never modify source values.

Python:
```python
proposal = propose_branch(document, "north_support",
    {"column_state": {"widths": {"support": 280}}},
    expected_revision=document["revision"], operation_id="north-width-280")
continued = commit_proposal(document, proposal)
```

R:
```r
proposal <- ti_propose_branch(document, "north_support",
  list(column_state=list(widths=list(support=280L))),
  expected_revision=document$revision, operation_id="north-width-280")
continued <- ti_commit_proposal(document, proposal)
```

Inspect the semantic diff before committing. The normal undo/redo and save/reopen contracts apply. Removing a displayed field with a saved width requires updating its branch column state in the same proposal; an orphan width refuses atomically.

The isolated SC native R adapter exposes a focusable resize slider in each detail header: Left/Right changes a width draft by 10 pixels; pointer dragging is also supported. Preview then Apply commits it. The isolated Python host exposes labeled numeric detail-width controls with the same Preview/Apply contract. These are owner adapter candidates, not components published into public ShinyCapabilities. Detail reordering remains the public `fields` operation, not a branch drag gesture.

Duplicate pivot coordinates refuse with `AGGREGATE_REQUIRED: duplicate pivot coordinate; supply authoritative aggregates` in both languages. Choose an executable alternative or obtain prepared authoritative aggregates upstream; TI does not choose an aggregation rule.
