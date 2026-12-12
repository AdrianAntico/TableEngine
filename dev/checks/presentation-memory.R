# One fresh-process trial. Usage:
# Rscript dev/checks/presentation-memory.R MODE DEST LIBRARY WORK
# Modes: presentation, authoring, closure.
# closure repeats the 100,000-row cold path in dev/checks/performance.R once.
# Memory is read after the timed section. This script does not call gc().
args <- commandArgs(trailingOnly=TRUE)
if (length(args) != 4L) stop("MODE DEST LIBRARY WORK required")
mode <- args[[1]]
dest <- args[[2]]
lib <- normalizePath(args[[3]], winslash="/")
work <- args[[4]]
.libPaths(c(lib, .libPaths()))
suppressPackageStartupMessages(library(TableEngine))
suppressPackageStartupMessages(library(data.table))
stopifnot(startsWith(normalizePath(find.package("TableEngine"), winslash="/"), lib))
dir.create(work, recursive=TRUE, showWarnings=FALSE)

once <- function(fn) {
  start <- proc.time()[["elapsed"]]
  value <- fn()
  list(value=value, seconds=unname(proc.time()[["elapsed"]] - start))
}

process_memory <- function() {
  line <- system2(
    "powershell.exe",
    c("-NoProfile", "-Command", sprintf("(Get-Process -Id %d) | ForEach-Object { '{0},{1}' -f $_.WorkingSet64, $_.PeakWorkingSet64 }", Sys.getpid())),
    stdout=TRUE
  )
  parts <- strsplit(line[[1]], ",", fixed=TRUE)[[1]]
  c(working_set=as.numeric(parts[[1]]), peak_working_set=as.numeric(parts[[2]]))
}

bench_frame <- function(rows) {
  index <- seq_len(rows) - 1L
  data.table(
    id=sprintf("r%d", index),
    region=ifelse(index %% 2L == 0L, "North", "South"),
    period=ifelse(index %% 3L == 0L, "2025", "2024"),
    amount=ifelse(index %% 17L == 0L, NA_integer_, as.integer(index %% 50L))
  )
}

rows <- 100000L
frame <- bench_frame(rows)
result <- if (identical(mode, "presentation")) {
  timed <- once(function() {
    table <- Table(frame, title="Supplied counts", ColumnStyleParams=ColumnStyleParams("amount", header="Visits"))
    updated <- Update(table, theme="studio")
    list(table=table, updated=updated)
  })
  stopifnot(
    is.null(timed$value$table$authoring),
    identical(values_digest(timed$value$table), values_digest(timed$value$updated)),
    identical(Inspect(timed$value$table)$theme, "nocturne"),
    identical(Inspect(timed$value$updated)$theme, "studio"),
    identical(Inspect(timed$value$table)$nrow, rows)
  )
  list(mode=mode, rows=rows, seconds=timed$seconds)
} else if (identical(mode, "authoring")) {
  timed <- once(function() Table(
    frame, title="Supplied counts",
    Authoring=Authoring("bench", "id", "id", "Synthetic benchmark r1", "Supplied values. Missing is not zero.", field=list(amount=list(unit="visits", definition="Supplied count")))
  ))
  document <- authoring_document(timed$value)
  stopifnot(length(document$sources[[1]]$rows) == rows)
  list(mode=mode, rows=rows, seconds=timed$seconds, revision=document$revision)
} else if (identical(mode, "closure")) {
  index <- seq_len(rows) - 1L
  built <- once(function() dataset(
    frame, id="bench", key="id", grain="id", lineage="Synthetic benchmark r1",
    qualifications="Supplied values. Missing is not zero.",
    field=list(amount=list(unit="visits", definition="Supplied count"))
  ))
  documented <- once(function() document(list(built$value), id="bench"))
  edited <- once(function() command(documented$value, expected_revision=0L, operation_id="group", mode="grouped", rows=list("region")))
  reduction <- pivot_measure("amount", "sum", authority="Benchmark owner authorized a sum", missing="exclude")
  proposed <- once(function() propose_pivot(
    edited$value, rows="region", columns="period", pivot_measure=list(reduction),
    expected_revision=edited$value$revision, operation_id="pivot", rows_are_disjoint=TRUE,
    totals=list(list(rows_depth=0, columns_depth=0))
  ))
  pivoted <- once(function() commit_proposal(edited$value, proposed$value))
  plan <- once(function() preview(pivoted$value))
  path <- file.path(work, "bench-100000.json")
  saved <- once(function() save_document(pivoted$value, path))
  reopened <- once(function() load_document(path))
  stopifnot(identical(reopened$value$revision, pivoted$value$revision), length(plan$value$pivot) == 5L)
  missing <- sum(vapply(built$value$rows, function(row) identical(row$values$amount$type, "missing"), logical(1)))
  stopifnot(missing == 5883L)
  list(
    mode=mode, rows=rows, seconds=reopened$seconds, build_s=built$seconds, document_s=documented$seconds,
    edit_s=edited$seconds, pivot_propose_s=proposed$seconds, pivot_commit_s=pivoted$seconds,
    preview_s=plan$seconds, save_s=saved$seconds, reopen_s=reopened$seconds,
    pivot_cells=length(plan$value$pivot), missing_source_cells=missing
  )
} else stop("MODE")

mem <- process_memory()
result$working_set_bytes <- unname(mem[["working_set"]])
result$peak_working_set_bytes <- unname(mem[["peak_working_set"]])
dir.create(dirname(dest), recursive=TRUE, showWarnings=FALSE)
jsonlite::write_json(result, dest, auto_unbox=TRUE, pretty=TRUE, digits=6)
cat(jsonlite::toJSON(result, auto_unbox=TRUE, digits=6))
