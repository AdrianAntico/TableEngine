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
