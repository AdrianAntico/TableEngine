# Usage: Rscript dev/checks/benchmark-long-decimal.R <installed-library-directory>
args <- commandArgs(TRUE)
library(TableEngine, lib.loc = normalizePath(args[[1]]))
encode <- getFromNamespace(".te_long_tokens", "TableEngine")
panel <- unlist(lapply(0:7, function(i) (0:9999) + i / 7))
x <- panel[panel != trunc(panel)]
x <- x[as.numeric(sprintf("%.15g", x)) != x]
expected <- sprintf("%.17g", x)
measure <- function(f) {
  start <- as.numeric(Sys.time())
  result <- f(x)
  elapsed <- as.numeric(Sys.time()) - start
  stopifnot(identical(result, expected))
  elapsed
}
methods <- list(original = function(x) sprintf("%.17g", x), installed = encode)
for (i in seq_len(9L)) {
  order <- if (i %% 2L) methods else rev(methods)
  print(vapply(order, measure, numeric(1)))
}
