# Five API categories, one TableSpec

The categories organize the public interface. They do not imply five runtimes or a new rendering framework.

| Category | Public operations | Meaning |
| --- | --- | --- |
| Construction | `dataset` / `dataset`, `document` / `document` | Polars/data.table inputs with declared identity, grain and provenance |
| Composition | `propose` / `propose`, `propose_branch` / `propose_branch`, `commit_proposal` / `commit_proposal` | Change structures and one typed member's details without reconstructing unrelated design |
| Scientific semantics | `cell` / `cell`, `annotate_source` / `annotate_source`, `suppressed` / `suppressed`, `validate` / `validate` | Raw values separate from display; supplied scope, units, uncertainty and qualifications |
| Persistent authoring | `discover` / `discover`, `recommend` / `recommend`, `save_document` / `save_document`, `load_document` / `load_document` | Explain choices, propose/preview/commit, revision guards, undo/redo and reopen |
| Rendering/integration | `studio` / `studio`, `studio_capabilities` / `studio_capabilities`, `EditSession` / `edit_session` | Explicit optional adapter and owner callbacks; core does not render or publish Office files |

## Run the equivalent examples

```python
from tableengine.api_examples import run
run('api-python')
```

```r
source(system.file('examples', 'api-layers.R', package='TableEngine'))
run_api_layers('api-r')
```

The complete short programs below are installed resources and execute all five categories. Their outputs reopen in either language. The integration category inspects the real owner contract without pretending an absent adapter has rendered a table.

### Python

```python
"""Executable examples for the five documentation categories (no UI dependency)."""
from pathlib import Path
import argparse,json
import polars as pl
import tableengine as ti

def run(output):
    out=Path(output);out.mkdir(parents=True,exist_ok=False)
    # 1. Construction: supplied observations, declared identity and grain.
    source=ti.dataset(pl.DataFrame({'id':['north','south'],'region':['North','South'],'n':[200,150]}),id='counts',key='id',grain=['region'],lineage=['Synthetic owner r1'],qualifications=['Illustrative supplied counts'],field_metadata={'n':ti.field(unit='observations',definition='Prepared count; no aggregation requested')})
    table=ti.document([source],id='first_table')
    # 2. Composition: partition records; this does not calculate group totals.
    grouped=ti.commit_proposal(table,ti.propose(table,expected_revision=0,operation_id='group-region',mode='grouped',rows=['region']))
    # 3. Scientific meaning is available in both the spec and its supplied-value plan.
    ti.validate(grouped);plan=ti.preview(grouped)
    assert grouped['sources'][0]['rows'][0]['values']['n']==ti.cell(200)
    assert grouped['sources'][0]['fields'][2]['unit']=='observations'
    # 4. Persist and continue through the same guarded public contract.
    ti.save_document(grouped,out/'grouped.json');reopened=ti.load_document(out/'grouped.json')
    choices=ti.recommend(reopened,'compare',rows=['region'],measures=['n'])
    undo=ti.commit_proposal(reopened,ti.propose(reopened,expected_revision=1,operation_id='undo',action='undo'))
    redo=ti.commit_proposal(undo,ti.propose(undo,expected_revision=2,operation_id='redo',action='redo'))
    assert redo['layout']==grouped['layout'];ti.save_document(redo,out/'continued.json')
    # 5. Inspect the optional owner's interface without loading a UI framework.
    integration=ti.studio_capabilities();assert integration['owner']=='ShinyCapabilities'
    (out/'recommendations.json').write_text(json.dumps(choices,indent=2),encoding='utf-8')
    return {'exact_count':200,'saved_revision':redo['revision'],'optional_ui_owner':integration['owner']}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',required=True);print(json.dumps(run(p.parse_args().output),indent=2))
```

### R

```r
# Executable examples for the five documentation categories (no UI dependency).
library(TableEngine)
run_api_layers=function(output){
 if(file.exists(output))stop('OUTPUT_EXISTS');dir.create(output,recursive=TRUE)
 # 1. Construction: supplied observations, declared identity and grain.
 source=dataset(data.table::data.table(id=c('north','south'),region=c('North','South'),n=c(200L,150L)),id='counts',key='id',grain='region',lineage='Synthetic owner r1',qualifications='Illustrative supplied counts',field_metadata=list(n=field(unit='observations',definition='Prepared count; no aggregation requested')))
 table=document(list(source),id='first_table')
 # 2. Composition: partition records; no calculated group totals.
 grouped=commit_proposal(table,propose(table,0L,'group-region',mode='grouped',rows=list('region')))
 # 3. Scientific meaning stays in the spec and its supplied-value plan.
 validate(grouped);plan=preview(grouped)
 stopifnot(identical(grouped$sources[[1]]$rows[[1]]$values$n,cell(200L)),grouped$sources[[1]]$fields[[3]]$unit=='observations')
 # 4. Persist and continue through the same guarded public contract.
 save_document(grouped,file.path(output,'grouped.json'));reopened=load_document(file.path(output,'grouped.json'))
 choices=recommend(reopened,'compare',rows='region',measures='n')
 undo=commit_proposal(reopened,propose(reopened,1L,'undo',action='undo'))
 redo=commit_proposal(undo,propose(undo,2L,'redo',action='redo'))
 stopifnot(isTRUE(all.equal(redo$layout,grouped$layout)));save_document(redo,file.path(output,'continued.json'))
 # 5. Inspect the optional owner's interface without loading a UI framework.
 integration=studio_capabilities();stopifnot(integration$owner=='ShinyCapabilities')
 jsonlite::write_json(choices,file.path(output,'recommendations.json'),auto_unbox=TRUE,null='null',pretty=TRUE)
 invisible(list(exact_count=200L,saved_revision=redo$revision,optional_ui_owner=integration$owner))
}
if(sys.nframe()==0L){args=commandArgs(TRUE);stopifnot(length(args)==1L);run_api_layers(args[[1]])}
```

