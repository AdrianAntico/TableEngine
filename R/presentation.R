# Named presentation contracts; no scientific calculation or UI ownership.
style_options=function()jsonlite::fromJSON(system.file('presentation.json',package='TableEngine'),simplifyVector=FALSE)
table_style=function(theme='light',variant='auto',density='comfortable',font='system',font_size=14L,accent='teal',grid='horizontal',numeric_alignment='right',units='header',uncertainty='emphasized',context='expanded',title='',subtitle='',cell_style=list()){
 value=list(theme=theme,variant=variant,density=density,font=font,font_size=font_size,accent=accent,grid=grid,numeric_alignment=numeric_alignment,units=units,uncertainty=uncertainty,context=context,title=title,subtitle=subtitle,rules=cell_style);ti_validate_presentation(value);ti_clone(value)
}
.te_fresh_style=function() table_style()
cell_style=function(field,equals,tone='highlight',label){value=list(field=field,equals=equals,tone=tone,label=label);ti_validate_presentation(list(rules=list(value)));ti_clone(value)}
ti_validate_presentation=function(value,source=NULL){
 ti_schema_validate(value,style_options()$schema)
 if(!is.null(source)&&!all(vapply(value$rules,function(r)r$field,character(1))%in%vapply(source$fields,function(f)f$id,character(1))))stop('STYLE_FIELD')
 for(rule in value$rules)ti_validate_cell(rule$equals)
 invisible(TRUE)
}
resolve_style=function(document){
 value=table_style();for(k in names(document$layout$presentation))value[k]=document$layout$presentation[k]
 if(value$variant=='auto'){
  s=Filter(function(s)s$id==document$layout$source,document$sources)[[1]]
  value$variant=if(any(vapply(s$fields,function(f)!is.null(f$uncertainty),logical(1)))||document$layout$mode%in%c('property','comparison'))'scientific' else if(document$layout$mode%in%c('hierarchy','grouped','pivot','sectioned'))'exploration' else 'ledger'
 };ti_clone(value)
}
propose_style=function(document,expected_revision,operation_id,table_style=NULL,theme=NULL,variant=NULL,density=NULL,font=NULL,font_size=NULL,accent=NULL,grid=NULL,numeric_alignment=NULL,units=NULL,uncertainty=NULL,context=NULL,title=NULL,subtitle=NULL,cell_style=NULL){
 validate(document)
 base=if(is.null(table_style)) document$layout$presentation else table_style
 if(is.null(base)) base=list()
 value=ti_clone(base)
 changes=list(theme=theme,variant=variant,density=density,font=font,font_size=font_size,accent=accent,grid=grid,numeric_alignment=numeric_alignment,units=units,uncertainty=uncertainty,context=context,title=title,subtitle=subtitle,rules=cell_style)
 for(k in names(changes)) if(!is.null(changes[[k]])) value[k]=changes[k]
 resolved=.te_fresh_style();for(k in names(value)) resolved[k]=value[k]
 ti_validate_presentation(resolved)
 propose(document,expected_revision,operation_id,list(presentation=value))
}
style_table=function(document,expected_revision,operation_id,table_style=NULL,theme=NULL,variant=NULL,density=NULL,font=NULL,font_size=NULL,accent=NULL,grid=NULL,numeric_alignment=NULL,units=NULL,uncertainty=NULL,context=NULL,title=NULL,subtitle=NULL,cell_style=NULL)commit_proposal(document,propose_style(document,expected_revision,operation_id,table_style,theme,variant,density,font,font_size,accent,grid,numeric_alignment,units,uncertainty,context,title,subtitle,cell_style))
