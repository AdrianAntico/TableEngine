library(TableEngine)
source(system.file('examples','gallery.R',package='TableEngine'))
run_presentation=function(output){
 if(file.exists(output))stop('OUTPUT_EXISTS')
 dir.create(output,recursive=TRUE)
 run_gallery(file.path(output,'gallery'))
 titles=c(hierarchy='Regional scenario exploration',pivot='Scenario matrix',scientific='Scientific comparison',`agent-saved`='Human and agent continuation')
 for(name in names(titles)){
  document=load_document(file.path(output,'gallery',paste0(name,'.json')))
  for(theme in c('light','dark')){
   styled=style_table(
    document=document,
    expected_revision=document$revision,
    operation_id=paste0('presentation-',theme),
    theme=theme,
    title=unname(titles[[name]]),
    subtitle='Supplied values and scientific context; no aggregation performed',
    density='comfortable',
    accent='teal'
   )
   stopifnot(identical(styled$sources,document$sources))
   path=file.path(output,paste0(name,'-',theme,'.json'))
   save_document(styled,path)
   stopifnot(identical(load_document(path),styled))
  }
 }
 invisible(output)
}
