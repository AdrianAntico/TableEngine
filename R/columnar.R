# Render reads column vectors. `table$native` is the data.table copied at
# admission and kept by reference across style-only Update. It is not part of
# canonical JSON. Open and project_authoring have no snapshot; those renders
# build atomics from `columns` for that call and do not store them.
# The compiled writer only serializes prepared column text. Formatting stays here.

.te_plain_numbers <- function(number) {
  number <- as.numeric(number)
  n <- length(number)
  if (!n) return(character())
  if (any(!is.na(number) & !is.finite(number))) stop("NONFINITE", call.=FALSE)
  out <- rep(NA_character_, n)
  known <- !is.na(number)
  zero <- known & number == 0
  negzero <- zero & (1 / number) < 0
  if (any(negzero)) out[negzero] <- "-0"
  if (any(zero & !negzero)) out[zero & !negzero] <- "0"
  active <- known & !zero
  if (!any(active)) return(out)
  value <- number[active]
  sign <- ifelse(value < 0, "-", "")
  sci <- sprintf("%.11e", abs(value))
  pos <- regexpr("e", sci, fixed=TRUE)
  mantissa <- substr(sci, 1L, pos - 1L)
  exponent <- as.integer(substr(sci, pos + 1L, 32L))
  digits <- sub("0+$", "", gsub(".", "", mantissa, fixed=TRUE))
  digits[!nzchar(digits)] <- "0"
  fixed <- exponent >= -4L & exponent < 12L
  nonneg <- fixed & exponent >= 0L
  negexp <- fixed & exponent < 0L
  scientific <- !fixed
  text <- character(length(value))
  if (any(nonneg)) {
    exp_i <- exponent[nonneg]
    dig <- digits[nonneg]
    whole_n <- exp_i + 1L
    short <- nchar(dig) < whole_n
    if (any(short)) dig[short] <- paste0(dig[short], strrep("0", whole_n[short] - nchar(dig[short])))
    whole <- substr(dig, 1L, whole_n)
    frac <- substr(dig, whole_n + 1L, 64L)
    shown <- whole
    has_frac <- nzchar(frac)
    if (any(has_frac)) shown[has_frac] <- paste0(whole[has_frac], ".", frac[has_frac])
    text[nonneg] <- shown
  }
  if (any(negexp)) {
    exp_i <- exponent[negexp]
    text[negexp] <- paste0("0.", strrep("0", -exp_i - 1L), digits[negexp])
  }
  if (any(scientific)) {
    dig <- digits[scientific]
    frac <- substr(dig, 2L, 64L)
    frac_txt <- character(length(dig))
    has <- nzchar(frac)
    if (any(has)) frac_txt[has] <- paste0(".", frac[has])
    text[scientific] <- paste0(substr(dig, 1L, 1L), frac_txt, "e", sprintf("%+03d", exponent[scientific]))
  }
  out[active] <- paste0(sign, text)
  out
}

.te_group_vec <- function(text) {
  n <- length(text)
  if (!n) return(character())
  sign <- ifelse(startsWith(text, "-"), "-", "")
  body <- ifelse(sign == "-", substring(text, 2L), text)
  dot <- regexpr(".", body, fixed=TRUE)
  has <- dot > 0L
  whole <- body
  frac <- character(n)
  if (any(has)) {
    whole[has] <- substr(body[has], 1L, dot[has] - 1L)
    frac[has] <- substr(body[has], dot[has], nchar(body[has]))
  }
  remaining <- whole
  acc <- character(n)
  guard <- 0L
  while (any(nzchar(remaining)) && guard < 40L) {
    guard <- guard + 1L
    len <- nchar(remaining)
    active <- len > 0L
    start <- pmax(1L, len - 2L)
    chunk <- substr(remaining, start, pmax(len, 1L))
    has_acc <- nzchar(acc) & active
    fresh <- !nzchar(acc) & active
    if (any(has_acc)) acc[has_acc] <- paste0(chunk[has_acc], ",", acc[has_acc])
    if (any(fresh)) acc[fresh] <- chunk[fresh]
    longer <- active & len > 3L
    shorter <- active & len <= 3L
    if (any(longer)) remaining[longer] <- substr(remaining[longer], 1L, len[longer] - 3L)
    if (any(shorter)) remaining[shorter] <- ""
  }
  paste0(sign, acc, frac)
}

