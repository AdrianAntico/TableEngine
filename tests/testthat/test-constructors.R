test_that("typed constructors compile into the document contract", {
  skip_if(Sys.getenv("TI_CORPUS") == "", "installed corpus required")
  amount <- field(unit="visits", uncertainty="supplied count", qualifications="owner-stated", format="raw", definition="Supplied visit count.", cell_kind="scalar")
  source <- dataset(data.table::data.table(id=c("a1","b1"), region=c("North","South"), amount=c(10L,0L)), id="observations", key="id", grain="id", lineage="owner", qualifications="supplied", field=list(amount=amount))
  notes <- dataset(data.table::data.table(parent_id="a1", text="Follow-up"), id="notes", key="parent_id", grain="parent_id", lineage="owner", qualifications="notes")
  source <- annotate_source(source, subtotal=subtotal("Clinic", list(amount=10L), id="clinic", authority="Clinic owner", scope="both regions", qualifications="supplied aggregate"))
  document <- document(list(source, notes), id="clinic", action_spec=action_spec("edit_amount","edit", field="amount", value_type="number", nullable=FALSE, minimum=0, maximum=1000))
  shaped <- command(document, 0L, "shape",
    headers=header("where","Where","region"),
    column_state=column_state(order=c("region","amount","id"), pinned="region", widths=list(amount=160L), formats=list(amount="raw")),
    filter_spec=filter_spec("region","North"),
    window_spec=window_spec(limit=50L, columns=c("region","amount"), sort_key=sort_key("region", FALSE)),
    branch=branch("notes","notes","id", cell("a1"), "parent_id", "text", column_state=column_state(widths=list(text=80L))))
  expect_identical(shaped$sources[[1]]$fields[[3]]$unit, "visits")
  expect_identical(shaped$sources[[1]]$subtotals[[1]]$values$amount$raw, "10")
  expect_identical(shaped$layout$filters[[1]]$value$type, "string")
  by_constructor <- command(document, document$revision, "shape-header", header=header("where","Where","region"))
  expect_identical(by_constructor$layout$headers, shaped$layout$headers)
  expect_error(command(document, document$revision, "both-headers", headers=header("where","Where","region"), header=header("where","Where","region")), "HEADER_ARGUMENT")
  grouped <- command(shaped, shaped$revision, "group", headers=header_group("all","All", list(header("where","Where", c("region","amount")))))
  ordered <- window_spec(sort_key=sort_key(c("region","amount"), c(FALSE, TRUE)))
  expect_identical(ordered$order[[2]]$field, "amount")
  expect_true(isTRUE(ordered$order[[2]]$descending))
  expect_error(sort_key(c("region","amount"), list(FALSE)), "ORDER")
  expect_identical(grouped$layout$headers[[1]]$children[[1]]$fields, list("region","amount"))
  path <- file.path(Sys.getenv("TI_TEST_OUTPUT"), paste0("constructors-", as.integer(Sys.time()), ".json"))
  dir.create(dirname(path), recursive=TRUE, showWarnings=FALSE)
  save_document(grouped, path)
  expect_true(isTRUE(all.equal(load_document(path), grouped, check.attributes=FALSE)))
  expect_error(field(format="currency"), "FIELD_FORMAT")
  expect_true(all(c("field","filter_spec","branch","header","header_group","column_state","sort_key","window_spec","action_spec","subtotal") %in% getNamespaceExports("TableEngine")))
})

test_that("one constructor configures several records", {
  filters <- filter_spec(c("region", "period"), c("North", "2024"))
  expect_identical(filters[[2]]$field, "period")
  expect_identical(filters[[2]]$value$raw, "2024")
  expect_error(filter_spec(c("region", "period"), "North"), "TARGET_LENGTH")
  expect_error(filter_spec(c("region", "period"), list("North")), "TARGET_LENGTH")
  actions <- action_spec(
    c("read_region", "edit_amount"), c("read", "edit"),
    field=list(NULL, "amount"), value_type=list(NULL, "number"), nullable=list(NULL, FALSE)
  )
  expect_identical(actions[[1]], list(id="read_region", kind="read"))
  expect_identical(actions[[2]]$field, "amount")
  expect_identical(actions[[2]]$nullable, FALSE)
  expect_error(action_spec(c("read_region", "edit_amount"), "edit", field="amount", value_type="number", nullable=FALSE), "EDIT_BINDING")
  totals <- subtotal(
    c("Clinic", "North"), list(list(amount=10L), list(amount=4L)),
    id=c("clinic", "north"), authority="Owner supplied the aggregate", scope="stated rows",
    qualifications="supplied aggregate"
  )
  expect_identical(totals[[2]]$id, "north")
  expect_identical(totals[[1]]$qualifications, list("supplied aggregate"))
  expect_error(subtotal(c("Clinic", "North"), list(list(amount=10L), list(amount=4L)), id="clinic", authority="Owner", scope="stated", qualifications="supplied"), "SUBTOTAL_CONTRACT")
  branches <- branch(c("notes", "audit"), "notes", "id", c("a1", "b1"), "parent_id", list(c("text"), c("text", "when")))
  expect_identical(branches[[1]]$member$raw, "a1")
  expect_identical(branches[[2]]$fields, list("text", "when"))
  expect_null(branches[[1]]$column_state)
  expect_error(branch(c("notes", "audit"), "notes", "id", "a1", "parent_id", list("text", "when")), "TARGET_LENGTH")
  measures <- pivot_measure(c("amount", "cost"), "sum", authority="Owner authorized both sums", missing="exclude")
  expect_identical(vapply(measures, function(item) item$field, character(1)), c("amount", "cost"))
  expect_identical(pivot_measure("amount", "sum", authority="Owner authorized the sum", missing="exclude")$field, "amount")
  expect_error(pivot_measure(c("amount", "cost"), "sum", authority="Owner", missing="exclude", weight="visits"), "PIVOT_MEASURE_FIELD")
  group <- header_group("all", "All", list(header("where", "Where", "region"), header_group("when", "When", list(header("year", "Year", "period")))))
  expect_identical(group$children[[2]]$children[[1]]$id, "year")
})
