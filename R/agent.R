.te_agent_cache <- new.env(parent = emptyenv())

.te_agent_json <- function(name) {
  path <- system.file("agent", name, package = "TableEngine")
  if (!nzchar(path)) stop("LANGUAGE_UNAVAILABLE: agent metadata", call. = FALSE)
  jsonlite::fromJSON(path, simplifyVector = FALSE)
}

#' Machine-readable TableEngine capabilities.
#'
#' The manifest is generated from the maintained catalog and the installed
#' constructors. `discover()` is unchanged and still advises a governed
#' representation. `table_discover()` searches this manifest.
#'
#' @return The capability manifest.
#' @seealso [table_discover()], [explain_agent_error()]
agent_manifest <- function() {
  if (is.null(.te_agent_cache$manifest)) .te_agent_cache$manifest <- .te_agent_json("capabilities.json")
  .te_agent_cache$manifest
}

.te_agent_tokens <- function(text) {
  if (is.null(text) || !length(text)) return(character())
  parts <- unlist(strsplit(tolower(paste(text, collapse = " ")), "[^a-z0-9]+", perl = TRUE), use.names = FALSE)
  parts[nchar(parts) > 1L]
}

.te_agent_query_tokens <- function(query, synonyms, stopwords) {
  seen <- character()
  for (token in .te_agent_tokens(query)) {
    if (token %in% stopwords) next
    if (!token %in% seen) seen <- c(seen, token)
    extra <- synonyms[[token]]
    if (!is.null(extra)) for (item in extra) if (!item %in% stopwords && !item %in% seen) seen <- c(seen, item)
  }
  seen
}

.te_agent_phrase <- function(text) paste(.te_agent_tokens(text), collapse = " ")

.te_agent_contains_phrase <- function(raw, phrase) {
  want <- .te_agent_tokens(phrase)
  if (!length(want) || length(want) > length(raw)) return(FALSE)
  width <- length(want)
  for (index in seq_len(length(raw) - width + 1L)) {
    if (identical(raw[index:(index + width - 1L)], want)) return(TRUE)
  }
  FALSE
}

.te_agent_clause <- function(raw, clause) {
  any_tokens <- unlist(clause$any_tokens, use.names = FALSE)
  any_phrase <- unlist(clause$any_phrase, use.names = FALSE)
  if (is.null(any_tokens)) any_tokens <- character()
  if (is.null(any_phrase)) any_phrase <- character()
  if (!length(any_tokens) && !length(any_phrase)) return(FALSE)
  if (length(any_tokens) && any(any_tokens %in% raw)) return(TRUE)
  length(any_phrase) && any(vapply(any_phrase, function(item) .te_agent_contains_phrase(raw, item), logical(1)))
}

.te_agent_rule_delta <- function(rules, raw) {
  delta <- list()
  if (is.null(rules) || !length(rules)) return(delta)
  for (rule in rules) {
    when <- rule$when
    if (is.null(when) || !length(when)) next
    if (!all(vapply(when, function(clause) .te_agent_clause(raw, clause), logical(1)))) next
    unless <- rule$unless
    if (!is.null(unless) && length(unless) && any(vapply(unless, function(clause) .te_agent_clause(raw, clause), logical(1)))) next
    boost <- rule$boost
    if (!is.null(boost)) for (name in names(boost)) delta[[name]] <- (if (is.null(delta[[name]])) 0L else delta[[name]]) + as.integer(boost[[name]])
    penalize <- rule$penalize
    if (!is.null(penalize)) for (name in names(penalize)) delta[[name]] <- (if (is.null(delta[[name]])) 0L else delta[[name]]) - as.integer(penalize[[name]])
  }
  delta
}

.te_agent_phrase_bonus <- function(capability, raw) {
  phrases <- unlist(capability$phrases, use.names = FALSE)
  if (is.null(phrases) || !length(phrases)) return(0L)
  bonus <- 0L
  for (phrase in phrases) if (.te_agent_contains_phrase(raw, phrase)) bonus <- bonus + 6L
  min(bonus, 12L)
}

