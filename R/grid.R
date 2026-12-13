# AG Grid Community rendering. Formatting stays in the table formatters.
# This file transports display strings and exact sort tokens. It does not
# calculate aggregates, and it does not call the retired HTML table writer.

.te_asset_cache <- new.env(parent=emptyenv())
.te_ag_version <- "36.3.0"
# Check length separately: TRE expands bounded repeats on every R render.
.te_valid_grid_id <- function(id) {
  is.character(id) && length(id) == 1L && !is.na(id) && nchar(id) <= 64L &&
    grepl("^[A-Za-z][A-Za-z0-9_-]*$", id)
}

.te_py_escape <- function(value) gsub("'", "&#x27;", .te_escape(value), fixed=TRUE)

.te_asset_path <- function(name) {
  installed <- system.file("assets", name, package="TableEngine")
  if (nzchar(installed) && file.exists(installed)) return(normalizePath(installed, winslash="/", mustWork=TRUE))
  root <- Sys.getenv("TE_ASSET_ROOT", "")
  if (nzchar(root)) {
    candidate <- file.path(root, name)
    if (file.exists(candidate)) return(normalizePath(candidate, winslash="/", mustWork=TRUE))
  }
  local <- file.path(getwd(), "inst", "assets", name)
  if (file.exists(local)) return(normalizePath(local, winslash="/", mustWork=TRUE))
  stop("AG_GRID_ASSET", call.=FALSE)
}

.te_asset_text <- function(name) {
  cached <- .te_asset_cache[[name]]
  if (!is.null(cached)) return(cached)
  path <- .te_asset_path(name)
  size <- file.info(path)$size
  if (is.na(size)) stop("AG_GRID_ASSET", call.=FALSE)
  raw <- readBin(path, "raw", n=size)
  text <- rawToChar(raw)
  Encoding(text) <- "UTF-8"
  text <- gsub("\r\n", "\n", text, fixed=TRUE)
  text <- gsub("\r", "\n", text, fixed=TRUE)
  text <- sub("^\n+", "", text)
  text <- sub("\n+$", "", text)
  .te_asset_cache[[name]] <- text
  text
}

#' Pinned AG Grid Community files shipped with the package.
#'
#' `enterprise` is false. Ordinary rendering does not call a CDN. Paths are
#' files inside this install. Hosts that embed several tables load them once.
#'
#' @return A named list with `version`, `license`, `enterprise`, `script`, `boot`, and `style`.
#' @seealso [Render()]
grid_assets <- function() {
  list(
    version=.te_ag_version, license="MIT", enterprise=FALSE,
    script=.te_asset_path("ag-grid-community.min.js"),
    boot=.te_asset_path("tableengine-grid.js"),
    style=.te_asset_path("tableengine-grid.css")
  )
}

.te_grid_json <- function(x) {
  encoded <- .Call(te_grid_wire, x)
  if (!is.null(encoded)) return(encoded)
  json <- gsub("\\/", "/", .te_json(x), fixed=TRUE)
  paste(strsplit(json, "<", fixed=TRUE)[[1]], collapse="\\u003c")
}

.te_interaction <- function(presentation) {
  stored <- presentation$InteractionParams
  if (is.null(stored)) stored <- .te_empty()
  resolved <- list(
    sorting=TRUE, filtering=TRUE, search=TRUE, selection="single", resizing=TRUE, reordering=TRUE,
    pinning=TRUE, columnVisibility=TRUE, pagination=FALSE, pageSize=50L, keyboard=TRUE, wrapping=TRUE,
    copy=TRUE, editable=FALSE, export=TRUE, visibleRows="auto"
  )
  for (key in names(resolved)) {
    if (!(key %in% names(stored)) || is.null(stored[[key]])) next
    value <- stored[[key]]
    if (identical(key, "selection") && isTRUE(value)) value <- "single"
    else if (identical(key, "selection") && identical(value, FALSE)) value <- "none"
    if (identical(key, "pageSize")) value <- as.integer(value)
    resolved[[key]] <- value
  }
  resolved
}

.te_id_text <- function(value) {
  if (is.null(value) || is.logical(value) || length(value) != 1L) stop("HIERARCHY_COLUMN", call.=FALSE)
  if (is.na(value)) stop("HIERARCHY_COLUMN", call.=FALSE)
  if (is.integer(value)) return(as.character(value))
  if (is.numeric(value)) {
    if (!is.finite(value) || value != round(value) || abs(value) > 2^53) stop("HIERARCHY_COLUMN", call.=FALSE)
    return(sprintf("%.0f", value))
  }
  if (is.character(value) && nzchar(value)) return(value)
  stop("HIERARCHY_COLUMN", call.=FALSE)
}

