test_that("agent admission preserves exact integers or refuses before conversion", {
  integer <- TableEngine:::.te_agent_integer
  expect_identical(integer(list("2147483647", NULL)), c(2147483647L, NA_integer_))
  for (bad in c("9223372036854775808", "-9223372036854775808", "-9223372036854775809", "999999999999999999999999999999")) expect_error(integer(list(bad)), "INTEGER_RANGE")
  for (bad in list("abc", "NA", "NaN", "Inf", TRUE, Inf, NaN)) expect_error(TableEngine:::.te_agent_column(list(bad), "number"), "NONFINITE")
  expect_identical(TableEngine:::.te_agent_column(list(1.25, NULL), "number"), c(1.25, NA_real_))
  if (requireNamespace("bit64", quietly=TRUE)) {
    for (text in c("-2147483648", "2147483648", "-9223372036854775807", "9223372036854775807", "9007199254740993")) expect_identical(as.character(integer(list(text))), text)
  }
})

test_that("wide integer conditional rules compare mathematical numbers", {
  values <- list("-9007199254740993", "-9007199254740992", "-10", "-2", "0", "2", "10", "9007199254740992", "9007199254740993", NULL)
  x <- Table(data.table::data.table(x=1:10))
  x$columns$x <- values; x$native <- NULL
  t <- tempfile(fileext=".json"); on.exit(unlink(t),add=TRUE)
  Save(x,t); x <- Open(t)
  expect_identical(OpenBytes(ArchiveBytes(x))$columns, x$columns)
  marks <- function(t) {
    h <- Render(t)
    p <- strsplit(strsplit(h,'id="te-grid-payload">',fixed=TRUE)[[1]][[2]],'</script>',fixed=TRUE)[[1]][[1]]
    z <- jsonlite::fromJSON(p)
    if (!length(z$marks)) integer() else z$marks$row
  }
  for (bound in list(list(value=2,less=1:5,equal=6L,greater=7:9), list(value=2^53,less=1:7,equal=8L,greater=9L), list(value=-2.5,less=1:3,equal=integer(),greater=4:9), list(value=-2^53,less=1L,equal=2L,greater=3:9))) {
    expected <- list(eq=bound$equal,neq=sort(c(bound$less,bound$greater)),gt=bound$greater,gte=sort(c(bound$equal,bound$greater)),lt=bound$less,lte=sort(c(bound$less,bound$equal)),between=bound$equal)
    for (op in names(expected)) {
      u <- Update(x,ConditionalStyleParams=ConditionalStyleParams('x',op,if(op=='between') c(bound$value,bound$value) else bound$value,fill='#FF0000'))
      expect_identical(marks(u),as.integer(expected[[op]]),info=paste(op,bound$value))
    }
  }
})

test_that("POSIXct timestamps do not truncate microsecond or negative epochs", {
  for (zone in c('UTC','America/Los_Angeles','Asia/Kathmandu')) {
    epochs <- c(-1700000000,-0.1,-0.000000001,0,0.123456789,1.000000001,1700000000.0000002)
    native <- as.POSIXct(epochs,origin='1970-01-01',tz=zone)
    t <- Table(data.table::data.table(when=native))
    p <- tempfile(fileext='.json');on.exit(unlink(p),add=TRUE)
    Save(t,p); expect_identical(Open(p)$columns$when,t$columns$when)
    expect_true(all(vapply(t$columns$when,function(v) grepl(v,Render(t),fixed=TRUE),logical(1))))
  }
  expect_error(Table(data.table::data.table(when=as.POSIXct(1e-10,origin='1970-01-01',tz='UTC'))),'UNSUPPORTED_TYPE')
})

test_that("interval formatting composes rather than dropping supplied bounds", {
  styles <- list(list(digits=2L),list(digits=1L,percent=TRUE),list(digits=2L,currency='USD'),list(digits=2L,scientific=TRUE),list(digits=2L,grouping=TRUE))
  expected <- c('1.25 (1.10, 1.40)','125.0% (110.0%, 140.0%)','$1.25 ($1.10, $1.40)','1.25e+00 (1.10e+00, 1.40e+00)','1.25 (1.10, 1.40)')
  t <- Table(data.table::data.table(estimate=c(1.25,NA_real_),lo=c(1.1,NA_real_),hi=c(1.4,NA_real_)),UncertaintyStyleParams=UncertaintyStyleParams('estimate','lo','hi',digits=3L))
  for (i in seq_along(styles)) {
    u <- Update(t,ColumnStyleParams=do.call(ColumnStyleParams,c(list(column='estimate'),styles[[i]])))
    p <- tempfile(fileext='.json');on.exit(unlink(p),add=TRUE);Save(u,p)
    expect_true(grepl(expected[[i]],Render(Open(p)),fixed=TRUE))
    expect_identical(values_digest(t),values_digest(u))
  }
})

