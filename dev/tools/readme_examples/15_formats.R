library(TableEngine)
library(data.table)

clinic <- data.table(
  region = c("North", "South", "West"),
  visits = c(18420L, 15110L, 9080L),
  rate = c(0.184, 0.207, 0.156),
  revenue = c(240150, 198440, NA_real_)
)
formatted <- Table(
  clinic,
  theme = "ink",
  title = "After number formatting",
  subtitle = "Grouping, a percent, and USD were requested explicitly.",
  ColumnStyleParams = ColumnStyleParams(
    column = c("visits", "rate", "revenue"),
    header = c("Visits", "Kept rate", "Revenue"),
    grouping = c(visits = TRUE, revenue = TRUE),
    digits = c(visits = 0L, rate = 1L, revenue = 2L),
    percent = c(rate = TRUE),
    currency = c(revenue = "USD")
  )
)
Export(formatted, "formatted.html")