.te_depth_values <- function(values) {
  n <- length(values)
  out <- rep(NA_integer_, n)
  if (!n || is.logical(values)) return(out)
  if (is.integer(values)) {
    ok <- !is.na(values) & values >= 0L
    out[ok] <- values[ok]
    return(out)
  }
  if (is.numeric(values)) {
    ok <- !is.na(values) & is.finite(values) & values == round(values) & values >= 0 & abs(values) <= 2^53
    out[ok] <- as.integer(values[ok])
  }
  out
}

.te_tree <- function(table, count) {
  hierarchy <- table$presentation$HierarchyStyleParams
  if (is.null(hierarchy) || !length(hierarchy) || !count) return(NULL)
  parent_name <- hierarchy$parent
  id_name <- hierarchy$id
  parent_mode <- !is.null(parent_name) && is.character(parent_name) && nzchar(parent_name) && !is.null(id_name) && is.character(id_name) && nzchar(id_name)
  if (parent_mode) {
    ids <- vapply(table$columns[[id_name]], .te_id_text, character(1))
    if (anyDuplicated(ids)) stop("HIERARCHY_COLUMN", call.=FALSE)
    index_of <- stats::setNames(seq_along(ids), ids)
    parents <- rep(NA_character_, count)
    for (index in seq_len(count)) {
      value <- table$columns[[parent_name]][[index]]
      if (is.null(value)) next
      text <- .te_id_text(value)
      if (is.na(match(text, ids))) stop("HIERARCHY_COLUMN", call.=FALSE)
      parents[[index]] <- text
    }
    depth <- rep(0L, count)
    visiting <- integer()
    walk <- function(index) {
      if (index %in% visiting) stop("HIERARCHY_COLUMN", call.=FALSE)
      parent <- parents[[index]]
      if (is.na(parent)) return(0L)
      parent_index <- index_of[[parent]]
      if (parent_index == index) stop("HIERARCHY_COLUMN", call.=FALSE)
      visiting <<- c(visiting, index)
      depth[[index]] <<- walk(parent_index) + 1L
      visiting <<- visiting[visiting != index]
      if (depth[[index]] > 64L) stop("HIERARCHY_COLUMN", call.=FALSE)
      depth[[index]]
    }
    for (index in seq_len(count)) walk(index)
    expand <- rep(FALSE, count)
    for (parent in parents) if (!is.na(parent)) expand[index_of[[parent]]] <- TRUE
    mode <- "parent"
  } else {
    raw <- .te_depth_values(.te_render_atoms(table, hierarchy$column, count)[[hierarchy$column]])
    raw[is.na(raw)] <- 0L
    depth <- as.integer(raw)
    ids <- paste0("r", seq_len(count))
    parents <- rep(NA_character_, count)
    stack_d <- integer()
    stack_id <- character()
    for (index in seq_len(count)) {
      d <- depth[[index]]
      while (length(stack_d) && stack_d[[length(stack_d)]] >= d) {
        stack_d <- stack_d[-length(stack_d)]
        stack_id <- stack_id[-length(stack_id)]
      }
      if (length(stack_id)) parents[[index]] <- stack_id[[length(stack_id)]]
      stack_d <- c(stack_d, d)
      stack_id <- c(stack_id, ids[[index]])
    }
    expand <- rep(FALSE, count)
    if (count > 1L) expand[-count] <- depth[-1L] > depth[-count]
    mode <- "depth"
  }
  list(column=hierarchy$column, depth=as.integer(depth), expand=as.logical(expand), field="c0", mode=mode, parent=parents, ids=ids)
}

.te_tree_ids <- function(table, count, tree) {
  hierarchy <- table$presentation$HierarchyStyleParams
  if (!is.null(tree) && !is.null(hierarchy$id) && is.character(hierarchy$id) && nzchar(hierarchy$id)) return(vapply(table$columns[[hierarchy$id]], .te_id_text, character(1)))
  if (!count) return(character())
  paste0("r", seq_len(count))
}