.te_agent_score <- function(capability, query, generic) {
  blob <- .te_agent_tokens(c(
    gsub(".", " ", capability$id, fixed = TRUE),
    capability$name,
    capability$description,
    unlist(capability$questions, use.names = FALSE),
    capability$keywords
  ))
  identity <- setdiff(.te_agent_tokens(gsub(".", " ", capability$id, fixed = TRUE)), generic)
  score <- 0L
  for (token in query) if (token %in% blob) score <- score + if (token %in% identity) 2L else 1L
  score
}

.te_agent_match <- function(capability, score) {
  list(
    id = capability$id,
    name = capability$name,
    status = capability$status,
    score = score,
    description = capability$description,
    r_entry = unlist(capability$r_entry, use.names = FALSE),
    python_entry = unlist(capability$python_entry, use.names = FALSE),
    constructors = unlist(capability$constructors, use.names = FALSE),
    required = unlist(capability$required, use.names = FALSE),
    unsupported = unlist(capability$unsupported, use.names = FALSE),
    limitations = unlist(capability$limitations, use.names = FALSE),
    scientific_ownership = capability$scientific_ownership,
    examples = unlist(capability$examples, use.names = FALSE),
    documentation = capability$documentation
  )
}

#' Search the interactive table API.
#'
#' Token overlap against the generated manifest. There is no model call.
#' `discover()` remains the governed-representation function.
#'
#' @param query A task sentence, such as `"freeze the identifier column"`.
#' @param limit Maximum matches, from 1 to 20.
#' @return Matches and the top example.
#' @seealso [agent_manifest()], [discover()]
table_discover <- function(query, limit = 5L) {
  if (!is.character(query) || length(query) != 1L || !nzchar(trimws(query))) stop("SPEC_FIELD: query", call. = FALSE)
  if (!is.numeric(limit) || length(limit) != 1L || is.na(limit) || limit < 1L || limit > 20L) stop("SPEC_BOUND: limit", call. = FALSE)
  manifest <- agent_manifest()
  generic <- unlist(manifest$id_prefixes, use.names = FALSE)
  qtokens <- .te_agent_query_tokens(query, manifest$synonyms, unlist(manifest$stopwords, use.names = FALSE))
  scored <- list()
  phrase <- .te_agent_phrase(query)
  raw <- .te_agent_tokens(query)
  delta <- .te_agent_rule_delta(manifest$contrast_rules, raw)
  for (capability in manifest$capabilities) {
    score <- .te_agent_score(capability, qtokens, generic)
    score <- score + .te_agent_phrase_bonus(capability, raw)
    if (!is.null(delta[[capability$id]])) score <- score + delta[[capability$id]]
    questions <- unlist(capability$questions, use.names = FALSE)
    if (nzchar(phrase) && length(questions) && any(vapply(questions, function(item) identical(.te_agent_phrase(item), phrase), logical(1)))) score <- score + 100L
    if (score > 0L) scored[[length(scored) + 1L]] <- list(score = score, id = capability$id, capability = capability)
  }
  if (!length(scored)) return(list(query = query, ambiguous = FALSE, matches = list(), example = NULL))
  scores <- vapply(scored, function(item) item$score, 0)
  ids <- vapply(scored, function(item) item$id, "")
  scored <- scored[order(-scores, ids)]
  chosen <- scored[seq_len(min(as.integer(limit), length(scored)))]
  top <- chosen[[1]]$capability
  ambiguous <- length(chosen) >= 2L && (chosen[[1]]$score - chosen[[2]]$score) <= 2L
  list(
    query = query,
    ambiguous = ambiguous,
    matches = lapply(chosen, function(item) .te_agent_match(item$capability, item$score)),
    example = list(id = top$id, python = top$python, r = top$r)
  )
}

.te_agent_code <- function(message) {
  text <- trimws(if (is.null(message)) "" else as.character(message))
  if (grepl(":", text, fixed = TRUE)) {
    head <- trimws(sub(":.*", "", text))
    if (grepl("^[A-Z][A-Z0-9_]*$", head)) return(head)
  }
  if (grepl("^[A-Z][A-Z0-9_]*$", text)) return(text)
  text
}

