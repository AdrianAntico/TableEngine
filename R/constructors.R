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

.te_id_sequence <- function(value, code) {
  if (is.character(value) && length(value) && !anyNA(value)) {
    if (!is.null(names(value)) && any(nzchar(names(value)))) stop("TARGET_NAMES", call.=FALSE)
    ids <- vapply(unname(value), .te_id, character(1), code, USE.NAMES=FALSE)
    if (anyDuplicated(ids)) stop(code, call.=FALSE)
    return(ids)
  }
  if (is.list(value) && length(value)) {
    if (!is.null(names(value)) && any(nzchar(names(value)))) stop("TARGET_NAMES", call.=FALSE)
    ids <- vapply(unname(value), function(item) {
      if (!is.character(item) || length(item) != 1L || is.na(item)) stop(code, call.=FALSE)
      .te_id(item, code)
    }, character(1), USE.NAMES=FALSE)
    if (anyDuplicated(ids)) stop(code, call.=FALSE)
    return(ids)
  }
  stop(code, call.=FALSE)
}
.te_broadcast_exact <- function(n, value, code, predicate) {
  if (isTRUE(predicate(value))) return(rep(list(value), n))
  if (is.list(value)) {
    if (length(value) != n || !all(vapply(value, function(item) isTRUE(predicate(item)), logical(1)))) stop(code, call.=FALSE)
    return(unname(value))
  }
  if (is.atomic(value) && !is.list(value) && length(value) == n && all(vapply(seq_len(n), function(i) isTRUE(predicate(value[[i]])), logical(1)))) {
    return(lapply(seq_len(n), function(i) value[[i]]))
  }
  stop(code, call.=FALSE)
}
.te_exact_optional <- function(n, value, code, predicate) {
  if (is.null(value)) return(rep(list(NULL), n))
  if (n == 1L && isTRUE(predicate(value))) return(list(value))
  if (is.list(value)) {
    if (length(value) != n || !all(vapply(value, function(item) is.null(item) || isTRUE(predicate(item)), logical(1)))) stop(code, call.=FALSE)
    return(unname(value))
  }
  if (is.atomic(value) && length(value) == n) {
    out <- lapply(seq_len(n), function(i) if (is.na(value[[i]])) NULL else value[[i]])
    if (!all(vapply(out, function(item) is.null(item) || isTRUE(predicate(item)), logical(1)))) stop(code, call.=FALSE)
    return(out)
  }
  stop(code, call.=FALSE)
}
.te_optional_broadcast <- function(n, value, code, predicate) {
  # NULL omits every record. A scalar is copied. A sequence matches the
  # record count. NULL or NA in that sequence omits that record.
  if (is.null(value)) return(rep(list(NULL), n))
  if (isTRUE(predicate(value))) return(rep(list(value), n))
  if (is.list(value)) {
    if (length(value) != n || !all(vapply(value, function(item) is.null(item) || isTRUE(predicate(item)), logical(1)))) stop(code, call.=FALSE)
    return(unname(value))
  }
  if (is.atomic(value) && length(value) == n) {
    out <- lapply(seq_len(n), function(i) if (is.na(value[[i]])) NULL else value[[i]])
    if (!all(vapply(out, function(item) is.null(item) || isTRUE(predicate(item)), logical(1)))) stop(code, call.=FALSE)
    return(out)
  }
  stop(code, call.=FALSE)
}
filter_spec <- function(field, value) {
  if (is.character(field) && length(field) == 1L) {
    if (!is.null(names(field)) && any(nzchar(names(field)))) stop("TARGET_NAMES", call.=FALSE)
    return(list(field=.te_id(unname(field), "FILTER_FIELD"), value=.te_cell_value(value)))
  }
  fields <- .te_id_sequence(field, "FILTER_FIELD")
  n <- length(fields)
  if (is.list(value)) {
    if (length(value) != n) stop("TARGET_LENGTH", call.=FALSE)
    values <- unname(value)
  } else if (is.atomic(value) && length(value) == n) {
    values <- lapply(seq_len(n), function(i) value[[i]])
  } else stop("TARGET_LENGTH", call.=FALSE)
  lapply(seq_len(n), function(i) list(field=fields[[i]], value=.te_cell_value(values[[i]])))
}
.te_one_branch <- function(id, source, parent_field, member, child_field, fields, column_state) {
  result <- list(id=.te_id(id, "BRANCH_ID"), source=.te_id(source, "BRANCH_SOURCE"), parent_field=.te_id(parent_field, "BRANCH_SOURCE"), member=.te_cell_value(member), child_field=.te_id(child_field, "CHILD_SCHEMA"), fields=as.list(.te_names(fields, "CHILD_SCHEMA")))
  if (!is.null(column_state)) result$column_state <- column_state
  result
}
branch <- function(id, source, parent_field, member, child_field, fields, column_state=NULL) {
  if (is.character(id) && length(id) == 1L) return(.te_one_branch(id, source, parent_field, member, child_field, fields, column_state))
  ids <- .te_id_sequence(id, "BRANCH_ID")
  n <- length(ids)
  sources <- .te_broadcast_exact(n, source, "BRANCH_SOURCE", function(item) is.character(item) && length(item) == 1L && !is.na(item))
  parents <- .te_broadcast_exact(n, parent_field, "BRANCH_SOURCE", function(item) is.character(item) && length(item) == 1L && !is.na(item))
  children <- .te_broadcast_exact(n, child_field, "CHILD_SCHEMA", function(item) is.character(item) && length(item) == 1L && !is.na(item))
  if (is.list(member) && length(member) == n) members <- unname(member)
  else if (is.atomic(member) && length(member) == n) members <- lapply(seq_len(n), function(i) member[[i]])
  else stop("TARGET_LENGTH", call.=FALSE)
  if (!is.list(fields) || length(fields) != n || any(vapply(fields, function(item) !is.character(item) || !length(item), logical(1)))) stop("CHILD_SCHEMA", call.=FALSE)
  if (is.null(column_state)) states <- rep(list(NULL), n)
  else if (is.list(column_state) && is.null(column_state$order) && is.null(column_state$widths) && is.null(column_state$pinned) && is.null(column_state$formats) && length(column_state) == n) states <- unname(column_state)
  else stop("TARGET_LENGTH", call.=FALSE)
  lapply(seq_len(n), function(i) .te_one_branch(ids[[i]], sources[[i]], parents[[i]], members[[i]], children[[i]], fields[[i]], states[[i]]))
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

.te_one_sort_key <- function(field, descending) {
  if (!is.logical(descending) || length(descending) != 1L || is.na(descending)) stop("ORDER", call.=FALSE)
  list(field=.te_id(field, "ORDER"), descending=descending)
}
sort_key <- function(field, descending=FALSE) {
  names <- .te_id_sequence(field, "ORDER")
  flags <- .te_broadcast_exact(length(names), descending, "ORDER", function(item) is.logical(item) && length(item) == 1L && !is.na(item))
  if (length(names) == 1L) .te_one_sort_key(names[[1L]], flags[[1L]]) else lapply(seq_along(names), function(i) .te_one_sort_key(names[[i]], flags[[i]]))
}
.te_sort_keys <- function(sort_key) {
  if (is.list(sort_key) && !is.null(sort_key$field) && !is.null(sort_key$descending)) sort_key <- list(sort_key)
  if (!is.list(sort_key)) stop("ORDER", call.=FALSE)
  compiled <- lapply(sort_key, function(item) {
    if (is.null(item$field) || is.null(item$descending) || !is.logical(item$descending) || length(item$descending) != 1L || is.na(item$descending)) stop("ORDER", call.=FALSE)
    list(field=.te_id(item$field, "ORDER"), descending=item$descending)
  })
  if (anyDuplicated(vapply(compiled, function(item) item$field, character(1)))) stop("ORDER", call.=FALSE)
  compiled
}
window_spec <- function(limit=NULL, columns=NULL, sort_key=NULL) {
  result <- list()
  if (!is.null(limit)) { if (!is.numeric(limit) || length(limit) != 1L || limit < 1 || limit > 10000 || limit != floor(limit)) stop("WINDOW_BOUND", call.=FALSE); result$limit <- as.integer(limit) }
  if (!is.null(columns)) result$columns <- as.list(.te_names(columns, "PROJECTION"))
  if (!is.null(sort_key)) result$order <- .te_sort_keys(sort_key)
  result
}

.te_one_action <- function(id, kind, field, value_type, nullable, choices, minimum, maximum) {
  if (!kind %in% c("read", "edit")) stop("ACTION_KIND", call.=FALSE)
  result <- list(id=.te_id(id, "ACTION_ID"), kind=kind)
  if (!is.null(field)) result$field <- .te_id(field, "EDIT_BINDING")
  if (!is.null(value_type)) { if (!value_type %in% c("string", "integer", "number", "decimal", "boolean")) stop("ACTION_VALUE", call.=FALSE); result$value_type <- value_type }
  if (!is.null(nullable)) { if (!is.logical(nullable) || length(nullable) != 1L || is.na(nullable)) stop("ACTION_VALUE", call.=FALSE); result$nullable <- nullable }
  if (!is.null(choices)) result$choices <- as.list(choices)
  if (!is.null(minimum)) result$minimum <- minimum
  if (!is.null(maximum)) result$maximum <- maximum
  if (!is.null(minimum) && !is.null(maximum) && minimum > maximum) stop("ACTION_VALUE", call.=FALSE)
  if ((!is.null(minimum) || !is.null(maximum)) && !identical(value_type, "number")) stop("BOUND_TYPE", call.=FALSE)
  if (identical(kind, "edit") && (is.null(field) || is.null(value_type) || is.null(nullable))) stop("EDIT_CONTRACT", call.=FALSE)
  result
}
.te_action_choices <- function(n, choices) {
  if (is.null(choices)) return(rep(list(NULL), n))
  if (n == 1L) return(list(choices))
  if (!is.list(choices) || length(choices) != n) stop("ACTION_VALUE", call.=FALSE)
  lapply(unname(choices), function(item) {
    if (is.null(item)) return(NULL)
    if (!is.character(item) || !length(item) || anyNA(item)) stop("ACTION_VALUE", call.=FALSE)
    as.list(item)
  })
}
action_spec <- function(id, kind, field=NULL, value_type=NULL, nullable=NULL, choices=NULL, minimum=NULL, maximum=NULL) {
  if (is.character(id) && length(id) == 1L) return(.te_one_action(id, kind, field, value_type, nullable, choices, minimum, maximum))
  ids <- .te_id_sequence(id, "ACTION_ID")
  n <- length(ids)
  kinds <- .te_broadcast_exact(n, kind, "ACTION_KIND", function(item) is.character(item) && length(item) == 1L && !is.na(item))
  fields <- .te_exact_optional(n, field, "EDIT_BINDING", function(item) is.character(item) && length(item) == 1L && !is.na(item))
  types <- .te_optional_broadcast(n, value_type, "ACTION_VALUE", function(item) is.character(item) && length(item) == 1L && !is.na(item))
  flags <- .te_optional_broadcast(n, nullable, "ACTION_VALUE", function(item) is.logical(item) && length(item) == 1L && !is.na(item))
  number <- function(item) is.numeric(item) && !is.logical(item) && length(item) == 1L && !is.na(item)
  mins <- .te_optional_broadcast(n, minimum, "ACTION_VALUE", number)
  maxes <- .te_optional_broadcast(n, maximum, "ACTION_VALUE", number)
  choice_rows <- .te_action_choices(n, choices)
  lapply(seq_len(n), function(i) .te_one_action(ids[[i]], kinds[[i]], fields[[i]], types[[i]], flags[[i]], choice_rows[[i]], mins[[i]], maxes[[i]]))
}
.te_one_subtotal <- function(label, values, id, authority, scope, qualifications) {
  if (!is.character(label) || length(label) != 1L || !nzchar(label) || !is.character(authority) || length(authority) != 1L || !nzchar(authority) || !is.character(scope) || length(scope) != 1L || !nzchar(scope)) stop("SUBTOTAL_CONTRACT", call.=FALSE)
  if (!is.list(values) || !length(values) || is.null(names(values))) stop("SUBTOTAL_CONTRACT", call.=FALSE)
  qualifications <- as.list(qualifications)
  if (!length(qualifications) || !all(vapply(qualifications, function(item) is.character(item) && length(item) == 1L && !is.na(item), logical(1)))) stop("SUBTOTAL_CONTRACT", call.=FALSE)
  list(id=.te_id(id, "SUBTOTAL_CONTRACT"), label=label, authority=authority, scope=scope, qualifications=qualifications, values=lapply(values, function(v) .te_cell_value(v)))
}
.te_qualification_rows <- function(n, qualifications) {
  if (is.character(qualifications) && length(qualifications) && !anyNA(qualifications)) return(rep(list(as.list(qualifications)), n))
  if (is.list(qualifications) && length(qualifications) == n && all(vapply(qualifications, function(item) is.character(item) && length(item) && !anyNA(item), logical(1)))) return(lapply(unname(qualifications), as.list))
  stop("SUBTOTAL_CONTRACT", call.=FALSE)
}
subtotal <- function(label, values, id, authority, scope, qualifications) {
  if (is.character(label) && length(label) == 1L) return(.te_one_subtotal(label, values, id, authority, scope, qualifications))
  if (!is.character(label) || !length(label) || anyNA(label) || any(!nzchar(label))) stop("SUBTOTAL_CONTRACT", call.=FALSE)
  if (!is.null(names(label)) && any(nzchar(names(label)))) stop("TARGET_NAMES", call.=FALSE)
  labels <- unname(label)
  n <- length(labels)
  ids <- .te_exact_optional(n, id, "SUBTOTAL_CONTRACT", function(item) is.character(item) && length(item) == 1L && !is.na(item))
  if (any(vapply(ids, is.null, logical(1))) || anyDuplicated(unlist(ids))) stop("SUBTOTAL_CONTRACT", call.=FALSE)
  authorities <- .te_broadcast_exact(n, authority, "SUBTOTAL_CONTRACT", function(item) is.character(item) && length(item) == 1L && nzchar(item))
  scopes <- .te_broadcast_exact(n, scope, "SUBTOTAL_CONTRACT", function(item) is.character(item) && length(item) == 1L && nzchar(item))
  if (!is.list(values) || !is.null(names(values)) || length(values) != n || any(vapply(values, function(item) !is.list(item) || is.null(names(item)) || !length(item), logical(1)))) stop("SUBTOTAL_CONTRACT", call.=FALSE)
  rows <- .te_qualification_rows(n, qualifications)
  lapply(seq_len(n), function(i) .te_one_subtotal(labels[[i]], values[[i]], ids[[i]], authorities[[i]], scopes[[i]], rows[[i]]))
}
.te_record_list <- function(value, predicate, code) {
  if (!is.list(value)) stop(code, call.=FALSE)
  if (isTRUE(predicate(value))) return(list(value))
  if (all(vapply(value, function(item) isTRUE(predicate(item)), logical(1)))) return(unname(value))
  stop(code, call.=FALSE)
}
.te_normalize_layout <- function(key, value) {
  if (identical(key, "filters")) return(.te_record_list(value, function(item) is.list(item) && !is.null(item$field) && !is.null(item$value), "FILTER_FIELD"))
  if (identical(key, "branches")) return(.te_record_list(value, function(item) is.list(item) && !is.null(item$id) && !is.null(item$source) && !is.null(item$member), "BRANCH_ID"))
  if (identical(key, "headers")) return(.te_record_list(value, function(item) is.list(item) && !is.null(item$id) && !is.null(item$label) && (is.null(item$fields) != is.null(item$children)), "HEADER_SHAPE"))
  value
}
.te_as_actions <- function(value) .te_record_list(value, function(item) is.list(item) && !is.null(item$id) && !is.null(item$kind), "ACTION_KIND")
.te_as_subtotals <- function(value) .te_record_list(value, function(item) is.list(item) && !is.null(item$id) && !is.null(item$values), "SUBTOTAL_CONTRACT")
.te_as_measures <- function(value) .te_record_list(value, function(item) is.list(item) && !is.null(item$field) && !is.null(item$method), "PIVOT_MEASURES_REQUIRED")
