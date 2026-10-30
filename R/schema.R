# Validator for the exact portable schema vocabulary shipped by this package.
# This is not a general JSON Schema implementation. Unknown keywords refuse.
.ti_schema_validate_uncached <- function(value,schema,path="$",depth=0L) {
  if(depth>100L)stop("SCHEMA_DEPTH")
  allowed=c("$schema","type","properties","required","additionalProperties","items","minItems","uniqueItems","pattern","enum","const","minimum","maximum","minLength")
  if(!all(names(schema)%in%allowed))stop("UNSUPPORTED_SCHEMA_KEYWORD")
  fail=function(reason)stop(paste("SCHEMA",path,reason),call.=FALSE)
  scalar=function(x)length(x)==1L&&!is.list(x)&&!is.na(x)
  istype=function(t)switch(t,
    object=is.list(value)&&(!length(value)||!is.null(names(value))),
    array=is.list(value)&&(is.null(names(value))||!length(value)),
    string=is.character(value)&&scalar(value),
    integer=is.numeric(value)&&scalar(value)&&is.finite(value)&&value==floor(value),
    number=is.numeric(value)&&scalar(value)&&is.finite(value),
    boolean=is.logical(value)&&scalar(value),
    null=is.null(value),FALSE)
  if(!is.null(schema$type)&&!any(vapply(as.list(schema$type),istype,logical(1))))fail("type")
  if("const"%in%names(schema)&&!ti_equal(value,schema$const))fail("const")
  if(!is.null(schema$enum)&&!any(vapply(schema$enum,function(x)ti_equal(value,x),logical(1))))fail("enum")
  if(!is.null(schema$minimum)&&value<schema$minimum)fail("minimum")
  if(!is.null(schema$maximum)&&value>schema$maximum)fail("maximum")
  if(!is.null(schema$minLength)&&nchar(value,type='chars')<schema$minLength)fail("minLength")
  if(!is.null(schema$pattern)&&!grepl(schema$pattern,value,perl=TRUE))fail("pattern")
  if(identical(schema$type,"object")) {
    if(anyDuplicated(names(value)))fail("duplicate property")
    if(!all(unlist(schema$required)%in%names(value)))fail("required")
    for(k in names(value)) {
      if(k%in%names(schema$properties))ti_schema_validate(value[[k]],schema$properties[[k]],paste0(path,".",k),depth+1L)
      else if(identical(schema$additionalProperties,FALSE))fail(paste("unknown property",k))
      else if(is.list(schema$additionalProperties))ti_schema_validate(value[[k]],schema$additionalProperties,paste0(path,".",k),depth+1L)
    }
  }
  if(identical(schema$type,"array")) {
    if(!is.null(schema$minItems)&&length(value)<schema$minItems)fail("minItems")
    if(isTRUE(schema$uniqueItems)&&anyDuplicated(vapply(value,function(x)as.character(ti_json(x)),character(1))))fail("uniqueItems")
    if(!is.null(schema$items))for(i in seq_along(value))ti_schema_validate(value[[i]],schema$items,paste0(path,"[",i,"]"),depth+1L)
  }
  invisible(TRUE)
}

# Only complete, successful schema checks are reusable. Errors are never cached.
ti_schema_validate <- function(value,schema,path='$',depth=0L) {
 if(depth>1L)return(.ti_schema_validate_uncached(value,schema,path,depth))
 key=.ti_reuse_key(list(value,schema,depth))
 if(!is.null(.ti_reuse_get('schema-section',key)))return(invisible(TRUE))
 .ti_schema_validate_uncached(value,schema,path,depth)
 .ti_reuse_put('schema-section',key,TRUE);invisible(TRUE)
}
