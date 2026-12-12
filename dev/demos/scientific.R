args=commandArgs(TRUE);root=args[[1]];.libPaths(c(file.path(root,'r-library'),.libPaths()));library(TableEngine)
d=load_document(file.path(root,'test-output','r-scientific.json'));source(file.path(root,'pivot-host.R'))
measures=d$layout$pivot_contract$measures
catalog=setNames(measures,vapply(measures,function(m)m$field,character(1)))
src=Filter(function(s)s$id==d$layout$source,d$sources)[[1]]
dimensions=setdiff(vapply(src$fields,function(f)f$id,character(1)),unlist(d$layout$values))
shiny::runApp(sc_pivot_studio(d,file.path(root,'test-output','scientific-design.json'),root,dimensions,catalog),host='127.0.0.1',port=as.integer(args[[2]]),launch.browser=FALSE)
