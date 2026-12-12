# Rscript dev/checks/verify-decimal-array.R INSTALL_DIR OUTPUT.bin
# Run with each installed release and compare the streams byte for byte.
args <- commandArgs(TRUE)
library(TableEngine, lib.loc=normalizePath(args[[1]]))
encode <- getFromNamespace(".te_number_json", "TableEngine")
set.seed(61579)
u <- c(runif(50000, 16, 1e12), 10^runif(50000, 1.21, 12),
       runif(50000, 16, 10000), as.numeric(sprintf("%.15g", 10^runif(50000, 1.21, 12))))
step <- 2^(floor(log2(u)) - 52)
ties <- unlist(lapply(2:12, function(w) 3 * 10^(w-1) + seq(1, 511, by=2) / 2^(18-w)))
neighbors <- function(x) {
  ulp <- 2^(floor(log2(x)) - 52)
  c(x, x + ulp, x - ulp)
}
values <- c(u, u+step, u-step, -u, neighbors(ties), -neighbors(ties),
            neighbors(10^(0:12)), neighbors(2^(0:40)), NA_real_, 0, -0.0, 1e-308,
            .Machine$double.xmax)
out <- file(args[[2]], "wb")
for (start in seq(1, length(values), by=16384)) {
  v <- values[start:min(length(values), start + 16383)]
  cells <- as.list(v)
  cells[is.na(v)] <- list(NULL)
  token <- sprintf("%.15g", v)
  long <- which(!is.na(v) & suppressWarnings(as.numeric(token)) != v)
  token[long] <- sprintf("%.17g", v[long])
  token[is.na(v)] <- "null"
  token[which(v == 0 & (1/v) < 0)] <- "-0.0"
  actual <- as.character(encode(cells))
  stopifnot(identical(actual, paste0("[", paste(token, collapse=","), "]")))
  writeBin(charToRaw(actual), out)
}
close(out)
cat(length(values), "values verified\n")
