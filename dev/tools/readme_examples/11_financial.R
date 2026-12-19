library(TableEngine)
library(data.table)

financial <- Table(
  data.table(
    account = c("Cash", "Fees", "Credit"),
    amount = c(1250430.5, NA_real_, -18640)
  ),
  theme = "editorial",
  title = "Supplied amounts",
  subtitle = "Currency, digits, and grouping were requested.",
  ColumnStyleParams = ColumnStyleParams(
    column = "amount",
    header = "Amount",
    currency = "USD",
    digits = 2L,
    grouping = TRUE
  )
)
Export(financial, "financial.html")
