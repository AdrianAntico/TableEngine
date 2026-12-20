run_pivot <- function(output) {
 dir.create(output,recursive=TRUE);stopifnot(!file.exists(file.path(output,'business.json')))
 d=load_document(system.file('examples/pivot-business-input.json',package='TableEngine'))
 ms <- pivot_measure(
   c("amount","rate","score","customer"), c("sum","ratio","weighted_mean","distinct_count"),
   authority=c("Finance additive amounts","Rate owner","Score owner","Customer count owner"),
   missing=c("propagate","exclude","exclude","exclude"),
   numerator=list(NULL,"num",NULL,NULL), denominator=list(NULL,"den",NULL,NULL),
   weight=list(NULL,NULL,"weight",NULL))
 p=propose_pivot(d,'zone','period',ms,0L,'pivot',TRUE,totals=list(list(rows_depth=0L,columns_depth=0L)));business=commit_proposal(d,p)
 business=style_table(business,1L,'business-style',theme='light',title='Regional business pivot');save_document(business,file.path(output,'business.json'))
 science=load_document(system.file('examples/flagships/scientific.json',package='TableEngine'))
 supplied <- pivot_measure(c("estimate","lower","upper","sample_n"), "supplied",
   authority="Scientific source owner: prepared estimates", missing="propagate")
 p=propose_pivot(science,'entity','period',supplied,science$revision,'scientific-pivot',TRUE);scientific=commit_proposal(science,p);save_document(scientific,file.path(output,'scientific.json'))
 reopened=load_document(file.path(output,'business.json'));agent=propose_pivot(reopened,'period','zone',ms,reopened$revision,'agent-arrangement',TRUE)
 human=style_table(reopened,reopened$revision,'human-density',density='compact');stale=try(commit_proposal(human,agent),silent=TRUE);stopifnot(inherits(stale,'try-error'),grepl('STALE_REVISION',as.character(stale)))
 fresh=propose_pivot(human,'period','zone',ms,human$revision,'agent-retry',TRUE);continued=commit_proposal(human,fresh);stopifnot(identical(continued$layout$presentation,human$layout$presentation))
 undo=command(continued,continued$revision,'undo',action='undo');redo=command(undo,undo$revision,'redo',action='redo');stopifnot(identical(redo$layout,continued$layout));save_document(redo,file.path(output,'collaboration.json'))
 invisible(output)
}
