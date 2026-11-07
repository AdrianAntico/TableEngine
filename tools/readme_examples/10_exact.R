library(TableEngine)
library(data.table)

if (requireNamespace("bit64", quietly = TRUE)) {
  exact <- Table(data.table(
    n = bit64::as.integer64(c("9007199254740993", "0"))
  ))
  Export(exact, "exact-integer.html")
}
