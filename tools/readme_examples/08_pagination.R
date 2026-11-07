library(TableEngine)
library(data.table)

paged_rows <- data.table(
  region = rep(c("North", "South", "West"), 4),
  service = rep(c("Primary", "Urgent"), 6),
  visits = 100:111
)
paged <- Table(
  paged_rows,
  InteractionParams = InteractionParams(pagination = TRUE, pageSize = 5L)
)
Export(paged, "paged-table.html")
