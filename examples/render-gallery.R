# Optional SC-native rendering. No SC code or assets are distributed here.
# Usage: Rscript render-gallery.R AUTHORIZED_SC_ROOT DOCUMENT_JSON SAVE_PATH PORT
args=commandArgs(TRUE);stopifnot(length(args)==4L)
library(TableEngine)
root=normalizePath(args[[1]],mustWork=TRUE)
entry=file.path(root,'pivot-host.R')
if(!file.exists(entry))stop('SC_ADAPTER_REQUIRED: supply the authorized separate SC bundle')
source(entry)
d=load_document(args[[2]])
app=studio(d,adapter=function(document,save_path){
  measures=document$layout$pivot_contract$measures
  catalog=setNames(measures,vapply(measures,function(m)m$field,character(1)))
  src=Filter(function(s)s$id==document$layout$source,document$sources)[[1]]
  dimensions=setdiff(vapply(src$fields,function(f)f$id,character(1)),unlist(document$layout$values))
  sc_pivot_studio(document,save_path,root,dimensions,catalog)
},save_path=args[[3]])
shiny::runApp(app,host='127.0.0.1',port=as.integer(args[[4]]),launch.browser=FALSE)
