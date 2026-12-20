# Ordinary tables. Omission inherits. NULL resets to the theme. Themes are the pinned PlotEngine catalog.
.te_unset <- new.env(parent=emptyenv())
.te_state <- new.env(parent=emptyenv())
.te_operators <- c("gt", "gte", "lt", "lte", "eq", "neq", "between")
.te_forbidden <- c("significant", "significance", "favorable", "favourable", "good", "bad", "positive", "threshold")
.te_currency <- c(USD="$", EUR="\u20ac", GBP="\u00a3")
.te_aligns <- c("left", "right", "center")
.te_grids <- c("solid", "dashed", "dotted")
# Canonical identity is the LF byte image. CRLF and lone CR are transport only.
.te_canonical_sha256 <- "bc6244635defa88eea3d2211d92e3f1ed13251b6f1ffef61999c389b2d8a45a6"
.te_canonical_bytes <- 517857L
.te_theme_order <- c(
  "studio", "nocturne", "editorial", "aurora", "copper", "ink", "laboratory", "fieldnotes",
  "blueprint", "observatory", "clinical", "journal", "gazette", "folio", "atlas", "letterpress",
  "contrast-light", "contrast-dark", "signal", "vellum", "swiss", "graphite", "silence", "porcelain",
  "linen", "arctic", "slate", "velvet", "ember", "circuit", "bauhaus", "orchid"
)

.te_pin <- function() {
  if (!is.null(.te_state$pin)) return(.te_state$pin)
  path <- system.file("designs", "PLOTENGINE-PIN.json", package="TableEngine")
  if (!nzchar(path)) stop("DESIGN_PIN", call.=FALSE)
  .te_state$pin <- jsonlite::fromJSON(path, simplifyVector=FALSE)
  .te_state$pin
}
# Newline canonicalization only. A changed color, name, or byte still fails the digest.
.te_canonical_newlines <- function(raw) {
  if (!is.raw(raw) || any(raw == as.raw(0L))) stop("DESIGN_PIN", call.=FALSE)
  if (length(raw) >= 3L && identical(raw[seq_len(3L)], as.raw(c(0xef, 0xbb, 0xbf)))) stop("DESIGN_PIN", call.=FALSE)
  cr <- as.raw(13L)
  lf <- as.raw(10L)
  if (!length(raw) || !any(raw == cr)) return(raw)
  nxt <- c(raw[-1L], as.raw(0L))
  kept <- raw[!(raw == cr & nxt == lf)]
  kept[kept == cr] <- lf
  kept
}
.te_catalog_from_raw <- function(raw) {
  canonical <- .te_canonical_newlines(raw)
  if (!identical(length(canonical), .te_canonical_bytes)) stop("DESIGN_PIN", call.=FALSE)
  if (!identical(digest::digest(canonical, algo="sha256", serialize=FALSE), .te_canonical_sha256)) stop("DESIGN_PIN", call.=FALSE)
  pin <- .te_pin()
  if (!identical(pin$sha256, .te_canonical_sha256) || !identical(as.integer(pin$bytes), .te_canonical_bytes) || !identical(pin$canonical, "lf")) stop("DESIGN_PIN", call.=FALSE)
  if (!identical(pin$commit, "a44d2988333ed5a86762453b75086a9eb6221be2") || !identical(pin$contract, "plotengine.designs") || !identical(as.integer(pin$themes), 32L)) stop("DESIGN_PIN", call.=FALSE)
  text <- rawToChar(canonical)
  Encoding(text) <- "UTF-8"
  catalog <- jsonlite::fromJSON(text, simplifyVector=FALSE)
  if (!identical(catalog$contract, "plotengine.designs") || !identical(catalog$version, "1.0")) stop("DESIGN_PIN", call.=FALSE)
  if (!identical(names(catalog$entries), .te_theme_order)) stop("DESIGN_PIN", call.=FALSE)
  if (!identical(catalog$entries$nocturne$native$backgroundColor, "#100C2A")) stop("DESIGN_PIN", call.=FALSE)
  for (name in .te_theme_order) {
    entry <- catalog$entries[[name]]
    if (!identical(entry$name, name) || is.null(entry$native) || !length(entry$settings$colors)) stop("DESIGN_PIN", call.=FALSE)
  }
  catalog
}
.te_catalog <- function() {
  if (!is.null(.te_state$catalog)) return(.te_state$catalog)
  path <- system.file("designs", "plotengine-curated-1.0.json", package="TableEngine")
  if (!nzchar(path)) stop("DESIGN_PIN", call.=FALSE)
  size <- file.info(path)$size
  raw <- readBin(path, "raw", size)
  if (!identical(length(raw), as.integer(size))) stop("DESIGN_PIN", call.=FALSE)
  .te_state$catalog <- .te_catalog_from_raw(raw)
  .te_state$catalog
}
#' The 32 built-in theme names, in pinned order.
#'
#' The default table theme is `nocturne`. `light` and `dark` are not in this list.
#' Those two words belong to `style_table()`.
#'
#' @return A character vector.
#' @seealso [theme_tokens()], [ThemeParams()]
#' @examples
#' theme_names()
theme_names <- function() names(.te_catalog()$entries)
#' Administrative defaults for a standalone table.
#'
#' `density` here is `comfortable`. HTML also accepts `compact`. The governed
#' document density `spacious` is not an HTML density. `never_inferred` lists
#' decisions `Render` does not invent.
#'
#' @return A named list.
#' @examples
#' table_defaults()$theme
table_defaults <- function() {
  .te_catalog()
  pin <- .te_pin()
  list(
    theme="nocturne", density="comfortable", numeric_align="right", text_align="left",
    missing_display="missing", suppressed_display="suppressed", currency_digits=2L,
    design_commit=pin$commit, design_sha256=.te_canonical_sha256,
    chart_grid_translation="A table always draws a 1px separator in the theme grid color. chart_grid records whether the chart itself showed that line.",
    never_inferred=list("aggregation authority", "currency conversion", "favorable outcome", "significance", "suppression", "thresholds", "uncertainty intervals", "units")
  )
}
.te_sort <- function(x) {
  if (is.list(x)) {
    if (!is.null(names(x))) x <- x[order(names(x), method="radix")]
    x <- lapply(x, .te_sort)
  }
  x
}
# Historical jsonlite digits=NA stays when it round-trips. Otherwise the token
# uses the host's 17-digit spelling. Negative zero is -0.0 so Open keeps the sign.
.te_number_tokens <- function(values) {
  if (any(is.nan(values)) || any(!is.na(values) & !is.finite(values))) stop("NONFINITE", call.=FALSE)
  short <- rep("null", length(values))
  present <- !is.na(values)
  # Integral binary64 values in the R integer range have the same 15g
  # spelling as their integer decimal representation. Preserve signed zero.
  whole <- present & abs(values) <= .Machine$integer.max & values == trunc(values)
  if (any(whole)) short[whole] <- as.character(as.integer(values[whole]))
  negative_zero <- present & values == 0 & (1 / values) < 0
  short[negative_zero] <- "-0.0"
  other <- which(present & !whole)
  if (length(other)) {
    x <- values[other]
    # Prices and rates often repeat. Reuse spellings only within this call
    # and only for exact values; signed zero was handled above.
    restore <- NULL
    if (length(x) >= 256L) {
      distinct <- unique(x)
      if (length(distinct) <= 0.75 * length(x)) {
        restore <- match(x, distinct)
        x <- distinct
      }
    }
    probe <- length(x) >= 64L
    if (length(x) >= 512L) {
      sample <- x[seq(1L, length(x), length.out = 32L)]
      probe <- sum(.Call(te_needs_long_decimal, sample)) >= 4L
    }
    longer <- if (probe) .Call(te_needs_long_decimal, x) else rep(FALSE, length(x))
    unknown <- which(!longer)
    token <- character(length(x))
    if (length(unknown)) {
      token[unknown] <- sprintf("%.15g", x[unknown])
      parsed <- suppressWarnings(as.numeric(token[unknown]))
      longer[unknown] <- is.na(parsed) | parsed != x[unknown]
    }
    if (any(longer)) token[longer] <- .te_long_tokens(x[longer])
    short[other] <- if (is.null(restore)) token else token[restore]
  }
  short
}
.te_long_tokens <- function(x) {
  if (length(x) < 64L || .Platform$OS.type != "windows" ||
      getRversion() != "4.5.2" || Sys.localeconv()[["decimal_point"]] != ".")
    return(sprintf("%.17g", x))
  token <- .Call(te_fixed17_tokens, x)
  fallback <- is.na(token)
  if (any(fallback)) token[fallback] <- sprintf("%.17g", x[fallback])
  token
}
.te_json_array <- function(tokens) structure(paste0("[", paste(tokens, collapse=","), "]"), class="json")
.te_number_json <- function(values) {
  numbers <- .Call(te_number_values, values)
  if (!is.null(numbers)) {
    if (length(numbers) >= 64L && .Platform$OS.type == "windows" &&
        getRversion() == "4.5.2" && Sys.localeconv()[["decimal_point"]] == ".") {
      encoded <- .Call(te_decimal_array, numbers, .te_number_tokens)
      if (!is.null(encoded)) return(structure(encoded, class="json"))
    }
    return(.te_json_array(.te_number_tokens(numbers)))
  }
  n <- length(values)
  if (!n) return(.te_json_array(character()))
  missing <- vapply(values, is.null, logical(1))
  nums <- rep(NA_real_, n)
  if (any(!missing)) {
    present <- values[!missing]
    if (any(vapply(present, function(value) is.logical(value) || !is.numeric(value), logical(1)))) stop("NONFINITE", call.=FALSE)
    got <- as.numeric(unlist(present, use.names=FALSE))
    if (any(!is.finite(got))) stop("NONFINITE", call.=FALSE)
    nums[!missing] <- got
  }
  .te_json_array(.te_number_tokens(nums))
}
.te_integer_tokens <- function(text) {
  if (!length(text)) return(character())
  if (!all(grepl("^-?(0|[1-9][0-9]*)$", text))) stop("INTEGER_RANGE", call.=FALSE)
  num <- suppressWarnings(as.numeric(text))
  unquoted <- !is.na(num) & is.finite(num) & abs(num) <= 2^53 & sprintf("%.0f", num) == text
  out <- text
  if (any(!unquoted)) out[!unquoted] <- paste0("\"", text[!unquoted], "\"")
  out
}
.te_integer_needs_tokens <- function(values) {
  any(vapply(values, function(value) {
    if (is.null(value) || is.integer(value)) return(FALSE)
    TRUE
  }, logical(1)))
}
.te_integer_json <- function(values) {
  n <- length(values)
  tokens <- rep("null", n)
  present <- which(!vapply(values, is.null, logical(1)))
  if (length(present)) {
    text <- character(length(present))
    for (j in seq_along(present)) {
      value <- values[[present[[j]]]]
      if (is.integer(value)) text[[j]] <- as.character(value)
      else if (is.numeric(value)) {
        if (!is.finite(value) || value != round(value) || abs(value) > 2^53) stop("INTEGER_RANGE", call.=FALSE)
        text[[j]] <- sprintf("%.0f", value)
      } else if (is.character(value)) text[[j]] <- value
      else stop("INTEGER_RANGE", call.=FALSE)
    }
    tokens[present] <- .te_integer_tokens(text)
  }
  .te_json_array(tokens)
}
.te_integer64_cells <- function(column) {
  text <- as.character(column)
  missing <- is.na(column)
  n <- length(column)
  if (!any(!missing)) return(rep(list(NULL), n))
  present <- text[!missing]
  num <- suppressWarnings(as.numeric(present))
  fits <- !is.na(num) & abs(num) <= .Machine$integer.max & sprintf("%.0f", num) == present
  if (all(fits)) {
    out <- rep(NA_integer_, n)
    out[!missing] <- as.integer(present)
    return(.te_nulls(as.list(out), missing))
  }
  out <- vector("list", n)
  at <- which(!missing)
  for (j in seq_along(at)) {
    if (fits[[j]]) out[[at[[j]]]] <- as.integer(present[[j]]) else out[[at[[j]]]] <- present[[j]]
  }
  out
}
.te_encoded_column <- function(values, type) {
  if (identical(type, "number")) return(.te_number_json(values))
  if (identical(type, "integer") && .te_integer_needs_tokens(values)) return(.te_integer_json(values))
  NULL
}
.te_portable_columns <- function(columns, types) {
  out <- columns
  for (name in names(columns)) {
    encoded <- .te_encoded_column(columns[[name]], types[[name]])
    if (!is.null(encoded)) out[[name]] <- encoded
  }
  out
}
.te_restore_numbers <- function(values) {
  n <- length(values)
  if (!n) return(list())
  missing <- vapply(values, is.null, logical(1))
  nums <- rep(NA_real_, n)
  if (any(!missing)) {
    present <- values[!missing]
    if (any(vapply(present, function(value) is.logical(value) || is.character(value) || !is.numeric(value), logical(1)))) stop("NONFINITE", call.=FALSE)
    got <- as.numeric(unlist(present, use.names=FALSE))
    if (any(!is.finite(got))) stop("NONFINITE", call.=FALSE)
    wide <- vapply(present, function(value) is.integer(value) && abs(value) > 2^53, logical(1))
    if (any(wide)) stop("NONFINITE", call.=FALSE)
    nums[!missing] <- got
  }
  .te_nulls(as.list(nums), missing)
}
.te_restore_integers <- function(values) {
  n <- length(values)
  if (!n) return(list())
  missing <- vapply(values, is.null, logical(1))
  if (all(missing)) return(rep(list(NULL), n))
  present <- values[!missing]
  if (all(vapply(present, is.integer, logical(1)))) {
    out <- rep(NA_integer_, n)
    out[!missing] <- unlist(present, use.names=FALSE)
    return(.te_nulls(as.list(out), missing))
  }
  out <- vector("list", n)
  for (i in seq_len(n)) {
    value <- values[[i]]
    if (is.null(value)) next
    if (is.logical(value)) stop("INTEGER_RANGE", call.=FALSE)
    if (is.integer(value)) {
      out[[i]] <- value
    } else if (is.character(value)) {
      if (!grepl("^-?(0|[1-9][0-9]*)$", value)) stop("INTEGER_RANGE", call.=FALSE)
      num <- suppressWarnings(as.numeric(value))
      if (!is.na(num) && abs(num) <= .Machine$integer.max && sprintf("%.0f", num) == value) out[[i]] <- as.integer(value) else out[[i]] <- value
    } else if (is.numeric(value)) {
      if (!is.finite(value) || value != round(value) || abs(value) > 2^53) stop("INTEGER_RANGE", call.=FALSE)
      if (abs(value) <= .Machine$integer.max) out[[i]] <- as.integer(value) else out[[i]] <- sprintf("%.0f", value)
    } else stop("INTEGER_RANGE", call.=FALSE)
  }
  out
}
.te_restore_columns <- function(columns, types) {
  for (name in names(columns)) {
    type <- types[[name]]
    if (identical(type, "number")) columns[[name]] <- .te_restore_numbers(columns[[name]])
    else if (identical(type, "integer")) columns[[name]] <- .te_restore_integers(columns[[name]])
  }
  columns
}
# Plain integer lists and AsIs integer vectors are the same JSON as jsonlite,
# including null for a missing cell. Length-1 lists stay unboxed. AsIs doubles,
# matrices, NaN, and Inf stay with jsonlite: .te_number_json spells signed zero
# as -0.0 and refuses non-finite values, which would change those bytes.
.te_integer_list_json <- function(values) {
  n <- length(values)
  missing <- vapply(values, is.null, logical(1))
  tokens <- rep("null", n)
  if (any(!missing)) {
    present <- values[!missing]
    ok <- vapply(present, function(value) is.integer(value) && length(value) == 1L && !is.na(value), logical(1))
    if (!all(ok)) return(NULL)
    tokens[!missing] <- as.character(unlist(present, recursive=FALSE, use.names=FALSE))
  }
  .te_json_array(tokens)
}
.te_number_list_json <- function(values) {
  missing <- vapply(values, is.null, logical(1))
  if (any(!missing)) {
    present <- values[!missing]
    ok <- vapply(present, function(value) is.double(value) && length(value) == 1L && !is.na(value) && is.finite(value), logical(1))
    if (!all(ok)) return(NULL)
  }
  .te_number_json(values)
}
.te_integer_atomic_json <- function(values) {
  tokens <- rep("null", length(values))
  ok <- !is.na(values)
  if (any(ok)) tokens[ok] <- as.character(values[ok])
  .te_json_array(tokens)
}
.te_preencode_unnamed <- function(values) {
  n <- length(values)
  if (n < 2L) return(NULL)
  missing <- vapply(values, is.null, logical(1))
  if (all(missing)) return(.te_json_array(rep("null", n)))
  item <- values[[which.min(missing)]]
  if (is.integer(item) && length(item) == 1L) return(.te_integer_list_json(values))
  if (is.double(item) && length(item) == 1L) return(.te_number_list_json(values))
  NULL
}
.te_preencode <- function(x) {
  if (inherits(x, "json")) return(x)
  if (is.list(x)) {
    if (!is.null(names(x))) {
      x[] <- lapply(x, .te_preencode)
      return(x)
    }
    if (length(x) == 1L) {
      if (is.list(x[[1L]]) || inherits(x[[1L]], "AsIs")) x[[1L]] <- .te_preencode(x[[1L]])
      return(x)
    }
    encoded <- .te_preencode_unnamed(x)
    if (!is.null(encoded)) return(encoded)
    if (length(x) && any(vapply(x, is.list, logical(1)))) x[] <- lapply(x, .te_preencode)
    return(x)
  }
  if (inherits(x, "AsIs") && is.integer(x) && is.null(dim(x))) return(.te_integer_atomic_json(x))
  x
}
.te_json <- function(x) as.character(jsonlite::toJSON(.te_preencode(.te_sort(x)), auto_unbox=TRUE, null="null", na="null", digits=NA, json_verbatim=TRUE))
.te_empty <- function() setNames(list(), character())
.te_put <- function(object, key, value) {
  object[key] <- list(value)
  object
}
# A structural copy. Update must not alias the previous presentation, and it
# must not send that presentation through JSON: JSON turns integers into doubles.
.te_clone <- function(x) {
  if (!is.list(x)) return(x)
  if (is.null(names(x))) {
    out <- vector("list", length(x))
    for (i in seq_along(x)) if (!is.null(x[[i]])) out[[i]] <- .te_clone(x[[i]])
    return(out)
  }
  out <- .te_empty()
  for (name in names(x)) out <- .te_put(out, name, .te_clone(x[[name]]))
  out
}
.te_supplied <- function(constructor, supplied) {
  keep <- !vapply(supplied, function(value) identical(value, .te_unset), logical(1))
  supplied <- supplied[keep]
  if (!length(supplied)) supplied <- .te_empty()
  list(constructor=constructor, supplied=supplied)
}
.te_color <- function(value, optional=FALSE) {
  if (optional && is.null(value)) return(NULL)
  if (!is.character(value) || length(value) != 1L || !grepl("^#([0-9A-Fa-f]{3}|[0-9A-Fa-f]{6})$", value)) stop("COLOR_VALUE", call.=FALSE)
  value
}
.te_font_size <- function(value, low, high) {
  if (is.null(value)) return(NULL)
  if (is.logical(value) || !is.numeric(value) || length(value) != 1L || is.na(value) || value != as.integer(value) || value < low || value > high) stop("FONT_SIZE", call.=FALSE)
  as.integer(value)
}
.te_family <- function(value) {
  if (is.null(value)) return(NULL)
  if (!is.character(value) || length(value) != 1L || !grepl("^[A-Za-z0-9][A-Za-z0-9 ,\\-]*$", value)) stop("FONT_FAMILY", call.=FALSE)
  value
}
.te_flag <- function(value) {
  if (is.null(value)) return(NULL)
  if (!is.logical(value) || length(value) != 1L || is.na(value)) stop("FORMAT_FLAG", call.=FALSE)
  value
}
.te_weight <- function(value) {
  if (is.null(value)) return(NULL)
  if (!is.numeric(value) || length(value) != 1L || !(as.integer(value) %in% c(400L, 500L, 600L, 700L))) stop("FONT_WEIGHT", call.=FALSE)
  as.integer(value)
}
.te_optional <- function(value, fun) if (identical(value, .te_unset)) .te_unset else fun(value)
# `column` is the target list. Names on it would be a second addressing scheme.
.te_target_names <- function(column) {
  if (!is.character(column) || !length(column) || anyNA(column) || any(!nzchar(column))) stop("COLUMN_UNKNOWN", call.=FALSE)
  if (!is.null(names(column)) && any(nzchar(names(column)))) stop("TARGET_NAMES", call.=FALSE)
  column <- unname(column)
  if (anyDuplicated(column)) stop("TARGET_DUPLICATE", call.=FALSE)
  column
}
.te_property_mode <- function(value) {
  if (!is.vector(value)) stop("TARGET_VALUE", call.=FALSE)
  labels <- names(value)
  if (is.null(labels) || !any(nzchar(labels))) return("positional")
  if (any(!nzchar(labels))) stop("TARGET_NAMES", call.=FALSE)
  if (anyDuplicated(labels)) stop("TARGET_DUPLICATE", call.=FALSE)
  "named"
}
# NULL clears every target. An unnamed length-1 atomic value broadcasts.
# An explicit list is positional, so a length-one list is not a scalar.
# A longer unnamed value must cover every target. A named value touches only its names.
.te_map_property <- function(targets, value) {
  if (is.null(value)) return(setNames(rep(list(NULL), length(targets)), targets))
  mode <- .te_property_mode(value)
  if (identical(mode, "named")) {
    if (length(setdiff(names(value), targets))) stop("TARGET_UNKNOWN", call.=FALSE)
    return(as.list(value))
  }
  value <- unname(value)
  n <- length(targets)
  if (is.list(value)) {
    if (length(value) != n) stop("TARGET_LENGTH", call.=FALSE)
    return(setNames(value, targets))
  }
  if (length(value) == 1L) return(setNames(rep(list(value[[1L]]), n), targets))
  if (length(value) != n) stop("TARGET_LENGTH", call.=FALSE)
  setNames(lapply(seq_len(n), function(i) value[[i]]), targets)
}
.te_checked_map <- function(targets, value, validate) {
  if (is.null(value) || (is.atomic(value) && is.vector(value) &&
      length(value) == 1L && is.null(names(value)))) {
    return(setNames(rep(list(validate(value)), length(targets)), targets))
  }
  lapply(.te_map_property(targets, value), validate)
}
.te_collect <- function(targets, mapped) {
  # Match each property once. A present NULL clears a setting, an absent key leaves it alone.
  positions <- lapply(mapped, function(values) match(targets, names(values), nomatch=0L))
  if (!length(positions)) return(list())
  touched <- which(as.logical(Reduce("|", positions)))
  lapply(touched, function(i) {
    slot <- list(column=targets[[i]])
    for (key in names(mapped)) {
      at <- positions[[key]][[i]]
      if (at) slot[key] <- mapped[[key]][at]
    }
    if ("group" %in% names(slot)) slot["header_path"] <- list(NULL)
    slot
  })
}
.te_digits <- function(value) {
  if (is.null(value)) return(NULL)
  if (is.logical(value) || !is.numeric(value) || length(value) != 1L || is.na(value) || value != as.integer(value) || value < 0 || value > 12) stop("DIGITS", call.=FALSE)
  as.integer(value)
}
.te_width <- function(value, argument="width") {
  if (is.null(value)) return(NULL)
  if (is.logical(value) || !is.numeric(value) || length(value) != 1L || is.na(value) || value != as.integer(value) || value < 48 || value > 1200) stop(sprintf("WIDTH: ColumnStyleParams(%s=) requires an integer from 48 to 1200 pixels.", argument), call.=FALSE)
  as.integer(value)
}
.te_refuse_width_assignment <- function(slot) {
  column <- if (is.null(slot$column) || !nzchar(slot$column)) "?" else slot$column
  min_width <- slot$minWidth
  max_width <- slot$maxWidth
  width <- slot$width
  if (!is.null(min_width) && !is.null(max_width) && min_width > max_width) stop(sprintf("WIDTH_BOUNDS: column %s minWidth %s is greater than maxWidth %s", column, min_width, max_width), call.=FALSE)
  if (!is.null(width) && !is.null(min_width) && width < min_width) stop(sprintf("WIDTH_BOUNDS: column %s width %s is outside %s to %s", column, width, min_width, if (is.null(max_width)) "the maximum" else max_width), call.=FALSE)
  if (!is.null(width) && !is.null(max_width) && width > max_width) stop(sprintf("WIDTH_BOUNDS: column %s width %s is outside %s to %s", column, width, if (is.null(min_width)) "the minimum" else min_width, max_width), call.=FALSE)
}
.te_column_widths <- function(header, numeric, style, column) {
  if (is.null(style)) style <- .te_empty()
  explicit <- style$width
  min_width <- style$minWidth
  max_width <- style$maxWidth
  if (!is.null(min_width) && !is.null(max_width) && min_width > max_width) stop(sprintf("WIDTH_BOUNDS: column %s minWidth %s is greater than maxWidth %s", column, as.integer(min_width), as.integer(max_width)), call.=FALSE)
  cap <- if (isTRUE(numeric)) 280L else 520L
  floor <- if (isTRUE(numeric)) 96L else 120L
  default_min <- as.integer(min(cap, max(floor, nchar(header) * 7L + 36L)))
  default_max <- cap
  fixed <- !is.null(explicit) && !is.na(explicit) && as.numeric(explicit) != 0 && is.null(min_width) && is.null(max_width)
  if (fixed) {
    width <- as.integer(explicit)
    return(list(width=width, min=width, max=width))
  }
  resolved_min <- if (is.null(min_width)) default_min else as.integer(min_width)
  resolved_max <- if (is.null(max_width)) default_max else as.integer(max_width)
  if (!is.null(max_width) && is.null(min_width) && resolved_min > resolved_max) resolved_min <- resolved_max
  if (resolved_min > resolved_max) stop(sprintf("WIDTH_BOUNDS: column %s minWidth %s is greater than maxWidth %s", column, resolved_min, resolved_max), call.=FALSE)
  if (!is.null(explicit) && !is.na(explicit) && as.numeric(explicit) != 0) {
    width <- as.integer(explicit)
    if (width < resolved_min || width > resolved_max) stop(sprintf("WIDTH_BOUNDS: column %s width %s is outside %s to %s", column, width, resolved_min, resolved_max), call.=FALSE)
    return(list(width=width, min=resolved_min, max=resolved_max))
  }
  list(width=NULL, min=resolved_min, max=resolved_max)
}
.te_align <- function(value) {
  if (is.null(value)) return(NULL)
  if (!is.character(value) || length(value) != 1L || !(value %in% .te_aligns)) stop("ALIGN", call.=FALSE)
  value
}
.te_currency_code <- function(value) {
  if (is.null(value)) return(NULL)
  if (!is.character(value) || length(value) != 1L || is.na(match(value, names(.te_currency)))) stop("CURRENCY_UNKNOWN", call.=FALSE)
  value
}
.te_header_text <- function(value) {
  if (is.null(value)) return(NULL)
  if (!is.character(value) || length(value) != 1L || is.na(value)) stop("TARGET_VALUE", call.=FALSE)
  value
}
.te_column_path <- function(style) {
  if (is.null(style)) return(character())
  path <- style$header_path
  if (is.list(path) && length(path)) {
    path <- unlist(path, use.names=FALSE)
    if (is.character(path) && length(path)) return(path)
  }
  if (is.character(path) && length(path)) return(path)
  group <- style$group
  if (is.character(group) && length(group) == 1L && !is.na(group) && nzchar(group)) return(group)
  character()
}
.te_group_label <- function(value) {
  if (is.null(value)) return(NULL)
  if (!is.character(value) || length(value) != 1L || is.na(value) || !nzchar(value)) stop("HEADER_GROUP", call.=FALSE)
  value
}
.te_group_show <- function(value) {
  if (is.null(value)) return(NULL)
  if (!is.character(value) || length(value) != 1L || is.na(value) || !(value %in% c("open", "closed", "always"))) stop("GROUP_SHOW", call.=FALSE)
  value
}
# One path is an unnamed character vector, outer group first. Names are refused
# so a path cannot be read as a per-column assignment.
.te_one_path <- function(value) {
  if (is.null(value) || !is.character(value) || !length(value) || anyNA(value) || any(!nzchar(value))) stop("HEADER_GROUP", call.=FALSE)
  if (!is.null(names(value)) && any(nzchar(names(value)))) stop("TARGET_NAMES", call.=FALSE)
  unname(value)
}
.te_row_index <- function(row) {
  if (is.logical(row) || !is.numeric(row) || !length(row) || anyNA(row) || any(row != as.integer(row)) || any(row < 1)) stop("CELL_ROW", call.=FALSE)
  if (!is.null(names(row)) && any(nzchar(names(row)))) stop("TARGET_NAMES", call.=FALSE)
  as.integer(unname(row))
}
.te_named_keys <- function(value) {
  if (is.null(value)) return(character())
  labels <- names(value)
  if (is.null(labels) || !any(nzchar(labels))) return(character())
  labels
}
.te_threshold <- function(comparison, value) {
  if (is.null(value)) stop("CONDITIONAL_COMPARISON", call.=FALSE)
  if (comparison %in% c("eq", "neq") && is.character(value) && length(value) == 1L && !is.na(value)) return(unname(value))
  if (is.logical(value) || !is.numeric(value) || length(value) != 1L || anyNA(value) || !is.finite(value)) stop("CONDITIONAL_COMPARISON", call.=FALSE)
  unname(value)
}

