# Neutral portable contract. No analytical aggregate calculation.
ti_normalize <- function(x) {
  if(is.list(x)) {
    if(!is.null(names(x)))x=x[order(names(x),method="radix")]
    x=lapply(x,ti_normalize)
  };x
}
.ti_row_count <- function(d) {
  if(!is.list(d)||is.null(d$sources)) return(0L)
  sum(vapply(d$sources,function(s) if(is.list(s)&&is.list(s$rows)) length(s$rows) else 0L, integer(1)))
}
.ti_finish_json <- function(text) {
  for(key in c("operations","presentation","column_state","header_paths","scope","window","pivot_contract","pivot_view","coordinates","overrides"))text=gsub(paste0('"',key,'":\\[\\]'),paste0('"',key,'":{}'),text)
  text
}
ti_json <- function(x) {
  json_key=NULL
  # The canonical-document cache key serializes every row. Large sources are written once at save.
  if(is.list(x)&&all(c('version','sources','layout','history','future','operations')%in%names(x))&&.ti_row_count(x)>4000L){fast=.ti_json_large(x);if(!is.null(fast))return(fast)}
  if(is.list(x)&&all(c('version','sources','layout','history','future','operations')%in%names(x))&&.ti_row_count(x)<=4000L){json_key=.ti_reuse_key(x);cached=.ti_reuse_get('canonical-document',json_key);if(!is.null(cached))return(cached)}
  text=.ti_finish_json(as.character(jsonlite::toJSON(ti_normalize(x),auto_unbox=TRUE,null="null",na="null",digits=NA)))
  if(!is.null(json_key)).ti_reuse_put('canonical-document',json_key,text)
  text
}
ti_clone <- function(x) jsonlite::fromJSON(ti_json(x), simplifyVector=FALSE)
# JSON clone keeps the installed corpus byte-stable. Above 4,000 rows, copy the rows by serialization and JSON-normalize only the shell.
.ti_isolate <- function(d) {
  copies=lapply(d$sources,function(s) unserialize(serialize(s$rows,NULL,version=2)))
  shell=d;shell$sources=lapply(d$sources,function(s){s$rows=list();s})
  cloned=ti_clone(shell)
  for(i in seq_along(copies)) cloned$sources[[i]]$rows=copies[[i]]
  cloned
}
.ti_materialize <- function(d) if(.ti_row_count(d)>4000L) .ti_isolate(d) else ti_clone(d)
.ti_cell_token <- function(c) {
  raw=if(is.null(c$raw)) "" else as.character(c$raw)
  reason=if(is.null(c$reason)) "" else as.character(c$reason)
  paste(nchar(c$type),c$type,nchar(raw),raw,nchar(reason),reason,sep=":")
}
ti_equal <- function(a,b) isTRUE(all.equal(ti_normalize(a),ti_normalize(b),check.attributes=FALSE))
ti_cell_value <- function(x) {
  if (length(x)!=1L) stop("SCALAR_REQUIRED")
  if (is.numeric(x) && is.nan(x)) stop("NONFINITE")
  if (is.na(x)) return(list(type="missing", raw=NULL))
  if (inherits(x,"integer64")) return(list(type="integer",raw=as.character(x)))
  if (is.object(x)) stop("UNSUPPORTED_SCALAR_CLASS")
  if (is.logical(x)) return(list(type="boolean", raw=if(x) "true" else "false"))
  if (is.integer(x)) return(list(type="integer", raw=as.character(x)))
  if (is.double(x)) {
    if (!is.finite(x)) stop("NONFINITE")
    return(list(type="number", raw=sprintf("%.17g",x)))
  }
  if (is.character(x)) return(list(type="string",raw=x))
  stop("UNSUPPORTED_SCALAR")
}
cell <- function(x) ti_normalize(ti_cell_value(x))
source_field_options <- function() {
  schema=jsonlite::fromJSON(system.file("schema/table.schema.json",package="TableEngine"),simplifyVector=FALSE)
  field=schema$properties$sources$items$properties$fields$items$properties
  list(identity="Column name is the field id and the initial label. id and label cannot be overridden.",properties=field[setdiff(names(field),c("id","label"))],refused_on_resident_fields=list("renderer","action"),cell_kind=field$cell$properties$kind$enum,format=field$format$enum)
}
layout_options <- function() {
  schema=jsonlite::fromJSON(system.file("schema/table.schema.json",package="TableEngine"),simplifyVector=FALSE)
  layout=schema$properties$layout
  list(keys=names(ti_defaults("")),mode=layout$properties$mode$enum,actions=list("set","unset","undo","redo"),properties=layout$properties,persisted_record="changes is the operation record stored by propose and replayed by commit_proposal. Pass layout keys as command and propose arguments.")
}
.ti_escape_json <- function(x) {
  y=gsub("\\","\\\\",x,fixed=TRUE)
  y=gsub("\"","\\\"",y,fixed=TRUE)
  y=gsub("\b","\\b",y,fixed=TRUE)
  y=gsub("\f","\\f",y,fixed=TRUE)
  y=gsub("\n","\\n",y,fixed=TRUE)
  y=gsub("\r","\\r",y,fixed=TRUE)
  y=gsub("\t","\\t",y,fixed=TRUE)
  for(i in c(1:7,11,14:31)) y=gsub(intToUtf8(i),sprintf("\\u%04x",i),y,fixed=TRUE)
  y
}
.ti_cell_json <- function(raw,type) {
  missing=is.na(raw)
  out=paste0('{"raw":"',.ti_escape_json(ifelse(missing,"",raw)),'","type":"',type,'"}')
  out[missing]=paste0('{"raw":null,"type":"',type[missing],'"}')
  out
}
.ti_column_json <- function(v) {
  if(inherits(v,"integer64")){missing=is.na(v);return(.ti_cell_json(ifelse(missing,NA_character_,as.character(v)),ifelse(missing,"missing","integer")))}
  if(is.object(v)) stop("UNSUPPORTED_SCALAR_CLASS")
  if(is.logical(v)){missing=is.na(v);return(.ti_cell_json(ifelse(missing,NA_character_,ifelse(v,"true","false")),ifelse(missing,"missing","boolean")))}
  if(is.integer(v)){missing=is.na(v);return(.ti_cell_json(ifelse(missing,NA_character_,as.character(v)),ifelse(missing,"missing","integer")))}
  if(is.double(v)){if(any(is.nan(v))||any(is.infinite(v)))stop("NONFINITE");missing=is.na(v);return(.ti_cell_json(ifelse(missing,NA_character_,sprintf("%.17g",v)),ifelse(missing,"missing","number")))}
  if(is.character(v)){missing=is.na(v);return(.ti_cell_json(v,ifelse(missing,"missing","string")))}
  stop("UNSUPPORTED_SCALAR")
}
.ti_encode_rows <- function(data,key) {
  fields=names(data)
  cells=lapply(fields,function(f).ti_column_json(data[[f]]))
  names(cells)=fields
  ordered=fields[order(fields,method="radix")]
  body=paste0('"',.ti_escape_json(ordered[[1]]),'":',cells[[ordered[[1]]]])
  if(length(ordered)>1L) for(f in ordered[-1]) body=paste0(body,',"',.ti_escape_json(f),'":',cells[[f]])
  paste0('{"id":',cells[[key]],',"values":{',body,'}}',collapse=",")
}
.ti_bare_rows <- function(rows) {
  if(is.null(attr(rows,"te_rows_json",exact=TRUE))) return(rows)
  attrs=attributes(rows);attrs$te_rows_json=NULL;attrs$te_row_fp=NULL
  attributes(rows)=if(length(attrs)) attrs else NULL
  rows
}
.ti_cached_rows_payload <- function(rows) {
  payload=attr(rows,"te_rows_json",exact=TRUE);fp=attr(rows,"te_row_fp",exact=TRUE)
  if(is.null(payload)||is.null(fp)) return(NULL)
  if(!identical(fp,digest::digest(.ti_bare_rows(rows),algo="xxhash64",serialize=TRUE))) return(NULL)
  payload
}
.ti_json_large <- function(x) {
  payloads=lapply(x$sources,function(s).ti_cached_rows_payload(s$rows))
  if(!any(!vapply(payloads,is.null,logical(1)))) return(NULL)
  shell=x
  shell$sources=lapply(seq_along(x$sources),function(i){s=x$sources[[i]];if(!is.null(payloads[[i]]))s$rows=list(sprintf("TIROWS%08dEND",i));s})
  text=as.character(jsonlite::toJSON(ti_normalize(shell),auto_unbox=TRUE,null="null",na="null",digits=NA))
  for(i in seq_along(payloads)) if(!is.null(payloads[[i]])) {
    needle=paste0('"rows":["',sprintf("TIROWS%08dEND",i),'"]')
    hit=gregexpr(needle,text,fixed=TRUE)[[1]]
    if(length(hit)!=1L||hit[[1]]<1L) return(NULL)
    text=sub(needle,paste0('"rows":[',payloads[[i]],']'),text,fixed=TRUE)
  }
  .ti_finish_json(text)
}
.te_column_cells <- function(v) {
  n=length(v);out=vector("list",n)
  if(inherits(v,"integer64")) {
    missing=is.na(v);raw=as.character(v)
    for(i in seq_len(n)) out[[i]]=if(missing[[i]]) list(raw=NULL,type="missing") else list(raw=raw[[i]],type="integer")
    return(out)
  }
  if(is.object(v)) stop("UNSUPPORTED_SCALAR_CLASS")
  if(is.logical(v)) {
    missing=is.na(v);raw=ifelse(v,"true","false")
    for(i in seq_len(n)) out[[i]]=if(missing[[i]]) list(raw=NULL,type="missing") else list(raw=raw[[i]],type="boolean")
    return(out)
  }
  if(is.integer(v)) {
    missing=is.na(v);raw=as.character(v)
    for(i in seq_len(n)) out[[i]]=if(missing[[i]]) list(raw=NULL,type="missing") else list(raw=raw[[i]],type="integer")
    return(out)
  }
  if(is.double(v)) {
    if(any(is.nan(v))||any(is.infinite(v))) stop("NONFINITE")
    missing=is.na(v);raw=sprintf("%.17g",v)
    for(i in seq_len(n)) out[[i]]=if(missing[[i]]) list(raw=NULL,type="missing") else list(raw=raw[[i]],type="number")
    return(out)
  }
  if(is.character(v)) {
    missing=is.na(v)
    for(i in seq_len(n)) out[[i]]=if(missing[[i]]) list(raw=NULL,type="missing") else list(raw=v[[i]],type="string")
    return(out)
  }
  stop("UNSUPPORTED_SCALAR")
}
dataset <- function(data,id,key,grain,lineage,qualifications=list(),coverage="complete",field_metadata=list(),revision=NULL,scope=NULL) {
  if (!data.table::is.data.table(data)) stop("DATA_TABLE_REQUIRED")
  if (!key %in% names(data)) stop("KEY_REQUIRED")
  key_column=data[[key]]
  if (!is.object(key_column) || inherits(key_column, "integer64")) {
    if (anyNA(key_column) || anyDuplicated(key_column)) stop("ROW_IDENTITY")
  }
  fields=names(data)
  columns=lapply(fields,function(f).te_column_cells(data[[f]]))
  n=nrow(data);rows=vector("list",n);key_at=match(key,fields)
  for(i in seq_len(n)) {
    values=vector("list",length(fields));names(values)=fields
    for(j in seq_along(fields)) values[[j]]=columns[[j]][[i]]
    rows[[i]]=list(id=columns[[key_at]][[i]],values=values)
  }
  # jsonlite spends the large-save time walking these cell lists. Keep canonical row text only while this hash still matches.
  if(n>4000L){
    payload=.ti_encode_rows(data,key)
    fp=digest::digest(rows,algo="xxhash64",serialize=TRUE)
    attr(rows,"te_row_fp")<-fp
    attr(rows,"te_rows_json")<-payload
  }
  out=list(id=id,key=key,grain=as.list(grain),lineage=as.list(lineage),qualifications=as.list(qualifications),coverage=coverage,
       fields=lapply(fields,function(f) {m=field_metadata[[f]];if(any(c("id","label")%in%names(m)))stop("FIELD_ID_IMMUTABLE");c(list(id=f,label=f),m)}),
       rows=rows)
  if(!is.null(revision))out$revision=revision
  if(!is.null(scope))out$scope=scope
  # These cells were built from the frame. Later validation reuses this content identity until a row changes.
  ti_validate_annotations(out)
  .ti_reuse_put("source-valid",.ti_source_fingerprint(out),TRUE)
  out
}
ti_defaults <- function(source) list(source=source,mode="records",rows=list(),columns=list(),values=list(),filters=list(),detail=list(),controls=list(),branches=list(),parent_field=NULL,headers=list(),column_state=list(),window=list(),pinned_rows=list(),presentation=list(),pivot_contract=list(),pivot_view=list(),views=list())
document <- function(sources,id="table",actions=NULL) {
  d=list(version="0.2",id=id,revision=0L,sources=sources,layout=ti_defaults(sources[[1]]$id),history=list(),future=list(),operations=setNames(list(),character()))
  if(!is.null(actions))d$actions=actions
  validate(d);.ti_materialize(d)
}
ti_validate_cell <- function(c) {
  if(!is.list(c)||is.null(names(c))||!all(names(c)%in%c("type","raw","reason"))||!"type"%in%names(c)||!"raw"%in%names(c))stop("SCHEMA cell")
  if(c$type=="suppressed"){if(!is.null(c$raw)||!is.character(c$reason)||length(c$reason)!=1L||!nzchar(c$reason))stop("SUPPRESSION_CONTRACT");return(invisible(TRUE))}
  if(!is.null(c$reason))stop("UNEXPECTED_REASON")
  if(c$type=="missing") {
    if(!is.null(c$raw))stop("MISSING_RAW")
    return(invisible(TRUE))
  }
  if(!is.character(c$raw)||length(c$raw)!=1L||is.na(c$raw))stop("RAW_TEXT_REQUIRED")
  if(c$type=="integer"&&!grepl("^-?(0|[1-9][0-9]*)$",c$raw))stop("INTEGER_RAW")
  if(c$type%in%c("decimal","number")&&!grepl("^[+-]?([0-9]+(\\.[0-9]*)?|\\.[0-9]+)([eE][+-]?[0-9]+)?$",c$raw))stop("NUMBER_RAW")
  if(c$type=="number"&&!is.finite(suppressWarnings(as.numeric(c$raw))))stop("NUMBER_RAW")
  if(c$type=="boolean"&&!c$raw%in%c("true","false"))stop("BOOLEAN_RAW")
  invisible(TRUE)
}
# Columnar admission for resident rows. A shape these vectors cannot represent falls back to the cell walk.
.ti_validate_rows_slow <- function(s, fs) {
  keys=vapply(s$rows,function(r).ti_cell_token(r$id),character(1))
  if(anyDuplicated(keys))stop("ROW_IDENTITY")
  for(r in s$rows) {
    if(!setequal(names(r),c("id","values"))||!setequal(names(r$values),fs)||r$id$type%in%c("missing","suppressed")||!identical(.ti_cell_token(r$id),.ti_cell_token(r$values[[s$key]])))stop("ROW_IDENTITY")
    for(c in c(r$values,list(r$id)))ti_validate_cell(c)
  }
  invisible(TRUE)
}
.ti_any <- function(x) any(x %in% TRUE)
.ti_check_typed <- function(type, raw, reason, raw_null, reason_null) {
  if(.ti_any(!type%in%c("missing","string","integer","decimal","number","boolean","suppressed")))stop("SCHEMA cell")
  if(.ti_any(type=="missing"&!raw_null))stop("MISSING_RAW")
  if(.ti_any(type=="suppressed"&(!raw_null|reason_null|is.na(reason)|!nzchar(reason))))stop("SUPPRESSION_CONTRACT")
  if(.ti_any(!type%in%c("missing","suppressed")&!reason_null))stop("UNEXPECTED_REASON")
  if(.ti_any(type=="missing"&!reason_null))stop("UNEXPECTED_REASON")
  active=!type%in%c("missing","suppressed")
  if(.ti_any(active&(raw_null|is.na(raw))))stop("RAW_TEXT_REQUIRED")
  if(.ti_any(type=="integer"&(is.na(raw)|!grepl("^-?(0|[1-9][0-9]*)$",raw))))stop("INTEGER_RAW")
  numeric=type%in%c("decimal","number")
  if(.ti_any(numeric&(is.na(raw)|!grepl("^[+-]?([0-9]+(\\.[0-9]*)?|\\.[0-9]+)([eE][+-]?[0-9]+)?$",raw))))stop("NUMBER_RAW")
  if(.ti_any(type=="number"&!is.finite(suppressWarnings(as.numeric(raw)))))stop("NUMBER_RAW")
  if(.ti_any(type=="boolean"&!raw%in%c("true","false")))stop("BOOLEAN_RAW")
  invisible(TRUE)
}
.ti_cell_names_ok <- function(cell) {
  nm=names(cell)
  is.list(cell)&&!is.null(nm)&&"type"%in%nm&&"raw"%in%nm&&!any(!nm%in%c("type","raw","reason"))
}
.ti_check_cell_column <- function(rows, pull) {
  type=vapply(rows,function(r) pull(r)[["type"]],character(1),USE.NAMES=FALSE)
  raw=vapply(rows,function(r) {value=pull(r)[["raw"]];if(is.null(value)) NA_character_ else value},character(1),USE.NAMES=FALSE)
  raw_null=vapply(rows,function(r) is.null(pull(r)[["raw"]]),logical(1),USE.NAMES=FALSE)
  n=vapply(rows,function(r) length(pull(r)),integer(1),USE.NAMES=FALSE)
  if(.ti_any(n<2L|n>3L))stop("SCHEMA cell")
  reason_null=rep(TRUE,length(rows))
  reason=rep(NA_character_,length(rows))
  if(.ti_any(n==3L)) {
    reason_null=vapply(rows,function(r) is.null(pull(r)[["reason"]]),logical(1),USE.NAMES=FALSE)
    reason=vapply(rows,function(r) {value=pull(r)[["reason"]];if(is.null(value)) NA_character_ else value},character(1),USE.NAMES=FALSE)
  }
  suspicious=raw_null|n!=2L|type%in%c("missing","suppressed")
  if(.ti_any(suspicious)) for(i in which(suspicious)) if(!.ti_cell_names_ok(pull(rows[[i]]))) stop("SCHEMA cell")
  .ti_check_typed(type,raw,reason,raw_null,reason_null)
}
.ti_validate_rows_columnar <- function(s, fs) {
  rows=s$rows
  nfield=length(fs)
  key=s$key
  if(.ti_any(vapply(rows,function(r) !is.list(r)||is.null(names(r))||length(r)!=2L||!is.list(r[["id"]])||!is.list(r[["values"]])||length(r[["values"]])!=nfield||!all(fs%in%names(r[["values"]])),logical(1),USE.NAMES=FALSE))) stop("ROW_IDENTITY")
  id_type=vapply(rows,function(r) r[["id"]][["type"]],character(1),USE.NAMES=FALSE)
  if(.ti_any(id_type%in%c("missing","suppressed"))) stop("ROW_IDENTITY")
  id_token=vapply(rows,function(r) .ti_cell_token(r[["id"]]),character(1),USE.NAMES=FALSE)
  key_token=vapply(rows,function(r) .ti_cell_token(r[["values"]][[key]]),character(1),USE.NAMES=FALSE)
  if(anyDuplicated(id_token)||!identical(id_token,key_token)) stop("ROW_IDENTITY")
  .ti_check_cell_column(rows,function(r) r[["id"]])
  for(f in fs) .ti_check_cell_column(rows,function(r) r[["values"]][[f]])
  invisible(TRUE)
}
.ti_validate_resident_rows <- function(s, fs) {
  if(!length(s$rows))return(invisible(TRUE))
  flat=tryCatch(.ti_validate_rows_columnar(s,fs),error=function(e)e)
  if(inherits(flat,"error")){
    if(grepl("SCHEMA cell|ROW_IDENTITY|MISSING_RAW|RAW_TEXT_REQUIRED|INTEGER_RAW|NUMBER_RAW|BOOLEAN_RAW|SUPPRESSION_CONTRACT|UNEXPECTED_REASON",conditionMessage(flat)))stop(conditionMessage(flat),call.=FALSE)
    return(.ti_validate_rows_slow(s,fs))
  }
  invisible(TRUE)
}
.ti_source_fingerprint <- function(s) digest::digest(list(ti_normalize(s[setdiff(names(s),"rows")]),.ti_bare_rows(s$rows)),algo="xxhash64",serialize=TRUE)
validate <- function(d,schema=system.file("schema/table.schema.json",package="TableEngine")) {
  if (!nzchar(schema)) stop("INSTALLED_SCHEMA_REQUIRED")
  trusted=.ti_trust_take(d)
  if(is.null(trusted)) fingerprints=lapply(d$sources,.ti_source_fingerprint) else {
    if(length(trusted)!=length(d$sources)) stop("SCHEMA: sources")
    fingerprints=trusted
  }
  meta=d;meta$sources=lapply(d$sources,function(s){s$rows=NULL;s})
  validation_key=digest::digest(list(meta,fingerprints),algo="sha256",serialize=TRUE)
  if(!is.null(.ti_reuse_get('validated',validation_key))){.ti_remember_bound(d,validation_key,fingerprints);return(invisible(d))}
  schema_value=jsonlite::fromJSON(schema,simplifyVector=FALSE)
  shell=d;shell$sources=lapply(d$sources,function(s){s$rows=list();s})
  ti_schema_validate(shell,schema_value)
  ids=vapply(d$sources,function(s)s$id,character(1))
  if(anyDuplicated(ids)) stop("DUPLICATE_SOURCE")
  for(i in seq_along(d$sources)) {
    s=d$sources[[i]];source_key=fingerprints[[i]]
    if(!is.null(.ti_reuse_get('source-valid',source_key)))next
    ti_validate_annotations(s)
    fs=vapply(s$fields,function(f)f$id,character(1))
    if(anyDuplicated(fs)||!s$key %in% fs||!all(unlist(s$grain)%in%fs))stop("FIELD_GRAIN")
    for(f in s$fields) if ((!is.null(f$renderer)&&f$renderer!="raw")||!is.null(f$action))stop("UNREGISTERED_SYMBOL")
    .ti_validate_resident_rows(s,fs)
    .ti_reuse_put('source-valid',source_key,TRUE)
  }
  context_key=validation_key
  check_layout=function(l) {
    layout_key=.ti_reuse_key(list(context_key,l))
    if(!is.null(.ti_reuse_get('layout-valid',layout_key)))return(invisible(TRUE))
    if(!l$source%in%ids)stop("UNKNOWN_SOURCE")
    s=d$sources[[match(l$source,ids)]];ti_validate_bounded(s,l);ti_validate_pins(s,l);fs=vapply(s$fields,function(f)f$id,character(1))
    for(k in c("rows","columns","values","detail","controls"))if(!all(unlist(l[[k]])%in%fs)||anyDuplicated(unlist(l[[k]])))stop("SHELF_FIELD")
    for(f in l$filters) {
      if(!f$field%in%fs)stop("FILTER_FIELD")
      ti_validate_cell(f$value)
    }
    if(l$mode=="grouped"&&!length(l$rows))stop("GROUP_ROWS_REQUIRED")
    if(l$mode=="pivot"&&(!length(l$rows)||!length(l$columns)||!length(l$values)))stop("PIVOT_SHELVES_REQUIRED")
    for(b in l$branches) {
      ti_validate_cell(b$member)
      if(!b$source%in%ids||!b$parent_field%in%fs)stop("BRANCH_SOURCE")
      child=d$sources[[match(b$source,ids)]];cfs=vapply(child$fields,function(f)f$id,character(1))
      if(!b$child_field%in%cfs||!all(unlist(b$fields)%in%cfs))stop("CHILD_SCHEMA")
      if('widths'%in%names(b$column_state)&&!length(b$column_state$widths))stop('BRANCH_WIDTH_EMPTY')
      if(!all(names(b$column_state$widths)%in%unlist(b$fields)))stop('BRANCH_WIDTH_FIELD')
      if(!any(vapply(s$rows,function(r)ti_equal(r$values[[b$parent_field]],b$member),logical(1))))stop("UNKNOWN_MEMBER")
    }
    if(anyDuplicated(vapply(l$branches,function(b)b$id,character(1))))stop("BRANCH_ID")
    ti_validate_presentation(if(is.null(l$presentation))list() else l$presentation,s)
    ti_validate_pivot(s,l,fingerprints[[match(l$source,ids)]])
    ti_validate_pivot_view(l$pivot_view,l)
    .ti_validate_views(l$views,l,s)
    ti_validate_forms(d,s,l)
    .ti_reuse_put('layout-valid',layout_key,TRUE)
  }
  for(l in c(list(d$layout),d$history,d$future))check_layout(l)
  if(is.null(trusted)) {
    again=lapply(d$sources,.ti_source_fingerprint);meta2=d;meta2$sources=lapply(d$sources,function(s){s$rows=NULL;s})
    if(!identical(validation_key,digest::digest(list(meta2,again),algo="sha256",serialize=TRUE)))stop('INPUT_CHANGED_DURING_VALIDATION')
  }
  .ti_reuse_put('validated',validation_key,TRUE)
  .ti_remember_bound(d,validation_key,fingerprints)
  invisible(d)
}
preview <- function(d,limit=100L) {
  validate(d)
  if(length(limit)!=1L||is.na(limit)||limit<1||limit>10000||limit!=floor(limit))stop("PREVIEW_LIMIT")
  bound=.ti_bound[[data.table::address(d)]]
  plan_key=paste0(bound,":",as.integer(limit))
  cached=.ti_reuse_get('preview',plan_key);if(!is.null(cached))return(cached)
  l=d$layout;s=Filter(function(s)s$id==l$source,d$sources)[[1]]
  if(!is.null(s$remote))return(list(mode='records',remote=TRUE,rows=list(),matched=NULL,shown=0L,truncated=TRUE,qualifications=s$qualifications,message='Use window_fetch with an explicit resolver; no resident data'))
  selected=if(!length(l$filters)) s$rows else Filter(function(r)all(vapply(l$filters,function(p)ti_equal(r$values[[p$field]],p$value),logical(1))),s$rows)
  shown=head(selected,limit)
  out=list(mode=l$mode,grain=s$grain,lineage=s$lineage,qualifications=s$qualifications,coverage=s$coverage,matched=length(selected),shown=length(shown),truncated=length(selected)>limit,rows=shown,groups=list(),pivot=list(),branches=list())
  if(l$mode=="grouped") {
    keys=vapply(shown,function(r)as.character(ti_json(r$values[unlist(l$rows)])),character(1))
    out$groups=lapply(unique(keys),function(k){rr=shown[keys==k];list(members=rr[[1]]$values[unlist(l$rows)],row_ids=lapply(rr,function(r)r$id))})
  }
  if(l$mode=="pivot"&&length(l$pivot_contract)) {
    known=.ti_source_fps[[data.table::address(d)]]
    source_fp=if(is.null(known)) NULL else known[[match(l$source,vapply(d$sources,function(x)x$id,character(1)))]]
    computed=ti_compute_pivot(s,l,selected,limit,source_fp);for(k in names(computed))out[k]=computed[k]
  } else if(l$mode=="pivot") {
    fields=unique(unlist(c(l$rows,l$columns)))
    keys=vapply(selected,function(r)as.character(ti_json(r$values[fields])),character(1))
    if(anyDuplicated(keys))stop("AGGREGATE_REQUIRED: duplicate pivot coordinate; supply authoritative aggregates")
    out$pivot=lapply(shown,function(r)list(coordinates=r$values[fields],values=r$values[unlist(l$values)],row_id=r$id))
  }
  for(b in l$branches) {
    if(!any(vapply(selected,function(r)ti_equal(r$values[[b$parent_field]],b$member),logical(1))))next
    child=Filter(function(s)s$id==b$source,d$sources)[[1]]
    matches=Filter(function(r)ti_equal(r$values[[b$child_field]],b$member),child$rows)
    out$branches[[length(out$branches)+1L]]=list(id=b$id,column_state=if(is.null(b$column_state))list() else b$column_state,source=child$id,grain=child$grain,lineage=child$lineage,qualifications=child$qualifications,coverage=child$coverage,matched=length(matches),truncated=length(matches)>limit,rows=lapply(head(matches,limit),function(r)list(id=r$id,values=r$values[unlist(b$fields)])))
  };out$subtotals=if(is.null(s$subtotals))list() else s$subtotals;out$pinned_rows=if(is.null(l$pinned_rows))list() else l$pinned_rows;if(length(l$presentation))out$presentation=resolve_style(d);result=ti_enrich_plan(d,s,l,out,selected,limit);if(identical(.ti_bound[[data.table::address(d)]],bound)).ti_reuse_put('preview',plan_key,result);result
}
.ti_supplied <- function(keys) {
  parent=parent.frame();built=list()
  for(k in keys) if(!eval(bquote(missing(.(as.name(k)))),parent)) built[k]=list(get(k,envir=parent))
  built
}
command <- function(d,expected_revision,operation_id,changes=NULL,action="set",source,mode,rows,columns,values,filters,detail,controls,branches,parent_field,headers,column_state,window,pinned_rows,presentation,pivot_contract,pivot_view,views) {
  validate(d)
  if(!grepl("^[A-Za-z0-9_-]{1,100}$",operation_id))stop("OPERATION_ID")
  built=.ti_supplied(c("source","mode","rows","columns","values","filters","detail","controls","branches","parent_field","headers","column_state","window","pinned_rows","presentation","pivot_contract","pivot_view","views"))
  if(length(built)&&!missing(changes))stop("CHANGES_OR_FORMALS")
  if(length(built))changes=built
  request=list(expected_revision=expected_revision,action=action,changes=changes)
  trusted=.ti_source_fps[[data.table::address(d)]]
  if(!is.null(d$operations[[operation_id]])) {
    if(!ti_equal(d$operations[[operation_id]]$request,request))stop("IDEMPOTENCY_CONFLICT")
    return(.ti_materialize(d))
  }
  if(expected_revision!=d$revision)stop("STALE_REVISION")
  command_key=.ti_request_key(d,operation_id,request);cached=.ti_reuse_get('command',command_key);if(!is.null(cached))return(cached)
  out=.ti_materialize(d);before=out$layout
  if(action%in%c("undo","redo")) {
    if(!is.null(changes))stop("UNEXPECTED_CHANGES")
    src=if(action=="undo")"history" else "future";dst=if(action=="undo")"future" else "history"
    if(!length(out[[src]]))stop("EMPTY_HISTORY")
    out[[dst]]=append(out[[dst]],list(before));out$layout=tail(out[[src]],1)[[1]];out[[src]]=head(out[[src]],-1)
  } else if(action%in%c("set","unset")) {
    if(!length(changes)||!all(names(changes)%in%names(ti_defaults(""))))stop("LAYOUT_ONLY")
    for(k in names(changes)) {
      if(action=="unset") {
        if(!is.null(changes[[k]])||k=="source")stop("UNSET_REQUIRES_NULL")
        out$layout[k]=ti_defaults(out$layout$source)[k]
      } else out$layout[k]=changes[k]
    }
    out$history=append(out$history,list(before));out$future=list()
  } else stop("UNKNOWN_COMMAND")
  out$revision=out$revision+1L;out$operations[[operation_id]]=list(request=request,revision=out$revision)
  if(out$layout$mode%in%c("hierarchy","property","comparison","sectioned")||any(names(changes)%in%c("parent_field","headers","column_state")))out$version="0.2"
  if(!is.null(trusted)).ti_trust_arm(out,trusted)
  validate(out)
  if(!is.null(trusted)).ti_trust_arm(out,trusted)
  preview(out)
  held=.ti_bound[[data.table::address(out)]];fps=if(!is.null(trusted)) trusted else .ti_source_fps[[data.table::address(out)]]
  out=.ti_materialize(out)
  if(!is.null(held)).ti_remember_bound(out,held,fps)
  if(.ti_row_count(out)<=4000L&&identical(command_key,.ti_request_key(d,operation_id,request))).ti_reuse_put('command',command_key,out)
  out
}
save_document <- function(d,path) {
  validate(d)
  # Conservative R first slice: never replace an existing file with uncertain platform rename semantics.
  if(file.exists(path))stop("DESTINATION_EXISTS: choose a new snapshot path")
  payload=ti_json(d);if(!length(d$operations))payload=sub('"operations":\\[\\]','"operations":{}',payload)
  con=file(path, open="wb");on.exit(close(con), add=TRUE)
  writeLines(enc2utf8(payload), con, sep="\n", useBytes=TRUE);invisible(path)
}
load_document <- function(path) {
  parsed=tryCatch(jsonlite::fromJSON(path,simplifyVector=FALSE), error=function(e) e)
  if(inherits(parsed,"error")) stop(paste0("DOCUMENT_JSON: ", conditionMessage(parsed)), call.=FALSE)
  validate(parsed);parsed
}
construction_defaults <- function() list(
  document=list(id="table", version="0.2", revision=0L, actions=NULL, layout_mode="records"),
  dataset=list(coverage="complete", revision=NULL, scope=NULL),
  style=list(theme="light", variant="auto", density="comfortable", font="system", font_size=14L, accent="teal", grid="horizontal", numeric_alignment="right", units="header", uncertainty="emphasized", context="expanded", title="", subtitle="", rules=list()),
  never_inferred=list("aggregation authority", "missing-data treatment", "rate or ratio method", "grain", "source owner", "units", "qualifications", "suppression"),
  note="Administrative defaults apply when the argument is omitted. A stored value equal to a default does not record whether the caller supplied it. Scientific authority is never inferred."
)
layout_default_status <- function(document) {
  validate(document)
  fresh=ti_defaults(document$layout$source)
  differs=Filter(function(key) !ti_equal(document$layout[[key]], fresh[[key]]), names(fresh))
  list(differs_from_fresh_document=as.list(differs), equal_to_fresh_document=as.list(setdiff(names(fresh), differs)), note=construction_defaults()$note)
}
engine_capabilities <- function()list(exploration=list(discover='exploration_discover',views='exploration_views',plan='view_plan',propose='propose_view',guide='EXPLORATION.md'),runtime_reuse=list(info='runtime_cache_info',clear='clear_runtime_cache',identity='actual schema/source/semantic content; no revision-only trust',guide='REUSE.md'),pivot_computation=list(discover='pivot_discover',measure='pivot_measure',propose='propose_pivot',precision='explicit binary64; supplied exact aggregates'),presentation=list(contract='1',discover='style_options',construct='table_style',propose='propose_style',commit='style_table',rendering='Separate SC adapter; RI retains settings as context'),examples=list(python='python -m tableengine.flagship_examples --output NEW_DIRECTORY',r='system.file("examples/flagships.R", package="TableEngine")',guide='FLAGSHIPS.md'),authoring=as.list(c('recommend','propose','propose_branch','commit_proposal')),version="0.2",package_version="1.1.0",discoverability=list("layout_options","source_field_options","style_options","pivot_discover","exploration_discover","construction_defaults","layout_default_status","field","filter_spec","branch","header","header_group","column_state","sort_key","window_spec","action_spec","subtotal"),structures=c("records","grouped","pivot","hierarchy","property","comparison","sectioned"),navigation=c("member_breakdown","related_detail"),cells=c("typed_scalar","status","link","symbolic_action","validated_editor_contract"),commands=c("set","unset","undo","redo"),delivery=c("bounded_record_windows","latest_response_gate"),execution_status="Executed shared-corpus slice; broader parity not established",ownership=list(core="TableEngine",interactive_ui="ShinyCapabilities",placement_export="ReportIntelligence",calculation="TableEngine explicit pivot reductions; upstream scientific estimates",report_publishing="Deferred. ReportIntelligence is not a TableEngine dependency."),studio=studio_capabilities())
