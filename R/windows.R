ti_window_source <- function(data,source_id,revision,key,grain,qualifications=list(),max_window=1000L) {
  if(!data.table::is.data.table(data))stop("DATA_TABLE_REQUIRED")
  if(!key%in%names(data)||anyNA(data[[key]])||anyDuplicated(data[[key]]))stop("ROW_IDENTITY")
  if(!is.character(revision)||length(revision)!=1L||!nzchar(revision)||!length(grain)||!all(grain%in%names(data)))stop("SOURCE_CONTRACT")
  if(length(max_window)!=1L||max_window<1||max_window>10000||max_window!=floor(max_window))stop("WINDOW_BOUND")
  frame=data.table::copy(data);cache=new.env(parent=emptyenv());metrics=list(queries=0L,windows=0L,query_seconds=0,window_seconds=0)
  query=function(order=list(),filters=list(),columns=names(frame)) {
    columns=unlist(columns,use.names=FALSE)
    if(!all(columns%in%names(frame))||anyDuplicated(columns))stop("PROJECTION")
    if(!key%in%columns)columns=c(key,columns)
    for(item in order)if(!setequal(names(item),c("field","descending"))||!item$field%in%names(frame)||!is.logical(item$descending)||length(item$descending)!=1L||is.na(item$descending))stop("ORDER")
    ofields=vapply(order,function(x)x$field,character(1));if(anyDuplicated(ofields))stop("ORDER")
    if(!key%in%ofields)order=append(order,list(list(field=key,descending=FALSE)))
    spec=list(source_id=source_id,source_revision=revision,order=order,filters=filters,columns=as.list(columns))
    id=digest::digest(as.character(ti_json(spec)),algo="sha256",serialize=FALSE)
    if(!exists(id,envir=cache,inherits=FALSE)) {
      if(length(ls(cache))>=16L)stop("QUERY_CAPACITY")
      start=proc.time()[["elapsed"]];selected=data.table::copy(frame)
      for(f in filters) {
        if(!setequal(names(f),c("field","value"))||!f$field%in%names(frame))stop("FILTER")
        value=f$value;column=selected[[f$field]]
        if(is.null(value))keep=is.na(column)
        else {
          if(length(value)!=1L||is.na(value)||typeof(value)!=typeof(column))stop("FILTER_TYPE")
          ti_cell(value);keep=!is.na(column)&column==value
        }
        selected=selected[which(keep)]
      }
      data.table::setorderv(selected,vapply(order,function(x)x$field,character(1)),vapply(order,function(x)if(x$descending)-1L else 1L,integer(1)),na.last=TRUE)
      selected=selected[,columns,with=FALSE]
      assign(id,list(spec=spec,data=selected),envir=cache)
      metrics$queries<<-metrics$queries+1L;metrics$query_seconds<<-metrics$query_seconds+proc.time()[["elapsed"]]-start
    }
    entry=get(id,envir=cache,inherits=FALSE)
    ti_clone(c(list(query_id=id),spec,list(count=nrow(entry$data),count_kind="exact",max_window=max_window)))
  }
  window=function(query_id,source_revision,request_id,offset=0L,limit=100L,cancelled=function()FALSE) {
    if(!identical(source_revision,revision))stop("STALE_SOURCE")
    if(length(offset)!=1L||is.na(offset)||offset<0||offset!=floor(offset)||length(limit)!=1L||is.na(limit)||limit<1||limit>max_window||limit!=floor(limit))stop("WINDOW_BOUND")
    if(!is.character(request_id)||length(request_id)!=1L||!nzchar(request_id))stop("REQUEST_ID")
    if(cancelled())stop("CANCELLED")
    if(!exists(query_id,envir=cache,inherits=FALSE))stop("UNKNOWN_QUERY")
    start=proc.time()[["elapsed"]];entry=get(query_id,envir=cache,inherits=FALSE);count=nrow(entry$data)
    indices=if(offset>=count)integer() else seq.int(offset+1L,min(count,offset+limit))
    rows=lapply(indices,function(i) {
      values=setNames(lapply(names(entry$data),function(f)ti_cell(entry$data[[f]][i])),names(entry$data))
      list(id=values[[key]],values=values)
    })
    metrics$windows<<-metrics$windows+1L;metrics$window_seconds<<-metrics$window_seconds+proc.time()[["elapsed"]]-start
    if(cancelled())stop("CANCELLED")
    ti_clone(list(query_id=query_id,source_revision=revision,request_id=request_id,offset=offset,limit=limit,rows=rows,count=count,count_kind="exact",has_more=offset+length(rows)<count,grain=as.list(grain),qualifications=as.list(qualifications),order=entry$spec$order))
  }
  describe=function(){types=lapply(frame,function(column){if(is.object(column))stop('WINDOW_FIELD_TYPE');switch(typeof(column),character='string',integer='integer',double='number',logical='boolean',stop('WINDOW_FIELD_TYPE'))});ti_clone(list(source_id=source_id,revision=revision,key=key,grain=as.list(grain),qualifications=as.list(qualifications),max_window=max_window,full_count=nrow(frame),types=types))}
  list(describe=describe,retained_queries=function()ls(cache),query=query,window=window,release=function(query_id){if(exists(query_id,envir=cache,inherits=FALSE))rm(list=query_id,envir=cache)},metrics=function()ti_clone(metrics))
}

ti_window_session <- function() {
  sequence=0L;pending=NULL;current=NULL
  begin=function(query) {
    sequence<<-sequence+1L
    pending<<-list(query_id=query$query_id,source_revision=query$source_revision,request_id=as.character(sequence))
    ti_clone(pending)
  }
  accept=function(response) {
    if(is.null(pending)||!ti_equal(pending,response[c("query_id","source_revision","request_id")]))return(FALSE)
    if(length(response$rows)>response$limit)stop("WINDOW_BOUND")
    current<<-ti_clone(response);pending<<-NULL;TRUE
  }
  list(begin=begin,accept=accept,cancel=function(){pending<<-NULL},current=function()ti_clone(current))
}
