library(TableEngine)
library(data.table)

review <- data.table(
  account = c("Cash", "Card receipts", "Grants", "Payroll", "Supplies", "Facilities"),
  q1 = c(842300.00, 316450.25, 120000.00, -488200.00, -62440.50, -91000.00),
  q2 = c(801150.00, 298220.50, 0.00, -501330.00, -58810.00, -91000.00),
  year = c(1643450.00, 614670.75, 120000.00, -989530.00, -121251.00, -182000.00),
  kept = c(0.962, 0.941, 1.0, NA_real_, 0.884, 0.910)
)
table <- Table(
  review,
  theme = "nocturne",
  title = "2024 operating review",
  subtitle = "Operating accounts for 2024, in US dollars.",
  HeaderPathParams = HeaderPathParams(column = c("q1", "q2", "year"), level = list(c("2024"), c("2024"), c("2024"))),
  ColumnStyleParams = ColumnStyleParams(
    column = c("account", "q1", "q2", "year", "kept"),
    header = c(account = "Account", q1 = "Q1", q2 = "Q2", year = "Year", kept = "Kept"),
    currency = c(q1 = "USD", q2 = "USD", year = "USD"),
    digits = c(q1 = 2L, q2 = 2L, year = 2L, kept = 1L),
    grouping = c(q1 = TRUE, q2 = TRUE, year = TRUE),
    percent = c(kept = TRUE)
  ),
  ConditionalStyleParams = ConditionalStyleParams(column = "kept", comparison = "gt", value = 0.95, fill = "#1f6f5b", color = "#f3fffb"),
  footnotes = "Kept is the share you supplied. Green is above 95%. Rose is under 90%.",
  density = "comfortable",
  InteractionParams = InteractionParams(
    search = FALSE, filtering = FALSE, columnVisibility = FALSE,
    pinning = FALSE, copy = FALSE, export = FALSE
  )
)
table <- Update(
  table,
  ConditionalStyleParams = ConditionalStyleParams(column = "kept", comparison = "lt", value = 0.90, fill = "#7a3040", color = "#fff6f7")
)
Export(table, "review.html")
