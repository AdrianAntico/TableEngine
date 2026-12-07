library(TableEngine)
rows <- data.table::data.table(label=letters[1:8], amount=1:8)
plain <- Table(rows)
styled <- Update(plain,ConditionalStyleParams=ConditionalStyleParams("amount","gt",4,fill="#FF6E76"))
check <- function(table, ...) {
  id <- "report-grid"
  html <- Render(table,embed=TRUE,id=id,...)
  parsed <- jsonlite::fromJSON(sub('(?s).*?<script type="application/json"[^>]*>(.*?)</script>.*',"\\1",html,perl=TRUE), simplifyVector=FALSE)
  fields <- c("id","headerColor","headerFill","headerSize","headerWeight")
  headers <- lapply(parsed$columns,function(x) x[fields])
  compact <- Render(table,embed=TRUE,id=id,appearance_only=TRUE,...)
  stopifnot(identical(compact$payload,list(theme=parsed$theme,density=parsed$density,columns=headers)),
            identical(compact$style,sub("(?s).*?<style>(.*?)</style>.*","\\1",html,perl=TRUE)))
}
check(plain)
check(Update(plain,HeaderStyleParams=HeaderStyleParams(color="#123456",fontSize=19)))
check(styled)
check(styled,DataWindowParams=DataWindowParams(offset=2L,limit=3L,fullCount=8L))

# Each theme read returns an independently editable token record.
original <- theme_tokens("journal")
second <- theme_tokens("journal")
data.table::setattr(second, "caller_attribute", TRUE)
stopifnot(identical(theme_tokens("journal"), original), is.null(attr(original, "caller_attribute")))
