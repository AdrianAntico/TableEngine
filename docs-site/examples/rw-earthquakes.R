library(TableEngine)
library(data.table)

args <- commandArgs(trailingOnly = FALSE)
match <- grep("^--file=", args, value = TRUE)
here <- dirname(normalizePath(sub("^--file=", "", match[[1]])))
read_rows <- function(name) {
  utils::read.csv(file.path(here, "..", "real-world-gallery", "data", name), colClasses = "character", check.names = FALSE)
}

rows <- read_rows("earthquakes.csv")
rows$magnitude_num <- as.numeric(rows$magnitude)
rows <- rows[order(rows$magnitude_num, decreasing = TRUE), ]
frame <- data.table(
  time = rows$time,
  place = rows$place,
  magnitude = as.numeric(rows$magnitude),
  depth_km = as.numeric(rows$depth_km)
)
table <- Table(
  frame,
  theme = "nocturne",
  title = "Earthquakes of magnitude 6 and above",
  subtitle = "Sorted by magnitude while this snapshot was built. 1 June through 30 November 2026.",
  ColumnStyleParams = ColumnStyleParams(
    column = c("time", "place", "magnitude", "depth_km"),
    header = c(time = "Time", place = "Place", magnitude = "Magnitude", depth_km = "Depth, km"),
    digits = c(magnitude = 1L, depth_km = 0L)
  )
)
Export(table, "rw-earthquakes.html")
