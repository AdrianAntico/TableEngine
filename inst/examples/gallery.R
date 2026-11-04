# Eight views, exact supplied values, and guarded continuation; installed APIs only.
library(TableEngine)
run_gallery=function(output){
 if(file.exists(output))stop('OUTPUT_EXISTS');dir.create(output,recursive=TRUE)
 b=jsonlite::fromJSON(system.file('examples','gallery-input.json',package='TableEngine'),simplifyVector=FALSE)
 base=b$document;validate(base);save_document(base,file.path(output,'base.json'));base=load_document(file.path(output,'base.json'))
 same=function(a,b)isTRUE(all.equal(a,b,check.attributes=FALSE))
 write=function(name,value)jsonlite::write_json(value,file.path(output,paste0(name,'.json')),auto_unbox=TRUE,null='null',digits=NA,pretty=TRUE)
 persist=function(name,d){p=file.path(output,paste0(name,'.json'));save_document(d,p);stopifnot(same(load_document(p),d),same(d$sources,base$sources));write(paste0(name,'-plan'),preview(d))}
 apply=function(d,op,changes)commit_proposal(d,propose(d,d$revision,op,changes))
 for(name in names(b$views))persist(name,apply(base,paste0('gallery-',name),b$views[[name]]))
 write('recommendations',recommend(base,'compare',rows='region',columns=c('period','scenario'),measures='estimate',parent='parent'))
 d=apply(base,'human-detail',list(branches=b$branches))
 pending=propose_branch(d,'evidence',list(fields=list('qualification','evidence'),column_state=list(widths=list(evidence=300L))),d$revision,'agent-old')
 state=d$layout$column_state;state$widths=list(id=240L)
 human=apply(d,'human-width',list(column_state=state));persist('human-saved',human)
 refused=tryCatch({commit_proposal(human,pending);FALSE},error=function(e){stopifnot(grepl('STALE_REVISION',conditionMessage(e)));write('stale-refusal',list(error=conditionMessage(e),revision_unchanged=human$revision));TRUE});stopifnot(refused)
 reopened=load_document(file.path(output,'human-saved.json'))
 proposal=propose_branch(reopened,'evidence',list(fields=list('qualification','evidence'),column_state=list(widths=list(evidence=300L))),reopened$revision,'agent-current');write('proposal',proposal)
 agent=commit_proposal(reopened,proposal);persist('agent-saved',agent)
 stopifnot(same(agent$layout$branches[[2]],human$layout$branches[[2]]),same(agent$layout$column_state,human$layout$column_state))
 undo=commit_proposal(agent,propose(agent,agent$revision,'human-undo',action='undo'));persist('undo',undo)
 redo=commit_proposal(undo,propose(undo,undo$revision,'human-redo',action='redo'));persist('redo',redo)
 stopifnot(same(undo$layout,human$layout),same(redo$layout,agent$layout))
 receipt=list(views=as.list(names(b$views)),sources_preserved=TRUE,stale_refused=TRUE,unrelated_branch_preserved=TRUE,undo_redo_reopen=TRUE,observations=6L,supplied_subtotals=1L);write('RESULTS',receipt);invisible(receipt)
}
if(sys.nframe()==0L){args=commandArgs(TRUE);stopifnot(length(args)==1L);run_gallery(args[[1]])}
