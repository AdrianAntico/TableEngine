library(TableEngine)
library(data.table)

estimates <- Table(
  data.table(
    endpoint = c("Readmission", "Follow-up kept", "Transfer"),
    estimate = c(0.184, 0.612, NA_real_),
    lower = c(0.161, 0.574, 0.02),
    upper = c(0.209, 0.649, 0.05),
    n = c(240L, 240L, 18L)
  ),
  theme = "journal",
  title = "Supplied endpoint estimates",
  subtitle = "Each interval was supplied. The transfer estimate was not.",
  UncertaintyStyleParams = UncertaintyStyleParams(
    estimate = "estimate", lower = "lower", upper = "upper", digits = 3L
  ),
  ColumnStyleParams = ColumnStyleParams(
    column = c("endpoint", "estimate", "lower", "upper", "n"),
    header = c("Endpoint", "Estimate (interval)", "Lower", "Upper", "Rows"),
    digits = c(n = 0L)
  )
)
Export(estimates, "estimates.html")
