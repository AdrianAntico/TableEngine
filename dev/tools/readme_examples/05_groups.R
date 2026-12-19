library(TableEngine)
library(data.table)

month_table <- Table(
  data.table(
    account = c("Cash", "Fees"),
    jan = c(10, 4),
    feb = c(12, 5),
    quarter = c(22, 9)
  ),
  theme = "journal",
  title = "Prepared quarter",
  subtitle = "Q1 stays visible when the group is collapsed.",
  HeaderPathParams = HeaderPathParams(
    column = c("jan", "feb", "quarter"),
    level = list(c("2024", "Q1"), c("2024", "Q1"), c("2024", "Q1"))
  ),
  ColumnStyleParams = ColumnStyleParams(
    column = c("account", "jan", "feb", "quarter"),
    header = c("Account", "Jan", "Feb", "Q1"),
    groupShow = c(quarter = "closed")
  )
)
Export(month_table, "month-table.html")
