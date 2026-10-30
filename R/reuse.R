.ti_reuse <- new.env(parent=emptyenv())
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
ti_clear_runtime_cache <- function(){.ti_reuse$entries=list();.ti_reuse$bytes=0;.ti_reuse$stats[]=0;invisible(NULL)}
ti_runtime_cache_info <- function()c(as.list(.ti_reuse$stats),list(entries=length(.ti_reuse$entries),bytes=.ti_reuse$bytes,max_entries=128,max_bytes=32*1024*1024))

# Portable proposals reorder named fields and JSON normalizes integer storage.
# Normalize request identity only; preserve every original request/data value.
.ti_request_key <- function(d,operation_id,request) {
 normalize=function(x){
  if(is.list(x)){if(!is.null(names(x)))x=x[order(names(x),method='radix')];return(lapply(x,normalize))}
  if(is.integer(x)&&!is.object(x)){a=attributes(x);x=as.double(x);attributes(x)=a}
  x
 }
 .ti_reuse_key(list(d,operation_id,normalize(request)))
}
