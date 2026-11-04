# Repeated cold and warm timings for the installed TableEngine package.
# Usage: Rscript checks/performance.R OUTPUT_DIRECTORY
args <- commandArgs(trailingOnly=TRUE)
if (length(args) != 1L) stop("OUTPUT_DIRECTORY required")
out <- args[[1]]
dir.create(out, recursive=TRUE, showWarnings=FALSE)
suppressPackageStartupMessages(library(TableEngine))
suppressPackageStartupMessages(library(data.table))

once <- function(fn) {
  start <- proc.time()[["elapsed"]]
  value <- fn()
  list(value=value, seconds=unname(proc.time()[["elapsed"]] - start))
}

# Working set after a trial. Peak is the process lifetime peak. Neither call is inside once().
process_memory <- function() {
  line <- system2(
    "powershell.exe",
    c("-NoProfile", "-Command", sprintf("(Get-Process -Id %d) | ForEach-Object { '{0},{1}' -f $_.WorkingSet64, $_.PeakWorkingSet64 }", Sys.getpid())),
    stdout=TRUE
  )
  parts <- strsplit(line[[1]], ",", fixed=TRUE)[[1]]
  c(working_set=as.numeric(parts[[1]]), peak_working_set=as.numeric(parts[[2]]))
}

measure <- function(rows, dest) {
  index <- seq_len(rows) - 1L
  frame <- data.table(
    id=sprintf("r%d", index),
    region=ifelse(index %% 2L == 0L, "North", "South"),
    period=ifelse(index %% 3L == 0L, "2025", "2024"),
    amount=ifelse(index %% 17L == 0L, NA_integer_, as.integer(index %% 50L))
  )
  built <- once(function() dataset(
    frame, id="bench", key="id", grain="id", lineage="Synthetic benchmark r1",
    qualifications="Supplied values. Missing is not zero.",
    field_metadata=list(amount=list(unit="visits", definition="Supplied count"))
  ))
  documented <- once(function() document(list(built$value), id="bench"))
  edited <- once(function() command(
    documented$value, expected_revision=0L, operation_id="group", mode="grouped", rows=list("region")
  ))
  reduction <- pivot_measure("amount", "sum", authority="Benchmark owner authorized a sum", missing="exclude")
  proposed <- once(function() propose_pivot(
    edited$value, rows="region", columns="period", measures=list(reduction),
    expected_revision=edited$value$revision, operation_id="pivot", rows_are_disjoint=TRUE,
    totals=list(list(rows_depth=0, columns_depth=0))
  ))
  pivoted <- once(function() commit_proposal(edited$value, proposed$value))
  plan <- once(function() preview(pivoted$value))
  path <- file.path(dest, sprintf("bench-%d.json", rows))
  saved <- once(function() save_document(pivoted$value, path))
  reopened <- once(function() load_document(path))
  stopifnot(identical(reopened$value$revision, pivoted$value$revision), length(plan$value$pivot) > 0L)
  mem <- process_memory()
  list(
    rows=rows,
    build_s=built$seconds,
    document_s=documented$seconds,
    edit_s=edited$seconds,
    pivot_propose_s=proposed$seconds,
    pivot_commit_s=pivoted$seconds,
    preview_s=plan$seconds,
    save_s=saved$seconds,
    reopen_s=reopened$seconds,
    pivot_cells=length(plan$value$pivot),
    missing_source_cells=sum(vapply(built$value$rows, function(row) identical(row$values$amount$type, "missing"), logical(1))),
    working_set_bytes=unname(mem[["working_set"]]),
    peak_working_set_bytes=unname(mem[["peak_working_set"]])
  )
}

summarize <- function(samples) {
  values <- as.numeric(unlist(samples, use.names=FALSE))
  ordered <- sort(values)
  list(trials=values, min=ordered[[1]], median=ordered[[ceiling(length(ordered) / 2)]], max=ordered[[length(ordered)]])
}

repeated <- function(rows, trials=3L) {
  cold <- list(); warm <- list()
  for (trial in seq_len(trials)) {
    clear_runtime_cache()
    cold_dir <- file.path(out, sprintf("cold-%d-%d", rows, trial - 1L))
    warm_dir <- file.path(out, sprintf("warm-%d-%d", rows, trial - 1L))
    dir.create(cold_dir, recursive=TRUE, showWarnings=FALSE)
    dir.create(warm_dir, recursive=TRUE, showWarnings=FALSE)
    cold[[trial]] <- measure(rows, cold_dir)
    warm[[trial]] <- measure(rows, warm_dir)
    message(sprintf("rows=%d trial=%d cold_document=%.3f warm_document=%.3f", rows, trial, cold[[trial]]$document_s, warm[[trial]]$document_s))
  }
  keys <- c("build_s", "document_s", "edit_s", "pivot_propose_s", "pivot_commit_s", "preview_s", "save_s", "reopen_s")
  memory_keys <- c("working_set_bytes", "peak_working_set_bytes")
  list(
    rows=rows,
    cold=setNames(lapply(keys, function(key) summarize(lapply(cold, function(sample) sample[[key]]))), keys),
    warm=setNames(lapply(keys, function(key) summarize(lapply(warm, function(sample) sample[[key]]))), keys),
    cold_memory=setNames(lapply(memory_keys, function(key) summarize(lapply(cold, function(sample) sample[[key]]))), memory_keys),
    warm_memory=setNames(lapply(memory_keys, function(key) summarize(lapply(warm, function(sample) sample[[key]]))), memory_keys),
    pivot_cells=cold[[length(cold)]]$pivot_cells,
    missing_source_cells=cold[[length(cold)]]$missing_source_cells,
    memory_note="working_set_bytes is the process working set after the trial. peak_working_set_bytes and gc max-used are process lifetime figures and are not reset between trials."
  )
}

report <- lapply(c(1000L, 20000L, 100000L), repeated)
heap <- gc(FALSE)
envelope <- list(
  trials=report,
  gc_max_ncells_mb=unname(heap[1, 6]),
  gc_max_vcells_mb=unname(heap[2, 6]),
  memory_note="gc_max figures are read once after every trial. They are the process lifetime maximum, not a per-call allocation."
)
jsonlite::write_json(envelope, file.path(out, "performance.json"), auto_unbox=TRUE, pretty=TRUE, digits=6)
cat(jsonlite::toJSON(envelope, auto_unbox=TRUE, pretty=TRUE, digits=6))