.te_sort_array <- function(values, kind, hidden) {
  n <- length(values)
  out <- rep(NA_character_, n)
  ok <- !is.na(values) & !hidden
  if (identical(kind, "number")) {
    tokens <- .te_number_tokens(as.numeric(values))
    if (any(ok)) out[ok] <- tokens[ok]
  } else if (identical(kind, "integer")) {
    if (!any(ok)) return(I(out))
    if (is.character(values)) out[ok] <- values[ok]
    else if (is.integer(values)) out[ok] <- as.character(values[ok])
    else out[ok] <- sprintf("%.0f", values[ok])
  } else if (any(ok)) out[ok] <- as.character(values[ok])
  I(out)
}

.te_widths <- function(header, numeric, style, column) {
  .te_column_widths(header, numeric, style, column)
}

.te_bands <- function(paths) {
  depth <- if (!length(paths)) 0L else max(vapply(paths, length, integer(1)))
  out <- list()
  if (!depth) return(out)
  n <- length(paths)
  for (level in seq_len(depth) - 1L) {
    index <- 1L
    while (index <= n) {
      path <- paths[[index]]
      label <- if (length(path) > level) path[[level + 1L]] else ""
      prefix <- if (length(path) > level) path[seq_len(level + 1L)] else character()
      span <- 1L
      while (index + span <= n) {
        nxt <- paths[[index + span]]
        nxt_label <- if (length(nxt) > level) nxt[[level + 1L]] else ""
        nxt_prefix <- if (length(nxt) > level) nxt[seq_len(level + 1L)] else character()
        if (!identical(nxt_label, label) || !identical(as.character(nxt_prefix), as.character(prefix))) break
        span <- span + 1L
      }
      out[[length(out) + 1L]] <- list(label=label, level=as.integer(level), span=as.integer(span), start=as.integer(index - 1L))
      index <- index + span
    }
  }
  out
}

.te_css_bits <- function(parts) paste(parts[nzchar(parts)], collapse=";")

.te_dynamic_css <- function(table, payload, layers=.te_theme_layers(table$presentation$theme)) {
  presentation <- table$presentation
  parts <- character()
  columns <- payload$columns
  has_styles <- length(layers$headers) || length(layers$columns) ||
    length(presentation$HeaderStyleParams) || length(presentation$ColumnStyleParams)
  for (index in if (has_styles) seq_along(columns) else integer()) {
    column <- columns[[index]]
    header <- .te_effective_header(presentation, column$id, layers)
    bits <- .te_css_bits(c(
      if (!is.null(header$fill) && nzchar(as.character(header$fill))) paste0("background:", header$fill) else "",
      if (!is.null(header$color) && nzchar(as.character(header$color))) paste0("color:", header$color) else "",
      if (!is.null(header$fontSize) && as.numeric(header$fontSize) != 0) paste0("font-size:", as.integer(header$fontSize), "px") else "",
      if (!is.null(header$fontWeight) && as.numeric(header$fontWeight) != 0) paste0("font-weight:", as.integer(header$fontWeight)) else "",
      if (!is.null(header$align) && nzchar(as.character(header$align))) paste0("text-align:", header$align) else ""
    ))
    if (nzchar(bits)) parts <- c(parts, paste0(".te-head-", index - 1L, "{", bits, "}"))
    style <- .te_effective_column(presentation, column$id, layers)
    cell <- .te_css_bits(c(
      if (!is.null(style$color) && nzchar(as.character(style$color))) paste0("color:", style$color) else "",
      if (!is.null(style$fontSize) && as.numeric(style$fontSize) != 0) paste0("font-size:", as.integer(style$fontSize), "px") else "",
      if (!is.null(style$fontFamily) && nzchar(as.character(style$fontFamily))) paste0("font-family:", style$fontFamily) else "",
      if (!is.null(style$align) && nzchar(as.character(style$align))) paste0("text-align:", style$align) else ""
    ))
    if (nzchar(cell)) parts <- c(parts, paste0(".te-cell-", index - 1L, "{", cell, "}"))
  }
  for (cell in payload$cells) {
    column_index <- which(vapply(columns, function(column) identical(column$id, cell$column), logical(1)))[[1]]
    extra <- .te_css_bits(c(
      if (!is.null(cell$fill) && nzchar(as.character(cell$fill))) paste0("background:", cell$fill) else "",
      if (!is.null(cell$color) && nzchar(as.character(cell$color))) paste0("color:", cell$color) else ""
    ))
    if (nzchar(extra)) parts <- c(parts, paste0(".te-at-", cell$row, "-", column_index - 1L, "{", extra, "}"))
  }
  tree <- payload$tree
  if (!is.null(tree)) {
    for (depth in sort(unique(as.integer(tree$depth)))) {
      rule <- paste0("padding-left:", 12L + depth * 20L, "px")
      if (depth) rule <- paste0(rule, ";box-shadow:inset 3px 0 0 var(--te-emphasis)")
      parts <- c(parts, paste0(".te-depth-", depth, "{", rule, "}"))
    }
  }
  paste(parts, collapse="")
}

