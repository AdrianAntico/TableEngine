test_that("native row scratch is released after malformed input and interrupted encoding", {
  bal <- function() .Call("te_native_balance", PACKAGE = "TableEngine")
  zero <- c(blocks = 0, bytes = 0)
  expect_identical(bal(), zero)

  expect_error(.Call("te_rows_create", 1L, "a", "b", "c", list(), list(), PACKAGE = "TableEngine"))
  expect_error(.Call("te_rows_json_array", list(), PACKAGE = "TableEngine"), "SCHEMA")
  expect_null(.Call("te_extract_uniform_rows", 1L, PACKAGE = "TableEngine"))
  expect_identical(bal(), zero)

  broken <- list(
    '{"rows":',
    '{"rows":[}',
    '{"rows":[{]}',
    '{"rows":[{"id":',
    '"rows"',
    '{"rows":[{"id":{"raw":"a","type":"string"},"values":{}}]}',
    '{"rows":[{"id":{"raw":"a","type":"string"},"values":{"amount":{"raw":"1","type":"integer"}}},{"id":{"raw":"b","type":"string"},"values":{"other":{"raw":"2","type":"integer"}}}]}'
  )
  for (text in broken) {
    for (k in seq_len(20L)) {
      expect_null(.Call("te_extract_uniform_rows", text, PACKAGE = "TableEngine"))
    }
  }
  huge <- paste0('{"rows":[{"id":{"raw":"', strrep("q", 300000L), '"')
  for (k in seq_len(8L)) {
    expect_null(.Call("te_extract_uniform_rows", huge, PACKAGE = "TableEngine"))
    expect_identical(bal(), zero)
  }
  expect_identical(bal(), zero)

  one_row <- function(n) {
    id <- sprintf("r%04d", seq_len(n))
    paste0(
      '{"id":{"raw":"', id, '","type":"string"},"values":{"amount":{"raw":"', seq_len(n), '","type":"integer"}}}'
    )
  }
  extract_n <- function(n) {
    text <- paste0('{"k":1,"rows":[', paste(one_row(n), collapse = ","), ']}\n')
    .Call("te_extract_uniform_rows", text, PACKAGE = "TableEngine")
  }
  expect_null(extract_n(3999L))
  expect_null(extract_n(4000L))
  expect_identical(bal(), zero)
  for (budget in c(0L, 4L, 6L)) {
    expect_null(.Call("te_native_fail_next", budget, PACKAGE = "TableEngine"))
    expect_null(extract_n(4001L))
    expect_identical(bal(), zero)
  }
  wide <- extract_n(4001L)
  expect_false(is.null(wide))
  expect_true(grepl('["TIROWS00000001"]', wide$text, fixed = TRUE))
  expect_true(.Call("te_rows_is", wide$stores[[1L]], PACKAGE = "TableEngine"))
  encoded <- .Call("te_rows_json_array", wide$stores[[1L]], PACKAGE = "TableEngine")
  prefix <- '{"id":{"raw":"r0001","type":"string"},"values":{"amount":{"raw":"1","type":"integer"}}}'
  expect_identical(substring(encoded, 1L, nchar(prefix)), prefix)
  expect_identical(bal(), zero)
  for (budget in c(0L, 4L, 12L)) {
    expect_null(.Call("te_native_fail_next", budget, PACKAGE = "TableEngine"))
    expect_error(.Call("te_rows_json_array", wide$stores[[1L]], PACKAGE = "TableEngine"), "SCHEMA")
    expect_identical(bal(), zero)
  }
  expect_identical(.Call("te_rows_json_array", wide$stores[[1L]], PACKAGE = "TableEngine"), encoded)
  expect_identical(bal(), zero)
  rm(wide, encoded)
  expect_identical(bal(), zero)

  rows <- .Call(
    "te_rows_create",
    "id",
    c("amount", "note"),
    c("string", "string", "missing", "string"),
    c("a1", "b", NA_character_, "c"),
    list(
      c("integer", "integer", "integer", "number"),
      c("string", "string", "string", "string")
    ),
    list(
      c("0", "-0", NA_character_, "1.5"),
      c("say \"hi\"\nnext", "caf\u00e9", "a\\b", "\u0001")
    ),
    PACKAGE = "TableEngine"
  )
  payload <- .Call("te_rows_json_array", rows, PACKAGE = "TableEngine")
  expected <- paste0(c(
    '{"id":{"raw":"a1","type":"string"},"values":{"amount":{"raw":"0","type":"integer"},"note":{"raw":"say \\"hi\\"\\nnext","type":"string"}}}',
    '{"id":{"raw":"b","type":"string"},"values":{"amount":{"raw":"-0","type":"integer"},"note":{"raw":"caf\u00e9","type":"string"}}}',
    '{"id":{"raw":null,"type":"missing"},"values":{"amount":{"raw":null,"type":"integer"},"note":{"raw":"a\\\\b","type":"string"}}}',
    '{"id":{"raw":"c","type":"string"},"values":{"amount":{"raw":"1.5","type":"number"},"note":{"raw":"\\u0001","type":"string"}}}'
  ), collapse = ",")
  expect_identical(payload, expected)
  expect_identical(bal(), zero)

  one <- .Call(
    "te_rows_create", "id", c("amount", "flag"), "s1", "s1",
    list("integer", "boolean"), list("1", "false"),
    PACKAGE = "TableEngine"
  )
  one[[1L]] <- list(
    id = list(raw = "s1", type = "string"),
    values = list(
      amount = list(raw = NULL, type = "suppressed", reason = "say \"no\""),
      flag = list(raw = "false", type = "boolean")
    )
  )
  suppressed <- .Call("te_rows_json_array", one, PACKAGE = "TableEngine")
  expect_identical(
    suppressed,
    '{"id":{"raw":"s1","type":"string"},"values":{"amount":{"raw":null,"reason":"say \\"no\\"","type":"suppressed"},"flag":{"raw":"false","type":"boolean"}}}'
  )
  expect_identical(bal(), zero)

  n <- 800L
  created <- .Call(
    "te_rows_create",
    "id",
    "note",
    rep("string", n),
    sprintf("r%04d", seq_len(n)),
    list(rep("string", n)),
    list(rep(strrep("abcdefg", 12L), n)),
    PACKAGE = "TableEngine"
  )
  created[[n]] <- list(
    id = list(raw = "bad", type = "string"),
    values = list(note = list(raw = "x", type = strrep("Z", 40L)))
  )
  for (k in seq_len(25L)) {
    expect_error(.Call("te_rows_json_array", created, PACKAGE = "TableEngine"), "SCHEMA")
    expect_identical(bal(), zero)
  }
})

