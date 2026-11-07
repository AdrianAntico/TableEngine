library(TableEngine)
library(data.table)

observations <- dataset(
  data.table(
    id = c("a1", "a2", "b1"),
    region = c("North", "North", "South"),
    period = c("2024", "2025", "2024"),
    amount = c(10L, NA_integer_, 0L),
    parent = c(NA_character_, "a1", NA_character_)
  ),
  id = "observations",
  key = "id",
  grain = "id",
  lineage = "Clinic owner r1",
  qualifications = "Supplied observations. Missing amount is not zero.",
  field = list(amount = field(unit = "visits", definition = "Supplied visit count."))
)
governed <- document(list(observations), id = "clinic")
choices <- recommend(
  governed, "compare", rows = "region", columns = "period", measures = "amount"
)
designed <- commit_proposal(governed, propose(
  governed, 0L, "design",
  column_state = column_state(
    order = c("region", "period", "amount", "id", "parent"),
    widths = list(amount = 160L)
  ),
  header = header("where", "Where", c("region", "period"))
))
measure <- pivot_measure(
  "amount", "sum",
  authority = "Clinic owner authorized an additive visit sum",
  missing = "exclude"
)
pivoted <- commit_proposal(designed, propose_pivot(
  designed,
  rows = list("region"),
  columns = list("period"),
  pivot_measure = measure,
  expected_revision = designed$revision,
  operation_id = "pivot",
  rows_are_disjoint = TRUE,
  totals = list(list(rows_depth = 0L, columns_depth = 0L))
))
styled <- style_table(
  pivoted, pivoted$revision, "style",
  theme = "dark", density = "compact", units = "header", title = "Clinic visits"
)
save_document(styled, "clinic-governed.json")
invisible(load_document("clinic-governed.json"))
choices$goal
sectioned <- command(
  governed, governed$revision, "sections",
  list(mode = "sectioned", rows = list("period"))
)
length(preview(sectioned)$sections)
