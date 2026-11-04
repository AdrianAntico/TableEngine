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