.te_option <- function(value, label, selected) {
  picked <- if (identical(as.character(value), as.character(selected))) " selected" else ""
  paste0("<option value=\"", value, "\"", picked, ">", label, "</option>")
}
.te_toolbar <- function(interaction, count, ncols, id, window=NULL) {
  parts <- character()
  if (!is.null(window) && identical(window$materialization, "window")) {
    parts <- c(parts, "<span class=\"te-window-status\" aria-live=\"polite\"></span><button type=\"button\" class=\"te-window-prev\">Previous window</button><button type=\"button\" class=\"te-window-next\">Next window</button>")
  }
  if (isTRUE(interaction$search)) parts <- c(parts, "<input class=\"te-search\" type=\"search\" aria-label=\"Search\" placeholder=\"Search\">")
  asked <- !identical(as.character(interaction$visibleRows), "auto")
  interactive <- isTRUE(interaction$search) || isTRUE(interaction$filtering) || isTRUE(interaction$copy) || isTRUE(interaction$columnVisibility) || isTRUE(interaction$pinning) || !identical(interaction$export, FALSE)
  show_window <- !isTRUE(interaction$pagination) && (asked || (count > 18L && interactive))
  if (isTRUE(show_window)) {
    selected <- interaction$visibleRows
    opts <- c(
      .te_option("auto", "Auto", selected), .te_option("10", "10", selected), .te_option("25", "25", selected),
      .te_option("50", "50", selected), .te_option("100", "100", selected)
    )
    parts <- c(parts, paste0("<label class=\"te-visible\">Visible rows <select class=\"te-visible-rows\" aria-label=\"Visible rows\">", paste(opts, collapse=""), "</select></label>"))
  }
  if (isTRUE(interaction$pagination)) {
    current <- as.integer(interaction$pageSize)
    sizes <- unique(c(current, 10L, 25L, 50L, 100L))
    opts <- vapply(sizes, function(size) .te_option(size, as.character(size), current), character(1))
    parts <- c(parts, paste0(
      "<label class=\"te-page\">Rows per page <select class=\"te-page-size\" aria-label=\"Rows per page\">", paste(opts, collapse=""), "</select></label>",
      "<span class=\"te-page-status\" aria-live=\"polite\"></span>"
    ))
  }
  if (ncols >= 8L) {
    parts <- c(parts, paste0(
      "<label class=\"te-jump-label\">Column <input class=\"te-jump\" type=\"text\" list=\"", id, "-jump\" aria-label=\"Jump to column\" placeholder=\"Jump to column\"></label>",
      "<datalist id=\"", id, "-jump\"></datalist>"
    ))
  }
  if (isTRUE(interaction$columnVisibility) || isTRUE(interaction$pinning)) parts <- c(parts, "<button type=\"button\" class=\"te-columns\" aria-expanded=\"false\" aria-haspopup=\"menu\">Columns</button>")
  if (isTRUE(interaction$copy)) parts <- c(parts, "<button type=\"button\" class=\"te-copy\">Copy</button>")
  if (!identical(interaction$export, FALSE)) parts <- c(parts, "<button type=\"button\" class=\"te-export\" aria-expanded=\"false\" aria-haspopup=\"menu\">Export CSV</button>")
  if (!length(parts)) return("")
  parts <- c(parts, "<button type=\"button\" class=\"te-reset\">Reset view</button>")
  paste0("<div class=\"te-toolbar\">", paste(parts, collapse=""), "</div>")
}

.te_scope_css <- function(css, grid_id) {
  host <- paste0("#", grid_id, "-host {")
  css <- sub(":root {", host, css, fixed=TRUE)
  sub("body {", host, css, fixed=TRUE)
}

