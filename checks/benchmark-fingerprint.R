# Invoked in its own process by benchmark-fingerprint.py.
args <- commandArgs(TRUE)
.libPaths(c(normalizePath(args[1]), .libPaths()))
library(TableEngine, lib.loc = args[1])
library(data.table)

panel <- function() as.data.table(setNames(lapply(0:7, function(i) (0:9999) + i / 7), paste0("x", 0:7)))
if (args[2] == "time") {
  d <- panel()
  invisible(Table(head(d, 3)))
  start <- as.numeric(Sys.time())
  table <- Table(d)
  elapsed <- as.numeric(Sys.time()) - start
  cat(jsonlite::toJSON(list(seconds = elapsed, fingerprint = values_digest(table)),
                       auto_unbox = TRUE, digits = 8))
} else {
  if (args[2] == "save") {
    x <- rep(c(-0.0, 0.0, 1 + 2^-52, 0.1 + 0.2, 0.3, -1/7, NA_real_, 1e-200), 16)
    d <- data.table(x = x, id = bit64::as.integer64(rep(c("9007199254740993", "-42"), 64)),
                    name = rep(c('quote,"', NA_character_), 64))
    table <- Table(d)
  } else if (args[2] == "panel") {
    table <- Table(panel())
  } else {
    table <- Open(args[4])
  }
  Save(table, paste0(args[3], ".json"))
  Export(table, paste0(args[3], ".csv"), format = "csv")
  cat(values_digest(table))
}
