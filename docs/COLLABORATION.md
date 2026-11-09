# A human and agent continue the same design

The installed gallery executes this sequence in both languages. The screenshots are actual reopened documents in native SC. The refusal shown below is actual core output, not a fabricated UI alert.

| Step | Operation and observed outcome |
| --- | --- |
| 1. Human creates and saves | Two different-schema branches; human pins and sets the Member width to 240. `human-saved.json`, revision 2. |
| 2. Agent reopens | `load` / `load` reads the latest shared document. |
| 3. Agent proposes | `propose_branch` / `propose_branch` targets only `evidence`: reorder fields and width 300. |
| 4. Old revision refuses | The proposal made before the human's width change raises `STALE_REVISION`; revision and sources are unchanged. |
| 5. Read and retry | Reopen the latest document and create a fresh proposal against its revision. No automatic overwrite or guessed merge. |
| 6. Commit | Evidence changes; assumptions branch, human width, source values and qualifications remain exactly unchanged. |
| 7. Undo / redo | Public proposal actions restore the previous layout and reapply the scoped edit. They do not undo external data transactions. |
| 8. Reopen across languages | Both runners emit identical saved documents; the check reopens R output in Python and Python output in R. |

## Before: the human's saved design

![Human saved document](images/human-saved.png)

## After: one branch changes

![Agent saved document](images/agent-saved.png)

Only `evidence.fields` and `evidence.column_state.widths.evidence` change in the design. The Python gallery receipt is [inspectable JSON](data/proposal.json). Its `binding.fingerprint_scope` is `language`, and its checksum authorizes replay in Python. The actual refusal is [preserved here](data/stale-refusal.json).

### Python continuation

```python
import tableengine as ti
d = ti.load_document('gallery-python/human-saved.json')
p = ti.propose_branch(d, 'evidence', {
    'fields':['qualification','evidence'],
    'column_state':{'widths':{'evidence':300}}},
    expected_revision=d['revision'], operation_id='agent-current')
changed = ti.commit_proposal(d, p)
ti.save_document(changed, 'continued-python.json')
```

### R continuation

```r
library(TableEngine)
d = load_document('gallery-r/human-saved.json')
p = propose_branch(d, 'evidence', list(
    fields=list('qualification','evidence'),
    column_state=list(widths=list(evidence=300L))),
    d$revision, 'agent-current')
changed = commit_proposal(d, p)
save_document(changed, 'continued-r.json')
```

## Actual keyboard authoring

![Native SC after keyboard resize, Preview and Apply](images/interactive-width.png)

In the native adapter the evidence-column slider receives keyboard focus; Right increases width from 300 to 310. Preview leaves the saved design unchanged, Apply commits the revision, and Undo restores 300. This is design editing. Analytical data editing requires an explicit owner callback and follows the separate [owner workflow](guides/OWNER-WORKFLOW.md).

![Undo restores the human layout](images/undo.png)

![Redo returns to the agent layout](images/redo.png)

The screenshots are static documentation. Interactive selection and navigation are session state; authored column widths and branch specifications persist. No screen-reader certification or universal device coverage is implied.