.te_grid_payload <- function(table, window_override=.te_unset) {
  spec <- .te_resolve_window(table, window_override)
  prepared <- .te_prepare_window(table, spec)
  payload <- .te_grid_payload_body(prepared)
  .te_annotate_window(payload, prepared$presentation, spec)
}

.te_grid_header_appearance <- function(header_style) {
  header_size <- header_style$fontSize
  header_weight <- header_style$fontWeight
  list(headerColor=if (is.null(header_style$color)) NULL else as.character(header_style$color),
      headerFill=if (is.null(header_style$fill)) NULL else as.character(header_style$fill),
      headerSize=if (is.null(header_size)) NULL else as.integer(header_size),
      headerWeight=if (is.null(header_weight)) NULL else as.integer(header_weight))
}

.te_grid_column_plan <- function(order, types, presentation, layers, interaction, noted) {
  # This key excludes rows and IDs. Cell values, suppression and marks from
  # conditional rules must always be computed on the current window.
  key <- NULL
  if (length(order) <= 128L && !length(presentation$ColumnStyleParams) &&
      !length(layers$columns) &&
      !length(layers$headers) && !length(noted$marks)) {
    headers <- presentation$HeaderStyleParams
    # Owner header assignments are lists of scalar style fields. Bypass reuse
    # for user objects whose accessors may depend on external state.
    simple <- !is.object(headers) && length(headers)<=128L &&
      all(vapply(headers, function(h) is.list(h) && !is.object(h) &&
        all(vapply(h, function(x) !is.object(x) && is.atomic(x) && length(x)<=1L, logical(1))), logical(1)))
    if (simple) key <- serialize(list(order, types, headers, interaction$pinning), NULL, version=3L)
    previous <- .te_asset_cache$column_plan
    if (!is.null(key) && !is.null(previous) && identical(key, previous$key)) return(unserialize(previous$plan))
  }
  columns <- styles <- paths <- vector("list",length(order))
  for (index in seq_along(order)) {
    column <- order[[index]]
    style <- .te_effective_column(presentation, column, layers)
    if (is.null(style)) style <- .te_empty()
    header_style <- .te_effective_header(presentation, column, layers)
    if (is.null(header_style)) header_style <- .te_empty()
    kind <- types[[column]]
    numeric <- kind %in% c("integer", "number")
    label <- style[["header"]]
    if (is.null(label) || length(label) != 1L || !nzchar(as.character(label))) label <- column
    label <- as.character(label)
    path <- unname(as.character(.te_column_path(style)))
    paths[[index]] <- path
    widths <- .te_widths(label, numeric, style, column)
    styles[[index]] <- style
    pin <- if (index == 1L && length(order) >= 8L && isTRUE(interaction$pinning)) "left" else NULL
    group_show <- style$groupShow
    if (!(is.character(group_show) && length(group_show) == 1L && !is.na(group_show) && group_show %in% c("open", "closed", "always"))) group_show <- NULL
    mark <- noted$marks[[column]]
    if (is.null(mark)) mark <- character()
    columns[[index]] <- c(list(
      align=if (is.null(style$align)) NULL else as.character(style$align),
      field=paste0("c", index - 1L),
      header=label,
      headerAlign=if (is.null(header_style$align)) NULL else as.character(header_style$align)), .te_grid_header_appearance(header_style), list(
      id=column,
      marks=I(unname(as.character(mark))),
      max=widths$max,
      min=widths$min,
      mode=if (numeric) kind else "text",
      numeric=isTRUE(numeric),
      path=I(path),
      pin=pin,
      groupShow=group_show,
      width=widths$width
    ))
  }
  plan <- list(columns=columns, styles=styles, bands=.te_bands(paths))
  if (!is.null(key) && length(key) <= 65536L) {
    .te_asset_cache$column_plan <- list(key=key, plan=serialize(plan, NULL, version=3L))
  }
  plan
}

