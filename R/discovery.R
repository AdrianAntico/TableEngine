discover <- function(document,compare=FALSE,inspect_records=FALSE,supporting_detail=FALSE,hierarchical=FALSE,nonadditive=FALSE,attributes=FALSE,sections=FALSE,rows,columns,values,parent_field,branches) {
  validate(document)
  intent=list(compare=compare,inspect_records=inspect_records,supporting_detail=supporting_detail,hierarchical=hierarchical,nonadditive=nonadditive,attributes=attributes,sections=sections)
  if(!all(vapply(intent,function(v)is.logical(v)&&length(v)==1L&&!is.na(v),logical(1))))stop("INTENT_FLAGS")
  supplied=.ti_supplied(c("rows","columns","values","parent_field","branches"))
  bindings=NULL
  if(length(supplied)){
    bindings=list()
    for(k in c("rows","columns","values","parent_field","branches")) bindings[k]=list(if(k%in%names(supplied))supplied[[k]] else document$layout[[k]])
  }
  suggestions=list()
  add=function(mode,reason,requires=list(),supported=TRUE) {
    suggestions[[length(suggestions)+1L]]<<-list(representation=mode,reason=reason,requires=requires,supported=supported)
  }
  if(isTRUE(intent$hierarchical))add("hierarchy","Preserves explicit parent-child identity and aligned measures.",list("declared parent field","valid parent identities"))
  if(isTRUE(intent$compare))add("pivot","Compare supplied measures across row and column dimensions.",list("unique supplied coordinates","explicit measure and denominator scope"))
  if(isTRUE(intent$supporting_detail))add("related_detail","Keep supporting records at their own grain.",list("typed member relation","child source and fields"))
  if(isTRUE(intent$attributes))add(if(isTRUE(intent$compare))"comparison" else "property","Read heterogeneous attributes with per-field units and qualifications.",list("attribute fields","one entity for property mode"))
  if(isTRUE(intent$sections))add("sectioned","Separate supplied records into explicit sections without calculating totals.",list("section fields"))
  add("records","Inspect supplied observations without changing their grain.")
  if(isTRUE(intent$nonadditive))suggestions=c(list(list(representation="grouped",reason="Group members without calculating totals; authoritative subtotals are supplied annotations, never additional observations.",requires=list("no automatic summation"),supported=TRUE)),suggestions)
  source=Filter(function(s)s$id==document$layout$source,document$sources)[[1]]
  if(!is.null(source$remote))for(i in seq_along(suggestions)){suggestions[[i]]$supported=suggestions[[i]]$representation=='records';suggestions[[i]]$public_entry=if(suggestions[[i]]$supported)'window_fetch / window_studio' else 'Unsupported remote shape; supply authoritative resident data'}
  if(!is.null(bindings)) {
    if(!is.list(bindings)||!all(names(bindings)%in%c("rows","columns","values","parent_field","branches")))stop("BINDINGS")
    value=function(k)if(k%in%names(bindings))bindings[[k]] else document$layout[[k]]
    for(i in seq_along(suggestions)) {
      mode=suggestions[[i]]$representation;changes=list(mode=mode)
      if(mode%in%c("grouped","pivot","sectioned"))changes$rows=value("rows")
      if(mode=="pivot")changes$columns=value("columns")
      if(mode%in%c("pivot","property","comparison"))changes$values=value("values")
      if(mode=="hierarchy")changes["parent_field"]=list(value("parent_field"))
      if(mode=="related_detail")changes=list(branches=value("branches"))
      operation=list(expected_revision=document$revision,operation_id=paste0("discover_",mode,"_",document$revision,"_",substr(digest::digest(as.character(ti_json(changes)),algo="sha256",serialize=FALSE),1,12)),changes=changes)
      suggestions[[i]]$command=operation
      outcome=tryCatch({candidate=do.call(command,c(list(d=document),operation));plan=preview(candidate);if(mode=="related_detail"&&!length(candidate$layout$branches))stop("RELATION_REQUIRED");list(executable=TRUE,shape=list(matched=plan$matched,shown=plan$shown,mode=plan$mode))},error=function(e)list(executable=FALSE,reason_unavailable=conditionMessage(e)))
      suggestions[[i]]=c(suggestions[[i]],outcome)
    }
  }
  list(recommendations=suggestions,fields=setNames(lapply(document$sources,function(s)s$fields),vapply(document$sources,function(s)s$id,character(1))),aggregation_policy="No aggregation selected. Analytical owners supply calculations.",revision=document$revision)
}