test_that("an injected allocation failure drains the scratch pool", {
  bal <- function() .Call("te_native_balance", PACKAGE = "TableEngine")
  zero <- c(blocks = 0, bytes = 0)
  rows <- .Call(
    "te_rows_create",
    "id",
    c("amount", "note"),
    c("string", "string", "missing", "string"),
    c("a1", "b", NA_character_, "c"),
    list(
      c("integer", "integer", "integer", "number"),
      c("string", "string", "string", "string")
    ),
    list(
      c("0", "-0", NA_character_, "1.5"),
      c("say \"hi\"\nnext", "caf\u00e9", "a\\b", "\u0001")
    ),
    PACKAGE = "TableEngine"
  )
  expected <- paste0(c(
    '{"id":{"raw":"a1","type":"string"},"values":{"amount":{"raw":"0","type":"integer"},"note":{"raw":"say \\"hi\\"\\nnext","type":"string"}}}',
    '{"id":{"raw":"b","type":"string"},"values":{"amount":{"raw":"-0","type":"integer"},"note":{"raw":"caf\u00e9","type":"string"}}}',
    '{"id":{"raw":null,"type":"missing"},"values":{"amount":{"raw":null,"type":"integer"},"note":{"raw":"a\\\\b","type":"string"}}}',
    '{"id":{"raw":"c","type":"string"},"values":{"amount":{"raw":"1.5","type":"number"},"note":{"raw":"\\u0001","type":"string"}}}'
  ), collapse = ",")
  for (budget in c(0L, 2L, 4L)) {
    expect_null(.Call("te_native_fail_next", budget, PACKAGE = "TableEngine"))
    expect_error(.Call("te_rows_json_array", rows, PACKAGE = "TableEngine"), "SCHEMA")
    expect_identical(bal(), zero)
  }
  expect_identical(.Call("te_rows_json_array", rows, PACKAGE = "TableEngine"), expected)
  expect_identical(bal(), zero)
  expect_error(.Call("te_native_fail_next", -1L, PACKAGE = "TableEngine"), "SCHEMA")
  expect_error(.Call("te_native_fail_next", NA_integer_, PACKAGE = "TableEngine"), "SCHEMA")
  expect_error(.Call("te_native_fail_next", 1.5, PACKAGE = "TableEngine"), "SCHEMA")
  expect_null(.Call("te_native_fail_next", 0L, PACKAGE = "TableEngine"))
  expect_null(.Call("te_extract_uniform_rows", '{"rows":[{"id":{"raw":"a","type":"string"},"values":{}}]}', PACKAGE = "TableEngine"))
  expect_identical(bal(), zero)
  expect_identical(.Call("te_rows_json_array", rows, PACKAGE = "TableEngine"), expected)
  expect_identical(bal(), zero)
})