#' Explain a TableEngine error code.
#'
#' Known codes return the maintained guidance. An unknown code is reported as
#' unknown. The package message stays authoritative.
#'
#' @param message A `TableError` message or a bare code.
#' @return Guidance for an agent.
#' @seealso [table_discover()]
explain_agent_error <- function(message) {
  text <- trimws(if (is.null(message)) "" else as.character(message))
  code <- .te_agent_code(text)
  entry <- agent_manifest()$errors[[code]]
  if (is.null(entry)) {
    return(list(
      known = FALSE,
      code = if (nzchar(code)) code else NULL,
      error_class = "unknown",
      package_message = text,
      why = "This code is not in the agent error index. The package message is authoritative.",
      accepted = list(),
      alternative = NULL,
      example = NULL
    ))
  }
  list(
    known = TRUE,
    code = code,
    package_message = text,
    error_class = entry$error_class,
    why = entry$why,
    accepted = unlist(entry$accepted, use.names = FALSE),
    alternative = entry$alternative,
    example = entry$example
  )
}

.te_agent_integer <- function(values) {
  text <- vapply(values, function(value) {
    if (is.null(value)) return(NA_character_)
    if (is.character(value)) {
      if (!grepl("^-?(?:0|[1-9][0-9]*)$", value, perl = TRUE)) stop("INTEGER_RANGE", call. = FALSE)
      return(value)
    }
    if (is.logical(value) || !is.numeric(value) || length(value) != 1L || !is.finite(value) || abs(value) > 2^53 || value != trunc(value)) stop("INTEGER_RANGE", call. = FALSE)
    sprintf("%.0f", value)
  }, "")
  plain <- text[!is.na(text)]
  digits <- nchar(sub("^-", "", plain))
  wide <- length(plain) && (any(digits > 10L) || any(digits == 10L & abs(as.numeric(plain[digits == 10L])) > .Machine$integer.max))
  if (isTRUE(wide)) {
    # bit64 reserves INT64_MIN for NA and clamps overflow. Never admit either.
    magnitude <- sub("^-", "", plain)
    bound <- "9223372036854775807"
    if (any(nchar(magnitude) > 19L | (nchar(magnitude) == 19L & magnitude > bound))) stop("INTEGER_RANGE: outside exact R integer64 range", call. = FALSE)
    if (!requireNamespace("bit64", quietly = TRUE)) stop("LANGUAGE_UNAVAILABLE: bit64", call. = FALSE)
    result <- bit64::as.integer64(text)
    if (any(is.na(result[!is.na(text)])) || !identical(unname(as.character(result)[!is.na(text)]), unname(plain))) stop("INTEGER_RANGE: integer round trip", call. = FALSE)
    return(result)
  }
  as.integer(text)
}

.te_agent_column <- function(values, kind) {
  if (identical(kind, "integer")) return(.te_agent_integer(values))
  if (identical(kind, "number")) {
    return(vapply(values, function(value) {
      if (is.null(value)) return(NA_real_)
      if (is.logical(value) || !is.numeric(value) || length(value) != 1L || !is.finite(value)) stop("NONFINITE: expected a finite number", call. = FALSE)
      as.numeric(value)
    }, 0))
  }
  if (identical(kind, "logical")) {
    return(vapply(values, function(value) {
      if (is.null(value)) return(NA)
      if (!is.logical(value) || length(value) != 1L) stop("FORMAT_FLAG", call. = FALSE)
      value
    }, TRUE))
  }
  if (identical(kind, "character")) {
    return(vapply(values, function(value) {
      if (is.null(value)) return(NA_character_)
      if (!is.character(value)) stop("TARGET_VALUE", call. = FALSE)
      value
    }, ""))
  }
  stop("UNSUPPORTED_TYPE", call. = FALSE)
}

