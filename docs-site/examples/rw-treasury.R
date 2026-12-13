library(TableEngine)
library(data.table)

args <- commandArgs(trailingOnly = FALSE)
match <- grep("^--file=", args, value = TRUE)
here <- dirname(normalizePath(sub("^--file=", "", match[[1]])))
read_rows <- function(name) {
  utils::read.csv(file.path(here, "..", "real-world-gallery", "data", name), colClasses = "character", check.names = FALSE)
}

quiet <- InteractionParams(search = FALSE, filtering = FALSE, columnVisibility = FALSE, pinning = FALSE, copy = FALSE, export = FALSE)
rows <- read_rows("treasury.csv")
frame <- data.table(
  date = rows$date,
  dgs2 = as.numeric(rows$dgs2),
  dgs10 = as.numeric(rows$dgs10),
  spread = as.numeric(rows$spread)
)
table <- Table(
  frame,
  theme = "journal",
  title = "Treasury yields",
  subtitle = "Spread is the ten-year print minus the two-year print, calculated while this snapshot was built.",
  HeaderPathParams = HeaderPathParams(c("dgs2", "dgs10", "spread"), "Percent"),
  ColumnStyleParams = ColumnStyleParams(
    c("date", "dgs2", "dgs10", "spread"),
    header = c(date = "Date", dgs2 = "2-year", dgs10 = "10-year", spread = "Spread"),
    digits = c(dgs2 = 2L, dgs10 = 2L, spread = 2L)
  ),
  InteractionParams = quiet
)

Export(table, "rw-treasury.html")
