test_that("embedded grid IDs retain the portable alphabet and 64-character limit", {
  t <- TableEngine::Table(data.table::data.table(units=1L))
  longest <- paste0("Z", strrep("_", 62L), "9")
  expect_match(TableEngine::Render(t, embed=TRUE, id=longest), longest, fixed=TRUE)
  for (id in list(paste0(longest, "-"), "9x", "x\n", "a/b", "", NA_character_))
    expect_error(TableEngine::Render(t, embed=TRUE, id=id), "GRID_ID", fixed=TRUE)
})
