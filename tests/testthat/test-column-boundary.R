boundary_frame <- function(n) {
  amount <- as.integer(seq_len(n) %% 50L)
  amount[seq_len(n) %% 17L == 0L] <- NA_integer_
  rate <- rep(1.5, n)
  rate[1] <- -0
  rate[2] <- NA_real_
  flag <- rep(c(TRUE, FALSE), length.out = n)
  flag[3] <- NA
  note <- rep("plain", n)
  note[1] <- "caf\u00e9"
  data.table::data.table(
    id = sprintf("r%04d", seq_len(n)),
    region = ifelse(seq_len(n) %% 2L == 0L, "North", "South"),
    period = ifelse(seq_len(n) %% 3L == 0L, "2025", "2024"),
    when = rep("2024-01-15", n),
    amount = amount,
    rate = rate,
    flag = flag,
    note = note
  )
}

boundary_document <- function(n) {
  document(list(dataset(
    boundary_frame(n), id = "observations", key = "id", grain = "id",
    lineage = "owner", qualifications = "supplied"
  )), id = "boundary")
}

pivot_detail <- function(doc) {
  reduction <- pivot_measure("amount", "sum", authority = "Owner authorized a sum", missing = "exclude")
  proposal <- propose_pivot(
    doc, rows = "region", columns = "period", pivot_measure = list(reduction),
    expected_revision = doc$revision, operation_id = "pivot", rows_are_disjoint = TRUE,
    totals = list(list(rows_depth = 0, columns_depth = 0))
  )
  pivoted <- commit_proposal(doc, proposal)
  Filter(function(row) row$kind == "detail", preview(pivoted, limit = 20L)$pivot)
}

expect_pivot_matches_frame <- function(n) {
  dt <- boundary_frame(n)
  doc <- boundary_document(n)
  rows <- doc$sources[[1]]$rows
  expect_identical(TableEngine:::.ti_is_columnar(rows), n > 4000L)
  expect_identical(doc$sources[[1]]$id, "observations")
  expect_identical(doc$sources[[1]]$lineage[[1]], "owner")
  if (TableEngine:::.ti_is_columnar(rows)) {
    vectors <- .Call("te_rows_vectors", rows, PACKAGE = "TableEngine")
    expect_equal(sum(vectors$types$amount == "missing"), sum(seq_len(n) %% 17L == 0L))
    expect_identical(doc$sources[[1]]$rows[[1]]$values$note$raw, "caf\u00e9")
    expect_identical(doc$sources[[1]]$rows[[1]]$values$rate$raw, "-0")
    expect_identical(doc$sources[[1]]$rows[[1]]$values$when$raw, "2024-01-15")
  } else {
    missing <- sum(vapply(rows, function(row) row$values$amount$type == "missing", logical(1)))
    expect_equal(missing, sum(seq_len(n) %% 17L == 0L))
    expect_identical(rows[[1]]$values$note$raw, "caf\u00e9")
    expect_identical(rows[[1]]$values$rate$raw, "-0")
    expect_identical(rows[[1]]$values$when$raw, "2024-01-15")
  }
  detail <- pivot_detail(doc)
  oracle <- dt[!is.na(amount), .(total = sum(as.numeric(amount)), observations = .N), by = .(region, period)]
  # Observation count includes missing amount rows; the reduction does not.
  counts <- dt[, .(observations = .N), by = .(region, period)]
  expect_length(detail, nrow(oracle))
  for (i in seq_len(nrow(oracle))) {
    hit <- Filter(function(row) {
      identical(row$coordinates$region$raw, oracle$region[[i]]) &&
        identical(row$coordinates$period$raw, oracle$period[[i]])
    }, detail)
    expect_length(hit, 1L)
    expect_equal(as.numeric(hit[[1]]$values$amount$raw), oracle$total[[i]])
    observed <- counts[region == oracle$region[[i]] & period == oracle$period[[i]]]$observations
    expect_equal(hit[[1]]$observation_count, observed)
  }
}

test_that("resident and columnar pivots match the frame at the storage boundary", {
  expect_pivot_matches_frame(3999L)
  expect_pivot_matches_frame(4000L)
  expect_pivot_matches_frame(4001L)
})

