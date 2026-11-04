.ti_json_shelf <- function(x) {
 if(is.null(x)||!length(x)) return(list())
 if(is.list(x)) return(unname(x))
 unname(as.list(x))
}
.ti_role_names <- function(x) {
 if(is.null(x)||!length(x))return(character())
 if(is.list(x))x=unlist(x,use.names=FALSE)
 if(!is.character(x)||anyNA(x)||any(!nzchar(x))||anyDuplicated(x))stop('FIELD_ROLES')
 x
}
recommend <- function(document,goal,dimensions=character(),rows=character(),columns=character(),measures=character(),parent=NULL) {
 validate(document)
 if(length(goal)!=1L||!goal%in%c('inspect','compare','explore'))stop('INTENT_GOAL')
 source=Filter(function(s)s$id==document$layout$source,document$sources)[[1]];ids=vapply(source$fields,function(f)f$id,'')
 dimensions=.ti_role_names(dimensions);rows=.ti_role_names(rows);columns=.ti_role_names(columns);measures=.ti_role_names(measures)
 if(!is.null(parent)&&(!is.character(parent)||length(parent)!=1L||is.na(parent)||!nzchar(parent)))stop('FIELD_ROLES')
 parents=if(is.null(parent))character() else parent
 declared=list();seen=character()
 for(pair in list(list(dimensions,'dimension'),list(rows,'row'),list(columns,'column'),list(measures,'measure'),list(parents,'parent'))){
  for(id in pair[[1]]){if(!id%in%ids||id%in%seen)stop('FIELD_ROLES');seen=c(seen,id);declared[[id]]=pair[[2]]}
 }
 field_roles=declared
 if(length(parents)>1L)stop('ONE_PARENT_FIELD')
 role_rows=rows;role_columns=columns;role_dimensions=dimensions
 if(!length(role_rows)&&length(role_dimensions)){role_rows=role_dimensions[1];role_dimensions=role_dimensions[-1]};role_columns=c(role_columns,role_dimensions)
 rows=role_rows;columns=role_columns;dimensions=role_dimensions
 units=unique(vapply(measures,function(id){f=source$fields[[match(id,ids)]];if(is.null(f$unit))'' else as.character(f$unit)},''))
 flags=list(compare=goal=='compare',hierarchical=goal=='explore'||length(parents)>0,attributes=goal=='compare'&&length(measures)>1,supporting_detail=goal=='explore'||length(document$layout$branches)>0,nonadditive=goal=='explore'&&length(rows)>0,inspect_records=TRUE)
 bindings=list(rows=as.list(rows),columns=as.list(columns),values=as.list(measures),parent_field=if(length(parents))parents[[1]] else NULL,branches=document$layout$branches)
 result=discover(document,compare=isTRUE(flags$compare),inspect_records=TRUE,supporting_detail=isTRUE(flags$supporting_detail),hierarchical=isTRUE(flags$hierarchical),nonadditive=isTRUE(flags$nonadditive),attributes=isTRUE(flags$attributes),sections=isTRUE(flags$sections),rows=bindings$rows,columns=bindings$columns,values=bindings$values,parent_field=bindings$parent_field,branches=bindings$branches)
 for(i in seq_along(result$recommendations)) {
  item=result$recommendations[[i]];mode=item$representation;missing=list()
  if(mode%in%c('pivot','grouped','sectioned')&&!length(rows))missing=append(missing,'Declare a row or dimension field.')
  if(mode=='pivot'&&!length(columns))missing=append(missing,'Declare a column or second dimension field.')
  if(mode%in%c('pivot','property','comparison')&&!length(measures))missing=append(missing,'Declare supplied measure fields.')
  if(mode=='hierarchy'&&!length(parents))missing=append(missing,'Declare one parent identity field.')
  if(mode=='related_detail'&&!length(bindings$branches))missing=append(missing,'Author a typed member relation to a child source.')
  item$required_information=missing
  if(length(missing)){item$executable=FALSE;item$command=NULL}
  item$field_usage=list(rows=if(mode%in%c('pivot','grouped','sectioned')).ti_json_shelf(rows) else list(),columns=if(mode=='pivot').ti_json_shelf(columns) else list(),values=if(mode%in%c('pivot','property','comparison')).ti_json_shelf(measures) else list(),parent_field=if(mode=='hierarchy')bindings$parent_field else NULL)
  if(mode=='comparison'&&length(units)>1)item$reason=paste0(item$reason,' Distinct declared units remain on individual attributes.')
  item$aggregation_rule='None. Use supplied coordinates; duplicate pivot coordinates refuse.';result$recommendations[[i]]=item
 }
 result$goal=goal;result$declared_roles=lapply(ids[ids%in%names(field_roles)],function(id)list(field=id,role=field_roles[[id]]));result$layout_convention='Explicit row/column roles take priority; otherwise the first declared dimension in source order becomes rows and remaining dimensions become columns.'
 result$scientific_context=setNames(lapply(c('grain','scope','qualifications','lineage','revision'),function(k)source[[k]]),c('grain','scope','qualifications','lineage','revision'))
 result$public_workflow=as.list(c('recommend','propose','commit_proposal','save_document','load_document','propose_branch'));ti_clone(result)
}
