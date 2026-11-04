# Installed public-API experiences; supplied synthetic data, no renderer.
library(TableEngine)
run_flagships <- function(output) {
 if(dir.exists(output)||file.exists(output))stop('OUTPUT_EXISTS')
 dir.create(output,recursive=TRUE)
 fixture=function(name)load_document(system.file('examples','flagships',paste0(name,'.json'),package='TableEngine'))
 clone=function(x)jsonlite::fromJSON(jsonlite::toJSON(x,auto_unbox=TRUE,null='null',digits=NA),simplifyVector=FALSE)
 same=function(a,b)isTRUE(all.equal(a,b,check.attributes=FALSE))
 persist=function(d,name){path=file.path(output,paste0(name,'.json'));save_document(d,path);stopifnot(same(load_document(path),d));jsonlite::write_json(preview(d),file.path(output,paste0(name,'-plan.json')),auto_unbox=TRUE,null='null',digits=NA,pretty=TRUE)}
 apply=function(d,op,changes)commit_proposal(d,propose(d,d$revision,op,changes))
 choose=function(d,goal,mode,...){choices=recommend(d,goal,...);choice=Filter(function(x)x$representation==mode&&isTRUE(x$executable),choices$recommendations)[[1]];commit_proposal(d,do.call(propose,c(list(document=d),choice$command)))}
 a=fixture('analytical');sources=clone(a$sources)
 hierarchy=choose(a,'explore','hierarchy',parent='parent',measures=c('baseline','scenario'));persist(hierarchy,'analytical-hierarchy')
 basis=apply(hierarchy,'scenario-source',list(source='allocation_scenarios',mode='records',rows=list(),columns=list(),values=list(),filters=list(),branches=list(),parent_field=NULL,headers=list(),column_state=list()))
 pivot=choose(basis,'compare','pivot',rows='entity',columns='scenario',measures='amount')
 branch=clone(a$layout$branches[[1]]);branch$parent_field='entity'
 pivot=apply(pivot,'pivot-detail',list(branches=list(branch)));persist(pivot,'analytical-pivot')
 detail=commit_proposal(pivot,propose_branch(pivot,'selected_support',list(member=cell('south')),pivot$revision,'select-south'))
 persist(detail,'analytical-selected-detail');stopifnot(same(detail$sources,sources),identical(preview(detail)$branches[[1]]$rows[[1]]$values$support$raw,'Service mix'))
 science=fixture('scientific');comparison=choose(science,'compare','comparison',rows='entity',columns='period',measures=c('estimate','lower','upper','sample_n'))
 stopifnot(same(comparison$sources,science$sources));persist(comparison,'scientific-comparison')
 d=fixture('collaboration');pending=propose_branch(d,'south_support',list(fields=list('qualification','support'),column_state=list(widths=list(support=280L))),d$revision,'agent-old')
 state=clone(d$layout$column_state);state$widths$name=240L
 human=apply(d,'human-width',list(column_state=state));persist(human,'human-saved')
 refused=tryCatch({commit_proposal(human,pending);FALSE},error=function(e){if(!grepl('STALE_REVISION',conditionMessage(e)))stop(e);TRUE});stopifnot(refused)
 reopened=load_document(file.path(output,'human-saved.json'))
 proposal=propose_branch(reopened,'south_support',list(fields=list('qualification','support'),column_state=list(widths=list(support=280L))),reopened$revision,'agent-current')
 agent=commit_proposal(reopened,proposal);persist(agent,'agent-saved')
 stopifnot(same(agent$layout$branches[[1]],human$layout$branches[[1]]),same(agent$layout$column_state,human$layout$column_state),same(agent$sources,d$sources))
 restored=load_document(file.path(output,'agent-saved.json'))
 undo=commit_proposal(restored,propose(restored,restored$revision,'human-undo',action='undo'))
 redo=commit_proposal(undo,propose(undo,undo$revision,'human-redo',action='redo'))
 stopifnot(same(undo$layout,human$layout),same(redo$layout,agent$layout));persist(redo,'collaboration-continued')
 receipt=list(analytical=list('analytical-hierarchy','analytical-pivot','analytical-selected-detail'),scientific=list('scientific-comparison'),collaboration=list('human-saved','agent-saved','collaboration-continued'),stale_proposal_refused=TRUE,unrelated_branch_and_human_width_preserved=TRUE,exact_sources_preserved=TRUE,undo_redo_reopen=TRUE,UI='Core documents and supplied-value plans; rendering belongs to a separate SC adapter.')
 jsonlite::write_json(receipt,file.path(output,'RESULTS.json'),auto_unbox=TRUE,null='null',pretty=TRUE)
 invisible(receipt)
}
if(sys.nframe()==0L){args=commandArgs(TRUE);if(length(args)!=1L)stop('Usage: Rscript flagships.R NEW_OUTPUT_DIRECTORY');run_flagships(args[[1]])}
