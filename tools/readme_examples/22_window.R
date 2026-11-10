library(TableEngine)
library(data.table)

frame <- data.table(
  region = c("North", "South", "West", "East"),
  visits = c(10L, 20L, 30L, 40L)
)
window <- DataWindowParams(offset = 1L, limit = 2L, fullCount = 4L)
table <- Table(frame, DataWindowParams = window)
payload <- grid_payload(table)
payload$count
payload$fullCount
payload$ids
payload$virtualization$materialization
Inspect(table)$nrow
