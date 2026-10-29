# Five API categories, one TableSpec

The categories organize the public interface. They do not imply five runtimes or a new rendering framework.

| Category | Public operations | Meaning |
| --- | --- | --- |
| Construction | `dataset` / `ti_dataset`, `document` / `ti_document` | Polars/data.table inputs with declared identity, grain and provenance |
| Composition | `propose` / `ti_propose`, `propose_branch` / `ti_propose_branch`, `commit_proposal` / `ti_commit_proposal` | Change structures and one typed member's details without reconstructing unrelated design |
| Scientific semantics | `cell` / `ti_cell`, `annotate_source` / `ti_annotate_source`, `suppressed` / `ti_suppressed`, `validate` / `ti_validate` | Raw values separate from display; supplied scope, units, uncertainty and qualifications |
| Persistent authoring | `discover` / `ti_discover`, `recommend` / `ti_recommend`, `save` / `ti_save`, `load` / `ti_load` | Explain choices, propose/preview/commit, revision guards, undo/redo and reopen |
| Rendering/integration | `studio` / `ti_studio`, `studio_capabilities` / `ti_studio_capabilities`, `EditSession` / `ti_edit_session` | Explicit optional adapter and owner callbacks; core does not render or publish Office files |

## Run the equivalent examples

```python
from tableintelligence.api_examples import run
run('api-python')
```

```r
source(system.file('examples', 'api-layers.R', package='tableintelligence'))
run_api_layers('api-r')
```

The complete short programs below are installed resources and execute all five categories. Their outputs reopen in either language. The integration category inspects the real owner contract without pretending an absent adapter has rendered a table.

### Python

```python
"""Executable examples for the five documentation categories (no UI dependency)."""
from pathlib import Path
import argparse,json
import polars as pl
import tableintelligence as ti

def run(output):
    out=Path(output);out.mkdir(parents=True,exist_ok=False)
    # 1. Construction: supplied observations, declared identity and grain.
    source=ti.dataset(pl.DataFrame({'id':['north','south'],'region':['North','South'],'n':[200,150]}),id='counts',key='id',grain=['region'],lineage=['Synthetic owner r1'],qualifications=['Illustrative supplied counts'],field_metadata={'n':{'unit':'observations','definition':'Prepared count; no aggregation requested'}})
    table=ti.document([source],id='first_table')
    # 2. Composition: partition records; this does not calculate group totals.
    grouped=ti.commit_proposal(table,ti.propose(table,expected_revision=0,operation_id='group-region',changes={'mode':'grouped','rows':['region']}))
    # 3. Scientific meaning is available in both the spec and its supplied-value plan.
    ti.validate(grouped);plan=ti.preview(grouped)
    assert grouped['sources'][0]['rows'][0]['values']['n']==ti.cell(200)
    assert grouped['sources'][0]['fields'][2]['unit']=='observations'
    # 4. Persist and continue through the same guarded public contract.
    ti.save(grouped,out/'grouped.json');reopened=ti.load(out/'grouped.json')
    choices=ti.recommend(reopened,'compare',{'region':'row','n':'measure'})
    undo=ti.commit_proposal(reopened,ti.propose(reopened,expected_revision=1,operation_id='undo',action='undo'))
    redo=ti.commit_proposal(undo,ti.propose(undo,expected_revision=2,operation_id='redo',action='redo'))
    assert redo['layout']==grouped['layout'];ti.save(redo,out/'continued.json')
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
library(tableintelligence)
run_api_layers=function(output){
 if(file.exists(output))stop('OUTPUT_EXISTS');dir.create(output,recursive=TRUE)
 # 1. Construction: supplied observations, declared identity and grain.
 source=ti_dataset(data.table::data.table(id=c('north','south'),region=c('North','South'),n=c(200L,150L)),id='counts',key='id',grain='region',lineage='Synthetic owner r1',qualifications='Illustrative supplied counts',field_metadata=list(n=list(unit='observations',definition='Prepared count; no aggregation requested')))
 table=ti_document(list(source),id='first_table')
 # 2. Composition: partition records; no calculated group totals.
 grouped=ti_commit_proposal(table,ti_propose(table,0L,'group-region',list(mode='grouped',rows=list('region'))))
 # 3. Scientific meaning stays in the spec and its supplied-value plan.
 ti_validate(grouped);plan=ti_preview(grouped)
 stopifnot(identical(grouped$sources[[1]]$rows[[1]]$values$n,ti_cell(200L)),grouped$sources[[1]]$fields[[3]]$unit=='observations')
 # 4. Persist and continue through the same guarded public contract.
 ti_save(grouped,file.path(output,'grouped.json'));reopened=ti_load(file.path(output,'grouped.json'))
 choices=ti_recommend(reopened,'compare',list(region='row',n='measure'))
 undo=ti_commit_proposal(reopened,ti_propose(reopened,1L,'undo',action='undo'))
 redo=ti_commit_proposal(undo,ti_propose(undo,2L,'redo',action='redo'))
 stopifnot(isTRUE(all.equal(redo$layout,grouped$layout)));ti_save(redo,file.path(output,'continued.json'))
 # 5. Inspect the optional owner's interface without loading a UI framework.
 integration=ti_studio_capabilities();stopifnot(integration$owner=='ShinyCapabilities')
 jsonlite::write_json(choices,file.path(output,'recommendations.json'),auto_unbox=TRUE,null='null',pretty=TRUE)
 invisible(list(exact_count=200L,saved_revision=redo$revision,optional_ui_owner=integration$owner))
}
if(sys.nframe()==0L){args=commandArgs(TRUE);stopifnot(length(args)==1L);run_api_layers(args[[1]])}
```

