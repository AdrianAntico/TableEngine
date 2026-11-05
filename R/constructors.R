# Typed configuration objects. They compile into the existing TableSpec records.
.te_id <- function(value, code) {
  if(!is.character(value)||length(value)!=1L||is.na(value)||!grepl("^[A-Za-z_][A-Za-z0-9_-]*$",value))stop(code)
  value
}
.te_names <- function(values, code) {
  values=unlist(values,use.names=FALSE)
  if(!length(values)||!is.character(values)||anyNA(values)||anyDuplicated(values))stop(code)
  unname(vapply(values,.te_id,character(1),code,USE.NAMES=FALSE))
}
.te_cell_value <- function(value) {
  if(is.list(value)&&!is.null(value$type)&&("raw"%in%names(value)))return(value)
  cell(value)
}
.te_omit <- function(result) result[!vapply(result,is.null,logical(1))]

field <- function(unit=NULL,uncertainty=NULL,qualifications=NULL,format=NULL,definition=NULL,cell_kind=NULL,cell_action=NULL,href_field=NULL) {
  if(!is.null(format)&&!format%in%c("raw","number","percent"))stop("FIELD_FORMAT")
  if(!is.null(qualifications))qualifications=as.list(qualifications)
  cell_contract=NULL
  if(!is.null(cell_kind)||!is.null(cell_action)||!is.null(href_field)){
    if(is.null(cell_kind)||!cell_kind%in%c("scalar","status","link","action","editor"))stop("CELL_KIND")
    cell_contract=list(kind=cell_kind)
    if(!is.null(cell_action))cell_contract$action=.te_id(cell_action,"CELL_ACTION")
    if(!is.null(href_field))cell_contract$href_field=.te_id(href_field,"LINK_FIELD")
  }
  .te_omit(list(unit=unit,uncertainty=uncertainty,qualifications=qualifications,format=format,definition=definition,cell=cell_contract))
}

filter_spec <- function(field,value) list(field=.te_id(field,"FILTER_FIELD"),value=.te_cell_value(value))

branch <- function(id,source,parent_field,member,child_field,fields,column_state=NULL) {
  result=list(id=.te_id(id,"BRANCH_ID"),source=.te_id(source,"BRANCH_SOURCE"),parent_field=.te_id(parent_field,"BRANCH_SOURCE"),member=.te_cell_value(member),child_field=.te_id(child_field,"CHILD_SCHEMA"),fields=as.list(.te_names(fields,"CHILD_SCHEMA")))
  if(!is.null(column_state))result$column_state=column_state
  result
}

header <- function(id,label,fields) {
  if(!is.character(label)||length(label)!=1L||!nzchar(label))stop("HEADER_SHAPE")
  list(id=.te_id(id,"HEADER_ID"),label=label,fields=as.list(.te_names(fields,"HEADER_FIELD")))
}

header_group <- function(id,label,children) {
  if(!is.character(label)||length(label)!=1L||!nzchar(label)||!is.list(children)||!length(children))stop("HEADER_SHAPE")
  for(child in children)if(is.null(child$id)||is.null(child$label)||(is.null(child$fields)==is.null(child$children)))stop("HEADER_SHAPE")
  list(id=.te_id(id,"HEADER_ID"),label=label,children=children)
}

column_state <- function(order=NULL,pinned=NULL,widths=NULL,formats=NULL) {
  result=list()
  if(!is.null(order))result$order=as.list(.te_names(order,"COLUMN_ORDER"))
  if(!is.null(pinned))result$pinned=if(length(pinned))as.list(.te_names(pinned,"COLUMN_PIN")) else list()
  if(!is.null(widths)){
    if(!is.list(widths)||!length(widths)||is.null(names(widths)))stop("COLUMN_WIDTH")
    for(name in names(widths)){ .te_id(name,"COLUMN_WIDTH");width=widths[[name]];if(!is.numeric(width)||length(width)!=1L||width<40||width!=floor(width))stop("COLUMN_WIDTH") }
    result$widths=widths
  }
  if(!is.null(formats)){
    if(!is.list(formats)||is.null(names(formats)))stop("COLUMN_FORMAT")
    for(name in names(formats)){ .te_id(name,"COLUMN_FORMAT");if(!formats[[name]]%in%c("raw","number","percent"))stop("COLUMN_FORMAT") }
    result$formats=formats
  }
  result
}

sort_key <- function(field,descending=FALSE) {
  if(!is.logical(descending)||length(descending)!=1L||is.na(descending))stop("ORDER")
  list(field=.te_id(field,"ORDER"),descending=descending)
}

window_spec <- function(limit=NULL,columns=NULL,sort_key=NULL) {
  result=list()
  if(!is.null(limit)){ if(!is.numeric(limit)||length(limit)!=1L||limit<1||limit>10000||limit!=floor(limit))stop("WINDOW_BOUND");result$limit=as.integer(limit) }
  if(!is.null(columns))result$columns=as.list(.te_names(columns,"PROJECTION"))
  if(!is.null(sort_key)){
    if(!is.list(sort_key))stop("ORDER")
    for(item in sort_key)if(is.null(item$field)||is.null(item$descending)||!is.logical(item$descending))stop("ORDER")
    result$order=lapply(sort_key,function(item)list(field=.te_id(item$field,"ORDER"),descending=item$descending))
  }
  result
}

action_spec <- function(id,kind,field=NULL,value_type=NULL,nullable=NULL,choices=NULL,minimum=NULL,maximum=NULL) {
  if(!kind%in%c("read","edit"))stop("ACTION_KIND")
  result=list(id=.te_id(id,"ACTION_ID"),kind=kind)
  if(!is.null(field))result$field=.te_id(field,"EDIT_BINDING")
  if(!is.null(value_type)){ if(!value_type%in%c("string","integer","number","decimal","boolean"))stop("ACTION_VALUE");result$value_type=value_type }
  if(!is.null(nullable)){ if(!is.logical(nullable)||length(nullable)!=1L)stop("ACTION_VALUE");result$nullable=nullable }
  if(!is.null(choices))result$choices=as.list(choices)
  if(!is.null(minimum))result$minimum=minimum
  if(!is.null(maximum))result$maximum=maximum
  if((!is.null(minimum)||!is.null(maximum))&&!identical(value_type,"number"))stop("BOUND_TYPE")
  if(identical(kind,"edit")&&(is.null(field)||is.null(value_type)||is.null(nullable)))stop("EDIT_CONTRACT")
  result
}

subtotal <- function(label,values,id,authority,scope,qualifications) {
  if(!is.character(label)||length(label)!=1L||!nzchar(label)||!is.character(authority)||!nzchar(authority)||!is.character(scope)||!nzchar(scope))stop("SUBTOTAL_CONTRACT")
  if(!is.list(values)||!length(values)||is.null(names(values)))stop("SUBTOTAL_CONTRACT")
  qualifications=as.list(qualifications)
  encoded=lapply(values,function(v).te_cell_value(v))
  list(id=.te_id(id,"SUBTOTAL_CONTRACT"),label=label,authority=authority,scope=scope,qualifications=qualifications,values=encoded)
}