.te_agent_frame <- function(spec) {
  kinds <- spec$column_kinds
  if (is.null(kinds)) kinds <- list()
  built <- list()
  for (name in names(spec$columns)) {
    kind <- kinds[[name]]
    if (is.null(kind)) kind <- "number"
    built[[name]] <- .te_agent_column(spec$columns[[name]], kind)
  }
  data.table::as.data.table(built)
}

.te_agent_column_style <- function(items) {
  columns <- vapply(items, function(item) item$column, "")
  args <- list(column = unname(columns))
  fields <- c("digits", "percent", "scientific", "date", "grouping", "width", "minWidth", "maxWidth", "align", "header", "fontFamily", "fontSize", "color", "currency", "group", "groupShow")
  for (field in fields) {
    present <- list()
    for (item in items) if (field %in% names(item)) present[[item$column]] <- item[[field]]
    if (length(present)) args[[field]] <- present
  }
  do.call(ColumnStyleParams, args)
}

.te_agent_inspect <- function(table) {
  info <- Inspect(table)
  list(
    nrow = info$nrow,
    ncol = info$ncol,
    columns = I(as.character(info$columns)),
    theme = info$theme,
    extends = info$extends,
    density = info$density,
    authoring = isTRUE(info$authoring),
    values_digest = info$values_digest,
    conditional_rules = info$conditional_rules,
    types = table$types
  )
}

.te_agent_preview <- function(table, limit = 5L) {
  order <- as.character(table$order)
  nrow <- length(table$columns[[order[[1]]]])
  take <- min(as.integer(limit), nrow)
  rows <- list()
  if (take > 0L) {
    for (index in seq_len(take)) {
      row <- list()
      for (column in order) {
        value <- table$columns[[column]][[index]]
        if (is.null(value) || (length(value) == 1L && is.na(value))) {
          row[[column]] <- NA
        } else if (inherits(value, "integer64")) {
          row[[column]] <- format(value, scientific = FALSE, trim = TRUE)
        } else {
          row[[column]] <- value
        }
      }
      rows[[index]] <- row
    }
  }
  list(
    admitted_preview = I(rows),
    preview_note = "Admitted values, not formatted display text.",
    preview_rows = take,
    nrow = nrow,
    truncated = nrow > take
  )
}

.te_agent_spec_keys <- c(
  "columns", "column_kinds", "theme", "title", "subtitle", "caption", "density",
  "column_style", "interaction", "hierarchy", "uncertainty", "header_path",
  "footnotes", "chrome", "title_style", "text_style", "header_style",
  "cell_style", "conditional", "footnote_style", "annotation"
)

.te_agent_chars <- function(value) {
  if (is.character(value)) return(unname(value))
  if (is.list(value) && length(value) && all(vapply(value, function(item) is.character(item) && length(item) == 1L && !is.na(item), logical(1)))) {
    return(unlist(value, use.names = FALSE))
  }
  value
}

.te_agent_numbers <- function(value) {
  if (is.numeric(value)) return(unname(value))
  if (is.list(value) && length(value) && all(vapply(value, function(item) is.numeric(item) && length(item) == 1L && !is.na(item), logical(1)))) {
    return(unlist(value, use.names = FALSE))
  }
  value
}

.te_agent_style <- function(fun, value, allowed, code, required = character(), character_fields = character(), number_fields = character()) {
  if (!is.list(value) || is.null(names(value))) stop(code, call. = FALSE)
  if (length(setdiff(names(value), allowed)) || length(setdiff(required, names(value)))) stop(code, call. = FALSE)
  for (field in character_fields) if (!is.null(value[[field]])) value[[field]] <- .te_agent_chars(value[[field]])
  for (field in number_fields) if (!is.null(value[[field]])) value[[field]] <- .te_agent_numbers(value[[field]])
  do.call(fun, value)
}