## Optional dependencies and authority

Python core requires Polars/jsonschema; R core requires data.table/jsonlite/digest. Gallery plan generation requires no Shiny, browser, SC or RI. Native rendering additionally requires an authorized SC bundle and Shiny. Capture additionally uses Python Playwright and an installed Edge browser. No renderer is downloaded by the core.

`studio(document, adapter=..., save_path=...)` and `ti_studio(document, adapter, save_path)` invoke an explicitly supplied owner adapter. Native R entry `sc_table_studio` belongs to SC, not TI. The [reproduction script](../examples/render-gallery.R) opens the shared JSON from either language through that adapter. Python-hosted and native R adapter features differ; the screenshots specifically qualify native R rendering.

RI receives a validated TableSpec and a supplied-value plan through its separate adapter. RI owns table placement and exports. Preserve typed source identity, all qualifications, subtotal authority and child completeness; do not reinterpret totals as observations. See [the consumer contract](../SUBTOTAL-EXPORT.md). No direct TI `export_xlsx` API is advertised.

## Discovery uses flags; recommendation uses a goal

`discover(document, intent, bindings=None)` / `ti_discover(document, intent, bindings=NULL)` accepts an intent object, **not** the string `'compare'` accepted by `recommend` / `ti_recommend`.

| Intent key | Exact type | Meaning when true |
| --- | --- | --- |
| `compare` | Python bool / R scalar logical | Suggest a supplied-coordinate pivot |
| `inspect_records` | bool / scalar logical | Accepted inspection flag; records are always included |
| `supporting_detail` | bool / scalar logical | Suggest a separate-grain related detail |
| `hierarchical` | bool / scalar logical | Suggest explicit parent/child hierarchy |
| `nonadditive` | bool / scalar logical | Prefer grouping without inferred totals |
| `attributes` | bool / scalar logical | Suggest property view, or comparison when compare is true |
| `sections` | bool / scalar logical | Suggest explicit record sections |

Omitted flags behave as false. Unknown keys, strings, numbers and missing/NA flag values refuse with `INTENT_FLAGS`. An empty intent is allowed and still offers records. These flags describe presentation goals, not scientific authority.

Optional `bindings` is a dictionary/named list with only `rows`, `columns`, `values` (lists of existing field IDs), `parent_field` (field ID or null), and `branches` (typed relation specifications, as in the gallery input). Omitted bindings reuse the current layout's corresponding fields. With bindings, each suggestion includes a validated command, `executable` and either a shape or `reason_unavailable`. Without bindings, suggestions explain requirements but do not prove a specific executable design. `supported` alone does not mean your bindings are valid. Remote sources remain limited to records.

### Equivalent executable discovery

```python
import json
from importlib.resources import files
import tableintelligence as ti
bundle = json.loads(files('tableintelligence').joinpath('gallery-input.json').read_text())
base = bundle['document']
choices = ti.discover(base,
    {'compare': True, 'hierarchical': True, 'nonadditive': True},
    {'rows': ['region'], 'columns': ['period', 'scenario'],
     'values': ['estimate'], 'parent_field': 'parent'})
pivot = next(x for x in choices['recommendations']
             if x['representation'] == 'pivot' and x['executable'])
view = ti.commit_proposal(base, ti.propose(base, **pivot['command']))
assert view['sources'] == base['sources']
with open('discovery-choices.json', 'w', encoding='utf-8') as output:
    json.dump(choices, output, indent=2)
ti.save(view, 'discovered-pivot.json')
```

```r
library(tableintelligence)
bundle = jsonlite::fromJSON(system.file('examples', 'gallery-input.json',
    package='tableintelligence'), simplifyVector=FALSE)
base = bundle$document
ti_save(base, 'discovery-base.json')
base = ti_load('discovery-base.json')
choices = ti_discover(base,
    list(compare=TRUE, hierarchical=TRUE, nonadditive=TRUE),
    list(rows=list('region'), columns=list('period','scenario'),
         values=list('estimate'), parent_field='parent'))
pivot = Filter(function(x) x$representation == 'pivot' && isTRUE(x$executable),
               choices$recommendations)[[1]]
view = ti_commit_proposal(base, do.call(ti_propose,
    c(list(document=base), pivot$command)))
stopifnot(identical(view$sources[[1]]$rows, base$sources[[1]]$rows))
jsonlite::write_json(choices, 'discovery-choices.json',
    auto_unbox=TRUE, null='null', pretty=TRUE)
ti_save(view, 'discovered-pivot.json')
```

These bindings use the same supplied scenario values as the gallery. The operation does not aggregate rates or calculate bounds. In contrast, `recommend(base, 'compare', field_roles)` takes the explicit string goal `inspect`, `compare` or `explore` and declared semantic field roles; see the [recommendation example](GALLERY.md#explained-discovery).
