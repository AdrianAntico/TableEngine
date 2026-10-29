ti_recommend <- function(document,goal,field_roles) {
 ti_validate(document)
 if(length(goal)!=1L||!goal%in%c('inspect','compare','explore'))stop('INTENT_GOAL')
 source=Filter(function(s)s$id==document$layout$source,document$sources)[[1]];ids=vapply(source$fields,function(f)f$id,'')
 if(!is.list(field_roles)||length(field_roles)&&is.null(names(field_roles))||!all(names(field_roles)%in%ids)||anyDuplicated(names(field_roles))||!all(vapply(field_roles,function(v)is.character(v)&&length(v)==1L&&!is.na(v)&&v%in%c('dimension','row','column','measure','parent'),logical(1))))stop('FIELD_ROLES')
 names_for=function(role)as.list(ids[vapply(ids,function(id)identical(field_roles[[id]],role),logical(1))])
 dimensions=names_for('dimension');rows=names_for('row');columns=names_for('column');measures=names_for('measure');parents=names_for('parent')
 if(length(parents)>1L)stop('ONE_PARENT_FIELD')
 if(!length(rows)&&length(dimensions)){rows=dimensions[1];dimensions=dimensions[-1]};columns=c(columns,dimensions)
 units=unique(vapply(measures,function(id){f=source$fields[[match(id,ids)]];if(is.null(f$unit))'' else as.character(f$unit)},''))
 flags=list(compare=goal=='compare',hierarchical=goal=='explore'||length(parents)>0,attributes=goal=='compare'&&length(measures)>1,supporting_detail=goal=='explore'||length(document$layout$branches)>0,nonadditive=goal=='explore'&&length(rows)>0,inspect_records=TRUE)
 bindings=list(rows=rows,columns=columns,values=measures,parent_field=if(length(parents))parents[[1]] else NULL,branches=document$layout$branches)
 result=ti_discover(document,flags,bindings)
 for(i in seq_along(result$recommendations)) {
  item=result$recommendations[[i]];mode=item$representation;missing=list()
  if(mode%in%c('pivot','grouped','sectioned')&&!length(rows))missing=append(missing,'Declare a row or dimension field.')
  if(mode=='pivot'&&!length(columns))missing=append(missing,'Declare a column or second dimension field.')
  if(mode%in%c('pivot','property','comparison')&&!length(measures))missing=append(missing,'Declare supplied measure fields.')
  if(mode=='hierarchy'&&!length(parents))missing=append(missing,'Declare one parent identity field.')
  if(mode=='related_detail'&&!length(bindings$branches))missing=append(missing,'Author a typed member relation to a child source.')
  item$required_information=missing
  if(length(missing)){item$executable=FALSE;item$command=NULL}
  item$field_usage=list(rows=if(mode%in%c('pivot','grouped','sectioned'))rows else list(),columns=if(mode=='pivot')columns else list(),values=if(mode%in%c('pivot','property','comparison'))measures else list(),parent_field=if(mode=='hierarchy')bindings$parent_field else NULL)
  if(mode=='comparison'&&length(units)>1)item$reason=paste0(item$reason,' Distinct declared units remain on individual attributes.')
  item$aggregation_rule='None. Use supplied coordinates; duplicate pivot coordinates refuse.';result$recommendations[[i]]=item
 }
 result$goal=goal;result$declared_roles=lapply(ids[ids%in%names(field_roles)],function(id)list(field=id,role=field_roles[[id]]));result$layout_convention='Explicit row/column roles take priority; otherwise the first declared dimension in source order becomes rows and remaining dimensions become columns.'
 result$scientific_context=setNames(lapply(c('grain','scope','qualifications','lineage','revision'),function(k)source[[k]]),c('grain','scope','qualifications','lineage','revision'))
 result$public_workflow=as.list(c('recommend','propose','commit_proposal','save','load','propose_branch'));ti_clone(result)
}
