# Usage: Rscript dev/checks/trace-r-constructor.R INSTALL_DIR OUTPUT.json
# Timings are inclusive: decimal encoding is nested inside the fingerprint.
args <- commandArgs(TRUE)
.libPaths(c(normalizePath(args[1]), .libPaths()))
library(TableEngine)
library(data.table)
clock <- function() as.numeric(Sys.time())
d <- as.data.table(setNames(lapply(0:7, function(i) (0:9999) + i / 7), paste0("x", 0:7)))
invisible(Table(head(d, 3)))
ns <- asNamespace("TableEngine")
stages <- c(".te_frame", ".te_payload", ".te_digest", ".te_number_json", ".te_number_tokens", ".te_long_tokens")
for (stage in stages) {
  trace(stage, where=ns, print=FALSE, tracer=quote(.t0 <- clock()),
        exit=substitute(times[[key]] <<- times[[key]] + 1000 * (clock() - .t0), list(key=stage)))
}
runs <- lapply(seq_len(9), function(i) {
  times <<- setNames(numeric(length(stages)), stages)
  start <- clock()
  tab <- Table(d)
  total <- 1000 * (clock() - start)
  as.list(c(total=total, times))
})
jsonlite::write_json(runs, args[2], auto_unbox=TRUE, digits=9)
print(vapply(names(runs[[1]]), function(k) median(vapply(runs, "[[", numeric(1), k)), numeric(1)))
