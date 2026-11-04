# Persistent views over TI cells; VI owns chart construction and rendering.
exploration_views <- function() lapply(c('table','bar','heatmap'),function(kind)list(id=switch(kind,table='table',bar='bars',heatmap='matrix'),kind=kind,measure=NULL,scope=if(kind=='table')'pivot' else 'detail',presentation=list()))

exploration_discover <- function(document) {
 validate(document);l=document$layout;views=l$views;if(!length(views))views=exploration_views()
 ti_clone(list(views=views,kinds=as.list(c('table','bar','heatmap')),maximum_views=6L,required_table_views=1L,dimensions=list(rows=l$rows,columns=l$columns),measures=l$pivot_contract$measures,scope=list(table='pivot',bar='detail',heatmap='detail'),operations=list(inspect='view_plan',propose='propose_view',apply='commit_proposal',history='command',persist=as.list(c('save_document','load_document'))),presentation=list(theme=as.list(c('inherit','studio','aurora','nocturne')),height=list(240L,720L),labels='boolean',title='1 to 120 characters',orientation=as.list(c('horizontal','vertical')),row_order='heatmap: complete permutation of axis_members.rows ids; [] resets',column_order='heatmap: complete permutation of axis_members.columns ids; [] resets'),boundary='TI selects exact computed cells. Optional VI renders charts. No inferred contributing observation identities.'))
}

.ti_axis_members <- function(rows,fields) {
 out=list();seen=character()
 for(coords in rows){values=lapply(fields,function(f)coords[[f]]);id=digest::digest(as.character(ti_json(list(fields,values))),algo='sha256',serialize=FALSE)
 if(!id%in%seen){seen=c(seen,id);out=append(out,list(list(id=id,coordinates=coords[unlist(fields)])))}}
 out
}

.ti_validate_views <- function(views,layout,source=NULL) {
 if(is.null(views))return(invisible(TRUE))
 if(!is.list(views)||length(views)>6L)stop('VIEW_BOUND')
 ids=character()
 for(v in views){
  if(!is.list(v)||!setequal(names(v),c('id','kind','measure','scope','presentation')))stop('VIEW_CONTRACT')
  if(!is.character(v$id)||length(v$id)!=1L||!nzchar(v$id)||nchar(v$id)>64L||v$id%in%ids)stop('VIEW_ID')
  ids=c(ids,v$id)
  if(!v$kind%in%c('table','bar','heatmap')||!identical(v$scope,if(v$kind=='table')'pivot' else 'detail'))stop('VIEW_KIND_SCOPE')
  if(!is.null(v$measure)&&!v$measure%in%unlist(layout$values))stop('VIEW_MEASURE')
  p=v$presentation
  if(!is.list(p)||!all(names(p)%in%c('title','theme','height','labels','orientation','row_order','column_order')))stop('VIEW_PRESENTATION')
  if(v$kind=='table'&&(!is.null(v$measure)||!all(names(p)%in%c('title','theme'))))stop('VIEW_TABLE_FULL_PIVOT')
  for(axis in c('row_order','column_order'))if(axis%in%names(p)){
   order=p[[axis]]
   if(v$kind!='heatmap'||!is.list(order)||any(!vapply(order,function(x)is.character(x)&&length(x)==1L&&!is.na(x),logical(1)))||anyDuplicated(unlist(order)))stop('VIEW_ORDER')
   if(length(order)&&!is.null(source)){
    rows=Filter(function(r)all(vapply(layout$filters,function(f)ti_equal(r$values[[f$field]],f$value),logical(1))),source$rows)
    fields=if(axis=='row_order')layout$rows else layout$columns
    members=.ti_axis_members(lapply(rows,function(r)r$values),fields)
    if(!setequal(unlist(order),vapply(members,function(m)m$id,character(1))))stop('VIEW_ORDER_PERMUTATION')
   }
  }
  if('title'%in%names(p)&&(!is.character(p$title)||length(p$title)!=1L||nchar(p$title)<1L||nchar(p$title)>120L))stop('VIEW_TITLE')
  if('theme'%in%names(p)&&!p$theme%in%c('inherit','studio','aurora','nocturne'))stop('VIEW_THEME')
  if('height'%in%names(p)&&(!is.numeric(p$height)||length(p$height)!=1L||!is.finite(p$height)||p$height!=floor(p$height)||p$height<240||p$height>720))stop('VIEW_HEIGHT')
  if('labels'%in%names(p)&&(!is.logical(p$labels)||length(p$labels)!=1L||is.na(p$labels)))stop('VIEW_LABELS')
  if('orientation'%in%names(p)&&(v$kind!='bar'||!p$orientation%in%c('horizontal','vertical')))stop('VIEW_ORIENTATION')
 }
 if(length(views)&&(layout$mode!='pivot'||!length(layout$pivot_contract)))stop('VIEW_COMPUTED_PIVOT_REQUIRED')
 if(length(views)&&sum(vapply(views,function(v)v$kind=='table',logical(1)))!=1L)stop('VIEW_ONE_TABLE_REQUIRED')
 invisible(TRUE)
}

