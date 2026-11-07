library(TableEngine)
library(data.table)

wide <- Table(data.table(
  region = c("North", "South"),
  jan = c(10, 8),
  feb = c(12, 9),
  mar = c(11, 7),
  apr = c(14, 6),
  may = c(13, 8),
  jun = c(15, 9),
  jul = c(16, 10),
  note = c("Primary", "Primary")
))
Export(wide, "wide-columns.html")