# Validate nested shapes before selecting fields. Selective extraction must
# never turn a misspelling into a successful no-op.
.te_agent_nested <- function(spec) {
  object <- function(x, allowed, required=character()) {
    if (!is.list(x) || is.null(names(x)) || anyDuplicated(names(x)) || length(setdiff(names(x), allowed)) || length(setdiff(required, names(x)))) stop("SPEC_FIELD: nested configuration", call.=FALSE)
  }
  for (key in c("column_style", "header_path")) {
    x <- spec[[key]]
    if (is.null(x)) next
    if (!is.list(x) || !length(x) || !is.null(names(x))) stop("SPEC_SHAPE: nested configuration", call.=FALSE)
    for (item in x) {
      if (key == "column_style") object(item, c("column", "digits", "percent", "scientific", "date", "grouping", "width", "minWidth", "maxWidth", "align", "header", "fontFamily", "fontSize", "color", "currency", "group", "groupShow"), "column")
      else object(item, c("column", "level"), c("column", "level"))
    }
  }
  if (!is.null(spec$hierarchy)) {
    object(spec$hierarchy, c("column", "parent", "id"), "column")
    if (("parent" %in% names(spec$hierarchy)) != ("id" %in% names(spec$hierarchy))) stop("HIERARCHY_COLUMN", call.=FALSE)
  }
  if (!is.null(spec$uncertainty)) object(spec$uncertainty, c("estimate", "lower", "upper", "digits"), c("estimate", "lower", "upper"))
  if (!is.null(spec$interaction)) object(spec$interaction, setdiff(names(formals(InteractionParams)), "..."))
  if (!is.null(spec$chrome)) object(spec$chrome, setdiff(names(formals(ChromeParams)), "..."))
}

agent_table_from_spec <- function(spec) {
  if (!is.list(spec) || is.null(names(spec))) stop("TABLE_DATA", call. = FALSE)
  unknown <- setdiff(names(spec), .te_agent_spec_keys)
  if (length(unknown)) stop(paste0("SPEC_FIELD: ", paste(sort(unknown), collapse = ", ")), call. = FALSE)
  if (is.null(spec$columns)) stop("TABLE_DATA", call. = FALSE)
  .te_agent_nested(spec)
  frame <- .te_agent_frame(spec)
  args <- list(frame)
  if (!is.null(spec$theme)) args$theme <- spec$theme
  for (key in c("title", "subtitle", "caption", "density")) if (!is.null(spec[[key]])) args[[key]] <- spec[[key]]
  if (!is.null(spec$column_style)) args$ColumnStyleParams <- .te_agent_column_style(spec$column_style)
  if (!is.null(spec$interaction)) args$InteractionParams <- do.call(InteractionParams, spec$interaction)
  if (!is.null(spec$hierarchy)) {
    if (is.null(spec$hierarchy$parent)) args$HierarchyStyleParams <- HierarchyStyleParams(spec$hierarchy$column)
    else args$HierarchyStyleParams <- HierarchyStyleParams(spec$hierarchy$column, parent = spec$hierarchy$parent, id = spec$hierarchy$id)
  }
  if (!is.null(spec$uncertainty)) {
    if (is.null(spec$uncertainty$digits)) args$UncertaintyStyleParams <- UncertaintyStyleParams(spec$uncertainty$estimate, spec$uncertainty$lower, spec$uncertainty$upper)
    else args$UncertaintyStyleParams <- UncertaintyStyleParams(spec$uncertainty$estimate, spec$uncertainty$lower, spec$uncertainty$upper, digits = spec$uncertainty$digits)
  }
  if (!is.null(spec$header_path)) {
    columns <- vapply(spec$header_path, function(item) item$column, "")
    levels <- lapply(spec$header_path, function(item) if (is.character(item$level)) item$level else unlist(item$level, use.names = FALSE))
    args$HeaderPathParams <- HeaderPathParams(unname(columns), levels)
  }
  if (!is.null(spec$footnotes)) args$footnotes <- unlist(spec$footnotes, use.names = FALSE)
  if (!is.null(spec$chrome)) {
    chrome <- spec$chrome
    if (!is.null(chrome$palette)) chrome$palette <- unlist(chrome$palette, use.names = FALSE)
    args$ChromeParams <- do.call(ChromeParams, chrome)
  }
  if (!is.null(spec$title_style)) args$TitleStyleParams <- .te_agent_style(TitleStyleParams, spec$title_style, c("text", "subtext", "fontSize", "fontFamily", "fontWeight", "color", "backgroundColor", "show"), "SPEC_FIELD: title_style")
  if (!is.null(spec$text_style)) args$TextStyleParams <- .te_agent_style(TextStyleParams, spec$text_style, c("fontFamily", "fontSize", "color"), "SPEC_FIELD: text_style")
  if (!is.null(spec$header_style)) args$HeaderStyleParams <- .te_agent_style(HeaderStyleParams, spec$header_style, c("column", "fill", "color", "fontSize", "fontWeight", "align"), "SPEC_FIELD: header_style", character_fields = "column")
  if (!is.null(spec$cell_style)) args$CellStyleParams <- .te_agent_style(CellStyleParams, spec$cell_style, c("row", "column", "fill", "color", "note"), "SPEC_FIELD: cell_style", c("row", "column"), character_fields = "column", number_fields = "row")
  if (!is.null(spec$conditional)) args$ConditionalStyleParams <- .te_agent_style(ConditionalStyleParams, spec$conditional, c("column", "comparison", "value", "fill", "color", "clear"), "SPEC_FIELD: conditional", c("column", "comparison", "value"), character_fields = "column", number_fields = "value")
  if (!is.null(spec$footnote_style)) args$FootnoteStyleParams <- .te_agent_style(FootnoteStyleParams, spec$footnote_style, c("text", "marker"), "SPEC_FIELD: footnote_style", "text", character_fields = c("text", "marker"))
  if (!is.null(spec$annotation)) args$AnnotationStyleParams <- .te_agent_style(AnnotationStyleParams, spec$annotation, c("text", "column"), "SPEC_FIELD: annotation", "text", character_fields = "text")
  do.call(Table, args)
}