propose_view <- function(document,view_id,expected_revision,operation_id,changes=NULL,create=NULL,remove=FALSE,measure,title,theme,height,labels,orientation,row_order,column_order,kind,scope) {
 validate(document)
 presentation=.ti_supplied(c('title','theme','height','labels','orientation','row_order','column_order'))
 formal=!missing(measure)||length(presentation)||!missing(kind)||!missing(scope)
 if(formal&&(!missing(changes)||!missing(create)||isTRUE(remove)))stop('CHANGES_OR_FORMALS')
 if(!missing(kind)||!missing(scope)){
  if(missing(kind))stop('VIEW_KIND_SCOPE')
  create=list(id=view_id,kind=kind,measure=if(missing(measure))NULL else measure,scope=if(missing(scope)) if(identical(kind,'table'))'pivot' else 'detail' else scope,presentation=presentation)
 } else if(formal){
  changes=list();if(!missing(measure))changes['measure']=list(measure);if(length(presentation))changes$presentation=presentation
 }
 views=ti_clone(document$layout$views);if(!length(views))views=exploration_views()
 hits=which(vapply(views,function(v)identical(v$id,view_id),logical(1)))
 if(sum(c(!is.null(changes),!is.null(create),isTRUE(remove)))!=1L)stop('VIEW_OPERATION')
 if(!is.null(create)){
  if(length(hits)||!is.list(create)||!identical(create$id,view_id))stop('VIEW_ID')
  views=append(views,list(ti_clone(create)))
 }else{
  if(length(hits)!=1L)stop('VIEW_ID')
  if(isTRUE(remove))views=views[-hits] else {
   if(!is.list(changes)||!length(changes)||!all(names(changes)%in%c('measure','presentation')))stop('VIEW_CHANGES')
   for(k in names(changes))views[[hits]][k]=ti_clone(changes[k])
  }
 }
 propose(document,expected_revision,operation_id,changes=list(views=views))
}

view_plan <- function(document) {
 validate(document);layout=document$layout;views=layout$views;if(!length(views))views=exploration_views()
 .ti_validate_views(views,layout)
 plan=preview(document,limit=10000)
 if(isTRUE(plan$truncated)||length(plan$pivot)>=10000L)stop('VIEW_PARTIAL_PIVOT')
 source=Filter(function(s)s$id==layout$source,document$sources)[[1]]
 fields=setNames(source$fields,vapply(source$fields,function(f)f$id,character(1)))
 detail=Filter(function(c)c$kind!='total',plan$pivot)
 if(length(detail)>1500L)stop('VIEW_CELL_BOUND')
 result=lapply(views,function(v){
  measure=v$measure;if(is.null(measure))measure=layout$values[[1]]
  contract=Filter(function(m)m$field==measure,layout$pivot_contract$measures)[[1]]
  unit=if(contract$method%in%c('sum','weighted_mean','supplied'))fields[[measure]]$unit else NULL
  cells=lapply(detail,function(c){coordinates=ti_clone(c$coordinates);id=digest::digest(as.character(ti_json(list(source$id,coordinates,measure))),algo='sha256',serialize=FALSE);list(id=id,coordinates=coordinates,value=c$values[[measure]],observation_count=c$observation_count)})
  p=ti_clone(v$presentation);base=layout$presentation
  theme=if(is.null(base$theme)||base$theme=='light')'studio' else if(identical(base$accent,'violet'))'nocturne' else 'aurora'
  title=fields[[measure]]$label;if(is.null(title))title=measure
  row_count=length(unique(vapply(cells,function(c)as.character(ti_json(lapply(layout$rows,function(f)c$coordinates[[f]]))),character(1))))
  height=if(v$kind=='bar')min(720,max(360,120+length(cells)*14)) else min(720,max(360,180+row_count*20))
  resolved=list(title=title,theme=theme,height=height,labels=length(cells)<=12L)
  if(v$kind=='bar')resolved$orientation='horizontal'
  for(k in names(p))if(!(k=='theme'&&p[[k]]=='inherit'))resolved[k]=p[k]
  item=list(id=v$id,kind=v$kind,measure=measure,scope='detail',presentation=resolved,overrides=p,defaults_reason='Leaf computed coordinates only; first authorized measure unless overridden; labels for at most 12 cells; stack below 800px.',unit=unit,measure_contract=contract,rows=layout$rows,columns=layout$columns,cells=cells)
  if(v$kind=='table'){
   item['measure']=list(NULL);item$scope='pivot';item['unit']=list(NULL);item['measure_contract']=list(NULL);item$cells=list();item$pivot=plan$pivot;item$measures=layout$pivot_contract$measures
   item$presentation=resolved[c('title','theme')];item$presentation$title=if(!is.null(p$title))p$title else if(!is.null(base$title)&&nzchar(base$title))base$title else 'Pivot result'
   item$defaults_reason='Full computed pivot, all authorized measures and explicit totals; existing table layout controls remain authoritative.'
  }
  if(v$kind=='heatmap')item$axis_members=list(rows=.ti_axis_members(lapply(cells,function(c)c$coordinates),layout$rows),columns=.ti_axis_members(lapply(cells,function(c)c$coordinates),layout$columns))
  item
 })
 ti_clone(list(document_id=document$id,revision=document$revision,source_id=source$id,source_revision=source$revision,lineage=source$lineage,qualifications=source$qualifications,grain=source$grain,filters=layout$filters,views=result,evidenceIds=NULL))
}