.te_grid_payload_body <- function(table) {
  layers <- .te_theme_layers(table$presentation$theme)
  presentation <- table$presentation
  order <- unlist(table$order, use.names=FALSE)
  count <- if (length(order)) length(table$columns[[order[[1]]]]) else 0L
  interaction <- .te_interaction(presentation)
  noted <- .te_annotation_html(presentation$AnnotationStyleParams)
  atoms <- if (count && length(order)) .te_render_atoms(table, order, count) else .te_empty()
  plan <- .te_grid_column_plan(order,table$types,presentation,layers,interaction,noted)
  text <- .te_empty()
  sort <- .te_empty()
  suppressed <- .te_empty()
  marks <- list()
  cells <- list()
  for (index in seq_along(order)) {
    column <- order[[index]]
    style <- plan$styles[[index]]
    kind <- table$types[[column]]
    hidden <- if (count) .te_hidden_mask(table, column, count) else logical()
    values <- if (count) atoms[[column]] else character()
    shown <- if (count) .te_column_text(table, column, values, atoms, style) else character()
    if (any(hidden)) shown[hidden] <- "suppressed"
    text[[column]] <- I(shown)
    if (kind %in% c("integer", "number", "date", "datetime")) sort[[column]] <- .te_sort_array(values, kind, if (count) hidden else logical())
    rows <- which(hidden)
    if (length(rows)) suppressed[[column]] <- I(as.integer(rows))
    for (rule in presentation$ConditionalStyleParams) {
      if (!identical(rule$column, column) || !count) next
      mask <- .te_rule_mask(values, rule$comparison, rule$value, table$types[[column]])
      hit <- which(mask & !hidden)
      for (row in hit) marks[[length(marks) + 1L]] <- list(color=if (is.null(rule$color)) NULL else as.character(rule$color), column=column, fill=if (is.null(rule$fill)) NULL else as.character(rule$fill), row=as.integer(row))
    }
    for (cell in presentation$CellStyleParams) {
      if (!identical(cell$column, column)) next
      row <- cell$row
      if (is.logical(row) || !is.numeric(row) || length(row) != 1L || is.na(row) || row < 1L || row > count) next
      row <- as.integer(row)
      note <- cell$note
      if (isTRUE(hidden[[row]]) || is.na(shown[[row]])) note <- NULL
      cells[[length(cells) + 1L]] <- list(color=if (is.null(cell$color)) NULL else as.character(cell$color), column=column, fill=if (is.null(cell$fill)) NULL else as.character(cell$fill), note=if (is.null(note)) NULL else as.character(note), row=row)
    }
  }
  tree <- .te_tree(table, count)
  choice <- interaction$visibleRows
  layout <- if (isTRUE(interaction$pagination) || count > 18L) "normal" else "autoHeight"
  if (!isTRUE(interaction$pagination) && is.numeric(choice) && count > as.integer(choice)) layout <- "normal"
  if (!isTRUE(interaction$pagination) && is.numeric(choice) && count <= as.integer(choice)) layout <- "autoHeight"
  ids <- .te_tree_ids(table, count, tree)
  tree_body <- NULL
  if (!is.null(tree)) tree_body <- list(column=tree$column, depth=I(unname(as.integer(tree$depth))), expand=I(unname(as.logical(tree$expand))), field=tree$field, mode=tree$mode, parent=I(unname(as.character(tree$parent))))
  list(
    ag=.te_ag_version, aggregation=FALSE, bands=plan$bands, cells=cells, columns=plan$columns,
    contract="tableengine.grid", count=as.integer(count), dark=FALSE, density=if (!is.null(presentation$density)) presentation$density else "comfortable",
    ids=I(unname(as.character(ids))), interaction=interaction, layout=layout, marks=marks,
    print=if (count <= 200L) "fit" else "bounded", renderer="ag-grid-community", sort=sort, suppressed=suppressed,
    text=text, theme="nocturne", tree=tree_body, version=1L
  )
}

.te_catalog_theme <- function(tokens) {
  parent <- tokens$extends
  if (is.character(parent) && length(parent) == 1L && !is.na(parent) && nzchar(parent)) parent else tokens$name
}
.te_data_theme <- function(tokens) {
  attr <- paste0("data-theme=\"", .te_py_escape(tokens$name), "\"")
  parent <- tokens$extends
  if (is.character(parent) && length(parent) == 1L && !is.na(parent) && nzchar(parent)) {
    attr <- paste0(attr, " data-extends=\"", .te_py_escape(parent), "\"")
  }
  attr
}
#' The grid payload object. A row window contains only the sent rows.
#'
#' The omitted argument uses the window stored on the table.
#' `DataWindowParams = NULL` sends every admitted row. `fullCount` is a
#' declaration. The payload does not allocate a row the host did not send.
#'
#' @param table A table from [Table()].
#' @param DataWindowParams A [DataWindowParams()] object, or `NULL` for every admitted row.
#' @return The payload list. `contract` is `tableengine.grid`.
#' @usage grid_payload(table, DataWindowParams)
#' @seealso [Render()], [DataWindowParams()]
grid_payload <- function(table, DataWindowParams=.te_unset) {
  if (!is.list(table) || !identical(table$constructor, "Table")) stop("UPDATE_OBJECT", call.=FALSE)
  .te_grid_payload(table, DataWindowParams)
}

