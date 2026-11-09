testthat::test_that("width refusal explains supported recovery", {
  testthat::expect_error(ColumnStyleParams(column="x", width=20), "48 to 1200")
  message <- tryCatch(ColumnStyleParams(column="x", width=20), error=conditionMessage)
  testthat::expect_equal(explain_agent_error(message)$code, "WIDTH")
})