test_that("columnar edits, filters, revisions, and reopening stay consistent", {
  doc <- boundary_document(4001L)
  addr <- TableEngine:::.ti_live_address(doc)
  expect_false(is.null(addr))
  doc$sources[[1]]$rows[[2]]$values$note$raw <- "edited"
  expect_null(TableEngine:::.ti_live_address(doc))
  validate(doc)
  expect_false(identical(TableEngine:::.ti_live_address(doc), addr))
  expect_error(command(doc, 9L, "stale", mode = "grouped", rows = list("region")), "STALE_REVISION")
  filtered <- command(doc, 0L, "keep", filter_spec = list(list(field = "region", value = cell("North"))))
  expect_equal(preview(filtered)$matched, sum(boundary_frame(4001L)$region == "North"))
  grouped <- command(doc, 0L, "group", mode = "grouped", rows = list("region"))
  expect_identical(grouped$layout$mode, "grouped")
  expect_true("rows" %in% unlist(grouped$layout$supplied))
  expect_true("mode" %in% unlist(grouped$layout$supplied))
  restored <- command(grouped, grouped$revision, "back", action = "undo")
  expect_identical(restored$layout$mode, "records")
  expect_error(window_fetch(doc, list(), "resident"), "REMOTE_SOURCE_REQUIRED")
  expect_equal(preview(doc)$matched, 4001L)
  digest <- portable_digest(doc)
  path <- tempfile(fileext = ".json")
  on.exit(unlink(path), add = TRUE)
  save_document(doc, path)
  opened <- load_document(path)
  expect_true(TableEngine:::.ti_is_columnar(opened$sources[[1]]$rows))
  expect_identical(portable_digest(opened), digest)
  expect_identical(opened$sources[[1]]$rows[[1]]$values$note$raw, "caf\u00e9")
  expect_identical(opened$sources[[1]]$rows[[1]]$values$rate$raw, "-0")
  vectors <- .Call("te_rows_vectors", opened$sources[[1]]$rows, PACKAGE = "TableEngine")
  expect_equal(sum(vectors$types$amount == "missing"), sum(seq_len(4001L) %% 17L == 0L))
})

test_that("hierarchy agrees across representations and refuses a broken tree", {
  tree <- function(n) {
    ident <- sprintf("r%04d", seq_len(n))
    parent <- rep(ident[[1]], n)
    parent[1] <- NA_character_
    data.table::data.table(id = ident, parent = parent, amount = seq_len(n))
  }
  build <- function(n) {
    document(list(dataset(
      tree(n), id = "observations", key = "id", grain = "id",
      lineage = "owner", qualifications = "supplied"
    )), id = "tree")
  }
  for (n in c(12L, 4001L)) {
    doc <- build(n)
    shown <- command(doc, 0L, "tree", mode = "hierarchy", parent_field = "parent")
    view <- preview(shown)
    expect_identical(view$hierarchy[[1]]$level, 0L)
    expect_identical(view$hierarchy[[2]]$level, 1L)
    cycled <- build(n)
    cycled$sources[[1]]$rows[[2]]$values$parent <- cell("r0003")
    cycled$sources[[1]]$rows[[3]]$values$parent <- cell("r0002")
    expect_error(command(cycled, 0L, "cycle", mode = "hierarchy", parent_field = "parent"), "HIERARCHY_CYCLE")
    orphan <- build(n)
    orphan$sources[[1]]$rows[[2]]$values$parent <- cell("missing-parent")
    expect_error(command(orphan, 0L, "orphan", mode = "hierarchy", parent_field = "parent"), "ORPHAN_PARENT")
  }
})

test_that("a columnar fingerprint follows the cells and clears when they change", {
  src <- dataset(boundary_frame(4001L), id = "s", key = "id", grain = "id", lineage = "owner", qualifications = "supplied")
  rows <- src$rows
  fp <- TableEngine:::.ti_column_fp(rows)
  marker <- TableEngine:::.ti_selected_marker(rows)
  expect_identical(TableEngine:::.ti_column_fp(rows), fp)
  expect_identical(TableEngine:::.ti_selected_marker(rows), marker)
  copy <- .Call("te_rows_copy", rows, PACKAGE = "TableEngine")
  expect_identical(.Call("te_rows_column_fp", copy, PACKAGE = "TableEngine"), fp)
  rows[[1]] <- rows[[2]]
  expect_false(identical(TableEngine:::.ti_column_fp(rows), fp))
  expect_identical(.Call("te_rows_column_fp", copy, PACKAGE = "TableEngine"), fp)
  .Call("te_rows_set_key", copy, "id", PACKAGE = "TableEngine")
  expect_null(.Call("te_rows_column_fp", copy, PACKAGE = "TableEngine"))
  expect_identical(TableEngine:::.ti_column_fp(copy), fp)
  copy[[1]] <- copy[[3]]
  expect_false(identical(TableEngine:::.ti_column_fp(copy), fp))
  expect_false(identical(TableEngine:::.ti_selected_marker(copy), marker))
})

test_that("a large columnar pivot matches data.table without walking every row", {
  n <- 100000L
  dt <- boundary_frame(n)
  doc <- boundary_document(n)
  expect_true(TableEngine:::.ti_is_columnar(doc$sources[[1]]$rows))
  vectors <- .Call("te_rows_vectors", doc$sources[[1]]$rows, PACKAGE = "TableEngine")
  expect_equal(sum(vectors$types$amount == "missing"), sum(seq_len(n) %% 17L == 0L))
  detail <- pivot_detail(doc)
  oracle <- dt[!is.na(amount), .(total = sum(as.numeric(amount))), by = .(region, period)]
  expect_length(detail, nrow(oracle))
  for (i in seq_len(nrow(oracle))) {
    hit <- Filter(function(row) {
      identical(row$coordinates$region$raw, oracle$region[[i]]) &&
        identical(row$coordinates$period$raw, oracle$period[[i]])
    }, detail)
    expect_length(hit, 1L)
    expect_equal(as.numeric(hit[[1]]$values$amount$raw), oracle$total[[i]])
  }
})