## Optional dependencies and authority

Python core requires Polars/jsonschema; R core requires data.table/jsonlite/digest. Gallery plan generation requires no Shiny, browser, SC or RI. Native rendering additionally requires an authorized SC bundle and Shiny. Capture additionally uses Python Playwright and an installed Edge browser. No renderer is downloaded by the core.

`studio(document, adapter=..., save_path=...)` and `studio(document, adapter, save_path)` invoke an explicitly supplied owner adapter. The native R pivot entry is `sc_pivot_studio` in the ShinyCapabilities adapter. Grouped records and source-cell edits are `sc_records_studio`. The [reproduction script](../examples/render-gallery.R) opens a pivot document through `sc_pivot_studio`. Python-hosted and native R adapter features differ; the screenshots specifically qualify native R rendering.

RI receives a validated TableSpec and a supplied-value plan through its separate adapter. RI owns table placement and exports. Preserve typed source identity, all qualifications, subtotal authority and child completeness; do not reinterpret totals as observations. See [the consumer contract](../SUBTOTAL-EXPORT.md). No direct TI `export_xlsx` API is advertised.

## Discovery uses flags; recommendation uses a goal

`discover` takes boolean flags and optional field shelves. It does not take an intent object. `recommend` takes the string goal `inspect`, `compare`, or `explore`, plus field-id arguments.

| Argument | Exact type | Meaning |
| --- | --- | --- |
| `compare` | bool, default false | Suggest a supplied-coordinate pivot |
| `inspect_records` | bool, default false | Accepted inspection flag; records are always included |
| `supporting_detail` | bool, default false | Suggest a separate-grain related detail |
| `hierarchical` | bool, default false | Suggest explicit parent/child hierarchy |
| `nonadditive` | bool, default false | Prefer grouping without inferred totals |
| `attributes` | bool, default false | Suggest property view, or comparison when compare is true |
| `sections` | bool, default false | Suggest explicit record sections |
| `rows`, `columns`, `values` | lists of existing field ids | Shelves attached to an executable command |
| `parent_field` | one field id | Parent identity for a hierarchy suggestion |
| `branches` | typed relation specifications | Member relations, as in the gallery input |

Omitted flags are false. A non-boolean flag refuses with `INTENT_FLAGS`. An all-false call still offers records. These flags describe presentation goals, not scientific authority.

Any supplied shelf attaches a validated command. Omitted shelves are filled from the current layout. Without a shelf, suggestions explain requirements and do not prove a specific executable design. `supported` alone does not mean a design is valid. Remote sources remain limited to records.

### Equivalent executable discovery

```python
import json
from importlib.resources import files
import tableengine as ti
bundle = json.loads(files('tableengine').joinpath('gallery-input.json').read_text())
base = bundle['document']
choices = ti.discover(base,
    compare=True, hierarchical=True, nonadditive=True,
    rows=['region'], columns=['period', 'scenario'],
    values=['estimate'], parent_field='parent')
pivot = next(x for x in choices['recommendations']
             if x['representation'] == 'pivot' and x['executable'])
view = ti.commit_proposal(base, ti.propose(base, **pivot['command']))
assert view['sources'] == base['sources']
with open('discovery-choices.json', 'w', encoding='utf-8') as output:
    json.dump(choices, output, indent=2)
ti.save_document(view, 'discovered-pivot.json')
```

```r
library(TableEngine)
bundle = jsonlite::fromJSON(system.file('examples', 'gallery-input.json',
    package='TableEngine'), simplifyVector=FALSE)
base = bundle$document
save_document(base, 'discovery-base.json')
base = load_document('discovery-base.json')
choices = discover(base,
    compare=TRUE, hierarchical=TRUE, nonadditive=TRUE,
    rows=list('region'), columns=list('period','scenario'),
    values=list('estimate'), parent_field='parent')
pivot = Filter(function(x) x$representation == 'pivot' && isTRUE(x$executable),
               choices$recommendations)[[1]]
view = commit_proposal(base, do.call(propose,
    c(list(document=base), pivot$command)))
stopifnot(identical(view$sources[[1]]$rows, base$sources[[1]]$rows))
jsonlite::write_json(choices, 'discovery-choices.json',
    auto_unbox=TRUE, null='null', pretty=TRUE)
save_document(view, 'discovered-pivot.json')
```

These shelves use the same supplied scenario values as the gallery. The operation does not aggregate rates or calculate bounds. `recommend(base, 'compare', rows=, columns=, measures=, parent=)` takes the explicit string goal and declared field ids; see the [recommendation example](GALLERY.md#explained-discovery).