#' Title and subtitle text, type, and color.
#'
#' Pass the result to `TitleStyleParams=` on [Table()], [Update()], or
#' [ThemeParams()]. Omit an argument to leave that property unset. `NULL`
#' resets it to the theme or built-in default. `show = FALSE` hides the title.
#' [Update()] merges onto the current title style.
#'
#' `fontSize` is an integer from 12 to 48. `fontWeight` is 400, 500, 600, or
#' 700. `color` and `backgroundColor` are hex colors such as `"#112233"`.
#' `fontFamily` is a family name such as `"Georgia, serif"`.
#'
#' `text` and [Table()]'s `title` must be the same string when both are
#' supplied and `title` is not `NULL`. A mismatch raises `TITLE_CONFLICT`.
#'
#' @param text,subtext Character string, or `NULL` to reset.
#' @param fontSize Integer from 12 to 48, or `NULL`.
#' @param fontFamily Font family, or `NULL`.
#' @param fontWeight 400, 500, 600, or 700, or `NULL`.
#' @param color,backgroundColor Hex color, or `NULL`.
#' @param show `TRUE` or `FALSE`. `FALSE` hides the title element.
#' @return A title-style object.
#' @usage TitleStyleParams(text, subtext, fontSize, fontFamily, fontWeight, color, backgroundColor, show)
#' @seealso [TextStyleParams()], [Table()]
#' @examples
#' TitleStyleParams(fontSize = 24, fontWeight = 700, color = "#112233")
TitleStyleParams <- function(text=.te_unset, subtext=.te_unset, fontSize=.te_unset, fontFamily=.te_unset, fontWeight=.te_unset, color=.te_unset, backgroundColor=.te_unset, show=.te_unset) {
  .te_supplied("TitleStyleParams", list(
    text=text, subtext=subtext,
    fontSize=.te_optional(fontSize, function(v) .te_font_size(v, 12, 48)),
    fontFamily=.te_optional(fontFamily, .te_family),
    fontWeight=.te_optional(fontWeight, .te_weight),
    color=.te_optional(color, function(v) .te_color(v, TRUE)),
    backgroundColor=.te_optional(backgroundColor, function(v) .te_color(v, TRUE)),
    show=.te_optional(show, .te_flag)
  ))
}
#' Body family, size, and color.
#'
#' `fontSize` is an integer from 10 to 32. `color` is a hex color. When
#' `color` and [ChromeParams()] `foreground` are both set, they must match.
#' A mismatch raises `CHROME_CONFLICT`. [Update()] merges onto the current
#' body style. `NULL` clears one property.
#'
#' @param fontFamily Font family, or `NULL`.
#' @param fontSize Integer from 10 to 32, or `NULL`.
#' @param color Hex color, or `NULL`.
#' @return A body-style object.
#' @usage TextStyleParams(fontFamily, fontSize, color)
#' @seealso [TitleStyleParams()], [ChromeParams()]
#' @examples
#' TextStyleParams(fontSize = 16, color = "#112233")
TextStyleParams <- function(fontFamily=.te_unset, fontSize=.te_unset, color=.te_unset) {
  .te_supplied("TextStyleParams", list(
    fontFamily=.te_optional(fontFamily, .te_family),
    fontSize=.te_optional(fontSize, function(v) .te_font_size(v, 10, 32)),
    color=.te_optional(color, function(v) .te_color(v, TRUE))
  ))
}
#' Alignment, width, numeric format, color, and one header band.
#'
#' One call addresses every named column. A scalar applies to each targeted
#' column. A named vector changes only the columns it names. An unnamed
#' vector must contain one value per targeted column, in order. A list of
#' `ColumnStyleParams` objects is refused.
#'
#' `column = "*"` means every column. On a table, that wildcard is stored on
#' the columns present when the table is finished. On a [ThemeParams()], `*`
#' follows whatever columns the table has. An unknown column raises
#' `COLUMN_UNKNOWN`.
#'
#' `digits` is an integer from 0 to 12. `percent`, `scientific`, `date`, and
#' `grouping` are `TRUE` or `FALSE`. `width`, `minWidth`, and `maxWidth` are
#' integers from 48 to 1200. `width` alone fixes the column. `minWidth` and
#' `maxWidth` are independent bounds. `NULL` resets one of them. `minWidth`
#' greater than `maxWidth`, or a `width` outside those bounds, raises
#' `WIDTH_BOUNDS`.
#' `align` is `"left"`, `"right"`, or `"center"`. `currency` is `"USD"`,
#' `"EUR"`, or `"GBP"`. `group` is one header-band label. `groupShow` is
#' `"open"`, `"closed"`, or `"always"` for a column inside a header group.
#' `"closed"` is the supplied column that stays visible when that group is
#' collapsed. TableEngine does not calculate a stand-in. `header` is the
#' column label. `fontSize` is an integer from 10 to 32. `NULL` clears one
#' property. [Update()] merges by column and does not restyle columns the
#' new call omits.
#'
#' Currency and percent together on one column are refused. The message is
#' `FORMAT_CONFLICT` and names that column and both formats.
#'
#' @param column Column names, or `"*"`.
#' @param digits,percent,scientific,date,grouping,width,minWidth,maxWidth,align,header,fontFamily,fontSize,color,currency,group,groupShow Values for the selected columns. See the description for the accepted values.
#' @return A column-style object.
#' @usage ColumnStyleParams(column, digits, percent, scientific, date, grouping, width, minWidth, maxWidth, align, header, fontFamily, fontSize, color, currency, group, groupShow)
#' @seealso [HeaderStyleParams()], [HeaderPathParams()], [CellStyleParams()]
#' @examples
#' ColumnStyleParams(column = c("visits", "rate"), digits = c(visits = 0L, rate = 1L), percent = c(rate = TRUE))
#' ColumnStyleParams("year", groupShow = "closed")
ColumnStyleParams <- function(column, digits=.te_unset, percent=.te_unset, scientific=.te_unset, date=.te_unset, grouping=.te_unset, width=.te_unset, minWidth=.te_unset, maxWidth=.te_unset, align=.te_unset, header=.te_unset, fontFamily=.te_unset, fontSize=.te_unset, color=.te_unset, currency=.te_unset, group=.te_unset, groupShow=.te_unset) {
  targets <- .te_target_names(column)
  mapped <- list()
  if (!identical(digits, .te_unset)) mapped$digits <- .te_checked_map(targets, digits, .te_digits)
  if (!identical(percent, .te_unset)) mapped$percent <- .te_checked_map(targets, percent, .te_flag)
  if (!identical(scientific, .te_unset)) mapped$scientific <- .te_checked_map(targets, scientific, .te_flag)
  if (!identical(date, .te_unset)) mapped$date <- .te_checked_map(targets, date, .te_flag)
  if (!identical(grouping, .te_unset)) mapped$grouping <- .te_checked_map(targets, grouping, .te_flag)
  if (!identical(width, .te_unset)) mapped$width <- .te_checked_map(targets, width, function(v) .te_width(v, "width"))
  if (!identical(minWidth, .te_unset)) mapped$minWidth <- .te_checked_map(targets, minWidth, function(v) .te_width(v, "minWidth"))
  if (!identical(maxWidth, .te_unset)) mapped$maxWidth <- .te_checked_map(targets, maxWidth, function(v) .te_width(v, "maxWidth"))
  if (!identical(align, .te_unset)) mapped$align <- .te_checked_map(targets, align, .te_align)
  if (!identical(header, .te_unset)) mapped$header <- .te_checked_map(targets, header, .te_header_text)
  if (!identical(fontFamily, .te_unset)) mapped$fontFamily <- .te_checked_map(targets, fontFamily, .te_family)
  if (!identical(fontSize, .te_unset)) mapped$fontSize <- .te_checked_map(targets, fontSize, function(v) .te_font_size(v, 10, 32))
  if (!identical(color, .te_unset)) mapped$color <- .te_checked_map(targets, color, function(v) .te_color(v, TRUE))
  if (!identical(currency, .te_unset)) mapped$currency <- .te_checked_map(targets, currency, .te_currency_code)
  if (!identical(group, .te_unset)) mapped$group <- .te_checked_map(targets, group, .te_group_label)
  if (!identical(groupShow, .te_unset)) mapped$groupShow <- .te_checked_map(targets, groupShow, .te_group_show)
  assignments <- .te_collect(targets, mapped)
  for (slot in assignments) .te_refuse_width_assignment(slot)
  list(constructor="ColumnStyleParams", assignments=assignments)
}
# `level` is one shared path when it is an unnamed character vector. A list
# assigns a separate path to each column. `ColumnStyleParams(group=)` remains one label per column.
#' Header levels, outer group first.
#'
#' `level` as one string, or one unnamed character vector, is the same path
#' for every targeted column. A list of paths must contain one path per
#' column. Names on that list select columns. [Update()] `HeaderPathParams = NULL`
#' clears paths and leaves the other column properties.
#'
#' @param column Column names.
#' @param level One shared path, or one path per column.
#' @return A header-path object.
#' @seealso [ColumnStyleParams()]
#' @examples
#' HeaderPathParams(c("region", "visits"), list(c("Place", "Region"), c("Activity", "Visits")))
HeaderPathParams <- function(column, level) {
  targets <- .te_target_names(column)
  if (is.character(level)) {
    if (!is.null(names(level)) && any(nzchar(names(level)))) stop("TARGET_NAMES", call.=FALSE)
    path <- .te_one_path(unname(level))
    paths <- setNames(rep(list(path), length(targets)), targets)
  } else if (is.list(level)) {
    if (!length(level)) stop("HEADER_GROUP", call.=FALSE)
    if (identical(.te_property_mode(level), "named")) {
      if (length(setdiff(names(level), targets))) stop("TARGET_UNKNOWN", call.=FALSE)
      paths <- list()
      for (label in names(level)) paths <- .te_put(paths, label, .te_one_path(level[[label]]))
    } else if (length(level) != length(targets)) stop("TARGET_LENGTH", call.=FALSE)
    else {
      paths <- list()
      bare <- unname(level)
      for (i in seq_along(targets)) paths <- .te_put(paths, targets[[i]], .te_one_path(bare[[i]]))
    }
  } else stop("HEADER_GROUP", call.=FALSE)
  assignments <- list()
  for (target in targets) {
    if (!(target %in% names(paths))) next
    path <- paths[[target]]
    slot <- .te_put(list(column=target), "group", path[[1L]])
    slot <- .te_put(slot, "header_path", if (length(path) == 1L) NULL else as.list(path))
    assignments[[length(assignments) + 1L]] <- slot
  }
  list(constructor="HeaderPathParams", assignments=assignments)
}
#' Header fill, color, size, weight, and alignment.
#'
#' Omit `column` to style every header. Otherwise the same scalar, named-vector,
#' and unnamed-vector rules as [ColumnStyleParams()] apply. `fill` and `color`
#' are hex colors. `fontSize` is an integer from 10 to 32. `fontWeight` is
#' 400, 500, 600, or 700. `align` is `"left"`, `"right"`, or `"center"`.
#' `NULL` clears one property. [Update()] merges by header.
#'
#' @param column Column names, or omitted for every header.
#' @param fill,color Hex colors, or `NULL`.
#' @param fontSize Integer from 10 to 32, or `NULL`.
#' @param fontWeight 400, 500, 600, or 700, or `NULL`.
#' @param align `"left"`, `"right"`, or `"center"`, or `NULL`.
#' @return A header-style object.
#' @usage HeaderStyleParams(column, fill, color, fontSize, fontWeight, align)
#' @seealso [ColumnStyleParams()]
#' @examples
#' HeaderStyleParams(fill = "#F7F1E5", fontWeight = 600)
HeaderStyleParams <- function(column=.te_unset, fill=.te_unset, color=.te_unset, fontSize=.te_unset, fontWeight=.te_unset, align=.te_unset) {
  targets <- if (identical(column, .te_unset) || is.null(column)) "*" else .te_target_names(column)
  mapped <- list()
  if (!identical(fill, .te_unset)) mapped$fill <- .te_checked_map(targets, fill, function(v) .te_color(v, TRUE))
  if (!identical(color, .te_unset)) mapped$color <- .te_checked_map(targets, color, function(v) .te_color(v, TRUE))
  if (!identical(fontSize, .te_unset)) mapped$fontSize <- .te_checked_map(targets, fontSize, function(v) .te_font_size(v, 10, 32))
  if (!identical(fontWeight, .te_unset)) mapped$fontWeight <- .te_checked_map(targets, fontWeight, .te_weight)
  if (!identical(align, .te_unset)) mapped$align <- .te_checked_map(targets, align, .te_align)
  list(constructor="HeaderStyleParams", assignments=.te_collect(targets, mapped))
}
.te_note_text <- function(value) {
  if (is.null(value)) return(NULL)
  if (!is.character(value) || length(value) != 1L || is.na(value)) stop("TARGET_VALUE", call.=FALSE)
  value
}
.te_pair_values <- function(n, value, validate) {
  if (is.null(value)) return(rep(list(validate(NULL)), n))
  if (!is.vector(value)) stop("TARGET_VALUE", call.=FALSE)
  labels <- names(value)
  if (!is.null(labels) && any(nzchar(labels))) stop("TARGET_NAMES", call.=FALSE)
  value <- unname(value)
  if (is.list(value)) {
    if (length(value) != n) stop("TARGET_LENGTH", call.=FALSE)
    return(lapply(value, validate))
  }
  if (length(value) == 1L) return(rep(list(validate(value[[1L]])), n))
  if (length(value) != n) stop("TARGET_LENGTH", call.=FALSE)
  lapply(seq_len(n), function(i) validate(value[[i]]))
}
#' Fill, color, and a note on specific cells.
#'
#' `row` is 1-based. One row with several columns, or several rows with one
#' column, pairs them. Two equal-length vectors pair by position. A cell the
#' call does not name is left alone. A list of `CellStyleParams` objects is
#' refused. Color and fill replace the column color and fill on the named
#' cells. [Update()] merges by row and column. `NULL` clears one property.
#'
#' @param row 1-based row index or indexes.
#' @param column Column name or names.
#' @param fill,color Hex colors, or `NULL`.
#' @param note A one-line note, or `NULL`.
#' @return A cell-style object.
#' @usage CellStyleParams(row, column, fill, color, note)
#' @seealso [ColumnStyleParams()], [ConditionalStyleParams()]
#' @examples
#' CellStyleParams(1L, "amount", color = "#1D4ED8", fill = "#FEF3C7")
CellStyleParams <- function(row, column, fill=.te_unset, color=.te_unset, note=.te_unset) {
  rows <- .te_row_index(row)
  cols <- .te_target_names(column)
  if (length(rows) > 1L && length(cols) > 1L && length(rows) != length(cols)) stop("TARGET_LENGTH", call.=FALSE)
  n <- if (length(rows) > 1L && length(cols) > 1L) length(rows) else max(length(rows), length(cols))
  pair_row <- if (length(rows) == 1L) rep(rows, n) else rows
  pair_col <- if (length(cols) == 1L) rep(cols, n) else cols
  if (anyDuplicated(paste(pair_row, pair_col, sep="\r"))) stop("TARGET_DUPLICATE", call.=FALSE)
  named <- length(rows) == 1L
  take <- function(value, validate) {
    if (identical(value, .te_unset)) return(NULL)
    if (named) .te_checked_map(pair_col, value, validate) else .te_pair_values(n, value, validate)
  }
  fills <- take(fill, function(v) .te_color(v, TRUE))
  colors <- take(color, function(v) .te_color(v, TRUE))
  notes <- take(note, .te_note_text)
  assignments <- list()
  put_pair <- function(slot, key, values, index, column_name) {
    if (is.null(values)) return(slot)
    if (named) {
      if (!(column_name %in% names(values))) return(slot)
      return(.te_put(slot, key, values[[column_name]]))
    }
    .te_put(slot, key, values[[index]])
  }
  for (i in seq_len(n)) {
    column_name <- pair_col[[i]]
    slot <- list(row=pair_row[[i]], column=column_name)
    slot <- put_pair(slot, "fill", fills, i, column_name)
    slot <- put_pair(slot, "color", colors, i, column_name)
    slot <- put_pair(slot, "note", notes, i, column_name)
    if (length(names(slot)) > 2L) assignments[[length(assignments) + 1L]] <- slot
  }
  list(constructor="CellStyleParams", assignments=assignments)
}
#' A mark from an explicit comparison.
#'
#' `comparison` is `gt`, `gte`, `lt`, `lte`, `eq`, `neq`, or `between`.
#' `between` takes two finite numbers. Words such as `significant` or
#' `threshold` are refused. The mark wraps the supplied value. It does not
#' infer a favorable direction. `clear = TRUE` removes the matching rule.
#' [Update()] replaces a rule with the same column, comparison, and value.
#'
#' @param column Column name or names.
#' @param comparison One comparison name.
#' @param value The comparison value, or two numbers for `between`.
#' @param fill,color Hex colors, or omitted.
#' @param clear `TRUE` removes the matching rule.
#' @return A conditional-style object.
#' @usage ConditionalStyleParams(column, comparison, value, fill, color, clear = FALSE)
#' @seealso [CellStyleParams()]
#' @examples
#' ConditionalStyleParams("rate", "gt", 0.18, fill = "#FF6E76")
ConditionalStyleParams <- function(column, comparison, value, fill=.te_unset, color=.te_unset, clear=FALSE) {
  targets <- .te_target_names(column)
  if (!is.character(comparison) || length(comparison) != 1L || is.na(comparison) || tolower(comparison) %in% .te_forbidden) stop("CONDITIONAL_AUTHORITY", call.=FALSE)
  if (!(comparison %in% .te_operators)) stop("CONDITIONAL_COMPARISON", call.=FALSE)
  if (!is.logical(clear) || length(clear) != 1L || is.na(clear)) stop("FORMAT_FLAG", call.=FALSE)
  if (is.null(value)) stop("CONDITIONAL_COMPARISON", call.=FALSE)
  if (identical(comparison, "between")) {
    if (!is.null(names(value)) && any(nzchar(names(value)))) stop("TARGET_NAMES", call.=FALSE)
    if (!is.numeric(value) || length(value) != 2L || anyNA(value) || any(is.logical(value))) stop("CONDITIONAL_COMPARISON", call.=FALSE)
    values <- setNames(rep(list(as.list(unname(value))), length(targets)), targets)
  } else {
    values <- .te_map_property(targets, value)
    checked <- .te_empty()
    for (name in names(values)) checked <- .te_put(checked, name, .te_threshold(comparison, values[[name]]))
    values <- checked
  }
  if (!identical(fill, .te_unset) && length(setdiff(.te_named_keys(fill), names(values)))) stop("TARGET_LENGTH", call.=FALSE)
  if (!identical(color, .te_unset) && length(setdiff(.te_named_keys(color), names(values)))) stop("TARGET_LENGTH", call.=FALSE)
  fills <- if (identical(fill, .te_unset)) NULL else .te_checked_map(targets, fill, function(v) .te_color(v, TRUE))
  colors <- if (identical(color, .te_unset)) NULL else .te_checked_map(targets, color, function(v) .te_color(v, TRUE))
  touched <- targets[targets %in% unique(c(names(values), names(fills), names(colors)))]
  assignments <- list()
  for (target in touched) {
    if (!(target %in% names(values))) next
    slot <- list(column=target, comparison=comparison, value=values[[target]], clear=clear)
    if (!is.null(fills) && target %in% names(fills)) slot <- .te_put(slot, "fill", fills[[target]])
    if (!is.null(colors) && target %in% names(colors)) slot <- .te_put(slot, "color", colors[[target]])
    assignments[[length(assignments) + 1L]] <- slot
  }
  list(constructor="ConditionalStyleParams", assignments=assignments)
}
.te_note_texts <- function(text, code) {
  if (is.character(text)) {
    if (!is.null(names(text)) && any(nzchar(names(text)))) stop("TARGET_NAMES", call.=FALSE)
    if (!length(text) || anyNA(text) || any(!nzchar(text))) stop(code, call.=FALSE)
    return(as.list(unname(text)))
  }
  if (is.list(text) && length(text)) {
    if (!is.null(names(text)) && any(nzchar(names(text)))) stop("TARGET_NAMES", call.=FALSE)
    return(lapply(unname(text), function(item) {
      if (!is.character(item) || length(item) != 1L || is.na(item) || !nzchar(item)) stop(code, call.=FALSE)
      item
    }))
  }
  stop(code, call.=FALSE)
}
.te_one_marker <- function(value) {
  if (is.null(value) || (length(value) == 1L && is.na(value))) return(NULL)
  if (!is.character(value) || length(value) != 1L || !nzchar(value)) stop("FOOTNOTE_TEXT", call.=FALSE)
  unname(value)
}
.te_note_markers <- function(n, marker) {
  if (identical(marker, .te_unset) || is.null(marker)) return(rep(list(NULL), n))
  if (!is.null(names(marker)) && any(nzchar(names(marker)))) stop("TARGET_NAMES", call.=FALSE)
  if (is.list(marker)) {
    if (length(marker) != n) stop("TARGET_LENGTH", call.=FALSE)
    return(lapply(unname(marker), .te_one_marker))
  }
  if (is.character(marker)) {
    if (length(marker) == 1L && n != 1L) stop("TARGET_LENGTH", call.=FALSE)
    if (length(marker) != n) stop("TARGET_LENGTH", call.=FALSE)
    return(lapply(as.list(unname(marker)), .te_one_marker))
  }
  stop("FOOTNOTE_TEXT", call.=FALSE)
}
.te_one_note_column <- function(value) {
  if (is.null(value) || (length(value) == 1L && is.na(value))) return(NULL)
  if (!is.character(value) || length(value) != 1L || !nzchar(value)) stop("COLUMN_UNKNOWN", call.=FALSE)
  unname(value)
}
.te_note_columns <- function(n, column) {
  if (identical(column, .te_unset) || is.null(column)) return(rep(list(NULL), n))
  if (!is.null(names(column)) && any(nzchar(names(column)))) stop("TARGET_NAMES", call.=FALSE)
  if (is.list(column)) {
    if (length(column) != n) stop("TARGET_LENGTH", call.=FALSE)
    return(lapply(unname(column), .te_one_note_column))
  }
  if (is.character(column)) {
    if (length(column) == 1L) return(rep(list(.te_one_note_column(column)), n))
    if (length(column) != n) stop("TARGET_LENGTH", call.=FALSE)
    return(lapply(as.list(unname(column)), .te_one_note_column))
  }
  stop("COLUMN_UNKNOWN", call.=FALSE)
}
#' Footnotes under the table.
#'
#' `text` is one string or one string per note. An omitted marker is numbered.
#' One marker applies only when there is one note. A marker vector must contain
#' one entry per note, and `NA` numbers that note. The same marker is not
#' reused. This argument is mutually exclusive with [Table()] `footnotes`.
#' [Update()] replaces the whole footnote list.
#'
#' @param text Note text.
#' @param marker Marker text, or omitted to number the notes.
#' @return A footnote object.
#' @usage FootnoteStyleParams(text, marker)
#' @seealso [AnnotationStyleParams()]
#' @examples
#' FootnoteStyleParams(c("Visits were supplied.", "The mark is not a test."))
FootnoteStyleParams <- function(text, marker=.te_unset) {
  texts <- .te_note_texts(text, "FOOTNOTE_TEXT")
  markers <- .te_note_markers(length(texts), marker)
  notes <- list()
  for (i in seq_along(texts)) {
    slot <- list(text=texts[[i]])
    if (!is.null(markers[[i]])) slot$marker <- markers[[i]]
    notes[[i]] <- slot
  }
  list(constructor="FootnoteStyleParams", notes=notes)
}
#' A qualification under the subtitle, or a numbered note on a column header.
#'
#' `text` is one string or one string per note. An omitted `column` belongs to
#' the table. One column name applies to every note in the call. A list assigns
#' one column per note, and `NA` leaves that note on the table. A list of
#' `AnnotationStyleParams` objects is refused. [Update()] appends. A note with
#' a column is numbered, and that number is drawn on the column header.
#'
#' @param text Note text.
#' @param column Column name, or omitted for a table note.
#' @return An annotation object.
#' @usage AnnotationStyleParams(text, column)
#' @seealso [FootnoteStyleParams()]
#' @examples
#' AnnotationStyleParams("TableEngine did not rank these rows.")
AnnotationStyleParams <- function(text, column=.te_unset) {
  texts <- .te_note_texts(text, "ANNOTATION_TEXT")
  columns <- .te_note_columns(length(texts), column)
  notes <- list()
  for (i in seq_along(texts)) {
    slot <- list(text=texts[[i]])
    if (!is.null(columns[[i]])) slot$column <- columns[[i]]
    notes[[i]] <- slot
  }
  list(constructor="AnnotationStyleParams", notes=notes)
}
#' A supplied estimate drawn with its supplied bounds.
#'
#' `estimate`, `lower`, and `upper` are column names. Bounds are not inferred.
#' `digits` is an integer from 0 to 12. The estimate cell is drawn as
#' `estimate (lower, upper)`. The bound columns stay visible. A missing
#' estimate stays missing. [Update()] replaces the interval specification.
#'
#' @param estimate,lower,upper Column names.
#' @param digits Integer from 0 to 12, or omitted.
#' @return An uncertainty object.
#' @usage UncertaintyStyleParams(estimate, lower, upper, digits)
#' @seealso [ColumnStyleParams()]
#' @examples
#' UncertaintyStyleParams("estimate", "lower", "upper", digits = 3L)
UncertaintyStyleParams <- function(estimate, lower, upper, digits=.te_unset) {
  for (name in list(estimate, lower, upper)) if (!is.character(name) || length(name) != 1L || !nzchar(name)) stop("UNCERTAINTY_COLUMN", call.=FALSE)
  .te_supplied("UncertaintyStyleParams", list(
    estimate=estimate, lower=lower, upper=upper,
    digits=.te_optional(digits, function(v) {
      if (is.null(v)) return(NULL)
      if (is.logical(v) || !is.numeric(v) || length(v) != 1L || is.na(v) || v != as.integer(v) || v < 0 || v > 12) stop("DIGITS", call.=FALSE)
      as.integer(v)
    })
  ))
}
#' Indent rows by a supplied depth column, or by a supplied parent and id.
#'
#' `column` is a depth column unless `parent` and `id` are both set. Supply
#' both of those columns, or neither. Parents are not rolled up and totals
#' are not calculated. [Update()] replaces the specification.
#'
#' @param column Depth column name, kept even when `parent` and `id` are set.
#' @param parent,id Column names. Both are required together.
#' @return A hierarchy object.
#' @usage HierarchyStyleParams(column, parent, id)
#' @examples
#' HierarchyStyleParams("depth")
HierarchyStyleParams <- function(column, parent=.te_unset, id=.te_unset) {
  if (!is.character(column) || length(column) != 1L || !nzchar(column)) stop("HIERARCHY_COLUMN", call.=FALSE)
  parent_set <- !identical(parent, .te_unset)
  id_set <- !identical(id, .te_unset)
  if (parent_set != id_set) stop("HIERARCHY_COLUMN", call.=FALSE)
  supplied <- list(column=column)
  if (parent_set) {
    if (!is.character(parent) || length(parent) != 1L || !nzchar(parent) || !is.character(id) || length(id) != 1L || !nzchar(id)) stop("HIERARCHY_COLUMN", call.=FALSE)
    supplied$parent <- parent
    supplied$id <- id
  }
  .te_supplied("HierarchyStyleParams", supplied)
}
.te_page_size <- function(value) {
  if (is.null(value)) return(NULL)
  if (is.logical(value) || !is.numeric(value) || length(value) != 1L || is.na(value) || value != as.integer(value) || value < 5L || value > 500L) stop("PAGE_SIZE", call.=FALSE)
  as.integer(value)
}
.te_selection <- function(value) {
  if (is.null(value)) return(NULL)
  if (isTRUE(value)) return("single")
  if (identical(value, FALSE)) return("none")
  if (is.character(value) && length(value) == 1L && value %in% c("single", "multiple", "none")) return(value)
  stop("SELECTION", call.=FALSE)
}
.te_visible_rows <- function(value) {
  if (is.null(value)) return(NULL)
  if (is.character(value) && length(value) == 1L && !is.na(value) && value == "auto") return("auto")
  if (is.logical(value) || !is.numeric(value) || length(value) != 1L || is.na(value) || !(as.integer(value) %in% c(10L, 25L, 50L, 100L)) || value != as.integer(value)) stop("VISIBLE_ROWS", call.=FALSE)
  as.integer(value)
}
#' Describe the rows placed in the grid payload.
#'
#' `offset` is the 0-based index of the first sent row. `limit` is how many
#' rows this payload contains, from 1 to 10000. `fullCount` is the declared
#' dataset size. Omit it when the admitted frame is the whole dataset and this
#' window is a slice. Set it higher than the admitted row count when those
#' rows are already the host window. `NULL` resets that one property. The
#' engine does not create rows that were not sent and does not change admitted
#' values. `visibleRows` and pagination still only size the painted viewport.
#'
#' @param offset Integer, zero or greater, or `NULL`.
#' @param limit Integer from 1 to 10000, or `NULL`.
#' @param fullCount Integer from 1 to `.Machine$integer.max`, or `NULL`.
#' @return A data-window object.
#' @usage DataWindowParams(offset, limit, fullCount)
#' @seealso [Table()], [grid_payload()]
#' @examples
#' DataWindowParams(offset = 0L, limit = 100L, fullCount = 100000L)
DataWindowParams <- function(offset=.te_unset, limit=.te_unset, fullCount=.te_unset) {
  .te_supplied("DataWindowParams", list(
    offset=.te_optional(offset, function(value) if (is.null(value)) NULL else .te_as_window_int(value, 0L, .Machine$integer.max)),
    limit=.te_optional(limit, function(value) if (is.null(value)) NULL else .te_as_window_int(value, 1L, .te_window_max)),
    fullCount=.te_optional(fullCount, function(value) if (is.null(value)) NULL else .te_as_window_int(value, 1L, .Machine$integer.max))
  ))
}
#' Override one interaction default. Omitted arguments keep the default.
#'
#' Defaults already sort, filter, search, select one row, resize, reorder,
#' pin, show or hide columns, copy, and export CSV. `pagination` is off.
#' `visibleRows` is `"auto"`, `10`, `25`, `50`, or `100`. It sizes the
#' scrolling window. It does not drop rows. `pageSize` is the pagination
#' window, used only when `pagination` is on, and is an integer from 5 to
#' 500. `editable` is off and never writes admitted values back. `selection`
#' is `FALSE`, `TRUE`, `"single"`, `"multiple"`, or `"none"`. `NULL` resets
#' that one switch to the default.
#'
#' @param sorting,filtering,search,resizing,reordering,pinning,columnVisibility,pagination,keyboard,wrapping,copy,editable,export `TRUE`, `FALSE`, or `NULL`.
#' @param selection `TRUE`, `FALSE`, `"single"`, `"multiple"`, `"none"`, or `NULL`.
#' @param pageSize Integer from 5 to 500, or `NULL`.
#' @param visibleRows `"auto"`, `10`, `25`, `50`, `100`, or `NULL`.
#' @return An interaction object.
#' @usage InteractionParams(sorting, filtering, search, selection, resizing, reordering, pinning, columnVisibility, pagination, pageSize, keyboard, wrapping, copy, editable, export, visibleRows)
#' @seealso [Table()]
#' @examples
#' InteractionParams(filtering = FALSE, selection = "multiple")
#' InteractionParams(visibleRows = 25L, pagination = FALSE)
InteractionParams <- function(sorting=.te_unset, filtering=.te_unset, search=.te_unset, selection=.te_unset, resizing=.te_unset, reordering=.te_unset, pinning=.te_unset, columnVisibility=.te_unset, pagination=.te_unset, pageSize=.te_unset, keyboard=.te_unset, wrapping=.te_unset, copy=.te_unset, editable=.te_unset, export=.te_unset, visibleRows=.te_unset) {
  .te_supplied("InteractionParams", list(
    sorting=.te_optional(sorting, .te_flag), filtering=.te_optional(filtering, .te_flag), search=.te_optional(search, .te_flag),
    selection=.te_optional(selection, .te_selection), resizing=.te_optional(resizing, .te_flag), reordering=.te_optional(reordering, .te_flag),
    pinning=.te_optional(pinning, .te_flag), columnVisibility=.te_optional(columnVisibility, .te_flag), pagination=.te_optional(pagination, .te_flag),
    pageSize=.te_optional(pageSize, .te_page_size), keyboard=.te_optional(keyboard, .te_flag), wrapping=.te_optional(wrapping, .te_flag),
    copy=.te_optional(copy, .te_flag), editable=.te_optional(editable, .te_flag), export=.te_optional(export, .te_flag),
    visibleRows=.te_optional(visibleRows, .te_visible_rows)
  ))
}
#' A governed document stored beside a table.
#'
#' This is a domain object, not a presentation style. It does not choose an
#' aggregate. A table created with `Authoring=` refuses [Update()] `data=`.
#' Change the document, then use [replace_authoring()].
#'
#' @param id,key,document_id Source identity. `document_id` defaults to `"table"`.
#' @param grain,lineage,qualifications Supplied claims. They are not inferred.
#' @param coverage Defaults to `"complete"`.
#' @param field Optional field metadata, including a unit and a definition.
#' @return An authoring object for [Table()] `Authoring=`.
#' @seealso [authoring_document()], [dataset()]
Authoring <- function(id, key, grain, lineage, qualifications, coverage="complete", field=NULL, document_id="table") {
  if (!is.character(id) || length(id) != 1L || !nzchar(id) || !is.character(key) || length(key) != 1L || !nzchar(key) || !is.character(document_id) || length(document_id) != 1L || !nzchar(document_id)) stop("AUTHORING_REQUIRED", call.=FALSE)
  list(constructor="Authoring", supplied=list(id=id, key=key, grain=grain, lineage=lineage, qualifications=qualifications, coverage=coverage, field=field, document_id=document_id))
}
# A catalog entry is shared across tables and columns. Only its own tokens
# are reusable; caller-supplied style layers are still applied in order.
.te_parent_tokens <- local({
  cache <- new.env(parent=emptyenv())
  function(parent, entry) {
    keyed <- is.character(parent) && length(parent)==1L && !is.na(parent) && nzchar(parent)
    cached <- if (keyed) cache[[parent]]
    if (!is.null(cached) && identical(cached$entry, entry)) return(data.table::copy(cached$tokens))
    native <- entry$native
    text <- native$textStyle
    title <- native$title$textStyle
    sub <- native$title$subtextStyle
    axis <- native$yAxis
    split <- axis$splitLine
    line <- split$lineStyle
    pointer <- native$tooltip$axisPointer$lineStyle
    palette <- .te_palette(entry)
    grid_style <- if (is.null(line$type)) "solid" else line$type
    if (!(grid_style %in% .te_grids)) grid_style <- "solid"
    tokens <- list(
      name=parent,
      extends=NULL,
      background=native$backgroundColor,
      foreground=text$color,
      muted=if (!is.null(sub$color)) sub$color else text$color,
      label=if (!is.null(axis$axisLabel$color)) axis$axisLabel$color else text$color,
      title_color=if (!is.null(title$color)) title$color else text$color,
      title_size=as.integer(if (!is.null(title$fontSize)) title$fontSize else if (!is.null(text$fontSize)) text$fontSize else 16),
      title_weight=as.integer(if (!is.null(title$fontWeight)) title$fontWeight else 600),
      font_family=if (!is.null(text$fontFamily)) text$fontFamily else entry$settings$font_family,
      font_size=as.integer(if (!is.null(text$fontSize)) text$fontSize else if (!is.null(entry$settings$font_size)) entry$settings$font_size else 14),
      palette=palette,
      grid=if (!is.null(line$color)) line$color else "#888888",
      grid_style=grid_style,
      chart_grid=if (is.null(split$show)) TRUE else isTRUE(split$show),
      surface=if (!is.null(native$tooltip$backgroundColor)) native$tooltip$backgroundColor else native$backgroundColor,
      border=if (!is.null(native$tooltip$borderColor)) native$tooltip$borderColor else line$color,
      emphasis=if (length(palette)) palette[[1]] else text$color,
      focus=if (!is.null(pointer$color)) pointer$color else if (length(palette)) palette[[1]] else text$color,
      dark=isTRUE(native$darkMode),
      padding_x=as.integer(if (!is.null(native$title$left)) native$title$left else 16),
      padding_y=as.integer(if (!is.null(native$title$top)) native$title$top else 16),
      radius=.te_radius(native),
      design_commit=.te_pin()$commit
    )
    if (keyed) cache[[parent]] <- list(entry=entry, tokens=data.table::copy(tokens))
    tokens
  }
})
.te_entry <- function(name) {
  entries <- .te_catalog()$entries
  if (is.null(entries[[name]])) stop("THEME_UNKNOWN", call.=FALSE)
  entries[[name]]
}
.te_radius <- function(native) {
  css <- native$tooltip$extraCssText
  if (is.null(css) || !nzchar(css)) return(0L)
  pos <- regexpr("border-radius:", css, fixed=TRUE)
  if (pos < 0) return(0L)
  rest <- substring(css, pos + nchar("border-radius:"))
  hit <- regexpr("^[0-9]+", rest)
  if (hit < 0) return(0L)
  as.integer(regmatches(rest, hit))
}
.te_palette <- function(entry) {
  palette <- entry$native$color
  if (is.null(palette)) palette <- entry$settings$colors
  if (is.null(palette)) return(list())
  as.list(unlist(palette, use.names=FALSE))
}
#' Colors and type for one theme.
#'
#' `name` is a catalog name or a [ThemeParams()] object. The result copies the
#' pinned design. It does not rewrite the catalog. A derived theme's title and
#' body styles are included. Chrome overrides on a table are not part of this
#' copy. They are applied when the table is rendered.
#'
#' @param name A theme name, or a theme object. The default is `"nocturne"`.
#' @return A named list of tokens.
#' @seealso [theme_names()], [ThemeParams()]
#' @examples
#' theme_tokens("journal")$background
theme_tokens <- function(name="nocturne") {
  overlay <- NULL
  parent <- name
  if (is.list(name) && identical(name$constructor, "ThemeParams")) {
    overlay <- name
    parent <- if (!is.null(name$extends)) name$extends else name$name
  }
  entry <- .te_entry(parent)
  tokens <- .te_parent_tokens(parent, entry)
  if (!is.null(overlay)) {
    tokens$name <- overlay$name
    tokens["extends"] <- list(overlay$extends)
  }
  if (!is.null(overlay)) {
    for (style in overlay$styles) {
      supplied <- style$supplied
      if (identical(style$constructor, "TitleStyleParams")) {
        if (!is.null(supplied$fontSize)) tokens$title_size <- as.integer(supplied$fontSize)
        if (!is.null(supplied$fontWeight)) tokens$title_weight <- as.integer(supplied$fontWeight)
        if (!is.null(supplied$color)) tokens$title_color <- supplied$color
        if (!is.null(supplied$fontFamily)) tokens$title_family <- supplied$fontFamily
      }
      if (identical(style$constructor, "TextStyleParams")) {
        if (!is.null(supplied$fontSize)) tokens$font_size <- as.integer(supplied$fontSize)
        if (!is.null(supplied$color)) tokens$foreground <- supplied$color
        if (!is.null(supplied$fontFamily)) tokens$font_family <- supplied$fontFamily
      }
    }
  }
  tokens
}
#' A reusable theme.
#'
#' `name` is the theme's own name. `extends` is a catalog name or another
#' theme object. `ChromeParams`, `TitleStyleParams`, `TextStyleParams`,
#' `ColumnStyleParams`, and `HeaderStyleParams` are defaults for every table
#' that uses the theme. A column of `*` applies to every column. A later table
#' style replaces one property at a time. `NULL` on that property clears the
#' theme default.
#'
#' Pass the result to [Table()] `ThemeParams=`. A catalog name belongs in
#' `theme=`. When both are supplied, `theme` must be this object's name or its
#' `extends` parent. Anything else raises `THEME_CONFLICT`.
#'
#' @param name Theme name. The default catalog name is `"nocturne"`.
#' @param extends Parent theme name or theme object.
#' @param ChromeParams,TitleStyleParams,TextStyleParams,ColumnStyleParams,HeaderStyleParams Nested configuration. Each argument takes the object of the same name.
#' @return A theme object.
#' @usage ThemeParams(name = "nocturne", extends, ChromeParams, TitleStyleParams, TextStyleParams, ColumnStyleParams, HeaderStyleParams)
#' @seealso [ChromeParams()], [Table()]
#' @examples
#' ThemeParams("room", extends = "nocturne", TitleStyleParams = TitleStyleParams(fontSize = 30))
ThemeParams <- function(name="nocturne", extends=.te_unset, ChromeParams=.te_unset, TitleStyleParams=.te_unset, TextStyleParams=.te_unset, ColumnStyleParams=.te_unset, HeaderStyleParams=.te_unset) {
  if (is.list(name) && identical(name$constructor, "ThemeParams")) {
    if (!identical(extends, .te_unset) || !identical(ChromeParams, .te_unset) || !identical(TitleStyleParams, .te_unset) || !identical(TextStyleParams, .te_unset) || !identical(ColumnStyleParams, .te_unset) || !identical(HeaderStyleParams, .te_unset)) stop("THEME_PARENT", call.=FALSE)
    return(name)
  }
  if (identical(extends, .te_unset)) extends <- NULL
  parent_name <- NULL
  styles <- list()
  if (is.list(extends) && identical(extends$constructor, "ThemeParams")) {
    parent_name <- extends$name
    styles <- extends$styles
  } else if (is.character(extends) && length(extends) == 1L) parent_name <- extends
  else if (!is.null(extends)) stop("THEME_UNKNOWN", call.=FALSE)
  base <- if (is.null(parent_name)) name else parent_name
  if (!is.character(base) || length(base) != 1L || !nzchar(base)) stop("THEME_UNKNOWN", call.=FALSE)
  .te_entry(base)
  for (item in list(ChromeParams, TitleStyleParams, TextStyleParams, ColumnStyleParams, HeaderStyleParams)) {
    if (identical(item, .te_unset) || is.null(item)) next
    if (!is.list(item) || !(item$constructor %in% c("ChromeParams", "TitleStyleParams", "TextStyleParams", "ColumnStyleParams", "HeaderStyleParams"))) stop("STYLE_OBJECT", call.=FALSE)
    styles <- c(styles, list(item))
  }
  if (is.null(parent_name) && !length(styles)) return(list(constructor="ThemeParams", name=name, extends=NULL, styles=list()))
  list(constructor="ThemeParams", name=name, extends=base, styles=styles)
}
#' Background, surface, grid, radius, padding, and palette.
#'
#' Every supplied argument is painted by [Render()]. Colors are hex strings
#' such as `"#112233"`. `gridStyle` is `"solid"`, `"dashed"`, `"dotted"`, or
#' `"none"`. `radius` is an integer from 0 to 48. `padding` is an integer from
#' 0 to 64 and sets both axes. `paddingX` and `paddingY` set one axis and must
#' agree with `padding` when both are supplied. A disagreement raises
#' `CHROME_CONFLICT`.
#'
#' `palette` is one to eight hex colors. The first is the accent unless
#' `emphasis` repeats it. The second is the focus color when `focus` is
#' omitted. Two or more colors also draw the palette bar. `foreground` must
#' match [TextStyleParams()] `color` when both are set.
#'
#' `NULL` resets that property to the current theme or catalog color. It does
#' not paint transparent, and it does not block a later theme. `NULL` inside a
#' [ThemeParams()] leaves the catalog value for that key.
#'
#' @param background,surface,foreground,muted,label,border,grid,emphasis,focus Hex colors, or `NULL` to reset.
#' @param gridStyle `"solid"`, `"dashed"`, `"dotted"`, or `"none"`.
#' @param radius Integer from 0 to 48, or `NULL`.
#' @param padding,paddingX,paddingY Integers from 0 to 64, or `NULL`.
#' @param palette One to eight hex colors, or `NULL`.
#' @return A chrome object.
#' @usage ChromeParams(background, surface, foreground, muted, label, border, grid, gridStyle, radius, padding, paddingX, paddingY, emphasis, focus, palette)
#' @seealso [ThemeParams()], [TextStyleParams()]
#' @examples
#' ChromeParams(background = "#102030", gridStyle = "dashed", radius = 16L, padding = 22L, palette = c("#E7C27A", "#7EB6FF"))
ChromeParams <- function(background=.te_unset, surface=.te_unset, foreground=.te_unset, muted=.te_unset, label=.te_unset, border=.te_unset, grid=.te_unset, gridStyle=.te_unset, radius=.te_unset, padding=.te_unset, paddingX=.te_unset, paddingY=.te_unset, emphasis=.te_unset, focus=.te_unset, palette=.te_unset) {
  paint <- function(value) if (identical(value, .te_unset)) .te_unset else .te_color(value, TRUE)
  px <- function(value, high) {
    if (identical(value, .te_unset)) return(.te_unset)
    if (is.null(value)) return(NULL)
    if (is.logical(value) || !is.numeric(value) || length(value) != 1L || is.na(value) || value != as.integer(value) || value < 0 || value > high) stop("CHROME_VALUE", call.=FALSE)
    as.integer(value)
  }
  background <- paint(background); surface <- paint(surface); foreground <- paint(foreground)
  muted <- paint(muted); label <- paint(label); border <- paint(border); grid <- paint(grid)
  emphasis <- paint(emphasis); focus <- paint(focus)
  radius <- px(radius, 48); padding <- px(padding, 64); paddingX <- px(paddingX, 64); paddingY <- px(paddingY, 64)
  if (!identical(padding, .te_unset) && !identical(paddingX, .te_unset) && !identical(padding, paddingX)) stop("CHROME_CONFLICT", call.=FALSE)
  if (!identical(padding, .te_unset) && !identical(paddingY, .te_unset) && !identical(padding, paddingY)) stop("CHROME_CONFLICT", call.=FALSE)
  if (!identical(gridStyle, .te_unset) && !is.null(gridStyle) && !(gridStyle %in% c("solid", "dashed", "dotted", "none"))) stop("GRID_STYLE", call.=FALSE)
  if (!identical(palette, .te_unset) && !is.null(palette)) {
    if (!is.character(palette) || !length(palette) || length(palette) > 8L) stop("PALETTE_VALUE", call.=FALSE)
    palette <- vapply(palette, function(item) .te_color(item, FALSE), character(1))
  }
  if (!identical(emphasis, .te_unset) && !identical(palette, .te_unset)) {
    if (is.null(emphasis) != is.null(palette)) stop("CHROME_CONFLICT", call.=FALSE)
    if (!is.null(emphasis) && !identical(emphasis, palette[[1]])) stop("CHROME_CONFLICT", call.=FALSE)
  }
  .te_supplied("ChromeParams", list(background=background, surface=surface, foreground=foreground, muted=muted, label=label, border=border, grid=grid, gridStyle=gridStyle, radius=radius, padding=padding, paddingX=paddingX, paddingY=paddingY, emphasis=emphasis, focus=focus, palette=palette))
}
.te_named_theme <- function(name) {
  if (!is.character(name) || length(name) != 1L || !nzchar(name)) stop("THEME_UNKNOWN", call.=FALSE)
  ThemeParams(name)
}
.te_choose_theme <- function(theme, theme_params, default=FALSE) {
  object_missing <- identical(theme_params, .te_unset) || is.null(theme_params)
  name_missing <- identical(theme, .te_unset) || is.null(theme)
  if (object_missing && name_missing) {
    if (isTRUE(default)) return(.te_named_theme("nocturne"))
    stop("THEME_UNKNOWN", call.=FALSE)
  }
  if (!object_missing) {
    if (!is.list(theme_params) || !identical(theme_params$constructor, "ThemeParams")) stop("STYLE_OBJECT", call.=FALSE)
    if (!name_missing) {
      allowed <- c(theme_params$name, theme_params$extends)
      allowed <- allowed[!vapply(allowed, is.null, logical(1))]
      if (!(theme %in% allowed)) stop("THEME_CONFLICT", call.=FALSE)
    }
    return(theme_params)
  }
  .te_named_theme(theme)
}
.te_frame <- function(data) {
  if (data.table::is.data.table(data)) frame <- data
  else if (is.list(data) && !is.null(names(data)) && length(data) >= 1L && all(vapply(data, is.atomic, logical(1)))) frame <- data.table::as.data.table(data)
  else stop("TABLE_DATA", call.=FALSE)
  if (ncol(frame) < 1L) stop("TABLE_DATA", call.=FALSE)
  if (anyDuplicated(names(frame))) stop("TABLE_COLUMNS", call.=FALSE)
  frame
}
.te_kind <- function(column) {
  if (inherits(column, "integer64")) return("integer")
  if (inherits(column, "Date")) return("date")
  if (inherits(column, "POSIXct")) return("datetime")
  if (is.logical(column)) return("logical")
  if (is.integer(column)) return("integer")
  if (is.numeric(column)) return("number")
  "character"
}
.te_nulls <- function(out, missing) {
  if (any(missing)) out[missing] <- rep(list(NULL), sum(missing))
  out
}
.te_values <- function(column) {
  if (inherits(column, "integer64")) return(.te_integer64_cells(column))
  if (inherits(column, "Date")) return(.te_nulls(as.list(format(column, "%Y-%m-%d")), is.na(column)))
  if (inherits(column, "POSIXct")) return(.te_nulls(as.list(.te_time_text(column)), is.na(column)))
  if (is.logical(column)) return(.te_nulls(as.list(column), is.na(column)))
  if (is.integer(column)) return(.te_nulls(as.list(column), is.na(column)))
  if (is.numeric(column)) {
    if (any(!is.finite(column) & !is.na(column))) stop("NONFINITE", call.=FALSE)
    return(.te_nulls(as.list(column), is.na(column)))
  }
  text <- as.character(column)
  .te_nulls(as.list(text), is.na(column) | !nzchar(text) & is.na(column))
}
.te_payload <- function(frame) {
  # setcolorder and setnames rewrite names(frame) in place. Each admitted
  # names vector is its own copy, so that rewrite cannot retarget columns.
  fresh <- function() names(frame)[seq_along(names(frame))]
  column_names <- fresh()
  columns <- setNames(lapply(column_names, function(name) .te_values(frame[[name]])), column_names)
  type_names <- fresh()
  types <- setNames(lapply(type_names, function(name) .te_kind(frame[[name]])), type_names)
  # native is copied here, shared by a style-only Update, and omitted from Save.
  list(columns=columns, types=types, order=as.list(fresh()), native=data.table::copy(frame))
}
.te_styles_of <- function(items) {
  if (identical(items, .te_unset)) return(list())
  if (is.null(items)) return(NULL)
  if (is.list(items) && !is.null(items$constructor)) return(list(items))
  if (is.list(items) && length(items) && all(vapply(items, function(item) is.list(item) && !is.null(item$constructor), logical(1)))) {
    kinds <- vapply(items, function(item) item$constructor, character(1))
    if (any(kinds %in% c("ColumnStyleParams", "HeaderPathParams", "HeaderStyleParams", "CellStyleParams", "ConditionalStyleParams", "FootnoteStyleParams", "AnnotationStyleParams"))) stop("STYLE_OBJECT", call.=FALSE)
    return(unname(items))
  }
  stop("STYLE_OBJECT", call.=FALSE)
}
.te_blank <- function(theme) {
  if (!is.list(theme)) theme <- ThemeParams(theme)
  list(theme=theme, title=NULL, subtitle=NULL, caption=NULL, density="comfortable", ChromeParams=.te_empty(), TitleStyleParams=.te_empty(), TextStyleParams=.te_empty(), ColumnStyleParams=.te_empty(), HeaderStyleParams=list("*"=.te_empty()), CellStyleParams=.te_empty(), ConditionalStyleParams=list(), FootnoteStyleParams=list(), AnnotationStyleParams=list(), UncertaintyStyleParams=NULL, HierarchyStyleParams=NULL)
}
.te_merge <- function(slot, supplied) {
  # NULL stays on the table so a later theme cannot restore the cleared property.
  if (is.null(slot)) slot <- .te_empty()
  if (is.null(supplied)) return(slot)
  for (key in names(supplied)) slot <- .te_put(slot, key, supplied[[key]])
  slot
}
.te_merge_kept <- function(slot, supplied) {
  if (is.null(slot)) slot <- .te_empty()
  if (is.null(supplied)) return(slot)
  for (key in names(supplied)) {
    if (identical(key, "column")) next
    if (is.null(supplied[[key]])) slot[[key]] <- NULL else slot <- .te_put(slot, key, supplied[[key]])
  }
  if (!length(slot)) .te_empty() else slot
}
.te_blank_layers <- list(columns=.te_empty(),headers=.te_empty(),title=.te_empty(),
                         text=.te_empty(),chrome=.te_empty())
