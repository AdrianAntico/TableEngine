library(tableintelligence)
source(system.file('examples','gallery.R',package='tableintelligence'))
run_presentation=function(output){
 if(file.exists(output))stop('OUTPUT_EXISTS')
 dir.create(output,recursive=TRUE)
 run_gallery(file.path(output,'gallery'))
 titles=c(hierarchy='Regional scenario exploration',pivot='Scenario matrix',scientific='Scientific comparison',`agent-saved`='Human and agent continuation')
 for(name in names(titles)){
  document=ti_load(file.path(output,'gallery',paste0(name,'.json')))
  for(theme in c('light','dark')){
   styled=ti_style_table(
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
   ti_save(styled,path)
   stopifnot(identical(ti_load(path),styled))
  }
 }
 invisible(output)
}
