library(TableEngine)

test_that("interactive discovery is exported and governed discover remains", {
  exports <- getNamespaceExports("TableEngine")
  expect_true(all(c("table_discover", "agent_manifest", "explain_agent_error") %in% exports))
  expect_true(all(c("table_discover", "agent_manifest", "explain_agent_error") %in% unlist(engine_capabilities()$discoverability)))
  expect_true("compare" %in% names(formals(discover)))
})

test_that("manifest themes and interaction defaults match the package", {
  manifest <- agent_manifest()
  expect_identical(unlist(manifest$themes, use.names = FALSE), theme_names())
  expect_identical(manifest$interaction_defaults$pagination, FALSE)
  expect_identical(manifest$interaction_defaults$selection, "single")
  expect_identical(manifest$interaction_defaults$visibleRows, "auto")
  expect_equal(manifest$interaction_defaults$pageSize, 50)
  expect_identical(manifest$defaults$theme, "nocturne")
  parameters <- jsonlite::fromJSON(system.file("agent", "parameters.json", package = "TableEngine"), simplifyVector = FALSE)
  expect_identical(names(formals(ColumnStyleParams)), vapply(parameters$constructors$ColumnStyleParams$parameters, function(item) item$name, ""))
  expect_identical(names(formals(InteractionParams)), vapply(parameters$constructors$InteractionParams$parameters, function(item) item$name, ""))
  expect_identical(names(formals(Table)), vapply(parameters$constructors$Table$parameters, function(item) item$name, ""))
})

test_that("every published question retrieves its capability", {
  manifest <- agent_manifest()
  for (capability in manifest$capabilities) {
    for (question in unlist(capability$questions, use.names = FALSE)) {
      expect_identical(table_discover(question, limit = 1L)$matches[[1]]$id, capability$id)
    }
  }
})

test_that("task search agrees with the published questions", {
  expect_identical(table_discover("How do I freeze the identifier column?")$matches[[1]]$id, "table.pin")
  expect_identical(table_discover("How do I collapse quarterly columns?")$matches[[1]]$id, "table.groups")
  expect_identical(table_discover("How do I display an estimate and a supplied interval?")$matches[[1]]$id, "table.uncertainty")
  expect_identical(table_discover("How do I disable editing?")$matches[[1]]$id, "table.interaction")
  expect_identical(table_discover("How do I export selected observations?")$matches[[1]]$id, "table.export")
  expect_identical(table_discover("How do I preserve a customized view?")$matches[[1]]$id, "table.save")
  expect_identical(table_discover("Will Table() total these rows for me?")$matches[[1]]$id, "unsupported.aggregation")
})

test_that("error guidance does not invent an unknown code", {
  explained <- explain_agent_error("FORMAT_CONFLICT: column amount cannot use currency and percent together")
  expect_true(explained$known)
  expect_identical(explained$code, "FORMAT_CONFLICT")
  unknown <- explain_agent_error("NOT_A_REAL_CODE")
  expect_false(unknown$known)
  expect_identical(unknown$error_class, "unknown")
})

test_that("one pivot measure refuses a blank authority", {
  expect_error(
    pivot_measure("amount", "sum", authority = " ", missing = "exclude"),
    "PIVOT_AUTHORITY_REQUIRED"
  )
  measure <- pivot_measure("amount", "sum", authority = "Owner authorized an additive sum", missing = "exclude")
  expect_identical(measure$authority, "Owner authorized an additive sum")
  expect_identical(measure$missing, "exclude")
})

test_that("the R runner admits a typed specification and refuses a mixed format", {
  admitted <- TableEngine:::agent_apply(list(
    columns = list(account = list("Cash", "Fees"), amount = list(12.5, NULL)),
    column_kinds = list(account = "character", amount = "number")
  ), mode = "inspect")
  expect_true(admitted$ok)
  expect_identical(admitted$language, "r")
  expect_equal(admitted$inspect$nrow, 2)
  expect_true(is.na(admitted$preview$admitted_preview[[2]]$amount))
  expect_error(
    TableEngine:::agent_table_from_spec(list(
      columns = list(amount = list(1.5)),
      column_style = list(list(column = "amount", currency = "USD", percent = TRUE))
    )),
    "FORMAT_CONFLICT"
  )
})