.te_time_text <- function(column) {
  zone <- attr(column, "tzone")
  if (is.null(zone) || !length(zone) || !any(nzchar(zone))) zone <- "UTC" else zone <- zone[[1L]]
  value <- as.numeric(column)
  if (!length(value)) return(character())
  missing <- is.na(value)
  if (any(!missing & !is.finite(value))) stop("NONFINITE",call.=FALSE)
  whole <- floor(value)
  fraction <- rep(NA_character_,length(value))
  fraction[!missing] <- sprintf("%.9f", (value-whole)[!missing])
  if (any(as.numeric(sprintf("%.9f", value[!missing])) != value[!missing])) stop("UNSUPPORTED_TYPE: timestamp precision below nanoseconds",call.=FALSE)
  # R's %OS formatter truncates at six decimal places. Separate whole
  # seconds from the fraction instead of allowing that conversion to round.
  at <- as.POSIXct(whole, origin="1970-01-01", tz=zone)
  offset <- as.POSIXlt(at,tz=zone)$gmtoff
  if (is.null(offset) || any(!missing & is.na(offset))) stop("UNSUPPORTED_TYPE: timezone offset unavailable",call.=FALSE)
  magnitude <- abs(offset)
  suffix <- sprintf("%s%02d%02d",ifelse(offset<0,"-","+"),magnitude %/% 3600L,(magnitude %/% 60L) %% 60L)
  seconds <- !missing & magnitude %% 60L != 0L
  if (any(seconds)) suffix[seconds] <- sprintf("%s%02d:%02d:%02d",ifelse(offset[seconds]<0,"-","+"),magnitude[seconds] %/% 3600L,(magnitude[seconds] %/% 60L) %% 60L,magnitude[seconds] %% 60L)
  stamp <- format(at,"%Y-%m-%dT%H:%M:%S",tz=zone)
  if (any(!missing & (is.na(stamp) | !grepl("^[0-9]{4}-",stamp) | startsWith(stamp,"0000-")))) stop("UNSUPPORTED_TYPE: temporal range",call.=FALSE)
  shown <- paste0(stamp,substring(fraction,2L),suffix)
  shown[missing] <- NA_character_
  shown
}

.te_exact_decimals <- function(value, style) {
  n <- length(value)
  if (!n) return(character())
  missing <- is.na(value)
  ok <- !missing
  unsafe <- rep(FALSE, n)
  if (any(ok)) {
    text <- value[ok]
    if (!all(grepl("^-?(0|[1-9][0-9]*)$", text))) stop("INTEGER_RANGE", call.=FALSE)
    num <- suppressWarnings(as.numeric(text))
    exact <- !is.na(num) & abs(num) <= 2^53 & sprintf("%.0f", num) == text
    unsafe[ok] <- !exact
  }
  if ((isTRUE(style$percent) || isTRUE(style$scientific)) && any(unsafe)) stop("INTEGER_RANGE", call.=FALSE)
  if ((isTRUE(style$percent) || isTRUE(style$scientific)) && !any(unsafe)) return(.te_numbers(suppressWarnings(as.numeric(value)), style))
  digits <- style$digits
  if (!is.null(style$currency) && is.null(digits)) digits <- 2L
  text <- value
  if (!is.null(digits) && as.integer(digits) > 0L && any(ok)) text[ok] <- paste0(value[ok], ".", strrep("0", as.integer(digits)))
  text[missing] <- NA_character_
  if (isTRUE(style$grouping) && !isTRUE(style$scientific) && any(ok)) text[ok] <- .te_group_vec(text[ok])
  if (!is.null(style$currency) && any(ok)) {
    symbol <- .te_currency[[style$currency]]
    piece <- text[ok]
    sign <- startsWith(piece, "-")
    body <- ifelse(sign, substring(piece, 2L), piece)
    text[ok] <- paste0(ifelse(sign, "-", ""), symbol, body)
  }
  text
}