.te_theme_layers <- function(theme) {
  if (!is.list(theme) || !length(theme$styles)) return(.te_blank_layers)
  columns <- .te_empty()
  headers <- .te_empty()
  title <- .te_empty()
  text <- .te_empty()
  chrome <- .te_empty()
  styles <- if (is.list(theme)) theme$styles else NULL
  if (!is.null(styles)) {
    for (style in styles) {
      if (identical(style$constructor, "ChromeParams")) chrome <- .te_merge_kept(chrome, style$supplied)
      else if (identical(style$constructor, "TitleStyleParams")) title <- .te_merge_kept(title, style$supplied)
      else if (identical(style$constructor, "TextStyleParams")) text <- .te_merge_kept(text, style$supplied)
      else if (identical(style$constructor, "ColumnStyleParams")) {
        assignments <- style$assignments
        if (is.null(assignments)) assignments <- list()
        for (item in assignments) {
          column <- item$column
          if (is.null(column) || !nzchar(column)) next
          columns[[column]] <- .te_merge_kept(columns[[column]], item)
        }
      } else if (identical(style$constructor, "HeaderStyleParams")) {
        assignments <- style$assignments
        if (is.null(assignments)) assignments <- list()
        for (item in assignments) {
          key <- item$column
          if (is.null(key) || !is.character(key) || !nzchar(key)) key <- "*"
          headers[[key]] <- .te_merge_kept(headers[[key]], item)
        }
      }
    }
  }
  list(columns=columns, headers=headers, title=title, text=text, chrome=chrome)
}
.te_overlay <- function(base, override) {
  if (is.null(base)) base <- .te_empty()
  if (is.null(override)) return(base)
  for (key in names(override)) {
    if (identical(key, "column") || is.null(override[[key]])) next
    base <- .te_put(base, key, override[[key]])
  }
  if (is.null(base) || !length(base)) .te_empty() else base
}
.te_effective_column <- function(presentation, column, layers=.te_theme_layers(presentation$theme)) {
  theme_columns <- layers$columns
  if (!length(theme_columns) && !length(presentation$ColumnStyleParams)) return(.te_empty())
  layered <- .te_overlay(.te_empty(), theme_columns[["*"]])
  layered <- .te_overlay(layered, theme_columns[[column]])
  .te_overlay(layered, presentation$ColumnStyleParams[[column]])
}
.te_effective_header <- function(presentation, column, layers=.te_theme_layers(presentation$theme)) {
  theme_headers <- layers$headers
  table <- presentation$HeaderStyleParams
  if (!length(theme_headers) && !length(table)) return(.te_empty())
  layered <- .te_overlay(.te_empty(), theme_headers[["*"]])
  layered <- .te_overlay(layered, theme_headers[[column]])
  layered <- .te_overlay(layered, table[["*"]])
  .te_overlay(layered, table[[column]])
}
.te_expand_column_star <- function(presentation, names) {
  star <- presentation$ColumnStyleParams[["*"]]
  if (is.null(star)) return(presentation)
  presentation$ColumnStyleParams[["*"]] <- NULL
  payload <- star[setdiff(names(star), "column")]
  if (!length(payload)) return(presentation)
  for (column in names) {
    existing <- presentation$ColumnStyleParams[[column]]
    slot <- .te_merge(list(column=column), payload)
    if (!is.null(existing)) slot <- .te_merge(slot, existing[setdiff(names(existing), "column")])
    presentation$ColumnStyleParams[[column]] <- slot
  }
  presentation
}
.te_style_field <- function(style, key) {
  if (identical(style, .te_unset) || is.null(style) || is.null(style$supplied) || !(key %in% names(style$supplied))) return(.te_unset)
  style$supplied[[key]]
}
.te_refuse_title <- function(title, subtitle, title_style) {
  text <- .te_style_field(title_style, "text")
  subtext <- .te_style_field(title_style, "subtext")
  if (!identical(title, .te_unset) && !is.null(title) && !identical(text, .te_unset) && !identical(text, title)) stop("TITLE_CONFLICT", call.=FALSE)
  if (!identical(subtitle, .te_unset) && !is.null(subtitle) && !identical(subtext, .te_unset) && !identical(subtext, subtitle)) stop("TITLE_CONFLICT", call.=FALSE)
}
.te_visible_text <- function(presentation, field, key, layers) {
  style <- presentation$TitleStyleParams
  if (is.null(style)) style <- .te_empty()
  if (identical(key, "text") && isFALSE(style$show)) return(NULL)
  if (key %in% names(style) && !is.null(style[[key]])) return(style[[key]])
  if (!is.null(presentation[[field]])) return(presentation[[field]])
  layers$title[[key]]
}
.te_annotation_html <- function(notes) {
  if (!length(notes)) return(list(html="", marks=.te_empty()))
  parts <- character()
  marks <- .te_empty()
  number <- 0L
  for (item in notes) {
    column <- item$column
    if (!is.null(column) && nzchar(column)) {
      number <- number + 1L
      marker <- as.character(number)
      marks[[column]] <- c(marks[[column]], marker)
      parts <- c(parts, paste0("<p class=\"te-annotation\" id=\"an-", marker, "\"><sup>", marker, "</sup> ", .te_escape(item$text), "</p>"))
    } else parts <- c(parts, paste0("<p class=\"te-annotation\">", .te_escape(item$text), "</p>"))
  }
  list(html=paste(parts, collapse=""), marks=marks)
}
.te_paint <- function(tokens, catalog, style, keys, targets) {
  if (is.null(style) || !length(style)) return(tokens)
  for (i in seq_along(keys)) {
    key <- keys[[i]]
    if (!(key %in% names(style))) next
    value <- style[[key]]
    if (is.null(value)) next
    target <- targets[[i]]
    tokens[[target]] <- if (target %in% c("title_size", "title_weight", "font_size")) as.integer(value) else value
  }
  tokens
}
.te_same_rule <- function(rule, supplied) identical(rule$column, supplied$column) && identical(rule$comparison, supplied$comparison) && identical(rule$value, supplied$value)
.te_merge_column <- function(presentation, supplied) {
  column <- supplied$column
  if (is.null(column) || !is.character(column) || length(column) != 1L || !nzchar(column)) stop("COLUMN_UNKNOWN", call.=FALSE)
  slot <- presentation$ColumnStyleParams[[column]]
  if (is.null(slot)) slot <- list(column=column)
  slot <- .te_merge(slot, supplied)
  if (length(setdiff(names(slot), "column")) == 0L) presentation$ColumnStyleParams[[column]] <- NULL else presentation$ColumnStyleParams[[column]] <- slot
  presentation
}
.te_clear_paths <- function(presentation) {
  for (column in names(presentation$ColumnStyleParams)) {
    slot <- presentation$ColumnStyleParams[[column]]
    slot <- .te_put(slot, "group", NULL)
    slot <- .te_put(slot, "header_path", NULL)
    presentation$ColumnStyleParams[[column]] <- slot
  }
  presentation
}
.te_apply_assignment <- function(presentation, style) {
  assignments <- style$assignments
  if (is.null(assignments)) assignments <- list()
  if (identical(style$constructor, "ColumnStyleParams") || identical(style$constructor, "HeaderPathParams")) {
    for (supplied in assignments) presentation <- .te_merge_column(presentation, supplied)
  } else if (identical(style$constructor, "HeaderStyleParams")) {
    for (supplied in assignments) {
      key <- supplied$column
      if (is.null(key) || !is.character(key) || length(key) != 1L || !nzchar(key)) key <- "*"
      if (identical(key, "*")) supplied$column <- NULL
      slot <- presentation$HeaderStyleParams[[key]]
      if (is.null(slot)) slot <- .te_empty()
      presentation$HeaderStyleParams[[key]] <- .te_merge(slot, supplied)
    }
  } else if (identical(style$constructor, "CellStyleParams")) {
    for (supplied in assignments) {
      key <- paste0(supplied$row, ":", supplied$column)
      slot <- presentation$CellStyleParams[[key]]
      if (is.null(slot)) slot <- list(row=supplied$row, column=supplied$column)
      presentation$CellStyleParams[[key]] <- .te_merge(slot, supplied)
    }
  } else if (identical(style$constructor, "ConditionalStyleParams")) {
    for (supplied in assignments) {
      kept <- Filter(function(rule) !.te_same_rule(rule, supplied), presentation$ConditionalStyleParams)
      if (!isTRUE(supplied$clear)) {
        rule <- supplied[setdiff(names(supplied), "clear")]
        rule <- rule[!vapply(rule, is.null, logical(1))]
        kept <- c(kept, list(rule))
      }
      presentation$ConditionalStyleParams <- unname(kept)
    }
  } else stop("STYLE_OBJECT", call.=FALSE)
  presentation
}
.te_apply <- function(presentation, styles) {
  if (!length(styles)) return(presentation)
  for (style in styles) {
    supplied <- style$supplied
    if (is.null(supplied)) supplied <- .te_empty()
    if (identical(style$constructor, "ChromeParams")) presentation$ChromeParams <- .te_merge(presentation$ChromeParams, supplied)
    else if (identical(style$constructor, "TitleStyleParams")) presentation$TitleStyleParams <- .te_merge(presentation$TitleStyleParams, supplied)
    else if (identical(style$constructor, "TextStyleParams")) presentation$TextStyleParams <- .te_merge(presentation$TextStyleParams, supplied)
    else if (style$constructor %in% c("ColumnStyleParams", "HeaderPathParams", "HeaderStyleParams", "CellStyleParams", "ConditionalStyleParams")) presentation <- .te_apply_assignment(presentation, style)
    else if (identical(style$constructor, "AnnotationStyleParams")) {
      notes <- style$notes
      if (is.null(notes)) notes <- list()
      for (note in notes) presentation$AnnotationStyleParams <- c(presentation$AnnotationStyleParams, list(note))
    }
    else if (identical(style$constructor, "UncertaintyStyleParams")) presentation$UncertaintyStyleParams <- supplied
    else if (identical(style$constructor, "HierarchyStyleParams")) presentation$HierarchyStyleParams <- supplied
    else if (identical(style$constructor, "InteractionParams")) {
      slot <- presentation$InteractionParams
      if (is.null(slot)) slot <- .te_empty()
      for (key in names(supplied)) {
        if (is.null(supplied[[key]])) slot[[key]] <- NULL else slot <- .te_put(slot, key, supplied[[key]])
      }
      if (!length(slot)) presentation$InteractionParams <- NULL else presentation$InteractionParams <- slot
    }
    else if (identical(style$constructor, "DataWindowParams")) {
      slot <- presentation$DataWindowParams
      if (is.null(slot)) slot <- .te_empty()
      for (key in names(supplied)) {
        if (is.null(supplied[[key]])) slot[[key]] <- NULL else slot <- .te_put(slot, key, supplied[[key]])
      }
      if (!length(slot)) presentation$DataWindowParams <- NULL else presentation$DataWindowParams <- slot
    }
    else stop("STYLE_OBJECT", call.=FALSE)
  }
  presentation
}
.te_check_columns <- function(presentation, names, layers=.te_theme_layers(presentation$theme)) {
  known <- names
  for (column in names(presentation$ColumnStyleParams)) if (!(column %in% known)) stop("COLUMN_UNKNOWN", call.=FALSE)
  themed <- c(names(layers$columns), names(layers$headers))
  themed <- themed[!themed %in% "*"]
  if (any(!(themed %in% known))) stop("COLUMN_UNKNOWN", call.=FALSE)
  for (cell in presentation$CellStyleParams) if (!(cell$column %in% known)) stop("COLUMN_UNKNOWN", call.=FALSE)
  for (rule in presentation$ConditionalStyleParams) if (!(rule$column %in% known)) stop("COLUMN_UNKNOWN", call.=FALSE)
  for (note in presentation$AnnotationStyleParams) if (!is.null(note$column) && !(note$column %in% known)) stop("COLUMN_UNKNOWN", call.=FALSE)
  hierarchy <- presentation$HierarchyStyleParams
  if (!is.null(hierarchy)) {
    if (is.null(hierarchy$column) || !(hierarchy$column %in% known)) stop("HIERARCHY_COLUMN", call.=FALSE)
    has_parent <- "parent" %in% names(hierarchy)
    has_id <- "id" %in% names(hierarchy)
    if (has_parent != has_id) stop("HIERARCHY_COLUMN", call.=FALSE)
    if (has_parent && !is.null(hierarchy$parent) && nzchar(hierarchy$parent) && !(hierarchy$parent %in% known)) stop("HIERARCHY_COLUMN", call.=FALSE)
    if (has_id && !is.null(hierarchy$id) && nzchar(hierarchy$id) && !(hierarchy$id %in% known)) stop("HIERARCHY_COLUMN", call.=FALSE)
  }
  if (!is.null(presentation$UncertaintyStyleParams)) for (key in c("estimate", "lower", "upper")) if (!(presentation$UncertaintyStyleParams[[key]] %in% known)) stop("UNCERTAINTY_COLUMN", call.=FALSE)
}
.te_refuse_formats <- function(presentation, order, layers=.te_theme_layers(presentation$theme)) {
  styles <- vector("list", length(order))
  for (i in seq_along(order)) {
    column <- order[[i]]
    style <- .te_effective_column(presentation, column, layers)
    styles[i] <- list(style)
    if (isTRUE(style$percent) && !is.null(style$currency)) stop(sprintf("FORMAT_CONFLICT: column %s cannot use currency and percent together", column), call.=FALSE)
  }
  invisible(styles)
}
.te_refuse_widths <- function(types, order, styles) {
  for (i in seq_along(order)) {
    column <- order[[i]]
    style <- styles[[i]]
    if (is.null(style)) style <- .te_empty()
    label <- style[["header"]]
    if (is.null(label) || length(label) != 1L || !nzchar(as.character(label))) label <- column
    numeric <- types[[column]] %in% c("integer", "number")
    .te_column_widths(as.character(label), numeric, style, column)
  }
}
# A list of 100,000 scalars makes jsonlite walk every cell. An AsIs atomic
# column is the same JSON, including a one-row array, because auto_unbox
# does not unwrap I() and na="null" matches a list null.
.te_digest_column <- function(values, type) {
  n <- length(values)
  if (!n) {
    empty <- if (identical(type, "integer")) integer() else if (identical(type, "number")) numeric() else if (identical(type, "logical")) logical() else character()
    return(I(empty))
  }
  missing <- vapply(values, is.null, logical(1))
  if (identical(type, "integer")) {
    out <- rep(NA_integer_, n)
    if (any(!missing)) out[!missing] <- as.integer(unlist(values[!missing], use.names=FALSE))
  } else if (identical(type, "number")) {
    out <- rep(NA_real_, n)
    if (any(!missing)) out[!missing] <- as.numeric(unlist(values[!missing], use.names=FALSE))
  } else if (identical(type, "logical")) {
    out <- rep(NA, n)
    if (any(!missing)) out[!missing] <- as.logical(unlist(values[!missing], use.names=FALSE))
  } else {
    out <- rep(NA_character_, n)
    if (any(!missing)) out[!missing] <- as.character(unlist(values[!missing], use.names=FALSE))
  }
  I(out)
}
.te_digest <- function(columns, order, suppressed, types) {
  encoded <- setNames(lapply(names(columns), function(name) {
    special <- .te_encoded_column(columns[[name]], types[[name]])
    if (!is.null(special)) special else .te_digest_column(columns[[name]], types[[name]])
  }), names(columns))
  payload <- list(columns=encoded, order=as.list(order), suppressed=if (length(suppressed)) suppressed else .te_empty(), types=types)
  json <- enc2utf8(.te_json(payload))
  if (.Platform$OS.type == "windows" && nchar(json, type="bytes") >= 65536L) {
    fingerprint <- .Call(te_system_sha256, json)
    if (!is.null(fingerprint)) return(fingerprint)
  }
  digest::digest(charToRaw(json), algo="sha256", serialize=FALSE)
}
.te_finish <- function(columns, types, order, suppressed, presentation, authoring, values_digest=NULL, native=NULL) {
  order <- as.list(order)
  if (!length(suppressed)) suppressed <- .te_empty()
  columns_in_order <- unlist(order, use.names=FALSE)
  presentation <- .te_expand_column_star(presentation, columns_in_order)
  layers <- .te_theme_layers(presentation$theme)
  .te_check_columns(presentation, columns_in_order, layers)
  # Validate every format before widths, using the same resolved column styles.
  styles <- .te_refuse_formats(presentation, columns_in_order, layers)
  .te_refuse_widths(types, columns_in_order, styles)
  if (is.null(values_digest)) values_digest <- .te_digest(columns, order, suppressed, types)
  out <- list(constructor="Table", contract="tableengine.table", version="1", columns=columns, order=order, types=types, suppressed=suppressed, presentation=presentation, authoring=authoring, values_digest=values_digest)
  if (!is.null(native)) out$native <- native
  out
}
.te_notes <- function(style) {
  if (identical(style, .te_unset) || is.null(style)) return(list())
  if (!is.list(style) || !identical(style$constructor, "FootnoteStyleParams")) stop("STYLE_OBJECT", call.=FALSE)
  notes <- style$notes
  if (is.null(notes)) notes <- list()
  prepared <- list()
  seen <- character()
  for (index in seq_along(notes)) {
    slot <- list(text=notes[[index]]$text)
    explicit <- !is.null(notes[[index]]$marker)
    if (explicit) slot$marker <- notes[[index]]$marker
    slot$marker_supplied <- explicit
    if (!explicit) slot$marker <- as.character(index)
    if (slot$marker %in% seen) stop("TARGET_DUPLICATE", call.=FALSE)
    seen <- c(seen, slot$marker)
    prepared[[index]] <- slot
  }
  prepared
}
.te_authoring_document <- function(frame, authoring) {
  if (is.null(authoring)) return(NULL)
  if (!is.list(authoring) || !identical(authoring$constructor, "Authoring")) stop("AUTHORING_REQUIRED", call.=FALSE)
  supplied <- authoring$supplied
  metadata <- supplied$field
  if (is.null(metadata)) metadata <- list()
  source <- dataset(frame, id=supplied$id, key=supplied$key, grain=supplied$grain, lineage=supplied$lineage, qualifications=supplied$qualifications, coverage=supplied$coverage, field=metadata)
  document(list(source), id=supplied$document_id)
}
.te_text_color <- function(style) {
  if (identical(style, .te_unset) || is.null(style) || is.null(style$supplied) || !("color" %in% names(style$supplied))) return(.te_unset)
  style$supplied$color
}
.te_refuse_chrome <- function(text_style, chrome, stored_text=NULL) {
  if (identical(chrome, .te_unset) || is.null(chrome)) return(invisible(NULL))
  if (!is.list(chrome) || !identical(chrome$constructor, "ChromeParams")) stop("STYLE_OBJECT", call.=FALSE)
  if (is.null(chrome$supplied) || !("foreground" %in% names(chrome$supplied))) return(invisible(NULL))
  foreground <- chrome$supplied$foreground
  incoming <- .te_text_color(text_style)
  color <- if (!identical(incoming, .te_unset)) incoming else if (!is.null(stored_text) && "color" %in% names(stored_text)) stored_text$color else .te_unset
  if (!identical(color, .te_unset) && !identical(color, foreground)) stop("CHROME_CONFLICT", call.=FALSE)
}
#' Build a standalone table from a data.table or a named list of columns.
#'
#' `theme` is a name from [theme_names()]. `ThemeParams` is a theme object.
#' Omit both and the theme is nocturne. Supply both only when `theme` is that
#' object's name or its `extends` parent. `args()` shows an internal omitted
#' sentinel on the style arguments. Leaving the argument out inherits. `NULL`
#' clears that property.
#'
#' `title`, `subtitle`, `caption`, and `density` are ordinary values.
#' `density` is `"comfortable"` or `"compact"`. `footnotes` is a character
#' vector of note text and is mutually exclusive with `FootnoteStyleParams`.
#' Structured arguments use the same name as their constructor:
#' `ColumnStyleParams = ColumnStyleParams(...)`.
#'
#' Paint order is the catalog, then the theme, then table configuration, then
#' column configuration, then cell overrides. `values_digest()` does not change
#' when only the presentation changes.
#'
#' @param data A data.table, or a named list of atomic columns.
#' @param theme A catalog theme name. Both this and `ThemeParams` omitted selects nocturne.
#' @param ThemeParams A [ThemeParams()] object.
#' @param title,subtitle,caption Character strings. `title = NULL` is the ordinary omission and does not conflict with a title style.
#' @param density `"comfortable"` or `"compact"`.
#' @param footnotes Character vector of notes, or `NULL`. Mutually exclusive with `FootnoteStyleParams`.
#' @param ChromeParams,TitleStyleParams,TextStyleParams,ColumnStyleParams,HeaderPathParams,HeaderStyleParams,CellStyleParams,ConditionalStyleParams,FootnoteStyleParams,AnnotationStyleParams,UncertaintyStyleParams,HierarchyStyleParams,InteractionParams,DataWindowParams Objects from the constructors of the same names.
#' @param Authoring An [Authoring()] object. It stores a governed document and does not choose an aggregate.
#' @param include_index `FALSE`. A pandas index is a Python column. An R frame has no pandas index, so `TRUE` is refused.
#' @return A table object for [Render()], [Update()], and [Save()].
#' @usage Table(data, theme = NULL, ThemeParams, title = NULL, subtitle = NULL, caption = NULL, density = "comfortable", footnotes = NULL, ChromeParams, TitleStyleParams, TextStyleParams, ColumnStyleParams, HeaderPathParams, HeaderStyleParams, CellStyleParams, ConditionalStyleParams, FootnoteStyleParams, AnnotationStyleParams, UncertaintyStyleParams, HierarchyStyleParams, InteractionParams, DataWindowParams, Authoring = NULL, include_index = FALSE)
#' @seealso [Update()], [Render()], [ChromeParams()], [ColumnStyleParams()]
#' @examples
#' frame <- data.table::data.table(region = "North", visits = 18420L)
#' Table(frame, title = "Visits", theme = "journal", ColumnStyleParams = ColumnStyleParams("visits", digits = 0L, grouping = TRUE))
Table <- function(data, theme=NULL, ThemeParams=.te_unset, title=NULL, subtitle=NULL, caption=NULL, density="comfortable", footnotes=NULL, ChromeParams=.te_unset, TitleStyleParams=.te_unset, TextStyleParams=.te_unset, ColumnStyleParams=.te_unset, HeaderPathParams=.te_unset, HeaderStyleParams=.te_unset, CellStyleParams=.te_unset, ConditionalStyleParams=.te_unset, FootnoteStyleParams=.te_unset, AnnotationStyleParams=.te_unset, UncertaintyStyleParams=.te_unset, HierarchyStyleParams=.te_unset, InteractionParams=.te_unset, DataWindowParams=.te_unset, Authoring=NULL, include_index=FALSE) {
  if (!identical(include_index, FALSE)) stop("INCLUDE_INDEX", call.=FALSE)
  .te_refuse_title(title, subtitle, TitleStyleParams)
  .te_refuse_chrome(TextStyleParams, ChromeParams)
  if (!(density %in% c("comfortable", "compact"))) stop("DENSITY", call.=FALSE)
  if (!is.null(footnotes) && !identical(FootnoteStyleParams, .te_unset)) stop("FOOTNOTE_CONFLICT", call.=FALSE)
  frame <- .te_frame(data)
  presentation <- .te_blank(.te_choose_theme(theme, ThemeParams, default=TRUE))
  presentation <- .te_put(presentation, "title", title)
  presentation <- .te_put(presentation, "subtitle", subtitle)
  presentation <- .te_put(presentation, "caption", caption)
  presentation$density <- density
  for (group in list(ChromeParams, TitleStyleParams, TextStyleParams, ColumnStyleParams, HeaderPathParams, HeaderStyleParams, CellStyleParams, ConditionalStyleParams, AnnotationStyleParams, UncertaintyStyleParams, HierarchyStyleParams, InteractionParams, DataWindowParams)) {
    parsed <- .te_styles_of(group)
    if (length(parsed)) presentation <- .te_apply(presentation, parsed)
  }
  if (!is.null(footnotes)) {
    if (!is.character(footnotes) || !length(footnotes) || any(!nzchar(footnotes))) stop("FOOTNOTE_TEXT", call.=FALSE)
    presentation$FootnoteStyleParams <- lapply(seq_along(footnotes), function(index) list(text=footnotes[[index]], marker=as.character(index), marker_supplied=FALSE))
  } else presentation$FootnoteStyleParams <- .te_notes(FootnoteStyleParams)
  payload <- .te_payload(frame)
  .te_finish(payload$columns, payload$types, payload$order, .te_empty(), presentation, .te_authoring_document(frame, Authoring), native=payload$native)
}
.te_resolve_theme <- function(value) if (is.list(value)) value else ThemeParams(value)
.te_clear <- function(name) {
  switch(name,
    ChromeParams=.te_empty(), TitleStyleParams=.te_empty(), TextStyleParams=.te_empty(), ColumnStyleParams=.te_empty(),
    HeaderStyleParams=list("*"=.te_empty()), CellStyleParams=.te_empty(), ConditionalStyleParams=list(),
    AnnotationStyleParams=list(), UncertaintyStyleParams=NULL, HierarchyStyleParams=NULL, stop("STYLE_OBJECT", call.=FALSE))
}
#' Change presentation, or replace the admitted frame.
#'
#' A style-only change keeps [values_digest()]. Column, header, cell, and
#' chrome styles merge by target. `NULL` resets that property to the theme or
#' built-in default. `title = NULL` drops the table title and the theme title
#' returns. `TitleStyleParams(show = FALSE)` hides the title.
#' `InteractionParams = NULL` restores every interaction default.
#' `DataWindowParams = NULL` clears a stored row window. Conditional
#' rules replace the same column, comparison, and value. Footnotes, the
#' uncertainty specification, and the hierarchy column are replaced.
#' Annotations are appended.
#'
#' `ThemeParams = NULL`, with `theme` omitted, drops derived theme styles and
#' keeps the catalog parent. `theme = NULL` with no theme object raises
#' `THEME_UNKNOWN`. A table created with [Authoring()] refuses `data=`.
#'
#' @param table An object returned by [Table()].
#' @param data A replacement frame. Refused when the table has an authoring document.
#' @param theme A catalog theme name.
#' @param ThemeParams A [ThemeParams()] object, or `NULL` to drop derived styles.
#' @param title,subtitle,caption Character strings, or `NULL` to reset.
#' @param density `"comfortable"` or `"compact"`.
#' @param ChromeParams,TitleStyleParams,TextStyleParams,ColumnStyleParams,HeaderPathParams,HeaderStyleParams,CellStyleParams,ConditionalStyleParams,FootnoteStyleParams,AnnotationStyleParams,UncertaintyStyleParams,HierarchyStyleParams,InteractionParams,DataWindowParams Objects from the constructors of the same names. `NULL` resets that slot where the constructor allows it.
#' @param include_index `FALSE`. A pandas index is a Python column. An R frame has no pandas index, so `TRUE` is refused.
#' @return The updated table.
#' @usage Update(table, data, theme, ThemeParams, title, subtitle, caption, density, ChromeParams, TitleStyleParams, TextStyleParams, ColumnStyleParams, HeaderPathParams, HeaderStyleParams, CellStyleParams, ConditionalStyleParams, FootnoteStyleParams, AnnotationStyleParams, UncertaintyStyleParams, HierarchyStyleParams, InteractionParams, DataWindowParams, include_index = FALSE)
#' @seealso [Table()], [Render()]
Update <- function(table, data=.te_unset, theme=.te_unset, ThemeParams=.te_unset, title=.te_unset, subtitle=.te_unset, caption=.te_unset, density=.te_unset, ChromeParams=.te_unset, TitleStyleParams=.te_unset, TextStyleParams=.te_unset, ColumnStyleParams=.te_unset, HeaderPathParams=.te_unset, HeaderStyleParams=.te_unset, CellStyleParams=.te_unset, ConditionalStyleParams=.te_unset, FootnoteStyleParams=.te_unset, AnnotationStyleParams=.te_unset, UncertaintyStyleParams=.te_unset, HierarchyStyleParams=.te_unset, InteractionParams=.te_unset, DataWindowParams=.te_unset, include_index=FALSE) {
  if (!identical(include_index, FALSE)) stop("INCLUDE_INDEX", call.=FALSE)
  .te_refuse_title(title, subtitle, TitleStyleParams)
  stored_text <- if (is.list(table) && is.list(table$presentation)) table$presentation$TextStyleParams else NULL
  .te_refuse_chrome(TextStyleParams, ChromeParams, stored_text)
  if (!is.list(table) || !identical(table$constructor, "Table")) stop("UPDATE_OBJECT", call.=FALSE)
  presentation <- .te_clone(table$presentation)
  columns <- table$columns
  types <- table$types
  order <- table$order
  suppressed <- table$suppressed
  authoring <- table$authoring
  native <- table$native
  if (!identical(data, .te_unset)) {
    if (!is.null(authoring)) stop("AUTHORING_DATA", call.=FALSE)
    payload <- .te_payload(.te_frame(data))
    columns <- payload$columns
    types <- payload$types
    order <- payload$order
    suppressed <- .te_empty()
    native <- payload$native
  }
  if (is.null(ThemeParams) && identical(theme, .te_unset)) {
    current <- presentation$theme
    parent <- if (!is.null(current$extends)) current$extends else current$name
    presentation <- .te_put(presentation, "theme", .te_named_theme(parent))
  } else if (!identical(theme, .te_unset) || !identical(ThemeParams, .te_unset)) presentation <- .te_put(presentation, "theme", .te_choose_theme(theme, ThemeParams, default=FALSE))
  if (!identical(title, .te_unset)) {
    presentation <- .te_put(presentation, "title", title)
    if (is.null(title)) presentation$TitleStyleParams <- .te_put(presentation$TitleStyleParams, "text", NULL)
    else if ("text" %in% names(presentation$TitleStyleParams)) presentation$TitleStyleParams$text <- title
  }
  if (!identical(subtitle, .te_unset)) {
    presentation <- .te_put(presentation, "subtitle", subtitle)
    if (is.null(subtitle)) presentation$TitleStyleParams <- .te_put(presentation$TitleStyleParams, "subtext", NULL)
    else if ("subtext" %in% names(presentation$TitleStyleParams)) presentation$TitleStyleParams$subtext <- subtitle
  }
  if (!identical(caption, .te_unset)) presentation <- .te_put(presentation, "caption", caption)
  if (!identical(density, .te_unset)) {
    if (!(density %in% c("comfortable", "compact"))) stop("DENSITY", call.=FALSE)
    presentation$density <- density
  }
  groups <- list(ChromeParams=ChromeParams, TitleStyleParams=TitleStyleParams, TextStyleParams=TextStyleParams, ColumnStyleParams=ColumnStyleParams, HeaderPathParams=HeaderPathParams, HeaderStyleParams=HeaderStyleParams, CellStyleParams=CellStyleParams, ConditionalStyleParams=ConditionalStyleParams, AnnotationStyleParams=AnnotationStyleParams, UncertaintyStyleParams=UncertaintyStyleParams, HierarchyStyleParams=HierarchyStyleParams, InteractionParams=InteractionParams, DataWindowParams=DataWindowParams)
  for (name in names(groups)) {
    group <- groups[[name]]
    if (identical(group, .te_unset)) next
    if (is.null(group) && identical(name, "DataWindowParams")) {
      presentation$DataWindowParams <- NULL
      next
    }
    if (is.null(group) && identical(name, "InteractionParams")) {
      presentation$InteractionParams <- NULL
      next
    }
    if (is.null(group) && identical(name, "HeaderPathParams")) {
      presentation <- .te_clear_paths(presentation)
      next
    }
    if (is.null(group)) presentation <- .te_put(presentation, name, .te_clear(name))
    else presentation <- .te_apply(presentation, .te_styles_of(group))
  }
  if (!identical(FootnoteStyleParams, .te_unset)) presentation$FootnoteStyleParams <- if (is.null(FootnoteStyleParams)) list() else .te_notes(FootnoteStyleParams)
  kept <- if (identical(data, .te_unset)) table$values_digest else NULL
  .te_finish(columns, types, order, suppressed, presentation, authoring, kept, native)
}
#' The governed document stored on a table, or `NULL` when there is none.
#'
#' @param table A table from [Table()].
#' @return The document, or `NULL`.
#' @seealso [Authoring()], [replace_authoring()]
authoring_document <- function(table) {
  if (!is.list(table) || is.null(table$authoring)) stop("AUTHORING_REQUIRED", call.=FALSE)
  table$authoring
}
#' Replace the governed document and keep the table's presentation.
#'
#' @param table A table from [Table()].
#' @param authored A governed document.
#' @return The table with that document attached.
#' @seealso [project_authoring()], [authoring_document()]
replace_authoring <- function(table, authored) {
  if (!is.list(table) || !identical(table$constructor, "Table")) stop("UPDATE_OBJECT", call.=FALSE)
  validate(authored)
  if (!is.null(table$authoring) && !identical(authored$id, table$authoring$id)) stop("AUTHORING_IDENTITY", call.=FALSE)
  table$authoring <- authored
  table
}
#' Project the current document's values back onto the table.
#'
#' Presentation is kept. Admitted values follow the document, including a
#' suppression supplied there.
#'
#' @param table A table from [Table()].
#' @return The projected table.
#' @seealso [replace_authoring()]
project_authoring <- function(table) {
  authored <- authoring_document(table)
  source <- authored$sources[[1]]
  fields <- vapply(source$fields, function(field) field$id, character(1))
  columns <- setNames(vector("list", length(fields)), fields)
  kinds <- setNames(rep(list(character()), length(fields)), fields)
  suppressed <- .te_empty()
  for (field in fields) columns[[field]] <- vector("list", length(source$rows))
  for (i in seq_along(source$rows)) {
    for (field in fields) {
      cell <- source$rows[[i]]$values[[field]]
      kind <- cell$type
      if (identical(kind, "suppressed")) {
        columns[[field]][i] <- list(NULL)
        suppressed[[field]] <- c(suppressed[[field]], list(as.integer(i)))
      } else if (identical(kind, "missing")) columns[[field]][i] <- list(NULL)
      else if (identical(kind, "integer")) {
        columns[[field]][i] <- .te_restore_integers(list(cell$raw))
        kinds[[field]] <- c(kinds[[field]], kind)
      } else if (identical(kind, "number")) {
        columns[[field]][[i]] <- as.numeric(cell$raw)
        kinds[[field]] <- c(kinds[[field]], kind)
      } else if (identical(kind, "boolean")) {
        columns[[field]][[i]] <- identical(cell$raw, "true")
        kinds[[field]] <- c(kinds[[field]], kind)
      } else {
        columns[[field]][[i]] <- if (is.null(cell$raw)) NULL else as.character(cell$raw)
        kinds[[field]] <- c(kinds[[field]], kind)
      }
    }
  }
  types <- setNames(vector("list", length(fields)), fields)
  for (field in fields) {
    seen <- unique(kinds[[field]])
    previous <- table$types[[field]]
    types[[field]] <- if (!length(seen)) {
      if (is.null(previous)) "character" else previous
    } else if (all(seen %in% "integer")) "integer"
    else if (all(seen %in% c("integer", "number"))) "number"
    else if (all(seen %in% "boolean")) "logical"
    else if (all(seen %in% "string") && identical(previous, "date")) "date"
    else "character"
  }
  .te_finish(columns, types, as.list(fields), suppressed, table$presentation, authored)
}
.te_channel <- function(hex) {
  hex <- sub("^#", "", hex)
  if (nchar(hex) == 3L) hex <- paste(rep(strsplit(hex, "")[[1]], each=2), collapse="")
  strtoi(substring(hex, c(1, 3, 5), c(2, 4, 6)), 16L) / 255
}
.te_luminance <- function(hex) {
  if (!is.character(hex) || length(hex) != 1L || is.na(hex) || !startsWith(hex, "#")) return(1)
  linear <- function(channel) ifelse(channel <= 0.04045, channel / 12.92, ((channel + 0.055) / 1.055)^2.4)
  parts <- linear(.te_channel(hex))
  0.2126 * parts[[1]] + 0.7152 * parts[[2]] + 0.0722 * parts[[3]]
}
.te_contrast <- function(foreground, background) {
  parts <- sort(c(.te_luminance(foreground), .te_luminance(background)), decreasing=TRUE)
  (parts[[1]] + 0.05) / (parts[[2]] + 0.05)
}
.te_resolved <- function(presentation, layers=.te_theme_layers(presentation$theme)) {
  theme <- presentation$theme
  parent <- if (is.list(theme) && !is.null(theme$extends)) theme$extends else if (is.list(theme)) theme$name else theme
  catalog <- theme_tokens(parent)
  tokens <- catalog
  tokens <- .te_paint(tokens, catalog, layers$title, c("fontSize", "fontWeight", "color"), c("title_size", "title_weight", "title_color"))
  tokens <- .te_paint(tokens, catalog, presentation$TitleStyleParams, c("fontSize", "fontWeight", "color"), c("title_size", "title_weight", "title_color"))
  tokens <- .te_paint(tokens, catalog, layers$text, c("fontSize", "color", "fontFamily"), c("font_size", "foreground", "font_family"))
  tokens <- .te_paint(tokens, catalog, presentation$TextStyleParams, c("fontSize", "color", "fontFamily"), c("font_size", "foreground", "font_family"))
  tokens <- .te_paint_chrome(tokens, layers$chrome, FALSE)
  tokens <- .te_paint_chrome(tokens, presentation$ChromeParams, TRUE)
  if (is.list(theme) && identical(theme$constructor, "ThemeParams")) {
    tokens$name <- theme$name
    tokens$extends <- theme$extends
  }
  tokens
}
.te_paint_chrome <- function(tokens, chrome, block) {
  # A table NULL leaves the theme color. It does not paint transparent.
  block <- NULL
  if (is.null(chrome) || !length(chrome)) return(tokens)
  keys <- c("background", "surface", "foreground", "muted", "label", "border", "grid", "gridStyle", "radius", "emphasis", "focus")
  targets <- c("background", "surface", "foreground", "muted", "label", "border", "grid", "grid_style", "radius", "emphasis", "focus")
  for (i in seq_along(keys)) {
    key <- keys[[i]]
    if (!(key %in% names(chrome))) next
    value <- chrome[[key]]
    if (is.null(value)) next
    tokens[[targets[[i]]]] <- value
  }
  touched <- FALSE
  if ("padding" %in% names(chrome) && !is.null(chrome$padding)) {
    touched <- TRUE
    tokens$padding_x <- chrome$padding
    tokens$padding_y <- chrome$padding
  }
  if ("paddingX" %in% names(chrome) && !is.null(chrome$paddingX)) {
    touched <- TRUE
    tokens$padding_x <- chrome$paddingX
  }
  if ("paddingY" %in% names(chrome) && !is.null(chrome$paddingY)) {
    touched <- TRUE
    tokens$padding_y <- chrome$paddingY
  }
  if (touched) tokens$padding_supplied <- TRUE
  if (!("palette" %in% names(chrome)) || is.null(chrome$palette)) return(tokens)
  value <- chrome$palette
  if (length(value)) {
    tokens$palette <- as.character(value)
    tokens$palette_supplied <- TRUE
    if (!("emphasis" %in% names(chrome))) tokens$emphasis <- value[[1]]
    if (!("focus" %in% names(chrome)) && length(value) > 1L) tokens$focus <- value[[2]]
  }
  tokens
}
#' Theme, contrast, and counts for a table.
#'
#' The reported theme is the table's own theme name. When that theme extends
#' a catalog parent, `extends` names the parent. Contrast is measured from
#' the colors [Render()] uses, including chrome overrides.
#'
#' @param table A table from [Table()].
#' @return A named list.
#' @seealso [Render()], [values_digest()]
Inspect <- function(table) {
  if (!is.list(table) || !identical(table$constructor, "Table")) stop("UPDATE_OBJECT", call.=FALSE)
  tokens <- .te_resolved(table$presentation)
  list(
    nrow=length(table$columns[[table$order[[1]]]]), ncol=length(table$order), columns=unlist(table$order, use.names=FALSE),
    theme=tokens$name, extends=tokens$extends, density=table$presentation$density,
    supplied_title=table$presentation$TitleStyleParams, supplied_columns=table$presentation$ColumnStyleParams,
    conditional_rules=length(table$presentation$ConditionalStyleParams), authoring=!is.null(table$authoring),
    values_digest=table$values_digest, contrast_body=round(.te_contrast(tokens$foreground, tokens$background), 2),
    contrast_muted=round(.te_contrast(tokens$muted, tokens$background), 2), design_commit=tokens$design_commit,
    background=tokens$background, chart_grid=tokens$chart_grid
  )
}
.te_group <- function(text) {
  sign <- if (startsWith(text, "-")) "-" else ""
  body <- if (nzchar(sign)) substring(text, 2) else text
  parts <- strsplit(body, ".", fixed=TRUE)[[1]]
  whole <- parts[[1]]
  grouped <- character()
  while (nzchar(whole)) {
    grouped <- c(substring(whole, max(1, nchar(whole) - 2)), grouped)
    whole <- if (nchar(whole) > 3) substring(whole, 1, nchar(whole) - 3) else ""
  }
  paste0(sign, paste(grouped, collapse=","), if (length(parts) > 1) paste0(".", parts[[2]]) else "")
}
# Python format(number, ".12g"): 12 significant digits, fixed when the
# exponent is in [-4, 12), otherwise scientific with a signed two-digit exponent.
.te_plain_number <- function(number) {
  number <- as.numeric(number)
  if (!is.finite(number)) stop("NONFINITE", call.=FALSE)
  if (number == 0) return(if ((1 / number) < 0) "-0" else "0")
  sign <- if (number < 0) "-" else ""
  sci <- sprintf("%.11e", abs(number))
  parts <- strsplit(sci, "e", fixed=TRUE)[[1]]
  digits <- sub("0+$", "", gsub(".", "", parts[[1]], fixed=TRUE))
  if (!nzchar(digits)) digits <- "0"
  exponent <- as.integer(parts[[2]])
  if (exponent >= -4L && exponent < 12L) {
    if (exponent >= 0L) {
      whole_n <- exponent + 1L
      if (nchar(digits) < whole_n) digits <- paste0(digits, strrep("0", whole_n - nchar(digits)))
      whole <- substring(digits, 1, whole_n)
      frac <- substring(digits, whole_n + 1)
      text <- if (nzchar(frac)) paste0(whole, ".", frac) else whole
    } else {
      text <- paste0("0.", strrep("0", -exponent - 1L), digits)
    }
    return(paste0(sign, text))
  }
  frac <- if (nchar(digits) > 1) paste0(".", substring(digits, 2)) else ""
  paste0(sign, substring(digits, 1, 1), frac, "e", sprintf("%+03d", exponent))
}
.te_number <- function(value, style) {
  digits <- style$digits
  if (!is.null(style$currency) && is.null(digits)) digits <- 2L
  number <- as.numeric(value)
  if (isTRUE(style$percent)) number <- number * 100
  if (isTRUE(style$scientific)) {
    precision <- if (is.null(digits)) 6L else as.integer(digits)
    text <- sprintf(paste0("%.", precision, "e"), number)
  } else if (!is.null(digits)) text <- sprintf(paste0("%.", as.integer(digits), "f"), number)
  else if (is.integer(value)) text <- as.character(value)
  else text <- .te_plain_number(number)
  if (isTRUE(style$grouping) && !isTRUE(style$scientific)) text <- .te_group(text)
  if (isTRUE(style$percent)) text <- paste0(text, "%")
  if (!is.null(style$currency)) {
    sign <- if (startsWith(text, "-")) "-" else ""
    body <- if (nzchar(sign)) substring(text, 2) else text
    text <- paste0(sign, .te_currency[[style$currency]], body)
  }
  text
}
.te_match <- function(value, comparison, expected) {
  if (is.null(value) || is.logical(value)) return(FALSE)
  if (identical(comparison, "between")) return(value >= expected[[1]] && value <= expected[[2]])
  if (identical(comparison, "gt")) return(value > expected)
  if (identical(comparison, "gte")) return(value >= expected)
  if (identical(comparison, "lt")) return(value < expected)
  if (identical(comparison, "lte")) return(value <= expected)
  if (identical(comparison, "eq")) return(identical(value, expected))
  if (identical(comparison, "neq")) return(!identical(value, expected))
  stop("CONDITIONAL_COMPARISON", call.=FALSE)
}
.te_cell_text <- function(table, column, row_index, value) {
  style <- .te_effective_column(table$presentation, column)
  if (is.null(style)) style <- .te_empty()
  kind <- table$types[[column]]
  if (is.null(value)) return(NULL)
  if (isTRUE(style$date) && is.character(value)) return(sub("T.*$", "", value))
  uncertainty <- table$presentation$UncertaintyStyleParams
  if (!is.null(uncertainty) && identical(column, uncertainty$estimate) && kind %in% c("integer", "number")) {
    lower <- table$columns[[uncertainty$lower]][[row_index]]
    upper <- table$columns[[uncertainty$upper]][[row_index]]
    rule <- if (is.null(uncertainty$digits)) .te_empty() else list(digits=uncertainty$digits)
    for (key in names(style)) rule[key] <- style[key]
    if (is.null(lower) || is.null(upper)) return(.te_number(value, rule))
    return(paste0(.te_number(value, rule), " (", .te_number(lower, rule), ", ", .te_number(upper, rule), ")"))
  }
  if (!is.null(uncertainty) && column %in% c(uncertainty$lower, uncertainty$upper) && kind %in% c("integer", "number") && !is.null(uncertainty$digits)) {
    return(.te_number(value, list(digits=uncertainty$digits)))
  }
  if (identical(kind, "logical")) return(if (isTRUE(value)) "TRUE" else "FALSE")
  if (kind %in% c("integer", "number")) return(.te_number(value, style))
  as.character(value)
}
.te_escape <- function(value) {
  value <- enc2utf8(as.character(value))
  value <- gsub("&", "&amp;", value, fixed=TRUE)
  value <- gsub("<", "&lt;", value, fixed=TRUE)
  value <- gsub(">", "&gt;", value, fixed=TRUE)
  gsub("\"", "&quot;", value, fixed=TRUE)
}
.te_css <- function(tokens, density) {
  scale <- if (identical(density, "compact")) 0.62 else 1
  if (isTRUE(tokens$padding_supplied)) {
    pad_x <- as.integer(round(tokens$padding_x * scale))
    pad_y <- as.integer(round(tokens$padding_y * scale))
  } else {
    pad_x <- max(8, as.integer(round(tokens$padding_x * scale)))
    pad_y <- max(6, as.integer(round(tokens$padding_y * scale * 0.45)))
  }
  track <- if (isTRUE(as.integer(tokens$title_weight) == 500L)) "0" else "-0.015em"
  paste0(":root {\n  --te-background: ", tokens$background, ";\n  --te-foreground: ", tokens$foreground, ";\n  --te-muted: ", tokens$muted, ";\n  --te-label: ", tokens$label, ";\n  --te-title: ", tokens$title_color, ";\n  --te-title-size: ", tokens$title_size, "px;\n  --te-title-weight: ", tokens$title_weight, ";\n  --te-font: ", tokens$font_family, ";\n  --te-font-size: ", tokens$font_size, "px;\n  --te-grid: ", tokens$grid, ";\n  --te-surface: ", tokens$surface, ";\n  --te-border: ", tokens$border, ";\n  --te-emphasis: ", tokens$emphasis, ";\n  --te-focus: ", tokens$focus, ";\n  --te-pad-x: ", pad_x, "px;\n  --te-pad-y: ", pad_y, "px;\n  --te-radius: ", tokens$radius, "px;\n}\nbody { margin: 0; background: var(--te-background); color: var(--te-foreground); font-family: var(--te-font); font-size: var(--te-font-size); }\n.te-wrap { padding: var(--te-pad-y) var(--te-pad-x) calc(var(--te-pad-y) * 1.4); }\n.te-title { margin: 0; color: var(--te-title); font-size: var(--te-title-size); font-weight: var(--te-title-weight); line-height: 1.15; letter-spacing: ", track, "; }\n.te-subtitle, .te-annotation { color: var(--te-muted); margin: 6px 0 0; max-width: 70ch; }\n.te-scroll { overflow-x: auto; margin-top: 14px; border: 1px solid var(--te-border); border-top: 3px solid var(--te-emphasis); border-radius: var(--te-radius); background: var(--te-surface); scroll-behavior: smooth; }\ntable.te-table { border-collapse: collapse; width: max-content; min-width: 100%; }\n.te-table caption { text-align: left; caption-side: bottom; padding: 8px var(--te-pad-x); color: var(--te-muted); font-size: 0.88em; border-top: 1px solid var(--te-border); }\n.te-table th, .te-table td { border-bottom: 1px ", tokens$grid_style, " var(--te-grid); padding: var(--te-pad-y) 12px; vertical-align: baseline; }\n.te-table th { color: var(--te-label); font-weight: 600; text-align: left; position: sticky; top: 0; background: var(--te-surface); z-index: 2; overflow-wrap: anywhere; }\n.te-table thead th { font-size: 0.92em; letter-spacing: 0.01em; vertical-align: bottom; }\n.te-table thead tr:last-child th { border-bottom: 2px solid var(--te-foreground); }\n.te-table th.te-numeric, .te-table td.te-number { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }\n.te-table th.te-group { text-align: center; font-size: 0.78em; letter-spacing: 0.06em; color: var(--te-muted); font-weight: 600; padding-top: calc(var(--te-pad-y) * 0.7); padding-bottom: calc(var(--te-pad-y) * 0.35); border-bottom: 1px solid var(--te-emphasis); }\n.te-table td.te-missing, .te-table td.te-suppressed { color: var(--te-muted); }\n.te-table td.te-missing::after { content: \"\"; display: inline-block; width: 1em; border-bottom: 1px solid var(--te-muted); vertical-align: baseline; }\n.te-table td.te-suppressed { font-style: italic; }\n.te-mark { display: inline-block; max-width: 100%; padding: 0 0.45em; border-radius: 0.35em; line-height: 1.45; }\n.te-note { display: block; color: var(--te-muted); font-size: 0.85em; }\n.te-table tr:focus-visible, .te-table td:focus-visible, .te-table th:focus-visible { outline: 2px solid var(--te-focus); outline-offset: -2px; }\n.te-footnotes { list-style: none; margin: 8px 0 0; color: var(--te-muted); font-size: 0.88em; padding: 0 var(--te-pad-x) 8px; }\n.te-footnotes sup { color: var(--te-emphasis); font-weight: 600; }\n@media (prefers-reduced-motion: reduce) {\n  .te-scroll { scroll-behavior: auto; }\n}\n@media (max-width: 640px) {\n  .te-wrap { padding: 12px; }\n  .te-title { font-size: max(20px, calc(var(--te-title-size) * 0.72)); }\n  .te-table th:first-child, .te-table td:first-child { position: sticky; left: 0; background: var(--te-surface); }\n  .te-table th:first-child { z-index: 3; }\n  .te-table td:first-child { z-index: 1; }\n}")
}
#' Standalone HTML for a table, or an embeddable fragment.
#'
#' AG Grid Community draws the table. Ordinary calls already sort, filter,
#' search, and select. `embed = TRUE` returns a fragment and does not inline
#' the library. `id` names the grid element. The default is `te-grid`.
#' Configuration alone is not the rendered table. `DataWindowParams` overrides
#' the stored row window for this render. `NULL` sends every admitted row.
#'
#' @param table A table from [Table()].
#' @param embed `TRUE` returns a fragment for a host page. The default is a full document.
#' @param id Element id. Letters, digits, underscore, and hyphen, up to 64 characters.
#' @param appearance_only Return the resolved header appearance, density, theme and stylesheet for a host that already has the grid rows.
#' @param DataWindowParams A [DataWindowParams()] object, or `NULL` to send every admitted row.
#' @return A single HTML string, or a list with payload and style when appearance_only is true.
#' @usage Render(table, embed = FALSE, id = "te-grid", DataWindowParams, appearance_only = FALSE)
#' @seealso [Export()], [Inspect()], [grid_assets()], [grid_payload()]
Render <- function(table, embed=FALSE, id="te-grid", DataWindowParams=.te_unset, appearance_only=FALSE) {
  .te_render_grid(table, embed=embed, id=id, DataWindowParams=DataWindowParams, appearance_only=appearance_only)
}
.te_canonical <- function(table) {
  payload <- list(authoring=table$authoring, columns=.te_portable_columns(table$columns, table$types), contract="tableengine.table", order=as.list(table$order), presentation=table$presentation, suppressed=if (length(table$suppressed)) table$suppressed else .te_empty(), types=table$types, version="1")
  .te_json(payload)
}
#' Write a table or a theme as canonical JSON.
#'
#' A table is stored as contract `tableengine.table`. A [ThemeParams()] object
#' is stored as contract `tableengine.theme`. Constructor tags use the public
#' `Params` names. [Open()] reads the file back.
#'
#' @param table A table, or a theme object.
#' @param path File path. An existing file is replaced.
#' @return The path, invisibly.
#' @seealso [Open()], [Export()]
Save <- function(table, path) {
  .ti_replace_file(path, .te_archive_payload(table))
}

