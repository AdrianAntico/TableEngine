# Host row windows. visibleRows and pagination size the painted viewport.
# A window payload contains only the rows the host sent. Admitted values stay
# exact. data.table selects the slice; it does not invent the unsent rows.

.te_window_max <- 10000L

.te_as_window_int <- function(value, low, high) {
  if (is.logical(value) || !is.numeric(value) || length(value) != 1L || is.na(value) || value != trunc(value) || value < low || value > high) stop("WINDOW_BOUND", call.=FALSE)
  as.integer(value)
}

.te_admitted_count <- function(table) {
  order <- unlist(table$order, use.names=FALSE)
  if (!length(order)) return(0L)
  length(table$columns[[order[[1]]]])
}

.te_resolve_window <- function(table, override=.te_unset) {
  admitted <- .te_admitted_count(table)
  stored <- table$presentation$DataWindowParams
  if (is.null(stored)) stored <- .te_empty()
  if (is.null(override)) stored <- .te_empty()
  else if (!identical(override, .te_unset)) {
    if (!is.list(override) || !identical(override$constructor, "DataWindowParams")) stop("STYLE_OBJECT", call.=FALSE)
    supplied <- override$supplied
    if (is.null(supplied)) supplied <- .te_empty()
    for (key in names(supplied)) {
      if (is.null(supplied[[key]])) stored[[key]] <- NULL else stored[[key]] <- supplied[[key]]
    }
  }
  offset <- if (is.null(stored$offset)) 0L else .te_as_window_int(stored$offset, 0L, .Machine$integer.max)
  full <- if (is.null(stored$fullCount)) admitted else .te_as_window_int(stored$fullCount, 1L, .Machine$integer.max)
  if (full < admitted) stop("WINDOW_COUNT", call.=FALSE)
  limit <- stored$limit
  host <- full > admitted
  if (host) {
    if (is.null(limit)) limit <- admitted else limit <- .te_as_window_int(limit, 1L, .te_window_max)
    if (admitted == 0L) limit <- 0L
    else if (!identical(as.integer(limit), as.integer(admitted))) stop("WINDOW_BOUND", call.=FALSE)
    if (offset + admitted > full) stop("WINDOW_BOUND", call.=FALSE)
    materialization <- "window"
  } else {
    if (is.null(limit)) limit <- admitted
    else if (admitted == 0L) limit <- 0L
    else limit <- .te_as_window_int(limit, 1L, .te_window_max)
    if (offset + limit > admitted) stop("WINDOW_BOUND", call.=FALSE)
    if (identical(offset, 0L) && identical(as.integer(limit), as.integer(admitted))) materialization <- "full"
    else {
      if (!is.null(table$presentation$HierarchyStyleParams)) stop("WINDOW_HIERARCHY", call.=FALSE)
      materialization <- "window"
    }
    host <- FALSE
  }
  list(admitted=as.integer(admitted), fullCount=as.integer(full), host=isTRUE(host), limit=as.integer(limit), materialization=materialization, offset=as.integer(offset))
}

.te_remap_cells <- function(cells, offset, limit) {
  out <- .te_empty()
  if (is.null(cells) || !length(cells)) return(out)
  for (cell in cells) {
    row <- cell$row
    if (is.logical(row) || !is.numeric(row) || length(row) != 1L || is.na(row)) next
    row <- as.integer(row)
    if (row <= offset || row > offset + limit) next
    local <- as.integer(row - offset)
    cell$row <- local
    out[[paste0(local, ":", cell$column)]] <- cell
  }
  out
}

.te_remap_suppressed <- function(suppressed, offset, limit) {
  out <- .te_empty()
  if (is.null(suppressed) || !length(suppressed)) return(out)
  for (column in names(suppressed)) {
    rows <- as.integer(unlist(suppressed[[column]], use.names=FALSE))
    local <- rows[!is.na(rows) & rows > offset & rows <= offset + limit] - offset
    if (length(local)) out[[column]] <- as.integer(local)
  }
  out
}

.te_prepare_window <- function(table, spec) {
  if (!identical(spec$materialization, "window") || isTRUE(spec$host)) return(table)
  offset <- spec$offset
  limit <- spec$limit
  index <- seq.int(offset + 1L, offset + limit)
  native <- table$native
  window_native <- NULL
  if (!is.null(native) && data.table::is.data.table(native) && nrow(native) == spec$admitted) {
    # data.table copies the selected rows. The unsent rows are not walked into the payload.
    window_native <- native[index]
    if (nrow(window_native) != limit) stop("WINDOW_BOUND", call.=FALSE)
  }
  columns <- lapply(table$columns, function(values) values[index])
  presentation <- .te_clone(table$presentation)
  presentation$CellStyleParams <- .te_remap_cells(presentation$CellStyleParams, offset, limit)
  view <- table
  view$columns <- columns
  view$native <- window_native
  view$presentation <- presentation
  view$suppressed <- .te_remap_suppressed(table$suppressed, offset, limit)
  view
}

.te_annotate_window <- function(payload, presentation, spec) {
  paint <- if (identical(payload$layout, "normal")) "virtual" else "document"
  kind <- spec$materialization
  hierarchy <- presentation$HierarchyStyleParams
  supplied_id <- !is.null(hierarchy) && !is.null(hierarchy$id) && is.character(hierarchy$id) && length(hierarchy$id) == 1L && nzchar(hierarchy$id)
  if (!supplied_id) {
    old <- as.character(payload$ids)
    new <- if (length(old)) paste0("r", seq.int(spec$offset + 1L, length.out=length(old))) else character()
    if (!is.null(payload$tree) && !is.null(payload$tree$parent)) {
      parent <- as.character(payload$tree$parent)
      mapped <- new[match(parent, old)]
      payload$tree$parent <- I(mapped)
    }
    payload$ids <- I(new)
  }
  payload$fullCount <- as.integer(spec$fullCount)
  role <- if (identical(kind, "window")) "host" else "client"
  payload$window <- list(
    export=if (identical(kind, "window")) "host" else "admitted",
    filter=role,
    fullCount=as.integer(spec$fullCount),
    limit=as.integer(payload$count),
    materialization=kind,
    offset=as.integer(spec$offset),
    paint=paint,
    sort=role
  )
  payload$virtualization <- list(materialization=kind, paint=paint)
  payload
}