.te_numbers <- function(value, style) {
  n <- length(value)
  if (!n) return(character())
  if (is.character(value)) return(.te_exact_decimals(value, style))
  digits <- style$digits
  if (!is.null(style$currency) && is.null(digits)) digits <- 2L
  missing <- is.na(value)
  percent <- isTRUE(style$percent)
  if (isTRUE(style$scientific)) {
    precision <- if (is.null(digits)) 6L else as.integer(digits)
    number <- as.numeric(value)
    if (percent) number <- number * 100
    text <- sprintf(paste0("%.", precision, "e"), number)
  } else if (!is.null(digits)) {
    number <- as.numeric(value)
    if (percent) number <- number * 100
    text <- sprintf(paste0("%.", as.integer(digits), "f"), number)
  } else if (is.integer(value)) {
    text <- as.character(value)
  } else {
    number <- as.numeric(value)
    if (percent) number <- number * 100
    text <- .te_plain_numbers(number)
  }
  text[missing] <- NA_character_
  if (isTRUE(style$grouping) && !isTRUE(style$scientific)) {
    ok <- !missing
    if (any(ok)) text[ok] <- .te_group_vec(text[ok])
  }
  if (percent) {
    ok <- !missing
    if (any(ok)) text[ok] <- paste0(text[ok], "%")
  }
  if (!is.null(style$currency)) {
    symbol <- .te_currency[[style$currency]]
    ok <- !missing
    if (any(ok)) {
      piece <- text[ok]
      sign <- startsWith(piece, "-")
      body <- ifelse(sign, substring(piece, 2L), piece)
      text[ok] <- paste0(ifelse(sign, "-", ""), symbol, body)
    }
  }
  text
}

# Compare an exact decimal integer with a finite binary64 threshold without
# converting the integer to double. sprintf on the *threshold* expands the
# exact integral part of its binary64 value, even beyond 2^53.
.te_integer_compare <- function(value, expected) {
  if (!is.numeric(expected) || is.logical(expected) || length(expected) != 1L || !is.finite(expected)) stop("CONDITIONAL_COMPARISON", call.=FALSE)
  floor_value <- floor(expected)
  bound <- sprintf("%.0f", floor_value)
  normal <- function(x) {
    negative <- startsWith(x, "-")
    body <- sub("^0+", "", sub("^-", "", x))
    if (!nzchar(body)) body <- "0"
    list(body=body, negative=negative && body != "0")
  }
  left <- normal(value); right <- normal(bound)
  if (left$negative != right$negative) return(if (left$negative) -1L else 1L)
  if (nchar(left$body) != nchar(right$body)) result <- sign(nchar(left$body) - nchar(right$body))
  else if (left$body == right$body) result <- 0L
  else result <- if (left$body < right$body) -1L else 1L
  if (left$negative) result <- -result
  if (result == 0L && expected != floor_value) result <- -1L
  as.integer(result)
}
.te_rule_mask <- function(value, comparison, expected, kind=NULL) {
  n <- length(value)
  if (!n || is.logical(value)) return(rep(FALSE, n))
  if (identical(kind, "integer") && is.character(value) && is.numeric(expected)) {
    compare <- function(bound) vapply(value, function(v) if (is.na(v)) NA_integer_ else .te_integer_compare(v, bound), 0L)
    if (comparison == "between") hit <- compare(expected[[1]]) >= 0L & compare(expected[[2]]) <= 0L
    else {
      result <- compare(expected)
      hit <- switch(comparison, eq=result == 0L, neq=result != 0L, gt=result > 0L, gte=result >= 0L, lt=result < 0L, lte=result <= 0L, stop("CONDITIONAL_COMPARISON", call.=FALSE))
    }
  } else if (identical(comparison, "eq")) {
    if (typeof(value) != typeof(expected) && !(is.numeric(value) && is.numeric(expected))) return(rep(FALSE, n))
    hit <- value == expected
  } else if (identical(comparison, "neq")) {
    if (typeof(value) != typeof(expected) && !(is.numeric(value) && is.numeric(expected))) hit <- !is.na(value)
    else hit <- value != expected
  } else if (identical(comparison, "between")) hit <- value >= expected[[1]] & value <= expected[[2]]
  else if (identical(comparison, "gt")) hit <- value > expected
  else if (identical(comparison, "gte")) hit <- value >= expected
  else if (identical(comparison, "lt")) hit <- value < expected
  else if (identical(comparison, "lte")) hit <- value <= expected
  else stop("CONDITIONAL_COMPARISON", call.=FALSE)
  hit[is.na(hit)] <- FALSE
  hit
}

