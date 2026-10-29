args=commandArgs(TRUE);root=args[[1]];.libPaths(c(file.path(root,'r-library'),.libPaths()));library(tableintelligence)
d=ti_load(file.path(root,'test-output','r-scientific.json'));source(file.path(root,'sc-owned-studio/studio.R'))
shiny::runApp(sc_table_studio(d,file.path(root,'test-output','scientific-design.json'),root),host='127.0.0.1',port=as.integer(args[[2]]),launch.browser=FALSE)
