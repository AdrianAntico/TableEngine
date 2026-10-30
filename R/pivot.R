# Explicit reductions; existing proposal, revision and persistence lifecycle.
ti_validate_pivot_view <- function(view,l) {
 if(is.null(view))return(invisible(TRUE))
 if(!is.list(view)||!all(names(view)%in%c('collapsed','row_order','columns')))stop('PIVOT_VIEW_KEYS')
 ids=unlist(view$collapsed);if(length(ids)&&(!is.character(ids)||any(!grepl('^[a-f0-9]{64}$',ids))||anyDuplicated(ids)))stop('PIVOT_EXPANSION_IDS')
 if(length(view$row_order)>1L)stop('PIVOT_ORDER')
 for(x in view$row_order)if(!setequal(names(x),c('field','descending'))||!x$field%in%unlist(l$rows)||!is.logical(x$descending)||length(x$descending)!=1L||is.na(x$descending))stop('PIVOT_ORDER')
 if(length(view$columns)>64L)stop('PIVOT_COLUMN_STATE')
 seen=character()
 for(x in view$columns){if(!is.list(x)||!all(names(x)%in%c('id','width','pinned'))||!is.character(x$id)||length(x$id)!=1L||nchar(x$id)>100||x$id%in%seen)stop('PIVOT_COLUMN_STATE');seen=c(seen,x$id)
  if(!is.null(x$width)&&(!is.numeric(x$width)||length(x$width)!=1L||!is.finite(x$width)||x$width<60||x$width>1200))stop('PIVOT_COLUMN_WIDTH')
  if(!is.null(x$pinned)&&!x$pinned%in%c('left','right'))stop('PIVOT_COLUMN_PIN')
 };invisible(TRUE)
}
ti_propose_pivot_view <- function(document,expected_revision,operation_id,collapsed=NULL,row_order=NULL,columns=NULL){view=document$layout$pivot_view;if(is.null(view))view=list();for(k in c('collapsed','row_order','columns'))if(!is.null(get(k)))view[k]=list(get(k));ti_propose(document,expected_revision,operation_id,changes=list(pivot_view=view))}
ti_pivot_measure <- function(field,method,authority,missing,numerator=NULL,denominator=NULL,weight=NULL) {
 m=list(field=field,method=method,authority=authority,missing=missing)
 for(k in c('numerator','denominator','weight'))if(!is.null(get(k)))m[[k]]=get(k)
 m
}
ti_pivot_contract <- function(grain,measures,rows_are_disjoint,precision='binary64',totals=list(),measure_axis='columns')list(grain=as.list(grain),measures=measures,rows_are_disjoint=rows_are_disjoint,precision=precision,totals=totals,measure_axis=measure_axis)
ti_validate_pivot <- function(s,l) {
 c=l$pivot_contract;if(!length(c))return(invisible(TRUE))
 if(!setequal(names(c),c('grain','measures','rows_are_disjoint','precision','totals','measure_axis')))stop('PIVOT_CONTRACT_KEYS')
 if(!ti_equal(c$grain,s$grain)||!isTRUE(c$rows_are_disjoint))stop('PIVOT_GRAIN_AUTHORITY')
 if(c$precision!='binary64'||!c$measure_axis%in%c('rows','columns'))stop('PIVOT_PRECISION_OR_AXIS')
 if(!is.null(s$remote)||s$coverage!='complete')stop('PIVOT_COMPLETE_RESIDENT_REQUIRED')
 dims=unlist(c(l$rows,l$columns));fs=vapply(s$fields,function(f)f$id,character(1))
 if(anyDuplicated(dims))stop('PIVOT_DIMENSION_COLLISION')
 if(!length(c$measures))stop('PIVOT_MEASURES_REQUIRED')
 if(!identical(vapply(c$measures,function(m)m$field,character(1)),unlist(l$values,use.names=FALSE)))stop('PIVOT_MEASURE_SHELF')
 keys=vapply(s$rows,function(r)ti_json(unname(r$values[unlist(c$grain)])),character(1));if(anyDuplicated(keys))stop('PIVOT_DUPLICATE_GRAIN')
 for(m in c$measures) {
  needed=switch(m$method,ratio=c('numerator','denominator'),weighted_mean='weight',character())
  if(!m$method%in%c('sum','ratio','weighted_mean','count','distinct_count','supplied')||!setequal(names(m),c('field','method','authority','missing',needed)))stop('PIVOT_MEASURE_CONTRACT')
  if(!is.character(m$authority)||length(m$authority)!=1L||!nzchar(trimws(m$authority)))stop('PIVOT_AUTHORITY_REQUIRED')
  if(!m$missing%in%c('propagate','exclude'))stop('PIVOT_MISSING_POLICY')
  if(!m$field%in%fs||!all(unlist(m[needed])%in%fs)||m$field%in%dims)stop('PIVOT_MEASURE_FIELD')
 }
 seen=character()
 for(t in c$totals) {
  if(!setequal(names(t),c('rows_depth','columns_depth')))stop('PIVOT_TOTAL_SCOPE')
  a=t$rows_depth;b=t$columns_depth;k=paste(a,b)
  if(length(a)!=1L||length(b)!=1L||!is.numeric(a)||!is.numeric(b)||a!=floor(a)||b!=floor(b)||a<0||b<0||a>length(l$rows)||b>length(l$columns)||(a==length(l$rows)&&b==length(l$columns))||k%in%seen)stop('PIVOT_TOTAL_SCOPE')
  seen=c(seen,k)
 }
 invisible(TRUE)
}
ti_pivot_discover <- function(d) {
 ti_validate(d);s=Filter(function(s)s$id==d$layout$source,d$sources)[[1]]
 list(fields=s$fields,grain=s$grain,methods=as.list(c('sum','ratio','weighted_mean','count','distinct_count','supplied')),required=as.list(c('explicit authority per measure','disjoint observation grain','missing policy','binary64 calculation consent')),configured=d$layout$pivot_contract,supplied='No reduction; duplicate coordinates require upstream qualified aggregates',precision='Typed exact inputs retained. Decimal computation refused; use supplied aggregates.',operations=as.list(c('ti_propose_pivot','ti_commit_proposal','ti_command undo/redo','ti_save','ti_load')))
}
ti_propose_pivot <- function(d,rows,columns,measures,expected_revision,operation_id,rows_are_disjoint,filters=NULL,totals=list(),measure_axis='columns') {
 s=Filter(function(s)s$id==d$layout$source,d$sources)[[1]]
 changes=list(mode='pivot',rows=as.list(rows),columns=as.list(columns),values=lapply(measures,function(m)m$field),pivot_contract=ti_pivot_contract(s$grain,measures,rows_are_disjoint,totals=totals,measure_axis=measure_axis))
 if(!is.null(filters))changes$filters=filters
 if(length(d$layout$pivot_view)){view=d$layout$pivot_view;view$row_order=Filter(function(x)x$field%in%rows,view$row_order);changes$pivot_view=view}
 ti_propose(d,expected_revision,operation_id,changes)
}
ti_pivot_reduce <- function(rows,m) {
 fields=if(m$method=='ratio')c(m$numerator,m$denominator) else c(m$field,if(m$method=='weighted_mean')m$weight)
 cells=lapply(rows,function(r)unname(r$values[fields]))
 if(any(vapply(cells,function(cs)any(vapply(cs,function(x)x$type=='suppressed',logical(1))),logical(1))))stop('PIVOT_SUPPRESSED_INPUT')
 missing=vapply(cells,function(cs)any(vapply(cs,function(x)x$type=='missing',logical(1))),logical(1))
 if(m$method=='supplied'){if(length(rows)!=1L)stop('PIVOT_SUPPLIED_AGGREGATE_REQUIRED');return(cells[[1]][[1]])}
 if(any(missing)&&m$missing=='propagate')return(ti_cell(NA_real_))
 cells=cells[!missing]
 if(m$method=='count')return(ti_cell(as.integer(length(cells))))
 if(m$method=='distinct_count')return(ti_cell(as.integer(length(unique(vapply(cells,function(cs)ti_json(cs[[1]]),character(1)))))))
 if(!length(cells))return(ti_cell(NA_real_))
 flat=unlist(cells,recursive=FALSE)
 if(any(!vapply(flat,function(x)x$type%in%c('integer','number'),logical(1))))stop('PIVOT_BINARY64_INPUT_REQUIRED: exact decimals require supplied aggregates')
 if(any(vapply(flat,function(x)x$type=='integer'&&abs(as.numeric(x$raw))>2^53,logical(1))))stop('PIVOT_INTEGER_PRECISION')
 dt=data.table::as.data.table(setNames(lapply(seq_along(fields),function(i)vapply(cells,function(cs)as.numeric(cs[[i]]$raw),numeric(1))),paste0('v',seq_along(fields))))
 if(m$method=='sum')value=dt[,sum(v1)]
 else if(m$method=='ratio'){parts=dt[,list(n=sum(v1),d=sum(v2))];value=if(parts$d==0)NA_real_ else parts$n/parts$d}
 else {if(any(dt$v2<0))stop('PIVOT_NEGATIVE_WEIGHT');parts=dt[,list(n=sum(v1*v2),d=sum(v2))];value=if(parts$d==0)NA_real_ else parts$n/parts$d}
 if(is.nan(value)||(!is.na(value)&&!is.finite(value)))stop('PIVOT_NONFINITE_RESULT')
 ti_cell(as.numeric(value))
}
.ti_compute_pivot_uncached <- function(s,l,selected,limit) {
 c=l$pivot_contract;ti_validate_pivot(s,l);scopes=c(list(list(rows_depth=length(l$rows),columns_depth=length(l$columns))),c$totals);out=list()
 for(scope in scopes) {
  dims=unlist(c(head(l$rows,scope$rows_depth),head(l$columns,scope$columns_depth)))
  if(!length(selected))next
  keys=vapply(selected,function(r)ti_json(unname(r$values[dims])),character(1))
  dt=data.table::data.table(coordinate=keys,index=seq_along(keys));parts=dt[,list(indices=list(index)),by='coordinate']
  for(i in seq_len(nrow(parts))) {
   rows=selected[parts$indices[[i]]];coords=rows[[1]]$values[dims];if(!length(coords))coords=setNames(list(),character())
   values=setNames(lapply(c$measures,function(m)ti_pivot_reduce(rows,m)),vapply(c$measures,function(m)m$field,character(1)))
   out[[length(out)+1L]]=list(coordinates=coords,values=values,row_id=ti_cell(ti_json(list(scope,parts$coordinate[i]))),scope=scope,kind=if(ti_equal(scope,scopes[[1]]))'detail' else 'total',observation_count=length(rows))
  }
 }
 if(length(out))out=out[order(vapply(out,function(x)ti_json(list(x$scope,x$coordinates)),character(1)),method='radix')]
 list(pivot=head(out,limit),pivot_matched=length(out),shown=min(limit,length(out)),truncated=length(out)>limit,aggregation=c,source_identity=list(id=s$id,revision=s$revision),calculation='data.table; explicitly authorized binary64 reductions; totals from filtered observations')
}

ti_compute_pivot <- function(s,l,selected,limit) {
 semantic=l[c('rows','columns','values','filters','pivot_contract')]
 key=.ti_reuse_key(list(s,semantic,selected,limit));cached=.ti_reuse_get('pivot-result',key)
 if(!is.null(cached))return(cached)
 result=.ti_compute_pivot_uncached(s,l,selected,limit)
 if(identical(key,.ti_reuse_key(list(s,semantic,selected,limit)))).ti_reuse_put('pivot-result',key,result)
 result
}