test_that("all structured agent fields validate presence and unknown properties", {
  fields <- c('column_style','interaction','hierarchy','uncertainty','header_path','chrome','title_style','text_style','header_style','cell_style','conditional','footnote_style','annotation')
  for (key in fields) for (value in list(FALSE,0L,'',list())) {
    spec <- list(columns=list(x=list(1L)),column_kinds=list(x='integer'));spec[key] <- list(value)
    expect_error(TableEngine:::agent_table_from_spec(spec),info=key)
  }
  for (item in list(list(hierarchy=list(column='x',typo=1L)),list(uncertainty=list(estimate='x',lower='lo',upper='hi',typo=1L)),list(column_style=list(list(column='x',digits=2L,typo=1L))),list(header_path=list(list(column='x',level='Group',typo=1L))))) expect_error(TableEngine:::agent_table_from_spec(c(list(columns=list(x=list(1L),lo=list(0L),hi=list(2L))),item)))
})

test_that("Open validates saved column shapes and presentation before use", {
  p <- tempfile(fileext='.json');on.exit(unlink(p),add=TRUE)
  Save(Table(data.table::data.table(x=1:2,n=c(1.25,2),flag=c(TRUE,FALSE))),p)
  doc <- jsonlite::fromJSON(p,simplifyVector=FALSE)
  bad <- list()
  add <- function(name,fn) { x <- fn(doc);bad[[name]] <<- x }
  add('suppression',function(x) { x$suppressed <- list(x=list(3L)); x })
  add('unknown header',function(x) { x$presentation$HeaderStyleParams <- list(unknown=list()); x })
  add('style typo',function(x) { x$presentation$TextStyleParams <- list(typo=1); x })
  add('number text',function(x) { x$columns$n <- list('1.25',2); x })
  add('digits array',function(x) { x$presentation$ColumnStyleParams <- list(x=list(column='x',digits=list(2L))); x })
  add('footnote array',function(x) { x$presentation$FootnoteStyleParams <- list(list(text=list('note'),marker='1',marker_supplied=FALSE)); x })
  add('conditional target array',function(x) { x$presentation$ConditionalStyleParams <- list(list(column=list('x'),comparison='gt',value=0,fill='#FF0000')); x })
  add('logical object',function(x) { x$columns$flag <- list(list(),TRUE); x })
  add('cell outside',function(x) { x$presentation$CellStyleParams <- list('3:x'=list(row=3L,column='x',fill='#FF0000')); x })
  for (name in names(bad)) {
    jsonlite::write_json(bad[[name]],p,auto_unbox=TRUE,null='null',digits=NA)
    expect_error(Open(p),info=name)
  }
})


test_that("empty and missing temporal columns remain typed", {
  for (values in list(numeric(),c(NA_real_,NA_real_))) {
    t <- Table(data.table::data.table(when=as.POSIXct(values,origin='1970-01-01',tz='UTC')))
    expect_identical(t$types$when,'datetime')
    p <- tempfile(fileext='.json');on.exit(unlink(p),add=TRUE);Save(t,p)
    expect_identical(Open(p)$columns$when,t$columns$when)
  }
})


test_that("currency glyphs stay exact with supplied intervals", {
  for (currency in c('EUR','GBP')) {
    symbol <- intToUtf8(if(currency=='EUR') 8364L else 163L)
    t <- Table(data.table::data.table(estimate=1.25,lo=1.1,hi=1.4),ColumnStyleParams=ColumnStyleParams('estimate',digits=2L,currency=currency),UncertaintyStyleParams=UncertaintyStyleParams('estimate','lo','hi'))
    expect_true(grepl(paste0(symbol,'1.25 (',symbol,'1.10, ',symbol,'1.40)'),Render(t),fixed=TRUE))
  }
})


test_that("saved themes validate falsy styles and unknown root keys", {
  path <- tempfile(fileext='.json');on.exit(unlink(path),add=TRUE)
  Save(ThemeParams('studio'),path);d <- jsonlite::fromJSON(path,simplifyVector=FALSE)
  for (bad in list(FALSE,0L,'',NULL,list(typo=1L))) {
    x <- d;x['styles'] <- list(bad);jsonlite::write_json(x,path,auto_unbox=TRUE,null='null')
    expect_error(Open(path))
  }
  malformed <- d;malformed$styles <- list(list(constructor='HeaderStyleParams',assignments=setNames(list(),character())))
  jsonlite::write_json(malformed,path,auto_unbox=TRUE,null='null');expect_error(Open(path),'STYLE_OBJECT')
  d$typo <- 1L;jsonlite::write_json(d,path,auto_unbox=TRUE,null='null');expect_error(Open(path),'TABLE_CONTRACT')
})