test_that("plain grid readings preserve exponent boundaries and signed zero", {
  x <- c(NA_real_, -0.0, 0.0, 1e-5, -1e-4, 1e11, 1e12, 1/7, 1e-308)
  expect_identical(TableEngine:::.te_plain_numbers(x),
    c(NA_character_, "-0", "0", "1e-05", "-0.0001", "100000000000",
      "1e+12", "0.142857142857", "1e-308"))
})

test_that("bulk fingerprint encoding retains historical numeric spellings", {
  x <- rep(c(-0.0, 0, NA_real_, 1 + 2^-52, .3, .1 + .2, .Machine$integer.max,
             1e-4, 1e-200, 2^53, pi, 2^53 + 2), 10)
  powers <- 10^(-308:308)
  x <- c(x, powers, powers * (1 - .Machine$double.eps))
  cells <- lapply(x, function(value) if (is.na(value)) NULL else value)
  reference <- vapply(cells, function(value) {
    if (is.null(value)) return("null")
    if (value == 0 && 1/value < 0) return("-0.0")
    token <- sprintf("%.15g", value)
    if (as.numeric(token) == value) token else sprintf("%.17g", value)
  }, character(1))
  expect_identical(as.character(TableEngine:::.te_number_json(cells)),
                   paste0("[", paste(reference, collapse=","), "]"))
  expect_error(TableEngine:::.te_number_json(list(NA_integer_)), "NONFINITE")
  expect_error(TableEngine:::.te_number_json(list(TRUE)), "NONFINITE")
})

test_that("skipping impossible short decimals preserves the host formatter at cell boundaries", {
  k <- seq_len(600L)
  grid <- as.numeric(sprintf("%.15g", (k + 1 / 7) * 10^((k %% 20L) - 6L)))
  shift <- grid * .Machine$double.eps
  x <- c(grid, grid + shift, grid - shift, -grid, 10^(0:12), 1e-200, 1e200,
         rep(c(grid[1:8], NA_real_, -0.0, 0.0), each = 400L))
  ref <- sprintf("%.15g", x)
  ref[is.na(x)] <- "null"
  zero <- !is.na(x) & x == 0
  ref[zero & (1/x < 0)] <- "-0.0"
  longer <- !is.na(x) & suppressWarnings(as.numeric(ref)) != x
  ref[longer] <- sprintf("%.17g", x[longer])
  expect_identical(TableEngine:::.te_number_tokens(x), ref)
  # Also exercise a large repeated column on its own.
  repeated <- rep(seq_len(7L) / 17, 1000L)
  expect_identical(TableEngine:::.te_number_tokens(repeated),
                   rep(TableEngine:::.te_number_tokens(repeated[1:7]), 1000L))
})

test_that("long decimals preserve host spelling at exact ties and adjacent doubles", {
  mid <- unlist(lapply(2:11, function(width) {
    3 * 10^(width - 1) + seq(1, 65, by = 2) / 2^(18 - width)
  }))
  ulp <- 2^(floor(log2(mid)) - 52)
  x <- c(mid, mid - ulp, mid + ulp, -mid, 10^(1:12), pi, Inf, -Inf,
         -0.0, NA_real_, NaN, 1e-300, 1e300, seq_len(800) + 1/7)
  expect_identical(TableEngine:::.te_long_tokens(x), sprintf("%.17g", x))
  expect_identical(TableEngine:::.te_long_tokens(x[1:32]), sprintf("%.17g", x[1:32]))
})

test_that("bulk decimal JSON preserves short round trips, boundaries, and exceptions", {
  grid <- as.numeric(sprintf("%.15g", (1:300 + 1/7) * 10^((1:300) %% 7)))
  ulp <- 2^(floor(log2(grid)) - 52)
  ties <- unlist(lapply(2:11, function(w) 3 * 10^(w-1) + (1:33) / 2^(18-w)))
  for (values in list(c(grid, grid - ulp, grid + ulp, -grid, ties, -ties, -0.0,
                        NA_real_, 1e-308, 1e200, .Machine$integer.max, pi),
                      rep(c(1e-200, -0.0, 1.25, NA_real_), 80))) {
    cells <- as.list(values)
    cells[is.na(values)] <- list(NULL)
    short <- sprintf("%.15g", values)
    longer <- which(!is.na(values) & suppressWarnings(as.numeric(short)) != values)
    short[longer] <- sprintf("%.17g", values[longer])
    short[is.na(values)] <- "null"
    short[which(values == 0 & (1/values) < 0)] <- "-0.0"
    expect_identical(as.character(TableEngine:::.te_number_json(cells)),
                     paste0("[", paste(short, collapse=","), "]"))
  }
})

test_that("large native SHA-256 uses exact UTF-8 bytes", {
  skip_if(.Platform$OS.type != "windows")
  text <- enc2utf8(strrep("A\u00e9\U0001f680\n", 12000L))
  expect_identical(.Call(TableEngine:::te_system_sha256, text),
                   digest::digest(charToRaw(text), algo="sha256", serialize=FALSE))
})
