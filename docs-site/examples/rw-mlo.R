library(TableEngine)
library(data.table)

args <- commandArgs(trailingOnly = FALSE)
match <- grep("^--file=", args, value = TRUE)
here <- dirname(normalizePath(sub("^--file=", "", match[[1]])))
read_rows <- function(name) {
  utils::read.csv(file.path(here, "..", "real-world-gallery", "data", name), colClasses = "character", check.names = FALSE)
}

rows <- read_rows("co2_monthly.csv")
frame <- data.table(year = as.integer(rows$year), month = as.integer(rows$month), average = as.numeric(rows$average))
table <- Table(
  frame,
  theme = "journal",
  title = "Mauna Loa monthly mean",
  subtitle = "Monthly average, ppm. The last 24 months run from 2024-11 through 2026-10.",
  ColumnStyleParams = ColumnStyleParams(
    column = c("year", "month", "average"),
    header = c(year = "Year", month = "Month", average = "Average"),
    digits = c(average = 2L)
  ),
  InteractionParams = InteractionParams(
    search = FALSE, filtering = FALSE, columnVisibility = FALSE,
    pinning = FALSE, copy = FALSE, export = FALSE
  )
)

Export(table, "rw-mlo.html")