.te_native_atom <- function(column) {
  if (inherits(column, "integer64")) return(as.character(column))
  if (inherits(column, "Date")) return(format(column, "%Y-%m-%d"))
  if (inherits(column, "POSIXct")) return(.te_time_text(column))
  if (is.logical(column) || is.integer(column) || is.numeric(column) || is.character(column)) return(column)
  as.character(column)
}

.te_atomic_from_list <- function(values, type) {
  n <- length(values)
  if (!n) {
    if (identical(type, "integer")) return(integer())
    if (identical(type, "number")) return(numeric())
    if (identical(type, "logical")) return(logical())
    return(character())
  }
  missing <- vapply(values, is.null, logical(1))
  if (identical(type, "integer")) {
    present <- values[!missing]
    if (!length(present) || all(vapply(present, is.integer, logical(1)))) {
      out <- rep(NA_integer_, n)
      if (length(present)) out[!missing] <- unlist(present, use.names=FALSE)
    } else {
      out <- rep(NA_character_, n)
      for (i in which(!missing)) {
        value <- values[[i]]
        if (is.integer(value)) out[[i]] <- as.character(value)
        else if (is.character(value)) out[[i]] <- value
        else if (is.numeric(value) && is.finite(value) && value == round(value) && abs(value) <= 2^53) out[[i]] <- sprintf("%.0f", value)
        else stop("INTEGER_RANGE", call.=FALSE)
      }
    }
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
  out
}

.te_render_atoms <- function(table, columns, n) {
  native <- table$native
  if (!is.null(native) && data.table::is.data.table(native) && nrow(native) == n && all(columns %in% names(native))) {
    return(setNames(lapply(columns, function(name) .te_native_atom(native[[name]])), columns))
  }
  setNames(lapply(columns, function(name) .te_atomic_from_list(table$columns[[name]], table$types[[name]])), columns)
}

.te_hidden_mask <- function(table, column, n) {
  hidden <- rep(FALSE, n)
  if (!(column %in% names(table$suppressed))) return(hidden)
  idx <- as.integer(unlist(table$suppressed[[column]], use.names=FALSE))
  if (!length(idx)) return(hidden)
  ok <- !is.na(idx) & idx >= 1L & idx <= n
  if (any(ok)) hidden[idx[ok]] <- TRUE
  hidden
}

.te_column_text <- function(table, column, values, atoms) {
  style <- .te_effective_column(table$presentation, column)
  if (is.null(style)) style <- .te_empty()
  kind <- table$types[[column]]
  n <- length(values)
  missing <- is.na(values)
  text <- rep(NA_character_, n)
  present <- !missing
  if (!any(present)) return(text)
  if (isTRUE(style$date) && is.character(values)) {
    text[present] <- sub("T.*$", "", values[present])
    return(text)
  }
  numeric_kind <- kind %in% c("integer", "number")
  uncertainty <- table$presentation$UncertaintyStyleParams
  if (!is.null(uncertainty) && identical(column, uncertainty$estimate) && numeric_kind) {
    rule <- if (is.null(uncertainty$digits)) .te_empty() else list(digits=uncertainty$digits)
    for (key in names(style)) rule[key] <- style[key]
    lower <- atoms[[uncertainty$lower]]
    upper <- atoms[[uncertainty$upper]]
    est <- .te_numbers(values, rule)
    low <- .te_numbers(lower, rule)
    up <- .te_numbers(upper, rule)
    both <- present & !is.na(lower) & !is.na(upper)
    alone <- present & !both
    if (any(alone)) text[alone] <- est[alone]
    if (any(both)) text[both] <- paste0(est[both], " (", low[both], ", ", up[both], ")")
    return(text)
  }
  if (!is.null(uncertainty) && column %in% c(uncertainty$lower, uncertainty$upper) && numeric_kind && !is.null(uncertainty$digits)) {
    formatted <- .te_numbers(values, list(digits=uncertainty$digits))
    text[present] <- formatted[present]
    return(text)
  }
  if (identical(kind, "logical")) {
    text[present] <- ifelse(values[present], "TRUE", "FALSE")
    return(text)
  }
  if (numeric_kind) {
    formatted <- .te_numbers(values, style)
    text[present] <- formatted[present]
    return(text)
  }
  text[present] <- as.character(values[present])
  text
}

.te_style_base <- function(style) {
  bits <- character()
  if (!is.null(style$width) && is.null(style$minWidth) && is.null(style$maxWidth)) bits <- c(bits, paste0("width:", style$width, "px;min-width:", style$width, "px"))
  else {
    if (!is.null(style$width)) bits <- c(bits, paste0("width:", as.integer(style$width), "px"))
    if (!is.null(style$minWidth)) bits <- c(bits, paste0("min-width:", as.integer(style$minWidth), "px"))
    if (!is.null(style$maxWidth)) bits <- c(bits, paste0("max-width:", as.integer(style$maxWidth), "px"))
  }
  if (!is.null(style$fontSize)) bits <- c(bits, paste0("font-size:", style$fontSize, "px"))
  if (!is.null(style$fontFamily)) bits <- c(bits, paste0("font-family:", style$fontFamily))
  if (!is.null(style$align)) bits <- c(bits, paste0("text-align:", style$align))
  if (!is.null(style$color)) bits <- c(bits, paste0("color:", style$color))
  if (length(bits)) paste(bits, collapse=";") else ""
}

.te_append_style <- function(body, mask, piece) {
  if (!any(mask)) return(body)
  current <- body[mask]
  add <- if (length(piece) == 1L) rep(piece, length(current)) else piece[mask]
  has <- nzchar(current)
  if (any(has)) current[has] <- paste0(current[has], ";", add[has])
  if (any(!has)) current[!has] <- add[!has]
  body[mask] <- current
  body
}

.te_render_column <- function(table, column, values, atoms, first) {
  n <- length(values)
  if (!n) return(character())
  presentation <- table$presentation
  kind <- table$types[[column]]
  numeric_kind <- kind %in% c("integer", "number")
  style <- .te_effective_column(presentation, column)
  if (is.null(style)) style <- .te_empty()
  hidden <- .te_hidden_mask(table, column, n)
  text <- .te_column_text(table, column, values, atoms)
  if (any(hidden)) text[hidden] <- "suppressed"
  present <- !is.na(text)
  escaped <- rep(NA_character_, n)
  if (any(present)) escaped[present] <- .te_escape(text[present])
  base <- .te_style_base(style)
  rules <- presentation$ConditionalStyleParams
  if (length(rules)) rules <- rules[vapply(rules, function(rule) identical(rule$column, column), logical(1))]
  cells <- presentation$CellStyleParams
  cell_hits <- list()
  if (length(cells)) {
    for (cell in cells) if (identical(cell$column, column)) cell_hits[[length(cell_hits) + 1L]] <- cell
  }
  hierarchy <- presentation$HierarchyStyleParams
  hierarchical <- isTRUE(first && !is.null(hierarchy))
  simple <- !any(hidden) && !length(rules) && !length(cell_hits) && !hierarchical
  style_attr_const <- if (nzchar(base)) paste0(' style="', base, '"') else ""
  if (simple) {
    td <- character(n)
    missing <- !present
    if (numeric_kind) {
      if (any(missing)) td[missing] <- paste0("<td class=\"te-number te-missing\"", style_attr_const, " data-missing=\"true\" aria-label=\"missing\"></td>")
      if (any(present)) td[present] <- paste0("<td class=\"te-number\"", style_attr_const, ">", escaped[present], "</td>")
    } else {
      if (any(missing)) td[missing] <- paste0("<td class=\"te-missing\"", style_attr_const, " data-missing=\"true\" aria-label=\"missing\"></td>")
      if (any(present)) td[present] <- paste0("<td", style_attr_const, ">", escaped[present], "</td>")
    }
    return(td)
  }
  style_body <- rep(base, n)
  if (hierarchical) {
    depth <- atoms[[hierarchy$column]]
    if (is.numeric(depth)) {
      as_int <- as.integer(depth)
      ok <- !hidden & !is.na(depth) & depth >= 0 & depth == as_int
      ok[is.na(ok)] <- FALSE
      if (any(ok)) {
        pad <- rep("", n)
        pad[ok] <- paste0("padding-left:", 12L + as_int[ok] * 20L, "px")
        style_body <- .te_append_style(style_body, ok, pad)
        shadow <- ok & !is.na(as_int) & as_int > 0L
        if (any(shadow)) style_body <- .te_append_style(style_body, shadow, "box-shadow:inset 3px 0 0 var(--te-emphasis)")
      }
    }
  }
  notes <- rep("", n)
  if (length(cell_hits)) {
    for (cell in cell_hits) {
      row <- cell$row
      if (!is.numeric(row) || length(row) != 1L || is.na(row) || row < 1L || row > n) next
      row <- as.integer(row)
      if (!is.null(cell$fill)) style_body[[row]] <- if (nzchar(style_body[[row]])) paste0(style_body[[row]], ";background:", cell$fill) else paste0("background:", cell$fill)
      if (!is.null(cell$color)) style_body[[row]] <- if (nzchar(style_body[[row]])) paste0(style_body[[row]], ";color:", cell$color) else paste0("color:", cell$color)
      if (!hidden[[row]] && !is.na(text[[row]]) && !is.null(cell$note)) notes[[row]] <- paste0("<span class=\"te-note\">", .te_escape(cell$note), "</span>")
    }
  }
  mark <- rep("", n)
  if (length(rules)) {
    for (rule in rules) {
      mask <- .te_rule_mask(values, rule$comparison, rule$value, table$types[[column]]) & !hidden
      if (!is.null(rule$fill)) mark <- .te_append_style(mark, mask, paste0("background:", rule$fill))
      if (!is.null(rule$color)) mark <- .te_append_style(mark, mask, paste0("color:", rule$color))
    }
  }
  style_attr <- rep("", n)
  has_style <- nzchar(style_body)
  if (any(has_style)) style_attr[has_style] <- paste0(' style="', style_body[has_style], '"')
  td <- character(n)
  if (any(hidden)) {
    cls <- if (numeric_kind) "te-number te-suppressed" else "te-suppressed"
    td[hidden] <- paste0("<td class=\"", cls, "\"", style_attr[hidden], " data-suppressed=\"true\">", escaped[hidden], "</td>")
  }
  missing <- !hidden & !present
  if (any(missing)) {
    cls <- if (numeric_kind) "te-number te-missing" else "te-missing"
    td[missing] <- paste0("<td class=\"", cls, "\"", style_attr[missing], " data-missing=\"true\" aria-label=\"missing\"></td>")
  }
  normal <- !hidden & present
  if (any(normal)) {
    shown <- escaped
    has_mark <- normal & nzchar(mark)
    if (any(has_mark)) shown[has_mark] <- paste0("<span class=\"te-mark\" style=\"", mark[has_mark], "\">", escaped[has_mark], "</span>")
    class_attr <- if (numeric_kind) " class=\"te-number\"" else ""
    td[normal] <- paste0("<td", class_attr, style_attr[normal], ">", shown[normal], notes[normal], "</td>")
  }
  td
}

.te_join_rows <- function(cells, idx) {
  parts <- vector("list", length(cells) + 2L)
  parts[[1L]] <- "<tr>"
  for (i in seq_along(cells)) parts[[i + 1L]] <- cells[[i]][idx]
  parts[[length(parts)]] <- "</tr>"
  paste(do.call(paste0, parts), collapse="")
}

.te_style_attr <- function(column, table) {
  style <- .te_effective_column(table$presentation, column)
  if (is.null(style)) style <- .te_empty()
  base <- .te_style_base(style)
  if (nzchar(base)) paste0(' style="', base, '"') else ""
}

.te_all_simple <- function(table, columns) {
  presentation <- table$presentation
  if (!is.null(presentation$HierarchyStyleParams)) return(FALSE)
  rules <- presentation$ConditionalStyleParams
  if (length(rules) && any(vapply(rules, function(rule) isTRUE(rule$column %in% columns), logical(1)))) return(FALSE)
  cells <- presentation$CellStyleParams
  if (length(cells) && any(vapply(cells, function(cell) isTRUE(cell$column %in% columns), logical(1)))) return(FALSE)
  suppressed <- table$suppressed
  n <- length(table$columns[[columns[[1L]]]])
  for (column in columns) {
    if (!(column %in% names(suppressed))) next
    idx <- as.integer(unlist(suppressed[[column]], use.names=FALSE))
    if (length(idx) && any(!is.na(idx) & idx >= 1L & idx <= n)) return(FALSE)
  }
  TRUE
}

.te_html <- function(symbol, ...) {
  out <- .Call(symbol, ...)
  if (is.character(out) && length(out) == 1L && !is.na(out)) out else NULL
}

.te_join_all <- function(cells) {
  out <- .te_html("te_html_join", cells)
  if (!is.null(out)) return(out)
  n <- length(cells[[1L]])
  chunk <- 65536L
  parts <- character((n + chunk - 1L) %/% chunk)
  for (i in seq_along(parts)) {
    a <- (i - 1L) * chunk + 1L
    b <- min(i * chunk, n)
    parts[[i]] <- .te_join_rows(cells, a:b)
  }
  paste0(parts, collapse="")
}

.te_body <- function(table) {
  columns <- unlist(table$order, use.names=FALSE)
  n <- length(table$columns[[columns[[1L]]]])
  if (!n) return("")
  atoms <- .te_render_atoms(table, columns, n)
  if (.te_all_simple(table, columns)) {
    texts <- lapply(columns, function(name) .te_column_text(table, name, atoms[[name]], atoms))
    numeric <- vapply(columns, function(name) table$types[[name]] %in% c("integer", "number"), logical(1))
    styles <- vapply(columns, .te_style_attr, character(1), table=table)
    out <- .te_html("te_html_simple", texts, numeric, styles)
    if (!is.null(out)) return(out)
  }
  cells <- lapply(seq_along(columns), function(i) .te_render_column(table, columns[[i]], atoms[[columns[[i]]]], atoms, i == 1L))
  .te_join_all(cells)
}
