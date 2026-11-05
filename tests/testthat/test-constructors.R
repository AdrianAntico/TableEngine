test_that("typed constructors compile into the document contract", {
  skip_if(Sys.getenv("TI_CORPUS") == "", "installed corpus required")
  amount <- field(unit="visits", uncertainty="supplied count", qualifications="owner-stated", format="raw", definition="Supplied visit count.", cell_kind="scalar")
  source <- dataset(data.table::data.table(id=c("a1","b1"), region=c("North","South"), amount=c(10L,0L)), id="observations", key="id", grain="id", lineage="owner", qualifications="supplied", field=list(amount=amount))
  notes <- dataset(data.table::data.table(parent_id="a1", text="Follow-up"), id="notes", key="parent_id", grain="parent_id", lineage="owner", qualifications="notes")
  source <- annotate_source(source, subtotal=list(subtotal("Clinic", list(amount=10L), id="clinic", authority="Clinic owner", scope="both regions", qualifications="supplied aggregate")))
  document <- document(list(source, notes), id="clinic", action_spec=list(action_spec("edit_amount","edit", field="amount", value_type="number", nullable=FALSE, minimum=0, maximum=1000)))
  shaped <- command(document, 0L, "shape",
    headers=list(header("where","Where","region")),
    column_state=column_state(order=c("region","amount","id"), pinned="region", widths=list(amount=160L), formats=list(amount="raw")),
    filter_spec=list(filter_spec("region","North")),
    window_spec=window_spec(limit=50L, columns=c("region","amount"), sort_key=list(sort_key("region", FALSE))),
    branch=list(branch("notes","notes","id", cell("a1"), "parent_id", "text", column_state=column_state(widths=list(text=80L)))))
  expect_identical(shaped$sources[[1]]$fields[[3]]$unit, "visits")
  expect_identical(shaped$sources[[1]]$subtotals[[1]]$values$amount$raw, "10")
  expect_identical(shaped$layout$filters[[1]]$value$type, "string")
  grouped <- command(shaped, shaped$revision, "group", headers=list(header_group("all","All", list(header("where","Where", c("region","amount"))))))
  expect_identical(grouped$layout$headers[[1]]$children[[1]]$fields, list("region","amount"))
  path <- file.path(Sys.getenv("TI_TEST_OUTPUT"), paste0("constructors-", as.integer(Sys.time()), ".json"))
  dir.create(dirname(path), recursive=TRUE, showWarnings=FALSE)
  save_document(grouped, path)
  expect_true(isTRUE(all.equal(load_document(path), grouped, check.attributes=FALSE)))
  expect_error(field(format="currency"), "FIELD_FORMAT")
  expect_true(all(c("field","filter_spec","branch","header","header_group","column_state","sort_key","window_spec","action_spec","subtotal") %in% getNamespaceExports("TableEngine")))
})