#' Return the canonical UTF-8 archive, including its final newline.
#' @param table A table or theme object accepted by [Save()].
#' @return A raw vector.
ArchiveBytes <- function(table) charToRaw(enc2utf8(paste0(.te_archive_payload(table), "\n")))

.te_archive_payload <- function(table) {
  if (is.list(table) && identical(table$constructor, "ThemeParams")) {
    payload <- .te_json(list(contract="tableengine.theme", extends=table$extends, name=table$name, styles=if (length(table$styles)) table$styles else list(), version="1"))
  } else if (is.list(table) && identical(table$constructor, "Table")) payload <- .te_canonical(table)
  else stop("UPDATE_OBJECT", call.=FALSE)
  if (grepl("\r", payload, fixed=TRUE)) stop("TABLE_TEXT", call.=FALSE)
  sub("\n+$", "", payload)
}
#' Read a table or a theme written by [Save()].
#'
#' @param path File path.
#' @return A table or a theme object.
#' @seealso [Save()]
Open <- function(path) {
  if (!is.character(path) || length(path) != 1L || dir.exists(path) || !file.exists(path)) stop("TABLE_JSON", call.=FALSE)
  archive <- tryCatch(readBin(path, "raw", file.size(path)), error=function(e) stop("TABLE_JSON", call.=FALSE))
  OpenBytes(archive)
}