.te_agent_file <- function(output, info, extra = list()) {
  c(list(ok = TRUE, language = "r", path = output, bytes = unname(file.info(output)$size), inspect = info, body_returned = FALSE), extra)
}

agent_apply <- function(spec, mode = "validate", output = NULL, format = "html", element_id = "te-grid") {
  if (!mode %in% c("validate", "inspect", "render", "save", "open", "embed")) stop("SPEC_FIELD: mode", call. = FALSE)
  if (identical(mode, "open")) {
    if (is.null(output) || !nzchar(output)) stop("PATH_REFUSED", call. = FALSE)
    opened <- Open(output)
    if (is.list(opened) && identical(opened$constructor, "ThemeParams")) {
      return(list(ok = TRUE, language = "r", path = output, kind = "theme", name = opened$name, extends = opened$extends, body_returned = FALSE))
    }
    return(list(ok = TRUE, language = "r", path = output, kind = "table", inspect = .te_agent_inspect(opened), preview = .te_agent_preview(opened), body_returned = FALSE))
  }
  table <- agent_table_from_spec(spec)
  info <- .te_agent_inspect(table)
  if (identical(mode, "validate")) return(list(ok = TRUE, language = "r", inspect = info))
  if (identical(mode, "inspect")) return(list(ok = TRUE, language = "r", inspect = info, preview = .te_agent_preview(table)))
  if (is.null(output) || !nzchar(output)) stop("PATH_REFUSED", call. = FALSE)
  if (identical(mode, "render")) {
    Export(table, output, format = format)
    return(.te_agent_file(output, info))
  }
  if (identical(mode, "save")) {
    Save(table, output)
    return(.te_agent_file(output, info))
  }
  if (!is.character(element_id) || length(element_id) != 1L || !grepl("^[A-Za-z][A-Za-z0-9_-]{0,63}$", element_id)) stop("SPEC_FIELD: element_id", call. = FALSE)
  .ti_replace_file(output, Render(table, embed = TRUE, id = element_id))
  assets <- grid_assets()
  .te_agent_file(output, info, list(
    embed = TRUE, id = element_id, standalone = FALSE,
    assets = list(version = assets$version, license = assets$license, enterprise = isTRUE(assets$enterprise), script = assets$script, boot = assets$boot, style = assets$style)
  ))
}
