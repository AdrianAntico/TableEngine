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

Python core requires Polars/jsonschema; R core requires data.table/jsonlite. Gallery plan generation requires no Shiny, browser, SC or RI. Native rendering additionally requires an authorized SC bundle and Shiny. Capture additionally uses Python Playwright and an installed Edge browser. No renderer is downloaded by the core.

`studio(document, adapter=..., save_path=...)` and `ti_studio(document, adapter, save_path)` invoke an explicitly supplied owner adapter. Native R entry `sc_table_studio` belongs to SC, not TI. The [reproduction script](../examples/render-gallery.R) opens the shared JSON from either language through that adapter. Python-hosted and native R adapter features differ; the screenshots specifically qualify native R rendering.

RI receives a validated TableSpec and a supplied-value plan through its separate adapter. RI owns table placement and exports. Preserve typed source identity, all qualifications, subtotal authority and child completeness; do not reinterpret totals as observations. See [the consumer contract](../SUBTOTAL-EXPORT.md). No direct TI `export_xlsx` API is advertised.
