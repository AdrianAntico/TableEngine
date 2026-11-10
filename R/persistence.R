# Portable documents are untrusted inputs. Validate before restoration, theme
# resolution or construction; reuse the ordinary public parameter validators.
.te_saved_object <- function(x) {
  if (!is.list(x) || is.null(names(x)) || anyDuplicated(names(x))) stop("TABLE_CONTRACT: expected unique object keys", call.=FALSE)
  invisible(x)
}
.te_saved_unique <- function(x) {
  if (is.list(x)) {
    if (!is.null(names(x)) && anyDuplicated(names(x))) stop("TABLE_JSON: duplicate object key", call.=FALSE)
    for (v in x) .te_saved_unique(v)
  }
  invisible(x)
}
.te_saved_call <- function(name, x) {
  .te_saved_object(x)
  fun <- get(name, envir=asNamespace("TableEngine"), inherits=FALSE)
  for (key in names(x)) {
    vector <- (name=="ChromeParams" && key=="palette") || (name=="ConditionalStyleParams" && key=="value" && identical(x$comparison,"between")) || (name=="HeaderPathParams" && key=="level")
    if (is.list(x[[key]]) && !vector) stop("TABLE_CONTRACT: stored presentation property must be scalar",call.=FALSE)
  }
  if (length(setdiff(names(x), names(formals(fun))))) stop("TABLE_CONTRACT: unknown presentation property", call.=FALSE)
  for (key in names(x)) if (is.list(x[[key]]) && is.null(names(x[[key]])) && length(x[[key]]) && all(vapply(x[[key]], function(v) !is.null(v) && is.atomic(v) && length(v)==1L, logical(1)))) x[[key]] <- unlist(x[[key]], use.names=FALSE)
  do.call(fun, x)
}
.te_saved_column <- function(x) {
  .te_saved_object(x)
  path <- x$header_path
  x$header_path <- NULL
  .te_saved_call("ColumnStyleParams", x)
  if (!is.null(path)) HeaderPathParams(x$column, unlist(path, use.names=FALSE))
  invisible(NULL)
}
.te_saved_theme <- function(x) {
  .te_saved_object(x)
  if (!setequal(names(x), c("constructor","name","extends","styles")) || !identical(x$constructor,"ThemeParams") || !is.character(x$name) || length(x$name)!=1L || !nzchar(x$name) || (!is.null(x$extends) && (!is.character(x$extends) || length(x$extends)!=1L))) stop("TABLE_CONTRACT: theme", call.=FALSE)
  .te_entry(if (is.null(x$extends)) x$name else x$extends)
  if (!is.list(x$styles) || !is.null(names(x$styles))) stop("STYLE_OBJECT", call.=FALSE)
  for (style in x$styles) {
    .te_saved_object(style)
    name <- style$constructor
    if (name %in% c("ChromeParams","TitleStyleParams","TextStyleParams") && setequal(names(style),c("constructor","supplied"))) .te_saved_call(name, style$supplied)
    else if (name %in% c("ColumnStyleParams","HeaderStyleParams") && setequal(names(style),c("constructor","assignments")) && is.list(style$assignments) && is.null(names(style$assignments))) {
      for (item in style$assignments) if (name=="ColumnStyleParams") .te_saved_column(item) else .te_saved_call(name,item)
    } else stop("STYLE_OBJECT",call.=FALSE)
  }
  invisible(NULL)
}
.te_saved_presentation <- function(p, order, n) {
  .te_saved_object(p)
  required <- names(.te_blank(.te_empty()))
  if (length(setdiff(required,names(p))) || length(setdiff(names(p),c(required,"InteractionParams","DataWindowParams")))) stop("TABLE_CONTRACT: presentation keys",call.=FALSE)
  .te_saved_theme(p$theme)
  for (key in c("title","subtitle","caption")) if (!is.null(p[[key]]) && (!is.character(p[[key]]) || length(p[[key]])!=1L)) stop("TITLE_TEXT",call.=FALSE)
  if (!is.character(p$density) || length(p$density)!=1L || !(p$density %in% c("compact","comfortable"))) stop("DENSITY",call.=FALSE)
  for (name in c("ChromeParams","TitleStyleParams","TextStyleParams","InteractionParams","DataWindowParams")) if (name %in% names(p)) .te_saved_call(name,p[[name]])
  .te_saved_object(p$ColumnStyleParams)
  for (key in names(p$ColumnStyleParams)) {
    slot <- p$ColumnStyleParams[[key]]
    if (!identical(slot$column,key)) stop("COLUMN_UNKNOWN",call.=FALSE)
    .te_saved_column(slot)
  }
  .te_saved_object(p$HeaderStyleParams)
  for (key in names(p$HeaderStyleParams)) {
    slot <- p$HeaderStyleParams[[key]]
    if (!(key %in% c("*",order)) || (!is.null(slot$column) && !identical(slot$column,key))) stop("COLUMN_UNKNOWN",call.=FALSE)
    .te_saved_call("HeaderStyleParams",slot)
  }
  .te_saved_object(p$CellStyleParams)
  for (key in names(p$CellStyleParams)) {
    slot <- p$CellStyleParams[[key]]
    .te_saved_call("CellStyleParams",slot)
    if (!identical(key,paste0(slot$row,":",slot$column)) || slot$row>n) stop("CELL_ROW",call.=FALSE)
  }
  for (name in c("ConditionalStyleParams","FootnoteStyleParams","AnnotationStyleParams")) {
    if (!is.list(p[[name]]) || !is.null(names(p[[name]]))) stop("STYLE_OBJECT",call.=FALSE)
    for (item in p[[name]]) {
      if (name=="FootnoteStyleParams") {
        if (!is.logical(item$marker_supplied) || length(item$marker_supplied)!=1L || !is.character(item$marker) || length(item$marker)!=1L || !is.character(item$text) || length(item$text)!=1L) stop("STYLE_OBJECT",call.=FALSE)
        item$marker_supplied <- NULL
      }
      .te_saved_call(name,item)
    }
  }
  for (name in c("HierarchyStyleParams","UncertaintyStyleParams")) if (!is.null(p[[name]])) .te_saved_call(name,p[[name]])
  .te_check_columns(p,order)
  .te_refuse_formats(p,order)
}
.te_saved_table <- function(doc) {
  .te_saved_object(doc)
  required <- c("contract","version","columns","types","order","suppressed","presentation","authoring")
  if (!setequal(names(doc),required) || !identical(doc$contract,"tableengine.table") || !identical(doc$version,"1")) stop("TABLE_CONTRACT: version or keys",call.=FALSE)
  order <- doc$order
  if (!is.list(order) || !is.null(names(order)) || !length(order) || any(!vapply(order,function(v) is.character(v)&&length(v)==1L&&nzchar(v),logical(1)))) stop("TABLE_COLUMNS",call.=FALSE)
  order <- unlist(order,use.names=FALSE)
  if (anyDuplicated(order)) stop("TABLE_COLUMNS",call.=FALSE)
  .te_saved_object(doc$columns); .te_saved_object(doc$types)
  if (!setequal(order,names(doc$columns)) || !setequal(order,names(doc$types))) stop("TABLE_COLUMNS",call.=FALSE)
  n <- NULL
  for (name in order) {
    values <- doc$columns[[name]]; kind <- doc$types[[name]]
    if (!is.list(values) || !is.null(names(values)) || !is.character(kind) || length(kind)!=1L || !(kind %in% c("integer","number","logical","character","date","datetime"))) stop("TABLE_CONTRACT: column type or shape",call.=FALSE)
    if (is.null(n)) n <- length(values)
    if (length(values)!=n) stop("TARGET_LENGTH",call.=FALSE)
    for (v in values) {
      if (is.null(v)) next
      if (length(v)!=1L || !is.atomic(v)) stop("TABLE_CONTRACT: scalar cell required",call.=FALSE)
      if (kind=="logical" && !is.logical(v)) stop("TABLE_CONTRACT: logical value",call.=FALSE)
      if (kind %in% c("character","date","datetime") && !is.character(v)) stop("TABLE_CONTRACT: text value",call.=FALSE)
      if (kind %in% c("date","datetime")) {
        day <- substr(v,1L,10L)
        valid <- tryCatch(!is.na(as.Date(day,format="%Y-%m-%d")) && identical(format(as.Date(day),"%Y-%m-%d"),day),error=function(e) FALSE)
        if (!valid || (kind=="date" && nchar(v)!=10L)) stop("TABLE_CONTRACT: temporal value",call.=FALSE)
        if (kind=="datetime" && !grepl("^[0-9]{4}-[0-9]{2}-[0-9]{2}T([01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9]([.][0-9]{1,9})?(Z|[+-]([01][0-9]|2[0-3]):?[0-5][0-9](:?[0-5][0-9])?)?$",v)) stop("TABLE_CONTRACT: temporal value",call.=FALSE)
      }
    }
  }
  .te_saved_object(doc$suppressed)
  for (name in names(doc$suppressed)) {
    indices <- doc$suppressed[[name]]
    if (!(name %in% order) || !is.list(indices) || !is.null(names(indices)) || any(!vapply(indices,function(i) is.numeric(i)&&!is.logical(i)&&length(i)==1L&&is.finite(i)&&i==trunc(i)&&i>=1&&i<=n,logical(1))) || anyDuplicated(unlist(indices))) stop("TABLE_CONTRACT: suppression",call.=FALSE)
  }
  .te_saved_presentation(doc$presentation,order,n)
  invisible(NULL)
}
