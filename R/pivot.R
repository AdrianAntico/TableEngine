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
propose_pivot_view <- function(document,expected_revision,operation_id,collapsed=NULL,row_order=NULL,columns=NULL){view=document$layout$pivot_view;if(is.null(view))view=list();for(k in c('collapsed','row_order','columns'))if(!is.null(get(k)))view[k]=list(get(k));propose(document,expected_revision,operation_id,changes=list(pivot_view=view))}
pivot_measure <- function(field,method,authority,missing,numerator=NULL,denominator=NULL,weight=NULL) {
  if (!(is.character(field) && length(field) > 1L)) {
    if (!is.character(authority) || length(authority) != 1L || is.na(authority) || !nzchar(trimws(authority))) stop("PIVOT_AUTHORITY_REQUIRED", call.=FALSE)
    if (!is.character(missing) || length(missing) != 1L || is.na(missing) || !missing %in% c("propagate", "exclude")) stop("PIVOT_MISSING_POLICY", call.=FALSE)
    if (!is.character(method) || length(method) != 1L || is.na(method)) stop("PIVOT_MEASURE_CONTRACT", call.=FALSE)
    m=list(field=field,method=method,authority=authority,missing=missing)
    for(k in c('numerator','denominator','weight'))if(!is.null(get(k)))m[[k]]=get(k)
    return(m)
  }
  fields <- unname(field)
  if (anyDuplicated(fields) || anyNA(fields) || any(!nzchar(fields))) stop("PIVOT_MEASURE_FIELD", call.=FALSE)
  if (!is.null(names(field)) && any(nzchar(names(field)))) stop("TARGET_NAMES", call.=FALSE)
  n <- length(fields)
  methods <- .te_broadcast_exact(n, method, "PIVOT_MEASURE_CONTRACT", function(item) is.character(item) && length(item)==1L && !is.na(item))
  authorities <- .te_broadcast_exact(n, authority, "PIVOT_AUTHORITY_REQUIRED", function(item) is.character(item) && length(item)==1L && nzchar(trimws(item)))
  policies <- .te_broadcast_exact(n, missing, "PIVOT_MISSING_POLICY", function(item) is.character(item) && length(item)==1L && item %in% c("propagate","exclude"))
  numerators <- .te_exact_optional(n, numerator, "PIVOT_MEASURE_FIELD", function(item) is.character(item) && length(item)==1L && !is.na(item))
  denominators <- .te_exact_optional(n, denominator, "PIVOT_MEASURE_FIELD", function(item) is.character(item) && length(item)==1L && !is.na(item))
  weights <- .te_exact_optional(n, weight, "PIVOT_MEASURE_FIELD", function(item) is.character(item) && length(item)==1L && !is.na(item))
  lapply(seq_len(n), function(i) {
    m <- list(field=fields[[i]], method=methods[[i]], authority=authorities[[i]], missing=policies[[i]])
    if (!is.null(numerators[[i]])) m$numerator <- numerators[[i]]
    if (!is.null(denominators[[i]])) m$denominator <- denominators[[i]]
    if (!is.null(weights[[i]])) m$weight <- weights[[i]]
    m
  })
}
pivot_contract <- function(grain,pivot_measure,rows_are_disjoint,precision='binary64',totals=list(),measure_axis='columns')list(grain=as.list(grain),measures=pivot_measure,rows_are_disjoint=rows_are_disjoint,precision=precision,totals=totals,measure_axis=measure_axis)
ti_validate_pivot <- function(s,l,source_key=NULL) {
 c=l$pivot_contract;if(!length(c))return(invisible(TRUE))
 if(!setequal(names(c),c('grain','measures','rows_are_disjoint','precision','totals','measure_axis')))stop('PIVOT_CONTRACT_KEYS')
 if(!ti_equal(c$grain,s$grain)||!isTRUE(c$rows_are_disjoint))stop('PIVOT_GRAIN_AUTHORITY')
 if(c$precision!='binary64'||!c$measure_axis%in%c('rows','columns'))stop('PIVOT_PRECISION_OR_AXIS')
 if(!is.null(s$remote)||s$coverage!='complete')stop('PIVOT_COMPLETE_RESIDENT_REQUIRED')
 dims=unlist(c(l$rows,l$columns));fs=vapply(s$fields,function(f)f$id,character(1))
 if(anyDuplicated(dims))stop('PIVOT_DIMENSION_COLLISION')
 if(!length(c$measures))stop('PIVOT_MEASURES_REQUIRED')
 if(!identical(vapply(c$measures,function(m)m$field,character(1)),unlist(l$values,use.names=FALSE)))stop('PIVOT_MEASURE_SHELF')
 grain=unlist(c$grain,use.names=FALSE)
 proven=length(grain)==1L&&identical(grain,s$key)&&!is.null(source_key)&&!is.null(.ti_reuse_get('source-valid',source_key))
 if(!proven && .ti_is_columnar(s$rows)) {
  v=.Call("te_rows_vectors", s$rows)
  tokens=lapply(grain,function(field) paste(v$types[[field]], v$raws[[field]], sep="\x1e"))
  keys=tokens[[1]]
  if(length(tokens)>1L) for(extra in tokens[-1]) keys=paste(keys, extra, sep="\x1e")
  if(anyDuplicated(keys)) stop('PIVOT_DUPLICATE_GRAIN')
 } else if(!proven){keys=vapply(s$rows,function(r)paste(vapply(unname(r$values[grain]),.ti_cell_token,character(1)),collapse="\x1e"),character(1));if(anyDuplicated(keys))stop('PIVOT_DUPLICATE_GRAIN')}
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
pivot_discover <- function(d) {
 validate(d);s=Filter(function(s)s$id==d$layout$source,d$sources)[[1]]
 list(fields=s$fields,grain=s$grain,methods=as.list(c('sum','ratio','weighted_mean','count','distinct_count','supplied')),required=as.list(c('explicit authority per measure','disjoint observation grain','missing policy','binary64 calculation consent')),configured=d$layout$pivot_contract,supplied='No reduction; duplicate coordinates require upstream qualified aggregates',precision='Typed exact inputs retained. Decimal computation refused; use supplied aggregates.',operations=as.list(c('propose_pivot','commit_proposal','command undo/redo','save_document','load_document')))
}
propose_pivot <- function(d,rows,columns,pivot_measure,expected_revision,operation_id,rows_are_disjoint,filter_spec=NULL,totals=list(),measure_axis='columns') {
 s=Filter(function(s)s$id==d$layout$source,d$sources)[[1]]
 measures=.te_as_measures(pivot_measure)
 changes=list(mode='pivot',rows=as.list(rows),columns=as.list(columns),values=lapply(measures,function(m)m$field),pivot_contract=pivot_contract(s$grain,measures,rows_are_disjoint,totals=totals,measure_axis=measure_axis))
 if(!is.null(filter_spec))changes$filters=.te_normalize_layout("filters", filter_spec)
 if(length(d$layout$pivot_view)){view=d$layout$pivot_view;view$row_order=Filter(function(x)x$field%in%rows,view$row_order);changes$pivot_view=view}
 propose(d,expected_revision,operation_id,changes)
}
ti_pivot_reduce <- function(rows,m) {
 fields=if(m$method=='ratio')c(m$numerator,m$denominator) else c(m$field,if(m$method=='weighted_mean')m$weight)
 cells=lapply(rows,function(r)unname(r$values[fields]))
 if(any(vapply(cells,function(cs)any(vapply(cs,function(x)x$type=='suppressed',logical(1))),logical(1))))stop('PIVOT_SUPPRESSED_INPUT')
 missing=vapply(cells,function(cs)any(vapply(cs,function(x)x$type=='missing',logical(1))),logical(1))
 if(m$method=='supplied'){if(length(rows)!=1L)stop('PIVOT_SUPPLIED_AGGREGATE_REQUIRED');return(cells[[1]][[1]])}
 if(any(missing)&&m$missing=='propagate')return(cell(NA_real_))
 cells=cells[!missing]
 if(m$method=='count')return(cell(as.integer(length(cells))))
 if(m$method=='distinct_count')return(cell(as.integer(length(unique(vapply(cells,function(cs)ti_json(cs[[1]]),character(1)))))))
 if(!length(cells))return(cell(NA_real_))
 flat=unlist(cells,recursive=FALSE)
 if(any(!vapply(flat,function(x)x$type%in%c('integer','number'),logical(1))))stop('PIVOT_BINARY64_INPUT_REQUIRED: exact decimals require supplied aggregates')
 if(any(vapply(flat,function(x)x$type=='integer'&&abs(as.numeric(x$raw))>2^53,logical(1))))stop('PIVOT_INTEGER_PRECISION')
 dt=data.table::as.data.table(setNames(lapply(seq_along(fields),function(i)vapply(cells,function(cs)as.numeric(cs[[i]]$raw),numeric(1))),paste0('v',seq_along(fields))))
 if(m$method=='sum')value=dt[,sum(v1)]
 else if(m$method=='ratio'){parts=dt[,list(n=sum(v1),d=sum(v2))];value=if(parts$d==0)NA_real_ else parts$n/parts$d}
 else {if(any(dt$v2<0))stop('PIVOT_NEGATIVE_WEIGHT');parts=dt[,list(n=sum(v1*v2),d=sum(v2))];value=if(parts$d==0)NA_real_ else parts$n/parts$d}
 if(is.nan(value)||(!is.na(value)&&!is.finite(value)))stop('PIVOT_NONFINITE_RESULT')
 cell(as.numeric(value))
}
.ti_scope_keys <- function(selected,dims) {
 if(!length(selected)) return(list(keys=character(),reps=list()))
 if(!length(dims)) {
  key=ti_json(list())
  return(list(keys=rep(key,length(selected)),reps=setNames(list(setNames(list(),character())),key)))
 }
 if(.ti_is_columnar(selected)) {
  v=.Call("te_rows_vectors", selected)
  by=list();by_names=character()
  for(j in seq_along(dims)) {
   field=dims[[j]]
   by[[length(by)+1L]]=v$types[[field]];by_names[[length(by_names)+1L]]=paste0('t',j)
   by[[length(by)+1L]]=v$raws[[field]];by_names[[length(by_names)+1L]]=paste0('w',j)
   reasons=v$reasons[[field]]
   if(!all(is.na(reasons))) { reasons[is.na(reasons)]=''; by[[length(by)+1L]]=reasons; by_names[[length(by_names)+1L]]=paste0('r',j) }
  }
  names(by)=by_names
  dt=data.table::as.data.table(by)
  dt[,gid:=.GRP,by=by_names]
  first=dt[,.(i=.I[1L]),by=gid]
  canon_of=character(max(dt$gid));reps=list()
  for(k in seq_len(nrow(first))) {
   i=first$i[[k]];canon=ti_json(unname(selected[[i]]$values[dims]));canon_of[[first$gid[[k]]]]=canon;reps[[canon]]=selected[[i]]$values[dims]
  }
  return(list(keys=canon_of[dt$gid],reps=reps))
 } else {
 tokens=vector('list',length(dims))
 for(j in seq_along(dims)) {
  field=dims[[j]]
  types=vapply(selected,function(r)r$values[[field]]$type,character(1))
  raws=vapply(selected,function(r){raw=r$values[[field]]$raw;if(is.null(raw)) '' else as.character(raw)},character(1))
  reasons=vapply(selected,function(r){reason=r$values[[field]]$reason;if(is.null(reason)) '' else as.character(reason)},character(1))
  tokens[[j]]=paste(nchar(types),types,nchar(raws),raws,nchar(reasons),reasons,sep=':')
 }
 }
 joined=tokens[[1]]
 if(length(dims)>1L) for(j in seq(2L,length(dims))) joined=paste(nchar(joined),joined,nchar(tokens[[j]]),tokens[[j]],sep=':')
 idx=which(!duplicated(joined));canons=character(length(idx));reps=list()
 for(k in seq_along(idx)) {
  i=idx[[k]];canons[[k]]=ti_json(unname(selected[[i]]$values[dims]));reps[[canons[[k]]]]=selected[[i]]$values[dims]
 }
 list(keys=canons[match(joined,joined[idx])],reps=reps)
}
.ti_field_column <- function(selected,field) {
 if(.ti_is_columnar(selected)) {
  v=.Call("te_rows_vectors", selected)
  types=v$types[[field]];raws=v$raws[[field]];reasons=v$reasons[[field]]
  raws[is.na(raws)|types%in%c('missing','suppressed')]=NA_character_
  reasons[is.na(reasons)]=''
  return(list(types=types,raws=raws,reasons=reasons))
 }
 types=vapply(selected,function(r)r$values[[field]]$type,character(1))
 raws=vapply(selected,function(r){raw=r$values[[field]]$raw;if(is.null(raw)) NA_character_ else as.character(raw)},character(1))
 reasons=vapply(selected,function(r){reason=r$values[[field]]$reason;if(is.null(reason)) '' else as.character(reason)},character(1))
 list(types=types,raws=raws,reasons=reasons)
}
.ti_combine_state <- function(types,raws) {
 ok=types%in%c('integer','number')
 state=ifelse(types=='suppressed',2L,ifelse(types=='missing',1L,ifelse(ok,0L,3L)))
 nums=suppressWarnings(as.numeric(raws))
 big=state==0L&types=='integer'&is.finite(nums)&abs(nums)>2^53
 unparsed=state==0L&types=='integer'&!is.finite(nums)
 state[big]=4L;state[unparsed]=3L
 list(state=state,nums=ifelse(state==0L,nums,NA_real_))
}
.ti_prepare_measure <- function(selected,m) {
 if(m$method=='supplied') return(NULL)
 if(m$method%in%c('count','distinct_count')) {
  col=.ti_field_column(selected,m$field)
  state=ifelse(col$types=='suppressed',2L,ifelse(col$types=='missing',1L,0L))
  canon=NULL
  if(m$method=='distinct_count') {
   raws=col$raws;raws[is.na(raws)]='';reasons=col$reasons
   canon=ifelse(state==0L,paste(nchar(col$types),col$types,nchar(raws),raws,nchar(reasons),reasons,sep=':'),NA_character_)
  }
  return(list(state=state,canon=canon,nums=NULL))
 }
 fields=if(m$method=='ratio') c(m$numerator,m$denominator) else c(m$field,if(m$method=='weighted_mean') m$weight)
 columns=lapply(fields,function(f).ti_field_column(selected,f))
 states=lapply(columns,function(col).ti_combine_state(col$types,col$raws))
 state=states[[1]]$state
 if(length(states)>1L) for(extra in states[-1]) state=ifelse(state==2L|extra$state==2L,2L,ifelse(state==1L|extra$state==1L,1L,ifelse(state==3L|extra$state==3L,3L,ifelse(state==4L|extra$state==4L,4L,0L))))
 # A missing companion clears numeric state so propagate does not also raise a type error.
 if(length(states)>1L) for(j in seq_along(states)) states[[j]]$nums[state!=0L]=NA_real_
 list(state=state,canon=NULL,nums=lapply(states,function(s)s$nums))
}
.ti_reduce_measure <- function(selected,keys,m,prep=NULL) {
 if(m$method=='supplied') {
  counts=data.table::data.table(k=keys)[,.N,by=k]
  if(any(counts$N!=1L)) stop('PIVOT_SUPPLIED_AGGREGATE_REQUIRED')
  out=list();for(i in seq_along(keys)) out[[keys[[i]]]]=selected[[i]]$values[[m$field]];return(out)
 }
 if(is.null(prep)) prep=.ti_prepare_measure(selected,m)
 # Grouping reorders by reference. Copy so a second scope still sees row order.
 dt=data.table::data.table(k=keys,state=prep$state)
 if(!is.null(prep$canon)) dt$canon=prep$canon
 if(!is.null(prep$nums)) for(j in seq_along(prep$nums)) dt[[paste0('v',j)]]=prep$nums[[j]]
 dt=data.table::copy(dt)
 if(m$method=='distinct_count') agg=dt[,.(suppressed=any(state==2L),missing_n=sum(state==1L),bad=FALSE,big=FALSE,used=sum(state==0L),distinct=data.table::uniqueN(canon,na.rm=TRUE)),by=k]
 else if(m$method=='count') agg=dt[,.(suppressed=any(state==2L),missing_n=sum(state==1L),bad=FALSE,big=FALSE,used=sum(state==0L)),by=k]
 else agg=if(m$method=='weighted_mean') dt[,.(suppressed=any(state==2L),missing_n=sum(state==1L),bad=any(state==3L),big=any(state==4L),used=sum(state==0L),s1=sum(v1,na.rm=TRUE),s2=sum(v2,na.rm=TRUE),weighted=sum(v1*v2,na.rm=TRUE),neg=any(v2<0,na.rm=TRUE)),by=k] else if(m$method=='ratio') dt[,.(suppressed=any(state==2L),missing_n=sum(state==1L),bad=any(state==3L),big=any(state==4L),used=sum(state==0L),s1=sum(v1,na.rm=TRUE),s2=sum(v2,na.rm=TRUE)),by=k] else dt[,.(suppressed=any(state==2L),missing_n=sum(state==1L),bad=any(state==3L),big=any(state==4L),used=sum(state==0L),s1=sum(v1,na.rm=TRUE)),by=k]
 out=list()
 for(i in seq_len(nrow(agg))) {
  row=agg[i]
  if(isTRUE(row$suppressed[[1]])) stop('PIVOT_SUPPRESSED_INPUT')
  if(identical(m$missing,'propagate')&&row$missing_n[[1]]>0){out[[row$k[[1]]]]=cell(NA_real_);next}
  if(isTRUE(row$bad[[1]])) stop('PIVOT_BINARY64_INPUT_REQUIRED: exact decimals require supplied aggregates')
  if(isTRUE(row$big[[1]])) stop('PIVOT_INTEGER_PRECISION')
  used=row$used[[1]]
  if(m$method=='count') out[[row$k[[1]]]]=cell(as.integer(used))
  else if(m$method=='distinct_count') out[[row$k[[1]]]]=cell(as.integer(row$distinct[[1]]))
  else if(m$method=='sum') {
   if(used==0) out[[row$k[[1]]]]=cell(NA_real_) else {value=as.numeric(row$s1[[1]]);if(!is.finite(value)) stop('PIVOT_NONFINITE_RESULT');out[[row$k[[1]]]]=cell(value)}
  } else if(m$method=='ratio') {
   den=as.numeric(row$s2[[1]]);if(used==0||den==0) out[[row$k[[1]]]]=cell(NA_real_) else {value=as.numeric(row$s1[[1]])/den;if(!is.finite(value)) stop('PIVOT_NONFINITE_RESULT');out[[row$k[[1]]]]=cell(value)}
  } else {
   if(isTRUE(row$neg[[1]])) stop('PIVOT_NEGATIVE_WEIGHT')
   den=as.numeric(row$s2[[1]]);if(used==0||den==0) out[[row$k[[1]]]]=cell(NA_real_) else {value=as.numeric(row$weighted[[1]])/den;if(!is.finite(value)) stop('PIVOT_NONFINITE_RESULT');out[[row$k[[1]]]]=cell(value)}
  }
 }
 out
}
.ti_compute_pivot_uncached <- function(s,l,selected,limit,source_fp=NULL) {
 c=l$pivot_contract;ti_validate_pivot(s,l,source_fp);scopes=c(list(list(rows_depth=length(l$rows),columns_depth=length(l$columns))),c$totals);out=list()
 prepared=if(length(selected)) lapply(c$measures,function(m).ti_prepare_measure(selected,m)) else list()
 if(length(selected)) for(scope in scopes) {
  dims=unlist(c(head(l$rows,scope$rows_depth),head(l$columns,scope$columns_depth)))
  sk=.ti_scope_keys(selected,dims)
  reduced=lapply(seq_along(c$measures),function(i).ti_reduce_measure(selected,sk$keys,c$measures[[i]],prepared[[i]]))
  measure_ids=vapply(c$measures,function(m)m$field,character(1))
  counts=data.table::data.table(k=sk$keys)[,.N,by=k];count_of=setNames(counts$N,counts$k)
  for(key in names(sk$reps)) {
   coords=sk$reps[[key]];if(!length(coords)) coords=setNames(list(),character())
   values=setNames(lapply(reduced,function(result)result[[key]]),measure_ids)
   out[[length(out)+1L]]=list(coordinates=coords,values=values,row_id=cell(ti_json(list(scope,key))),scope=scope,kind=if(ti_equal(scope,scopes[[1]]))'detail' else 'total',observation_count=unname(count_of[[key]]))
  }
 }
 if(length(out))out=out[order(vapply(out,function(x)ti_json(list(x$scope,x$coordinates)),character(1)),method='radix')]
 list(pivot=head(out,limit),pivot_matched=length(out),shown=min(limit,length(out)),truncated=length(out)>limit,aggregation=c,source_identity=list(id=s$id,revision=s$revision),calculation='data.table; explicitly authorized binary64 reductions; totals from filtered observations')
}
.ti_selected_marker <- function(rows) {
 if(!length(rows)) return('0')
 if(.ti_is_columnar(rows)) {
  cached=.Call("te_rows_marker", rows)
  if(is.character(cached)&&length(cached)==1L&&!is.na(cached)) return(cached)
  v=.Call("te_rows_vectors", rows)
  raws=v$id_raw;raws[is.na(raws)]=''
  marker=digest::digest(list(v$id_type,raws),algo='xxhash64',serialize=TRUE)
  .Call("te_rows_set_marker", rows, marker)
  return(marker)
 }
 types=vapply(rows,function(r)r$id$type,character(1))
 raws=vapply(rows,function(r){raw=r$id$raw;if(is.null(raw)) '' else as.character(raw)},character(1))
 digest::digest(list(types,raws),algo='xxhash64',serialize=TRUE)
}
ti_compute_pivot <- function(s,l,selected,limit,source_fp=NULL) {
 semantic=l[c('rows','columns','values','filters','pivot_contract')]
 fp=if(is.null(source_fp)) .ti_source_fingerprint(s) else source_fp
 marker=.ti_selected_marker(selected)
 key=digest::digest(list(fp,semantic,marker,limit),algo='xxhash64',serialize=TRUE)
 cached=.ti_reuse_get('pivot-result',key)
 if(!is.null(cached))return(cached)
 result=.ti_compute_pivot_uncached(s,l,selected,limit,source_fp)
 after=.ti_selected_marker(selected)
 if(identical(marker,after)) {
  after_fp=if(is.null(source_fp)) .ti_source_fingerprint(s) else source_fp
  again=digest::digest(list(after_fp,semantic,after,limit),algo='xxhash64',serialize=TRUE)
  if(identical(key,again)).ti_reuse_put('pivot-result',key,result)
 }
 result
}