.te_grid_style <- function(table,payload,tokens,embed,id,layers) {
  presentation <- table$presentation
  dynamic <- .te_dynamic_css(table, payload, layers)
  # Only the unscoped stylesheet is shared. Each grid gets its own ID and
  # row-specific styling, even when consecutive tables have identical tokens.
  key <- serialize(list(tokens, presentation$density), NULL, version=3L)
  entry <- .te_asset_cache$grid_base_style
  if (is.null(entry) || !identical(key, entry$key)) {
    entry <- list(key=key, css=paste0(.te_css(tokens, presentation$density), "\n",
                                      .te_asset_text("tableengine-grid.css")))
    .te_asset_cache$grid_base_style <- entry
  }
  style <- if (nzchar(dynamic)) paste0(entry$css, "\n", dynamic) else entry$css
  if (isTRUE(embed)) style <- .te_scope_css(style, id)
  style
}

.te_render_grid <- function(table, embed=FALSE, id="te-grid", DataWindowParams=.te_unset, appearance_only=FALSE) {
  if (!is.list(table) || !identical(table$constructor, "Table")) stop("UPDATE_OBJECT", call.=FALSE)
  if (!is.logical(embed) || length(embed) != 1L || is.na(embed)) stop("GRID_ID", call.=FALSE)
  if (!.te_valid_grid_id(id)) stop("GRID_ID", call.=FALSE)
  presentation <- table$presentation
  layers <- .te_theme_layers(presentation$theme)
  tokens <- .te_resolved(presentation,layers)
  if (!is.logical(appearance_only) || length(appearance_only)!=1L || is.na(appearance_only)) stop("GRID_APPEARANCE",call.=FALSE)
  if (appearance_only) {
    # Windows and row-specific styles can change the effective cell and tree CSS.
    row_styles <- c("CellStyleParams","ConditionalStyleParams","HierarchyStyleParams",
                    "UncertaintyStyleParams","AnnotationStyleParams","FootnoteStyleParams")
    if (!identical(DataWindowParams,.te_unset) || length(presentation$DataWindowParams) ||
        length(table$authoring) || length(table$suppressed) || any(lengths(presentation[row_styles]))) {
      payload <- .te_grid_payload(table, DataWindowParams)
    } else {
      columns <- lapply(unname(as.character(table$order)), function(id) {
        c(list(id=id), .te_grid_header_appearance(.te_effective_header(presentation,id,layers)))
      })
      payload <- list(columns=columns, density=if (is.null(presentation$density)) "comfortable" else presentation$density)
    }
    fields <- c("id","headerColor","headerFill","headerSize","headerWeight")
    return(list(payload=list(theme=.te_catalog_theme(tokens),density=payload$density,
                             columns=lapply(payload$columns,function(column) column[fields])),
                style=paste0("\n",.te_grid_style(table,payload,tokens,embed,id,layers),"\n")))
  }
  title_style <- presentation$TitleStyleParams
  if (is.null(title_style)) title_style <- .te_empty()
  title <- .te_visible_text(presentation, "title", "text", layers)
  subtitle <- .te_visible_text(presentation, "subtitle", "subtext", layers)
  payload <- .te_grid_payload(table, DataWindowParams)
  payload$dark <- isTRUE(tokens$dark)
  payload$theme <- .te_catalog_theme(tokens)
  payload_json <- .te_grid_json(payload)
  style <- .te_grid_style(table,payload,tokens,embed,id,layers)
  noted <- .te_annotation_html(presentation$AnnotationStyleParams)
  annotations <- gsub("'", "&#x27;", noted$html, fixed=TRUE)
  notes <- character()
  for (note in presentation$FootnoteStyleParams) {
    marker <- .te_py_escape(note$marker)
    notes <- c(notes, paste0("<li id=\"fn-", marker, "\"><sup>", marker, "</sup> ", .te_py_escape(note$text), "</li>"))
  }
  caption <- presentation$caption
  if (is.null(caption) || !nzchar(as.character(caption))) caption <- title
  if (is.null(caption) || !nzchar(as.character(caption))) caption <- "Table"
  title_css <- character()
  background <- if ("backgroundColor" %in% names(title_style) && !is.null(title_style$backgroundColor)) title_style$backgroundColor else layers$title$backgroundColor
  family <- if ("fontFamily" %in% names(title_style) && !is.null(title_style$fontFamily)) title_style$fontFamily else layers$title$fontFamily
  if (!is.null(background) && nzchar(as.character(background))) title_css <- c(title_css, paste0("background:", background))
  if (!is.null(family) && nzchar(as.character(family))) title_css <- c(title_css, paste0("font-family:", family))
  title_attr <- if (length(title_css)) paste0(" style=\"", paste(title_css, collapse=";"), "\"") else ""
  title_html <- if (!is.null(title) && nzchar(as.character(title))) paste0("<h1 class=\"te-title\"", title_attr, ">", .te_py_escape(title), "</h1>") else ""
  subtitle_html <- if (!is.null(subtitle) && nzchar(as.character(subtitle))) paste0("<p class=\"te-subtitle\">", .te_py_escape(subtitle), "</p>") else ""
  palette_html <- ""
  if (isTRUE(tokens$palette_supplied) && length(tokens$palette) > 1L) palette_html <- paste0("<div class=\"te-palette\" style=\"height:4px;margin-top:8px;border-radius:999px;background:linear-gradient(90deg,", paste(tokens$palette, collapse=","), ")\"></div>")
  footnote_html <- if (length(notes)) paste0("<ol class=\"te-footnotes\">", paste(notes, collapse=""), "</ol>") else ""
  escaped_caption <- .te_py_escape(caption)
  host <- paste0(
    "<div class=\"te-grid-host\" id=\"", id, "-host\" data-layout=\"", payload$layout, "\" ",
    "data-renderer=\"ag-grid-community\" data-ag-grid=\"", .te_ag_version, "\" data-dark=\"", if (isTRUE(payload$dark)) "true" else "false", "\" ",
    "data-density=\"", .te_py_escape(payload$density), "\" data-print=\"", payload$print, "\" ",
    "data-rows=\"", payload$count, "\" data-full-count=\"", payload$fullCount, "\" data-materialization=\"", payload$window$materialization, "\" data-cols=\"", length(payload$columns), "\" ", .te_data_theme(tokens), ">"
  )
  body <- paste0(
    title_html, subtitle_html, palette_html, annotations, "\n", host, .te_toolbar(payload$interaction, payload$count, length(payload$columns), id, payload$window),

    "<div id=\"", id, "\" class=\"te-grid\" role=\"region\" aria-label=\"", escaped_caption, "\"></div>",
    "</div>\n", footnote_html
  )
  mount <- paste0("<script type=\"application/json\" id=\"", id, "-payload\">", payload_json, "</script>\n<script>TableEngineGrid.mount(\"", id, "\");</script>")
  if (isTRUE(embed)) {
    lines <- c(
      "<style>", style, "</style>",
      paste0("<section class=\"te-wrap\" ", .te_data_theme(tokens), " data-design-commit=\"", tokens$design_commit, "\" data-renderer=\"ag-grid-community\" data-ag-grid=\"", .te_ag_version, "\">"),
      body, "</section>", mount
    )
    return(paste0(paste(lines, collapse="\n"), "\n"))
  }
  lines <- c(
    "<!DOCTYPE html>",
    "<html lang=\"en\">",
    "<head>",
    "<meta charset=\"utf-8\">",
    "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">",
    paste0("<title>", escaped_caption, "</title>"),
    "<style>", style, "</style>",
    "</head>",
    "<body>",
    paste0("<main class=\"te-wrap\" ", .te_data_theme(tokens), " data-design-commit=\"", tokens$design_commit, "\" data-renderer=\"ag-grid-community\" data-ag-grid=\"", .te_ag_version, "\">"),
    body,
    "</main>",
    "<!-- AG Grid Community 36.3.0, MIT, Copyright 2015-2026 AG GRID LTD. TableEngine does not import Enterprise. -->",
    "<script>", .te_asset_text("ag-grid-community.min.js"), "</script>",
    "<script>", .te_asset_text("tableengine-grid.js"), "</script>",
    mount,
    "</body>",
    "</html>"
  )
  paste0(paste(lines, collapse="\n"), "\n")
}
