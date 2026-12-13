library(TableEngine)
library(data.table)

args <- commandArgs(trailingOnly = FALSE)
match <- grep("^--file=", args, value = TRUE)
here <- dirname(normalizePath(sub("^--file=", "", match[[1]])))
read_rows <- function(name) {
  utils::read.csv(file.path(here, "..", "real-world-gallery", "data", name), colClasses = "character", check.names = FALSE)
}

quiet <- InteractionParams(search = FALSE, filtering = FALSE, columnVisibility = FALSE, pinning = FALSE, copy = FALSE, export = FALSE)
rows <- read_rows("gistemp_annual.csv")
frame <- data.table(year = as.integer(rows$year), anomaly = as.numeric(rows$anomaly))
table <- Table(
  frame,
  theme = "journal",
  title = "Global temperature anomaly",
  subtitle = "J-D anomaly, degrees Celsius. A year marked *** in the source was omitted.",
  ColumnStyleParams = ColumnStyleParams(
    c("year", "anomaly"),
    header = c(year = "Year", anomaly = "Anomaly"),
    digits = c(anomaly = 2L)
  ),
  InteractionParams = quiet
)

Export(table, "rw-temperature.html")
