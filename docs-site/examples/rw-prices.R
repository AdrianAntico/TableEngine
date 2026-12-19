library(TableEngine)
library(data.table)

args <- commandArgs(trailingOnly = FALSE)
match <- grep("^--file=", args, value = TRUE)
here <- dirname(normalizePath(sub("^--file=", "", match[[1]])))
read_rows <- function(name) {
  utils::read.csv(file.path(here, "..", "real-world-gallery", "data", name), colClasses = "character", check.names = FALSE)
}

rows <- read_rows("cpi.csv")
frame <- data.table(date = rows$date, index = as.numeric(rows$index))
table <- Table(
  frame,
  theme = "journal",
  title = "Consumer price index",
  subtitle = "Index level, 1982-84=100. The latest print is 2026-11-01: 337.196.",
  ColumnStyleParams = ColumnStyleParams(
    column = c("date", "index"),
    header = c(date = "Date", index = "Index"),
    digits = c(index = 3L)
  ),
  InteractionParams = InteractionParams(
    search = FALSE, filtering = FALSE, columnVisibility = FALSE,
    pinning = FALSE, copy = FALSE, export = FALSE
  )
)

Export(table, "rw-prices.html")
