window_document <- function(provider,resolver_id,lineage,field_metadata=list(),id='table') {
  for(m in field_metadata)if(any(c('id','label')%in%names(m)))stop('FIELD_ID_IMMUTABLE')
  info=provider$describe();fields=lapply(names(info$types),function(f)c(list(id=f,label=f),field_metadata[[f]]))
  source=list(id=info$source_id,revision=info$revision,key=info$key,grain=info$grain,lineage=as.list(lineage),qualifications=info$qualifications,coverage='complete',fields=fields,rows=list(),remote=list(resolver_id=resolver_id,max_window=info$max_window,full_count=info$full_count,types=info$types))
  document(list(source),id=id)
}

ti_validate_bounded <- function(s,l) {
  if(is.null(s$remote))return(invisible(TRUE))
  r=s$remote;fields=vapply(s$fields,function(f)f$id,'')
  if(length(s$rows)||is.null(s$revision)||!setequal(names(r$types),fields))stop('REMOTE_SOURCE_CONTRACT')
  if(l$mode!='records'||length(l$branches))stop('REMOTE_RECORDS_ONLY')
  if(length(s$subtotals))stop('REMOTE_ANNOTATIONS_REQUIRE_OWNER_WINDOWS')
  w=l$window;columns=if(is.null(w$columns))fields else unlist(w$columns,use.names=FALSE)
  if(!length(columns)||anyDuplicated(columns)||!all(columns%in%fields))stop('PROJECTION')
  if(!is.null(w$limit)&&w$limit>r$max_window)stop('WINDOW_BOUND')
  order=vapply(w$order,function(o)o$field,'')
  if(anyDuplicated(order)||!all(order%in%fields))stop('ORDER')
  for(f in l$filters)if(!f$value$type%in%c('missing',r$types[[f$field]]))stop('FILTER_TYPE')
  invisible(TRUE)
}

window_fetch <- function(d,resolvers,request_id,offset=0L,cancelled=function()FALSE) {
  validate(d);s=Filter(function(s)s$id==d$layout$source,d$sources)[[1]];r=s$remote
  if(is.null(r))stop('REMOTE_SOURCE_REQUIRED')
  provider=resolvers[[r$resolver_id]];if(is.null(provider))stop('RESOLVER_UNAVAILABLE')
  info=provider$describe()
  if(!identical(info$source_id,s$id)||!identical(info$revision,s$revision)||!identical(info$key,s$key)||info$full_count!=r$full_count||!ti_equal(info$types,r$types)||!ti_equal(info$grain,s$grain)||!ti_equal(info$qualifications,s$qualifications))stop('STALE_SOURCE_BINDING')
  if(cancelled())stop('CANCELLED')
  decode=function(c){switch(c$type,missing=NULL,string=c$raw,boolean=c$raw=='true',integer={v=suppressWarnings(as.integer(c$raw));if(is.na(v))stop('FILTER_INTEGER_RANGE');v},number=as.numeric(c$raw),stop('FILTER_TYPE'))}
  w=d$layout$window;columns=w$columns
  if(is.null(columns))columns=d$layout$column_state$order
  if(is.null(columns))columns=as.list(vapply(s$fields,function(f)f$id,''))
  retained=provider$retained_queries()
  q=provider$query(order=if(is.null(w$order))list() else w$order,filters=lapply(d$layout$filters,function(f)list(field=f$field,value=decode(f$value))),columns=columns)
  if(!q$query_id%in%retained)on.exit(provider$release(q$query_id))
  result=provider$window(q$query_id,q$source_revision,request_id,offset,if(is.null(w$limit))min(100L,r$max_window) else w$limit,cancelled)
  result$document_revision=d$revision;result$source_id=s$id;result$full_count=r$full_count;result$coverage=s$coverage;result$lineage=s$lineage;result$fields=s$fields;result$columns=q$columns
  ti_clone(result)
}

window_studio <- function(document,adapter,save_path,resolvers,owner_handler=NULL,refresh_handler=NULL) {
  validate(document);if(!is.function(adapter))stop('STUDIO_ADAPTER_REQUIRED')
  args=list(ti_clone(document),save_path,resolvers=resolvers)
  if(!is.null(owner_handler))args$owner_handler=owner_handler
  if(!is.null(refresh_handler))args$refresh_handler=refresh_handler
  do.call(adapter,args)
}
