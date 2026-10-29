# Optional SC-native rendering. No SC code or assets are distributed here.
# Usage: Rscript render-gallery.R AUTHORIZED_SC_ROOT DOCUMENT_JSON SAVE_PATH PORT
args=commandArgs(TRUE);stopifnot(length(args)==4L)
library(tableintelligence)
root=normalizePath(args[[1]],mustWork=TRUE)
entry=file.path(root,'sc-owned-studio','studio.R')
if(!file.exists(entry))stop('SC_ADAPTER_REQUIRED: supply the authorized separate SC bundle')
source(entry)
d=ti_load(args[[2]])
app=ti_studio(d,adapter=function(document,save_path)sc_table_studio(document,save_path,root),save_path=args[[3]])
shiny::runApp(app,host='127.0.0.1',port=as.integer(args[[4]]),launch.browser=FALSE)
