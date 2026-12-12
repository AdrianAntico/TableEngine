library(TableEngine)
library(data.table)

clinic <- data.table(
  region = c("North", "North", "South", "South", "West"),
  service = c("Primary", "Urgent", "Primary", "Urgent", "Primary"),
  visits = c(18420L, 3260L, 15110L, NA_integer_, 9080L),
  rate = c(0.184, 0.121, 0.207, 0.098, 0.156),
  revenue = c(240150, 81240.5, 198440, 22110, NA_real_)
)
table <- Table(
  clinic,
  theme = "nocturne",
  title = "Regional clinic activity",
  subtitle = "Synthetic counts. A blank cell was not supplied.",
  caption = "Records"
)
Export(table, "clinic-records.html")
