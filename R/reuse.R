.ti_reuse <- new.env(parent=emptyenv())
.ti_bound <- new.env(parent=emptyenv())
.ti_source_fps <- new.env(parent=emptyenv())
.ti_receipt_gen <- new.env(parent=emptyenv())
.ti_gen <- new.env(parent=emptyenv())
.ti_state <- new.env(parent=emptyenv())
.ti_state$order <- character()
.ti_identity_max_entries <- 64L
.ti_identity_max_bytes <- 256L * 1024L
.ti_trust <- new.env(parent=emptyenv())
.ti_watch_gen <- function(watch) {
  if(is.null(watch) || !exists(watch, envir=.ti_gen, inherits=FALSE)) 0L else .ti_gen[[watch]]
}
.ti_note_write <- function(x) {
  watch <- attr(x, "te.watch", exact=TRUE)
  if(is.null(watch)) return(invisible(NULL))
  .ti_gen[[watch]] <- .ti_watch_gen(watch) + 1L
  invisible(NULL)
}
# A nested replacement still calls the outer `$<-` / `[[<-` / `[<-`.
`$<-.te_node` <- function(x, name, value) { .ti_note_write(x); NextMethod() }
`[[<-.te_node` <- function(x, ..., value) { .ti_note_write(x); NextMethod() }
`[<-.te_node` <- function(x, ..., value) { .ti_note_write(x); NextMethod() }
.ti_drop_receipt <- function(addr) {
  .ti_state$order <- .ti_state$order[.ti_state$order != addr]
  watch <- if(exists(addr, envir=.ti_bound, inherits=FALSE)) .ti_bound[[addr]] else NULL
  if(exists(addr, envir=.ti_bound, inherits=FALSE)) rm(list=addr, envir=.ti_bound)
  if(exists(addr, envir=.ti_source_fps, inherits=FALSE)) rm(list=addr, envir=.ti_source_fps)
  if(exists(addr, envir=.ti_receipt_gen, inherits=FALSE)) rm(list=addr, envir=.ti_receipt_gen)
  if(!is.null(watch) && exists(watch, envir=.ti_gen, inherits=FALSE)) rm(list=watch, envir=.ti_gen)
}
.ti_identity_bytes <- function() {
  total <- 0
  for(addr in .ti_state$order) {
    key <- .ti_bound[[addr]]
    if(is.character(key)) total <- total + sum(nchar(key, type="bytes", keepNA=FALSE))
    fps <- if(exists(addr, envir=.ti_source_fps, inherits=FALSE)) .ti_source_fps[[addr]] else NULL
    if(is.list(fps)) for(item in fps) if(is.character(item)) total <- total + sum(nchar(item, type="bytes", keepNA=FALSE))
  }
  total
}
.ti_evict_receipts <- function() {
  while(length(.ti_state$order) && (length(.ti_state$order) > .ti_identity_max_entries || .ti_identity_bytes() > .ti_identity_max_bytes)) {
    .ti_drop_receipt(.ti_state$order[[1L]])
  }
}
.ti_remember_bound <- function(d, validation_key, source_fps=NULL) {
  if(!is.list(d)) return(invisible(NULL))
  # The watch is the content key. Root attributes are excluded from the validation digest.
  data.table::setattr(d, "te.watch", validation_key)
  data.table::setattr(d, "class", "te_node")
  addr <- data.table::address(d)
  .ti_state$order <- c(.ti_state$order[.ti_state$order != addr], addr)
  .ti_bound[[addr]] <- validation_key
  if(!is.null(source_fps)) .ti_source_fps[[addr]] <- source_fps
  .ti_receipt_gen[[addr]] <- .ti_watch_gen(validation_key)
  .ti_evict_receipts()
  invisible(NULL)
}
# Address reuse cannot satisfy a hit: the content watch and its write generation must match.
.ti_live_address <- function(d) {
  if(!is.list(d)) return(NULL)
  addr <- data.table::address(d)
  if(!exists(addr, envir=.ti_bound, inherits=FALSE)) return(NULL)
  watch <- attr(d, "te.watch", exact=TRUE)
  if(!identical(watch, .ti_bound[[addr]]) || !identical(.ti_watch_gen(watch), .ti_receipt_gen[[addr]])) {
    .ti_drop_receipt(addr)
    return(NULL)
  }
  .ti_state$order <- c(.ti_state$order[.ti_state$order != addr], addr)
  addr
}
# One-shot proof for a clone still referenced by the caller. It does not retain the document.
.ti_trust_arm <- function(d, source_fps) {
  .ti_trust$addr <- data.table::address(d)
  .ti_trust$watch <- attr(d, "te.watch", exact=TRUE)
  .ti_trust$gen <- .ti_watch_gen(.ti_trust$watch)
  .ti_trust$fps <- source_fps
}
.ti_trust_take <- function(d) {
  fps <- NULL
  if(!is.null(.ti_trust$fps) && identical(.ti_trust$addr, data.table::address(d)) &&
     identical(.ti_trust$watch, attr(d, "te.watch", exact=TRUE)) &&
     identical(.ti_trust$gen, .ti_watch_gen(.ti_trust$watch))) fps <- .ti_trust$fps
  .ti_trust$addr <- NULL
  .ti_trust$watch <- NULL
  .ti_trust$gen <- NULL
  .ti_trust$fps <- NULL
  fps
}
.ti_reuse$entries=list();.ti_reuse$bytes=0;.ti_reuse$stats=c(hits=0,misses=0,stores=0,evictions=0)
.ti_reuse_key <- function(value) digest::digest(serialize(value,NULL,version=2),algo='sha256',serialize=FALSE)
.ti_reuse_get <- function(kind,key) {
 k=paste(kind,key,sep=':');v=.ti_reuse$entries[[k]]
 if(is.null(v)){.ti_reuse$stats['misses']=.ti_reuse$stats['misses']+1;return(NULL)}
 .ti_reuse$stats['hits']=.ti_reuse$stats['hits']+1
 .ti_reuse$entries[[k]]=NULL;.ti_reuse$entries[[k]]=v
 unserialize(v)
}
.ti_reuse_put <- function(kind,key,value) {
 k=paste(kind,key,sep=':');v=serialize(value,NULL,version=2);n=length(v)
 if(n>32*1024*1024)return(invisible(NULL))
 old=.ti_reuse$entries[[k]];if(!is.null(old)){.ti_reuse$bytes=.ti_reuse$bytes-length(old);.ti_reuse$entries[[k]]=NULL}
 while(length(.ti_reuse$entries)&&(.ti_reuse$bytes+n>32*1024*1024||length(.ti_reuse$entries)>=128)){
  .ti_reuse$bytes=.ti_reuse$bytes-length(.ti_reuse$entries[[1]]);.ti_reuse$entries=.ti_reuse$entries[-1];.ti_reuse$stats['evictions']=.ti_reuse$stats['evictions']+1
 }
 .ti_reuse$entries[[k]]=v;.ti_reuse$bytes=.ti_reuse$bytes+n;.ti_reuse$stats['stores']=.ti_reuse$stats['stores']+1
 invisible(NULL)
}
clear_runtime_cache <- function(){
  .ti_reuse$entries=list();.ti_reuse$bytes=0;.ti_reuse$stats[]=0
  rm(list=ls(.ti_bound), envir=.ti_bound)
  rm(list=ls(.ti_source_fps), envir=.ti_source_fps)
  rm(list=ls(.ti_receipt_gen), envir=.ti_receipt_gen)
  rm(list=ls(.ti_gen), envir=.ti_gen)
  .ti_state$order <- character()
  .ti_trust$addr <- NULL
  .ti_trust$watch <- NULL
  .ti_trust$gen <- NULL
  .ti_trust$fps <- NULL
  invisible(NULL)
}
runtime_cache_info <- function()c(as.list(.ti_reuse$stats),list(entries=length(.ti_reuse$entries),bytes=.ti_reuse$bytes,max_entries=128,max_bytes=32*1024*1024,identity_entries=length(.ti_state$order),identity_bytes=.ti_identity_bytes(),identity_max_entries=.ti_identity_max_entries,identity_max_bytes=.ti_identity_max_bytes))

# Portable proposals reorder named fields and JSON normalizes integer storage.
# Normalize request identity only; preserve every original request/data value.
.ti_request_key <- function(d,operation_id,request) {
 normalize=function(x){
  if(is.list(x)){if(!is.null(names(x)))x=x[order(names(x),method='radix')];return(lapply(x,normalize))}
  if(is.integer(x)&&!is.object(x)){a=attributes(x);x=as.double(x);attributes(x)=a}
  x
 }
 # Resident sources above the command-cache limit are already identified by the validation key.
 if(.ti_row_count(d)>4000L) {
  base_addr=.ti_live_address(d)
  base=if(is.null(base_addr)) NULL else .ti_bound[[base_addr]]
  if(is.null(base)) base=digest::digest(list(lapply(d$sources,.ti_source_fingerprint),d$id,d$revision,d$layout,d$history,d$future,d$operations),algo="sha256",serialize=TRUE)
  return(digest::digest(list(base,operation_id,normalize(request)),algo="sha256",serialize=TRUE))
 }
 digest::digest(list(lapply(d$sources,.ti_source_fingerprint),d$id,d$revision,d$layout,d$history,d$future,d$operations,operation_id,normalize(request)),algo="sha256",serialize=TRUE)
}
