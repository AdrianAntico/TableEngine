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
  if(is.list(x)&&all(c('version','sources','layout','history','future','operations')%in%names(x))&&.ti_row_count(x)>4000L){fast=.ti_json_large(x);if(is.null(fast))fast=.ti_stitch_rows(x,TRUE);if(!is.null(fast))return(fast)}
  if(is.list(x)&&all(c('version','sources','layout','history','future','operations')%in%names(x))&&.ti_row_count(x)<=4000L){json_key=.ti_reuse_key(x);cached=.ti_reuse_get('canonical-document',json_key);if(!is.null(cached))return(cached)}
  text=.ti_finish_json(as.character(jsonlite::toJSON(ti_normalize(x),auto_unbox=TRUE,null="null",na="null",digits=NA)))
  if(!is.null(json_key)).ti_reuse_put('canonical-document',json_key,text)
  text
}
ti_clone <- function(x) jsonlite::fromJSON(ti_json(x), simplifyVector=FALSE)
# JSON clone keeps the installed corpus byte-stable. Above 4,000 rows, copy the rows by serialization and JSON-normalize only the shell.
.ti_isolate <- function(d) {
  # data.table::copy walks list elements and would materialize every row.
  copies=lapply(d$sources,function(s) if(.ti_is_columnar(s$rows)) .Call("te_rows_copy", s$rows) else unserialize(serialize(s$rows, NULL, version=2)))
  # Subsetting drops the receipt class. Replacing `$sources` on the original advances the shared write generation.
  shell=d[names(d)]
  shell$sources=lapply(d$sources,function(s){s$rows=list();s})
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
  list(keys=names(ti_defaults("")),mode=layout$properties$mode$enum,actions=list("set","unset","undo","redo"),properties=layout$properties,persisted_record="changes is the operation record stored by propose and replayed by commit_proposal. A typed argument uses its constructor name. changes stores the layout key.")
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
.ti_column_cell_json <- function(types, raws, reasons) {
  n <- length(types)
  if (is.null(reasons) || length(reasons) != n) reasons <- rep(NA_character_, n)
  raw_missing <- is.na(raws) | types %in% c("missing", "suppressed")
  reason_present <- !is.na(reasons)
  raw_text <- raws
  raw_text[raw_missing | is.na(raw_text)] <- ""
  reason_text <- reasons
  reason_text[!reason_present] <- ""
  raw_json <- ifelse(raw_missing, "null", paste0("\"", .ti_escape_json(raw_text), "\""))
  type_json <- .ti_escape_json(types)
  plain <- paste0("{\"raw\":", raw_json, ",\"type\":\"", type_json, "\"}")
  detailed <- paste0("{\"raw\":", raw_json, ",\"reason\":\"", .ti_escape_json(reason_text), "\",\"type\":\"", type_json, "\"}")
  ifelse(reason_present, detailed, plain)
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
.ti_is_columnar <- function(rows) isTRUE(.Call("te_rows_is", rows))
.ti_settled_chr <- function(x) {
  if(!is.character(x)) return(x)
  settled <- character(length(x))
  if(length(x)) settled[] <- x
  settled
}
.ti_settled_named <- function(x) {
  if(!is.list(x)) return(.ti_settled_chr(x))
  out <- vector("list", length(x))
  if(length(x)) for(i in seq_along(x)) out[[i]] <- .ti_settled_chr(x[[i]])
  nm <- names(x)
  if(!is.null(nm)) {
    fresh <- character(length(nm))
    if(length(fresh)) fresh[] <- nm
    names(out) <- fresh
  }
  out
}
.ti_column_fp <- function(rows) {
  cached=.Call("te_rows_column_fp", rows)
  if(is.character(cached)&&length(cached)==1L&&!is.na(cached)) return(cached)
  v=.Call("te_rows_vectors", rows)
  # digest() serializes GROWABLE. A duplicated copy clears that flag, so hash fresh vectors.
  fp=digest::digest(list(.ti_settled_chr(v$key),.ti_settled_chr(v$fields),.ti_settled_chr(v$id_type),.ti_settled_chr(v$id_raw),.ti_settled_chr(v$id_reason),.ti_settled_named(v$types),.ti_settled_named(v$raws),.ti_settled_named(v$reasons)),algo="xxhash64",serialize=TRUE)
  .Call("te_rows_set_column_fp", rows, fp)
  fp
}
# One C pass. The R paste/gsub encoder allocated a character vector per column.
.ti_encode_column_rows <- function(rows) .Call("te_rows_json_array", rows)
.ti_bare_rows <- function(rows) {
  if(.ti_is_columnar(rows)) {
    if(is.null(attr(rows,"te_rows_json",exact=TRUE))&&is.null(attr(rows,"te_row_fp",exact=TRUE))) return(rows)
    clone=unserialize(serialize(rows, NULL, version=2))
    attr(clone,"te_rows_json")<-NULL
    attr(clone,"te_row_fp")<-NULL
    attr(clone,"te_column_fp")<-NULL
    attr(clone,"te_row_marker")<-NULL
    return(clone)
  }
  if(is.null(attr(rows,"te_rows_json",exact=TRUE))) return(rows)
  attrs=attributes(rows);attrs$te_rows_json=NULL;attrs$te_row_fp=NULL;attrs$te_column_fp=NULL;attrs$te_row_marker=NULL
  attributes(rows)=if(length(attrs)) attrs else NULL
  rows
}
.ti_cached_rows_payload <- function(rows) {
  payload=attr(rows,"te_rows_json",exact=TRUE);fp=attr(rows,"te_row_fp",exact=TRUE)
  if(is.null(payload)||is.null(fp)) return(NULL)
  if(!identical(fp,digest::digest(.ti_bare_rows(rows),algo="xxhash64",serialize=TRUE))) return(NULL)
  payload
}
.ti_row_payload <- function(rows, rebuild=FALSE) {
  if(.ti_is_columnar(rows)) {
    dirty=isTRUE(attr(rows,"te_rows_dirty",exact=TRUE))
    if(dirty&&!rebuild) return(NULL)
    payload=attr(rows,"te_rows_json",exact=TRUE);fp=attr(rows,"te_row_fp",exact=TRUE)
    current=.ti_column_fp(rows)
    if(!dirty&&!is.null(payload)&&identical(fp,current)) return(payload)
    encoded=.ti_encode_column_rows(rows)
    .Call("te_rows_set_cache", rows, encoded, current)
    return(encoded)
  }
  .ti_cached_rows_payload(rows)
}
.ti_stitch_rows <- function(x, rebuild=FALSE) {
  if(isTRUE(rebuild)&&!any(vapply(x$sources,function(s).ti_is_columnar(s$rows),logical(1)))) return(NULL)
  payloads=lapply(x$sources,function(s).ti_row_payload(s$rows, rebuild))
  if(!any(!vapply(payloads,is.null,logical(1)))) return(NULL)
  shell=x[names(x)]
  shell$sources=lapply(seq_along(x$sources),function(i){s=x$sources[[i]];if(!is.null(payloads[[i]]))s$rows=list(sprintf("TIROWS%08dEND",i));s})
  text=.ti_finish_json(as.character(jsonlite::toJSON(ti_normalize(shell),auto_unbox=TRUE,null="null",na="null",digits=NA)))
  for(i in seq_along(payloads)) if(!is.null(payloads[[i]])) {
    needle=paste0('"rows":["',sprintf("TIROWS%08dEND",i),'"]')
    hit=gregexpr(needle,text,fixed=TRUE)[[1]]
    if(length(hit)!=1L||hit[[1]]<1L) return(NULL)
    text=sub(needle,paste0('"rows":[',payloads[[i]],']'),text,fixed=TRUE)
  }
  text
}
.ti_json_large <- function(x) .ti_stitch_rows(x, FALSE)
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
.te_parts <- function(v) {
  if(inherits(v,"integer64")) {
    missing=is.na(v);raw=as.character(v);raw[missing]=NA_character_
    return(list(type=ifelse(missing,"missing","integer"),raw=raw))
  }
  if(is.object(v)) stop("UNSUPPORTED_SCALAR_CLASS")
  if(is.logical(v)) {
    missing=is.na(v);raw=ifelse(v,"true","false");raw[missing]=NA_character_
    return(list(type=ifelse(missing,"missing","boolean"),raw=raw))
  }
  if(is.integer(v)) {
    missing=is.na(v);raw=as.character(v);raw[missing]=NA_character_
    return(list(type=ifelse(missing,"missing","integer"),raw=raw))
  }
  if(is.double(v)) {
    if(any(is.nan(v))||any(is.infinite(v))) stop("NONFINITE")
    missing=is.na(v);raw=sprintf("%.17g",v);raw[missing]=NA_character_
    return(list(type=ifelse(missing,"missing","number"),raw=raw))
  }
  if(is.character(v)) {
    missing=is.na(v)
    return(list(type=ifelse(missing,"missing","string"),raw=v))
  }
  stop("UNSUPPORTED_SCALAR")
}
dataset <- function(data,id,key,grain,lineage,qualifications=list(),coverage="complete",field=list(),revision=NULL,scope=NULL) {
  if (!data.table::is.data.table(data)) stop("DATA_TABLE_REQUIRED")
  if (!key %in% names(data)) stop("KEY_REQUIRED")
  key_column=data[[key]]
  if (!is.object(key_column) || inherits(key_column, "integer64")) {
    if (anyNA(key_column) || anyDuplicated(key_column)) stop("ROW_IDENTITY")
  }
  fields=names(data)
  n=nrow(data)
  # Above the canonical-cache cutoff, columns stay resident. A typed row is built only when an operation asks for one.
  if(n>4000L) {
    parts=lapply(fields,function(f).te_parts(data[[f]]))
    names(parts)=fields
    key_part=parts[[key]]
    rows=.Call("te_rows_create", key, fields, key_part$type, key_part$raw, lapply(parts, `[[`, "type"), lapply(parts, `[[`, "raw"))
  } else {
    columns=lapply(fields,function(f).te_column_cells(data[[f]]))
    rows=vector("list",n);key_at=match(key,fields)
    for(i in seq_len(n)) {
      values=vector("list",length(fields));names(values)=fields
      for(j in seq_along(fields)) values[[j]]=columns[[j]][[i]]
      rows[[i]]=list(id=columns[[key_at]][[i]],values=values)
    }
  }
  out=list(id=id,key=key,grain=as.list(grain),lineage=as.list(lineage),qualifications=as.list(qualifications),coverage=coverage,
       fields=lapply(fields,function(f) {m=field[[f]];if(any(c("id","label")%in%names(m)))stop("FIELD_ID_IMMUTABLE");c(list(id=f,label=f),m)}),
       rows=rows)
  if(!is.null(revision))out$revision=revision
  if(!is.null(scope))out$scope=scope
  # These cells were built from the frame. Later validation reuses this content identity until a row changes.
  ti_validate_annotations(out)
  .ti_reuse_put("source-valid",.ti_source_fingerprint(out),TRUE)
  out
}
ti_defaults <- function(source) list(source=source,mode="records",rows=list(),columns=list(),values=list(),filters=list(),detail=list(),controls=list(),branches=list(),parent_field=NULL,headers=list(),column_state=list(),window=list(),pinned_rows=list(),presentation=list(),pivot_contract=list(),pivot_view=list(),views=list())
document <- function(sources,id="table",action_spec=NULL) {
  layout=ti_defaults(sources[[1]]$id)
  # Empty, not absent: a new document records that no layout key was passed.
  layout$supplied=list()
  d=list(version="0.2",id=id,revision=0L,sources=sources,layout=layout,history=list(),future=list(),operations=setNames(list(),character()))
  if(!is.null(action_spec))d$actions=.te_as_actions(action_spec)
  validate(d)
  # Normalization returns a new list. Stamp that list from its own content.
  out=.ti_materialize(d)
  .ti_drop_receipt(data.table::address(d))
  validate(out)
  out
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
# Shapes the single pass cannot represent return NULL. The resident wrapper then uses the cell walk.
.ti_unusual_cell <- function(cell) {
  if(!is.list(cell)) return(NULL)
  nlen=length(cell)
  if(nlen<2L||nlen>3L) stop("SCHEMA cell", call.=FALSE)
  type=cell[["type"]];raw=cell[["raw"]]
  if(is.null(type)) return(NULL)
  if(!(is.character(type)&&length(type)==1L)) {
    if(!(length(type)==1L&&is.atomic(type))) return(NULL)
    type=as.character(type)
  }
  raw_null=is.null(raw)
  if(!raw_null) {
    if(!(is.character(raw)&&length(raw)==1L)) {
      if(!(length(raw)==1L&&is.atomic(raw))) return(NULL)
      raw=as.character(raw)
    }
  } else raw=NA_character_
  reason=NA_character_;reason_null=TRUE
  if(nlen==3L) {
    reason_v=cell[["reason"]]
    if(!is.null(reason_v)) {
      if(!(is.character(reason_v)&&length(reason_v)==1L)) {
        if(!(length(reason_v)==1L&&is.atomic(reason_v))) return(NULL)
        reason_v=as.character(reason_v)
      }
      reason=reason_v;reason_null=FALSE
    }
  }
  if(raw_null||nlen!=2L||(!is.na(type)&&type%in%c("missing","suppressed"))) {
    nm=names(cell)
    if(is.null(nm)||!all(c("type","raw")%in%nm)||any(!nm%in%c("type","raw","reason"))) stop("SCHEMA cell", call.=FALSE)
  }
  list(type=type, raw=raw, raw_null=raw_null, reason=reason, reason_null=reason_null)
}
.ti_make_tokens <- function(type, raw, raw_null, reason, reason_null) {
  raw_tok=raw;raw_tok[raw_null]=""
  reason_tok=reason;reason_tok[reason_null]=""
  paste(nchar(type),type,nchar(raw_tok),raw_tok,nchar(reason_tok),reason_tok,sep=":")
}
.ti_validate_rows_columnar <- function(s, fs) {
  rows=s$rows;n=length(rows);nfield=length(fs);key=s$key
  if(!is.character(key)||length(key)!=1L||!key%in%fs) stop("ROW_IDENTITY", call.=FALSE)
  id_type=character(n);id_raw=character(n);id_raw_null=logical(n)
  id_reason=rep(NA_character_,n);id_reason_null=rep(TRUE,n)
  f_type=vector("list",nfield);f_raw=vector("list",nfield);f_raw_null=vector("list",nfield)
  f_reason=vector("list",nfield);f_reason_null=vector("list",nfield)
  for(j in seq_len(nfield)) {
    f_type[[j]]=character(n);f_raw[[j]]=character(n);f_raw_null[[j]]=logical(n)
    f_reason[[j]]=rep(NA_character_,n);f_reason_null[[j]]=rep(TRUE,n)
  }
  key_at=match(key,fs)
  for(i in seq_len(n)) {
    r=rows[[i]]
    if(!is.list(r)||is.null(names(r))||length(r)!=2L) stop("ROW_IDENTITY", call.=FALSE)
    ident=r[["id"]];values=r[["values"]]
    if(!is.list(ident)||!is.list(values)||is.null(names(values))||length(values)!=nfield||!all(fs%in%names(values))) stop("ROW_IDENTITY", call.=FALSE)
    type=ident[["type"]];raw=ident[["raw"]];nlen=length(ident)
    if(is.character(type)&&length(type)==1L&&!is.na(type)&&nlen==2L&&is.character(raw)&&length(raw)==1L&&!is.na(raw)) {
      id_type[[i]]=type;id_raw[[i]]=raw
    } else {
      parts=.ti_unusual_cell(ident)
      if(is.null(parts)) stop("columnar shape", call.=FALSE)
      id_type[[i]]=parts$type;id_raw[[i]]=parts$raw;id_raw_null[[i]]=parts$raw_null
      id_reason[[i]]=parts$reason;id_reason_null[[i]]=parts$reason_null
    }
    for(j in seq_len(nfield)) {
      cell=values[[fs[[j]]]]
      type=cell[["type"]];raw=cell[["raw"]];nlen=length(cell)
      if(is.character(type)&&length(type)==1L&&!is.na(type)&&nlen==2L&&is.character(raw)&&length(raw)==1L&&!is.na(raw)) {
        f_type[[j]][[i]]=type;f_raw[[j]][[i]]=raw
      } else {
        parts=.ti_unusual_cell(cell)
        if(is.null(parts)) stop("columnar shape", call.=FALSE)
        f_type[[j]][[i]]=parts$type;f_raw[[j]][[i]]=parts$raw;f_raw_null[[j]][[i]]=parts$raw_null
        f_reason[[j]][[i]]=parts$reason;f_reason_null[[j]][[i]]=parts$reason_null
      }
    }
  }
  if(any(id_type%in%c("missing","suppressed"))) stop("ROW_IDENTITY", call.=FALSE)
  id_token=.ti_make_tokens(id_type,id_raw,id_raw_null,id_reason,id_reason_null)
  key_token=.ti_make_tokens(f_type[[key_at]],f_raw[[key_at]],f_raw_null[[key_at]],f_reason[[key_at]],f_reason_null[[key_at]])
  if(anyDuplicated(id_token)||!identical(id_token,key_token)) stop("ROW_IDENTITY", call.=FALSE)
  .ti_check_typed(id_type,id_raw,id_reason,id_raw_null,id_reason_null)
  for(j in seq_len(nfield)) .ti_check_typed(f_type[[j]],f_raw[[j]],f_reason[[j]],f_raw_null[[j]],f_reason_null[[j]])
  invisible(TRUE)
}
.ti_validate_rows_store <- function(s, fs) {
  if(!.ti_is_columnar(s$rows)) stop("columnar shape", call.=FALSE)
  .Call("te_rows_audit", s$rows, s$key, fs)
  invisible(TRUE)
}
.ti_validate_resident_rows <- function(s, fs) {
  if(!length(s$rows))return(invisible(TRUE))
  if(.ti_is_columnar(s$rows)) {
    flat=tryCatch(.ti_validate_rows_store(s,fs),error=function(e)e)
    if(!inherits(flat,"error")) return(invisible(TRUE))
    if(grepl("SCHEMA cell|ROW_IDENTITY|MISSING_RAW|RAW_TEXT_REQUIRED|INTEGER_RAW|NUMBER_RAW|BOOLEAN_RAW|SUPPRESSION_CONTRACT|UNEXPECTED_REASON",conditionMessage(flat)))stop(conditionMessage(flat),call.=FALSE)
  }
  flat=tryCatch(.ti_validate_rows_columnar(s,fs),error=function(e)e)
  if(inherits(flat,"error")){
    if(grepl("SCHEMA cell|ROW_IDENTITY|MISSING_RAW|RAW_TEXT_REQUIRED|INTEGER_RAW|NUMBER_RAW|BOOLEAN_RAW|SUPPRESSION_CONTRACT|UNEXPECTED_REASON",conditionMessage(flat)))stop(conditionMessage(flat),call.=FALSE)
    return(.ti_validate_rows_slow(s,fs))
  }
  invisible(TRUE)
}
.ti_source_fingerprint <- function(s) {
  rows=if(.ti_is_columnar(s$rows)) .ti_column_fp(s$rows) else .ti_bare_rows(s$rows)
  digest::digest(list(ti_normalize(s[setdiff(names(s),"rows")]),rows),algo="xxhash64",serialize=TRUE)
}
# Root watch and class record the receipt. They are not part of the content digest.
.ti_validation_body <- function(d, fingerprints) {
  meta <- d[names(d)]
  meta$sources <- lapply(d$sources, function(s) { s$rows <- NULL; s })
  list(meta, fingerprints)
}
validate <- function(d,schema=system.file("schema/table.schema.json",package="TableEngine")) {
  if (!nzchar(schema)) stop("INSTALLED_SCHEMA_REQUIRED")
  trusted=.ti_trust_take(d)
  if(!is.null(trusted) && length(trusted)!=length(d$sources)) trusted=NULL
  if(is.null(trusted)) fingerprints=lapply(d$sources,.ti_source_fingerprint) else fingerprints=trusted
  validation_key=digest::digest(.ti_validation_body(d, fingerprints),algo="sha256",serialize=TRUE)
  if(!is.null(.ti_reuse_get('validated',validation_key))){.ti_remember_bound(d,validation_key,fingerprints);return(invisible(d))}
  schema_value=jsonlite::fromJSON(schema,simplifyVector=FALSE)
  shell=d[names(d)];shell$sources=lapply(d$sources,function(s){s$rows=list();s})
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
      if(!.ti_any_equal(s$rows, b$parent_field, b$member))stop("UNKNOWN_MEMBER")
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
    again=lapply(d$sources,.ti_source_fingerprint)
    if(!identical(validation_key,digest::digest(.ti_validation_body(d, again),algo="sha256",serialize=TRUE)))stop('INPUT_CHANGED_DURING_VALIDATION')
  }
  .ti_reuse_put('validated',validation_key,TRUE)
  .ti_remember_bound(d,validation_key,fingerprints)
  invisible(d)
}
.ti_cell_matches <- function(type, raw, reason, want) {
  raw_ok=if(is.null(want$raw)) is.na(raw) else !is.na(raw) & raw==as.character(want$raw)
  type_ok=type==want$type
  reason_ok=if(is.null(want$reason)) is.na(reason) else !is.na(reason) & reason==as.character(want$reason)
  type_ok & raw_ok & reason_ok
}
.ti_any_equal <- function(rows, field, want) {
  if(!.ti_is_columnar(rows)) return(any(vapply(rows, function(r) ti_equal(r$values[[field]], want), logical(1))))
  v=.Call("te_rows_vectors", rows)
  any(.ti_cell_matches(v$types[[field]], v$raws[[field]], v$reasons[[field]], want))
}
.ti_filter_rows <- function(rows, filters) {
  if(!length(filters)) return(rows)
  if(.ti_is_columnar(rows)) {
    v=.Call("te_rows_vectors", rows)
    keep=rep(TRUE, length(rows))
    for(p in filters) keep=keep & .ti_cell_matches(v$types[[p$field]], v$raws[[p$field]], v$reasons[[p$field]], p$value)
    idx=which(keep)
    if(!length(idx)) return(list())
    return(.Call("te_rows_subset", rows, as.integer(idx)))
  }
  Filter(function(r) all(vapply(filters, function(p) ti_equal(r$values[[p$field]], p$value), logical(1))), rows)
}
preview <- function(d,limit=100L) {
  validate(d)
  if(length(limit)!=1L||is.na(limit)||limit<1||limit>10000||limit!=floor(limit))stop("PREVIEW_LIMIT")
  bound_addr=.ti_live_address(d);bound=if(is.null(bound_addr)) NULL else .ti_bound[[bound_addr]]
  plan_key=paste0(bound,":",as.integer(limit))
  cached=.ti_reuse_get('preview',plan_key);if(!is.null(cached))return(cached)
  l=d$layout;s=Filter(function(s)s$id==l$source,d$sources)[[1]]
  if(!is.null(s$remote))return(list(mode='records',remote=TRUE,rows=list(),matched=NULL,shown=0L,truncated=TRUE,qualifications=s$qualifications,message='Use window_fetch with an explicit resolver; no resident data'))
  selected=if(!length(l$filters)) s$rows else .ti_filter_rows(s$rows, l$filters)
  shown=head(selected,limit)
  out=list(mode=l$mode,grain=s$grain,lineage=s$lineage,qualifications=s$qualifications,coverage=s$coverage,matched=length(selected),shown=length(shown),truncated=length(selected)>limit,rows=shown,groups=list(),pivot=list(),branches=list())
  if(l$mode=="grouped") {
    keys=vapply(shown,function(r)as.character(ti_json(r$values[unlist(l$rows)])),character(1))
    out$groups=lapply(unique(keys),function(k){rr=shown[keys==k];list(members=rr[[1]]$values[unlist(l$rows)],row_ids=lapply(rr,function(r)r$id))})
  }
  if(l$mode=="pivot"&&length(l$pivot_contract)) {
    known_addr=.ti_live_address(d);known=if(is.null(known_addr)) NULL else .ti_source_fps[[known_addr]]
    source_fp=if(is.null(known)) NULL else known[[match(l$source,vapply(d$sources,function(x)x$id,character(1)))]]
    computed=ti_compute_pivot(s,l,selected,limit,source_fp);for(k in names(computed))out[k]=computed[k]
  } else if(l$mode=="pivot") {
    fields=unique(unlist(c(l$rows,l$columns)))
    keys=vapply(selected,function(r)as.character(ti_json(r$values[fields])),character(1))
    if(anyDuplicated(keys))stop("AGGREGATE_REQUIRED: duplicate pivot coordinate; supply authoritative aggregates")
    out$pivot=lapply(shown,function(r)list(coordinates=r$values[fields],values=r$values[unlist(l$values)],row_id=r$id))
  }
  for(b in l$branches) {
    if(!.ti_any_equal(selected, b$parent_field, b$member))next
    child=Filter(function(s)s$id==b$source,d$sources)[[1]]
    matches=.ti_filter_rows(child$rows, list(list(field=b$child_field, value=b$member)))
    out$branches[[length(out$branches)+1L]]=list(id=b$id,column_state=if(is.null(b$column_state))list() else b$column_state,source=child$id,grain=child$grain,lineage=child$lineage,qualifications=child$qualifications,coverage=child$coverage,matched=length(matches),truncated=length(matches)>limit,rows=lapply(head(matches,limit),function(r)list(id=r$id,values=r$values[unlist(b$fields)])))
  };out$subtotals=if(is.null(s$subtotals))list() else s$subtotals;out$pinned_rows=if(is.null(l$pinned_rows))list() else l$pinned_rows;if(length(l$presentation))out$presentation=resolve_style(d);result=ti_enrich_plan(d,s,l,out,selected,limit);if(identical(.ti_live_address(d),bound_addr)&&identical(if(is.null(bound_addr)) NULL else .ti_bound[[bound_addr]],bound)).ti_reuse_put('preview',plan_key,result);result
}
.ti_record_supplied <- function(layout, action, keys) {
  have=layout[["supplied"]]
  have=if(is.null(have)) character() else as.character(unlist(have, use.names=FALSE))
  have=if(identical(action,"set")) union(have, keys) else setdiff(have, keys)
  layout$supplied=as.list(sort(unique(have), method="radix"))
  layout
}
.ti_layout_name <- function(formal) switch(formal,filter_spec="filters",branch="branches",window_spec="window",table_style="presentation",header="headers",formal)
.ti_supplied <- function(keys) {
  parent=parent.frame();built=list()
  if ("headers" %in% keys && !eval(bquote(missing(header)), parent) && !eval(bquote(missing(headers)), parent)) stop("HEADER_ARGUMENT", call.=FALSE)
  for(k in keys) if(!eval(bquote(missing(.(as.name(k)))),parent)) {
    name=.ti_layout_name(k)
    built[name]=list(.te_normalize_layout(name, get(k,envir=parent)))
  }
  built
}
command <- function(d,expected_revision,operation_id,changes=NULL,action="set",source,mode,rows,columns,values,filter_spec,detail,controls,branch,parent_field,headers,column_state,window_spec,pinned_rows,table_style,pivot_contract,pivot_view,views,header) {
  validate(d)
  if(!grepl("^[A-Za-z0-9_-]{1,100}$",operation_id))stop("OPERATION_ID")
  built=.ti_supplied(c("source","mode","rows","columns","values","filter_spec","detail","controls","branch","parent_field","headers","column_state","window_spec","pinned_rows","table_style","pivot_contract","pivot_view","views","header"))
  if(length(built)&&!missing(changes))stop("CHANGES_OR_FORMALS")
  if(length(built))changes=built
  request=list(expected_revision=expected_revision,action=action,changes=changes)
  trusted_addr=.ti_live_address(d);trusted=if(is.null(trusted_addr)) NULL else .ti_source_fps[[trusted_addr]]
  if(!is.null(d$operations[[operation_id]])) {
    if(!ti_equal(d$operations[[operation_id]]$request,request))stop("IDEMPOTENCY_CONFLICT")
    out=.ti_materialize(d)
    validate(out)
    return(out)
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
    out$layout=.ti_record_supplied(out$layout, action, names(changes))
    out$history=append(out$history,list(before));out$future=list()
  } else stop("UNKNOWN_COMMAND")
  out$revision=out$revision+1L;out$operations[[operation_id]]=list(request=request,revision=out$revision)
  if(out$layout$mode%in%c("hierarchy","property","comparison","sectioned")||any(names(changes)%in%c("parent_field","headers","column_state")))out$version="0.2"
  if(!is.null(trusted)).ti_trust_arm(out,trusted)
  validate(out)
  if(!is.null(trusted)).ti_trust_arm(out,trusted)
  preview(out)
  out=.ti_materialize(out)
  validate(out)
  if(.ti_row_count(out)<=4000L&&identical(command_key,.ti_request_key(d,operation_id,request))).ti_reuse_put('command',command_key,out)
  out
}
.ti_document_text <- function(d) ti_json(d)
# Windows uses MoveFileExW REPLACE_EXISTING, which does not vacate the destination first.
# Other systems use rename, which replaces in one step. The two-rename fallback remains
# only when the compiled routine is absent.
# Native failure leaves the destination path and its bytes, and creates no .te-backup- file.
# Fallback failure before the first rename does the same. After that rename succeeds, the
# destination path is absent and .te-backup- holds the previous bytes until the second
# rename finishes. A crash in that interval is not possible on the native path.
# tableengine.replace_pause is an internal test probe, unset in ordinary use.
.ti_replace_two_rename <- function(tmp, path) {
  backup=NULL
  parent=dirname(path)
  if(file.exists(path)) {
    backup=tempfile(pattern=".te-backup-", tmpdir=parent)
    if(!file.rename(path, backup)) stop("SAVE_REPLACE", call.=FALSE)
    if(isTRUE(getOption("tableengine.replace_pause"))) {
      options(tableengine.replace_pause=NULL)
      stop("SAVE_INTERRUPTED", call.=FALSE)
    }
  }
  if(!file.rename(tmp, path)) {
    if(!is.null(backup) && !file.rename(backup, path)) stop("SAVE_REPLACE", call.=FALSE)
    stop("SAVE_REPLACE", call.=FALSE)
  }
  if(!is.null(backup) && file.exists(backup)) unlink(backup)
  invisible(path)
}
.ti_replace_file <- function(path, payload) {
  if(dir.exists(path)) stop("SAVE_DIRECTORY", call.=FALSE)
  parent=dirname(path)
  if(!dir.exists(parent)) stop("SAVE_DIRECTORY", call.=FALSE)
  tmp=tempfile(pattern=".te-save-", tmpdir=parent)
  con=file(tmp, open="wb")
  open=TRUE
  wrote=FALSE
  on.exit({
    if(open) { close(con); open <- FALSE }
    if(!wrote && file.exists(tmp)) unlink(tmp)
  }, add=TRUE)
  writeLines(enc2utf8(payload), con, sep="\n", useBytes=TRUE)
  flush(con);close(con);open <- FALSE
  if(is.loaded("te_replace_file", "TableEngine")) {
    if(!isTRUE(.Call("te_replace_file", tmp, path))) stop("SAVE_REPLACE", call.=FALSE)
    wrote=TRUE
    return(invisible(path))
  }
  .ti_replace_two_rename(tmp, path)
  wrote=TRUE
  invisible(path)
}
save_document <- function(d,path) {
  validate(d)
  .ti_replace_file(path, .ti_document_text(d))
  invisible(path)
}
portable_digest <- function(d) {
  validate(d)
  digest::digest(charToRaw(enc2utf8(.ti_document_text(d))), algo="sha256", serialize=FALSE)
}
.ti_stitch_loaded <- function(parsed, stores) {
  if(!is.list(parsed$sources)) return(parsed)
  for(i in seq_along(parsed$sources)) {
    rows=parsed$sources[[i]]$rows
    if(length(rows)==1L && is.character(rows[[1]]) && grepl("^TIROWS[0-9]{8}$", rows[[1]])) {
      k=as.integer(substr(rows[[1]], 7L, 14L))
      if(is.na(k)||k<1L||k>length(stores)) stop("DOCUMENT_JSON: row store", call.=FALSE)
      parsed$sources[[i]]$rows=stores[[k]]
      .Call("te_rows_set_key", parsed$sources[[i]]$rows, parsed$sources[[i]]$key)
    }
  }
  parsed
}
load_document <- function(path) {
  info=file.info(path)
  parsed=NULL
  if(!is.na(info$size) && info$size>8192) {
    text=readChar(path, info$size, useBytes=TRUE)
    Encoding(text)<-"UTF-8"
    extracted=tryCatch(.Call("te_extract_uniform_rows", text), error=function(e) NULL)
    if(is.list(extracted) && is.character(extracted$text) && length(extracted$text)==1L) {
      shell=tryCatch(jsonlite::fromJSON(extracted$text, simplifyVector=FALSE), error=function(e) NULL)
      if(is.list(shell)) parsed=tryCatch(.ti_stitch_loaded(shell, extracted$stores), error=function(e) e)
      if(inherits(parsed,"error")) parsed=NULL
    }
  }
  if(is.null(parsed)) {
    parsed=tryCatch(jsonlite::fromJSON(path,simplifyVector=FALSE), error=function(e) e)
    if(inherits(parsed,"error")) stop(paste0("DOCUMENT_JSON: ", conditionMessage(parsed)), call.=FALSE)
  }
  validate(parsed);parsed
}
construction_defaults <- function() list(
  document=list(id="table", version="0.2", revision=0L, actions=NULL, layout_mode="records"),
  dataset=list(coverage="complete", revision=NULL, scope=NULL),
  style=list(theme="light", variant="auto", density="comfortable", font="system", font_size=14L, accent="teal", grid="horizontal", numeric_alignment="right", units="header", uncertainty="emphasized", context="expanded", title="", subtitle="", rules=list()),
  never_inferred=list("aggregation authority", "missing-data treatment", "rate or ratio method", "grain", "source owner", "units", "qualifications", "suppression"),
  note="Administrative defaults apply when the argument is omitted. Keys stored in layout.presentation were supplied. Absent presentation keys stay at the administrative defaults, and resolve_style fills them. layout.supplied records every layout key passed to command, including a value equal to its administrative default. An empty array means the caller passed none. A document with no layout.supplied field does not record omission. Undo and redo restore the field with the layout. Scientific authority is never inferred."
)
layout_default_status <- function(document) {
  validate(document)
  fresh=ti_defaults(document$layout$source)
  differs=Filter(function(key) !ti_equal(document$layout[[key]], fresh[[key]]), names(fresh))
  explicit=names(document$layout$presentation)
  if(is.null(explicit)) explicit=character()
  recorded=!is.null(document$layout[["supplied"]])
  supplied=if(recorded) as.character(unlist(document$layout$supplied, use.names=FALSE)) else character()
  if(is.null(supplied)) supplied=character()
  list(differs_from_fresh_document=as.list(differs), equal_to_fresh_document=as.list(setdiff(names(fresh), differs)), explicit_presentation=as.list(sort(explicit)), explicit_layout=as.list(sort(supplied, method="radix")), layout_provenance=if(recorded) "recorded" else "absent", note=construction_defaults()$note)
}
engine_capabilities <- function()list(exploration=list(discover='exploration_discover',views='exploration_views',plan='view_plan',propose='propose_view',guide='EXPLORATION.md'),runtime_reuse=list(info='runtime_cache_info',clear='clear_runtime_cache',identity='actual schema/source/semantic content; no revision-only trust',guide='REUSE.md'),pivot_computation=list(discover='pivot_discover',measure='pivot_measure',propose='propose_pivot',precision='explicit binary64; supplied exact aggregates'),presentation=list(contract='1',discover='style_options',construct='table_style',propose='propose_style',commit='style_table',rendering='Standalone HTML from Table(); AG Grid Community renders the table component; document layout.presentation remains the governed style record'),table=list(construct='Table',update='Update',inspect='Inspect',render='Render',save='Save',open='Open',export='Export',themes='theme_names',tokens='theme_tokens',defaults='table_defaults',design='plotengine.designs 1.0',default_theme='nocturne'),examples=list(python='python -m tableengine.flagship_examples --output NEW_DIRECTORY',r='system.file("examples/flagships.R", package="TableEngine")',guide='FLAGSHIPS.md'),authoring=as.list(c('recommend','propose','propose_branch','commit_proposal')),version="0.2",package_version="2.0.0",discoverability=list("layout_options","source_field_options","style_options","pivot_discover","exploration_discover","construction_defaults","layout_default_status","portable_digest","field","filter_spec","branch","header","header_group","column_state","sort_key","window_spec","action_spec","subtotal","Table","Update","Inspect","Render","ThemeParams","ChromeParams","Save","Open","Export","TitleStyleParams","TextStyleParams","ColumnStyleParams","HeaderPathParams","HeaderStyleParams","CellStyleParams","ConditionalStyleParams","FootnoteStyleParams","AnnotationStyleParams","UncertaintyStyleParams","HierarchyStyleParams","InteractionParams","PptxFrameParams","SlideExportParams","SlideTargetParams","AddToSlide","grid_assets","Authoring","theme_names","theme_tokens","table_defaults","authoring_document","replace_authoring","project_authoring","values_digest","table_discover","agent_manifest","explain_agent_error"),structures=c("records","grouped","pivot","hierarchy","property","comparison","sectioned"),navigation=c("member_breakdown","related_detail"),cells=c("typed_scalar","status","link","symbolic_action","validated_editor_contract"),commands=c("set","unset","undo","redo"),delivery=c("bounded_record_windows","latest_response_gate"),execution_status="Executed shared-corpus slice; broader parity not established",ownership=list(core="TableEngine",interactive_ui="ShinyCapabilities",table_component="TableEngine",placement_export="ReportIntelligence",calculation="TableEngine explicit pivot reductions; upstream scientific estimates",report_publishing="Deferred. ReportIntelligence is not a TableEngine dependency."),studio=studio_capabilities())
