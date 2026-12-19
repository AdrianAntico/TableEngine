library(TableEngine)
library(data.table)

clinic <- data.table(
  region = c("North", "North", "South", "South", "West"),
  service = c("Primary", "Urgent", "Primary", "Urgent", "Primary"),
  visits = c(18420L, 3260L, 15110L, NA_integer_, 9080L),
  rate = c(0.184, 0.121, 0.207, 0.098, 0.156),
  revenue = c(240150, 81240.5, 198440, 22110, NA_real_)
)
flagship <- Table(
  clinic,
  theme = "nocturne",
  title = "Regional clinic activity",
  subtitle = "Blank means not supplied. A kept rate above 18% uses the caller's cutoff.",
  ColumnStyleParams = ColumnStyleParams(
    column = c("region", "service", "visits", "rate", "revenue"),
    header = c("Region", "Service", "Visits", "Kept rate", "Revenue"),
    group = c(
      region = "Where",
      service = "Where",
      visits = "Supplied results",
      rate = "Supplied results",
      revenue = "Supplied results"
    ),
    grouping = c(visits = TRUE, revenue = TRUE),
    digits = c(visits = 0L, rate = 1L, revenue = 2L),
    percent = c(rate = TRUE),
    currency = c(revenue = "USD")
  ),
  ConditionalStyleParams = ConditionalStyleParams(
    column = "rate", comparison = "gt", value = 0.18, fill = "#FF6E76"
  ),
  HeaderStyleParams = HeaderStyleParams(align = "left"),
  FootnoteStyleParams = FootnoteStyleParams(
    text = c("Visits and revenue were supplied.", "The 18% mark is not a test."),
    marker = c(NA, "a")
  ),
  AnnotationStyleParams = AnnotationStyleParams(
    text = "TableEngine did not rank regions or services."
  )
)
invisible(Render(flagship))
