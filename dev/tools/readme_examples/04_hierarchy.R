library(TableEngine)
library(data.table)

tree <- data.table(
  account = c("All", "North", "Primary", "Urgent", "South", "Primary", "West"),
  depth = c(0L, 1L, 2L, 2L, 1L, 2L, 1L),
  visits = c(45870L, 21680L, 18420L, 3260L, 15110L, 15110L, 9080L)
)
hierarchy <- Table(
  tree,
  theme = "clinical",
  title = "Supplied clinic tree",
  subtitle = "Depth and parent visits were supplied. The table did not roll them up.",
  HierarchyStyleParams = HierarchyStyleParams(column = "depth"),
  ColumnStyleParams = ColumnStyleParams(
    column = "visits", header = "Visits", grouping = TRUE, digits = 0L
  )
)
Export(hierarchy, "clinic-hierarchy.html")