#' Restore a table or theme from UTF-8 bytes using the same checks as [Open()].
#'
#' @param archive Raw vector returned by [ArchiveBytes()].
#' @return A table or a theme object.
OpenBytes <- function(archive) {
  if (!is.raw(archive)) stop("OpenBytes expects raw bytes from ArchiveBytes. Use Open for a file path.", call.=FALSE)
  parsed <- tryCatch({
    text <- rawToChar(archive)
    if (!validUTF8(text) || any(archive == as.raw(0))) stop("TABLE_JSON")
    Encoding(text) <- "UTF-8"
    jsonlite::parse_json(text, simplifyVector=FALSE)
  }, error=function(e) stop("TABLE_JSON", call.=FALSE))
  .te_saved_unique(parsed)
  .te_saved_object(parsed)
  if (identical(parsed$contract, "tableengine.theme")) {
    if (!setequal(names(parsed),c("contract","version","name","extends","styles"))) stop("TABLE_CONTRACT: theme keys",call.=FALSE)
    theme <- list(constructor="ThemeParams", name=parsed$name, extends=parsed$extends, styles=parsed$styles)
    if (!identical(parsed$version,"1")) stop("TABLE_CONTRACT: theme version",call.=FALSE)
    .te_saved_theme(theme)
    return(theme)
  }
  if (!identical(parsed$contract, "tableengine.table") || is.null(parsed$order)) stop("TABLE_CONTRACT", call.=FALSE)
  .te_saved_table(parsed)
  # Save encodes wide integers as decimal strings. For independently authored
  # JSON with bare wide integer tokens, recover those tokens before jsonlite's
  # double conversion can round them. Ordinary binary64 columns keep their
  # numeric JSON type; strings mislabeled number must still be rejected.
  wide_names <- unlist(Filter(function(name) identical(parsed$types[[name]], "integer") && any(vapply(parsed$columns[[name]], function(v) is.double(v) && is.finite(v) && abs(v)>=2^53, logical(1))), as.list(names(parsed$columns))), use.names=FALSE)
  if (length(wide_names)) {
    exact <- jsonlite::parse_json(text, simplifyVector=FALSE, bigint_as_char=TRUE)
    for (name in wide_names) parsed$columns[[name]] <- exact$columns[[name]]
  }
  order <- as.list(unlist(parsed$order, use.names=FALSE))
  columns <- .te_restore_columns(setNames(lapply(order, function(name) parsed$columns[[name]]), unlist(order, use.names=FALSE)), parsed$types)
  suppressed <- parsed$suppressed
  if (is.null(suppressed) || !length(suppressed)) suppressed <- .te_empty()
  table <- list(constructor="Table", contract="tableengine.table", version="1", columns=columns, order=order, types=parsed$types, suppressed=suppressed, presentation=parsed$presentation, authoring=parsed$authoring)
  table$values_digest <- .te_digest(table$columns, table$order, table$suppressed, table$types)
  if (!is.null(table$authoring)) validate(table$authoring)
  parent <- table$presentation$theme$extends
  .te_entry(if (!is.null(parent)) parent else table$presentation$theme$name)
  table
}
.te_csv_field <- function(value) {
  if (is.null(value)) return("")
  if (inherits(value, "integer64")) {
    if (is.na(value)) return("")
    text <- as.character(value)
  } else if (is.double(value)) {
    if (is.na(value)) return("")
    if (!is.finite(value)) stop("NONFINITE", call.=FALSE)
    if (value == 0) text <- if ((1 / value) < 0) "-0" else "0"
    else {
      text <- sprintf("%.17g", value)
      short <- as.character(value)
      if (!identical(short, text)) {
        parsed <- suppressWarnings(as.numeric(short))
        if (length(parsed) == 1L && !is.na(parsed) && identical(parsed, value)) text <- short
      }
    }
  } else if (is.logical(value)) text <- if (isTRUE(value)) "TRUE" else "FALSE"
  else text <- as.character(value)
  if (grepl("[\",\n]", text)) paste0("\"", gsub("\"", "\"\"", text, fixed=TRUE), "\"") else text
}
#' Write rendered HTML, a CSV of the admitted values, or a native PowerPoint table.
#'
#' Finite binary64 is written so it round-trips. Signed zero stays signed.
#' An exact integer wider than 32 bits stays a decimal string.
#' `format = "pptx"` validates here, saves the table, and asks the installed
#' Python package `tableengine[slides]` to write the native table.
#'
#' @param table A table from [Table()].
#' @param path File path. An existing file is replaced.
#' @param format `"html"`, `"csv"`, or `"pptx"`.
#' @param PptxFrameParams,SlideExportParams Objects from the constructors of the same names. Used when `format` is `"pptx"`.
#' @return The path, invisibly, or the slide manifest for `"pptx"`.
#' @seealso [Render()], [Save()], [AddToSlide()]
Export <- function(table, path, format="html", PptxFrameParams=NULL, SlideExportParams=NULL) {
  if (!is.list(table) || !identical(table$constructor, "Table")) stop("UPDATE_OBJECT", call.=FALSE)
  if (identical(format, "pptx")) return(.te_export_pptx(table, path, PptxFrameParams, SlideExportParams))
  if (identical(format, "html")) {
    html <- sub("\n+$", "", Render(table))
    if (grepl("\r", html, fixed=TRUE)) stop("TABLE_TEXT", call.=FALSE)
    return(.ti_replace_file(path, html))
  }
  if (!identical(format, "csv")) stop("EXPORT_FORMAT", call.=FALSE)
  columns <- unlist(table$order, use.names=FALSE)
  lines <- paste(vapply(columns, .te_csv_field, character(1)), collapse=",")
  nrow <- length(table$columns[[columns[[1]]]])
  if (nrow) {
    rows <- character(nrow)
    for (row_index in seq_len(nrow)) {
      fields <- character(length(columns))
      for (i in seq_along(columns)) {
        column <- columns[[i]]
        hidden <- column %in% names(table$suppressed) && row_index %in% unlist(table$suppressed[[column]])
        fields[[i]] <- if (hidden) "" else .te_csv_field(table$columns[[column]][[row_index]])
      }
      rows[[row_index]] <- paste(fields, collapse=",")
    }
    lines <- paste(c(lines, rows), collapse="\n")
  }
  .ti_replace_file(path, lines)
}
#' SHA-256 of the admitted values.
#'
#' Presentation changes, including a theme change, do not change this digest.
#' Replacing the frame does.
#'
#' @param table A table from [Table()].
#' @return A 64-character hex string.
#' @seealso [Inspect()]
values_digest <- function(table) table$values_digest
.te_series_legend <- function(name, palette) {
  items <- paste(vapply(palette, function(color) paste0("<li><span style=\"background:", .te_escape(color), "\"></span><code>", .te_escape(color), "</code></li>"), character(1)), collapse="")
  label <- .te_escape(name)
  paste0("<section class=\"te-palette\" aria-label=\"Series colors for ", label, "\"><style>.te-palette{margin-top:16px}.te-palette p{margin:0 0 8px}.te-palette ul{display:flex;gap:12px;list-style:none;padding:0;margin:0;flex-wrap:wrap}.te-palette li{display:flex;align-items:center;gap:6px}.te-palette span{width:28px;height:12px;display:block;border-radius:2px}</style><p>Series colors for ", label, "</p><ul>", items, "</ul></section>")
}
#' Write one HTML page per built-in theme.
#'
#' `output` must not already exist. Each page is a [Render()] of the same
#' small table. The gallery may add a series-color legend that ordinary
#' `Render` does not draw.
#'
#' @param output A new directory path.
#' @return The output path, invisibly.
#' @seealso [theme_names()], [Render()]
presentation_gallery <- function(output) {
  if (dir.exists(output) || file.exists(output)) stop("File exists", call.=FALSE)
  dir.create(output)
  performance <- data.table::data.table(model=c("ridge", "forest", "boosted"), rmse=c(0.184, 0.121, 0.098), mae=c(0.11, 0.08, 0.07), n=c(240L, 240L, 240L))
  pages <- theme_names()
  for (name in pages) {
    table <- Table(performance, theme=name, title="Model performance", subtitle="Supplied scores. Lower error is not a declared preference.", caption=paste(name, "model performance"), ColumnStyleParams=ColumnStyleParams(column=c("rmse", "mae", "n"), header=c("RMSE", "MAE", "Rows"), digits=c(rmse=3L, mae=3L)), footnotes="Scores were supplied by the model owner. TableEngine did not rank them.")
    tokens <- .te_resolved(table$presentation)
    html <- sub("</main>", paste0(.te_series_legend(tokens$name, tokens$palette), "</main>"), Render(table), fixed=TRUE)
    .ti_replace_file(file.path(output, paste0("theme-", name, ".html")), sub("\n+$", "", html))
  }
  families <- file.path(output, "families")
  dir.create(families)
  Export(Table(data.table::data.table(lab=c("A", "B"), estimate=c(1.2, NA_real_), lower=c(1.0, 0.4), upper=c(1.4, 0.9)), theme="journal", title="Supplied estimates", caption="Scientific comparison", UncertaintyStyleParams=UncertaintyStyleParams("estimate", "lower", "upper", digits=2L), ColumnStyleParams=ColumnStyleParams("estimate", header="Estimate (interval)"), AnnotationStyleParams=AnnotationStyleParams("The interval was supplied. It was not computed here.")), file.path(families, "scientific.html"))
  Export(Table(data.table::data.table(account=c("Cash", "Fees"), amount=c(1250.5, NA_real_)), theme="editorial", title="Treasury", caption="Financial amounts", ColumnStyleParams=ColumnStyleParams("amount", currency="USD", digits=2L, grouping=TRUE, header="Amount")), file.path(families, "financial.html"))
  Export(Table(data.table::data.table(label=c("All", "North", "Clinic"), depth=c(0L, 1L, 2L), visits=c(40L, 25L, 25L)), theme="clinical", title="Supplied hierarchy", caption="Hierarchy", HierarchyStyleParams=HierarchyStyleParams("depth")), file.path(families, "hierarchy.html"))
  Export(Table(performance, theme="nocturne", title="Explicit threshold", caption="Conditional formatting", ConditionalStyleParams=ConditionalStyleParams("rmse", "gt", 0.15, fill="#FF6E76"), AnnotationStyleParams=AnnotationStyleParams("The 0.15 cutoff was supplied by the caller. It is not a significance test.")), file.path(families, "conditional.html"))
  links <- paste0("<li><a href=\"theme-", pages, ".html\">", pages, "</a></li>", collapse="")
  family_links <- paste0("<li><a href=\"families/", c("scientific", "financial", "hierarchy", "conditional"), ".html\">", c("scientific", "financial", "hierarchy", "conditional"), "</a></li>", collapse="")
  .ti_replace_file(file.path(output, "index.html"), paste0("<!DOCTYPE html><html lang=en><meta charset=utf-8><title>TableEngine themes</title><body><h1>32 PlotEngine themes</h1><ul>", links, "</ul><ul>", family_links, "</ul></body></html>"))
  invisible(list(themes=length(pages), families=4L))
}
