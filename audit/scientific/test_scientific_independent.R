library(TableEngine)
library(data.table)
p <- 'tableengine-audit/source/audit/scientific/interop'
results <- list()
check <- function(name, expr) {
  results[[name]] <<- tryCatch({force(expr);list(status='PASS')},error=function(e)list(status='FAIL',message=conditionMessage(e)))
}
x <- readBin(file.path(p,'binary64.bin'),'double',n=5012L,size=8L,endian='little')
bits <- function(v)writeBin(v,raw(),size=8L,endian='little')
check('5012 binary64 admission and Save/Open', {
 t <- Table(data.table(x=x)); stopifnot(identical(bits(unlist(t$columns$x)),bits(x)))
 Save(t,file.path(p,'r-floats.json'));o<-Open(file.path(p,'r-floats.json'));stopifnot(identical(bits(unlist(o$columns$x)),bits(x)))
})
check('Python-to-R binary64 bit equality',{
 o<-Open(file.path(p,'python-floats.json'));stopifnot(identical(bits(unlist(o$columns$x)),bits(x)));Save(o,file.path(p,'python-r-floats.json'))
})
check('Python-to-R Int64 and UInt64 exact decimal preservation',{
 for(n in c('int64','uint64')){o<-Open(file.path(p,paste0('python-',n,'.json')));Save(o,file.path(p,paste0('python-r-',n,'.json')))}
})
check('ULP and negative-zero digests',{
 v<-c(0,-0,1,1+2^-52,1-2^-53,5e-324);d<-vapply(v,function(z)values_digest(Table(data.table(x=z))),character(1));stopifnot(length(unique(d))==length(v))
})
check('Configuration Update Save Open',{
 t<-Table(data.table(id=c('a','b'),x=c(1.5,NA_real_)),title='Original',theme='studio',footnotes='Supplied values',ColumnStyleParams=ColumnStyleParams('x',digits=2L,header='Estimate'))
 u<-Update(t,title='Updated',theme='nocturne',ColumnStyleParams=ColumnStyleParams('x',digits=4L),ConditionalStyleParams=ConditionalStyleParams('x','gt',1,fill='#FF0000'))
 Save(u,file.path(p,'r-styled.json'));o<-Open(file.path(p,'r-styled.json'));stopifnot(identical(values_digest(o),values_digest(t)),identical(Render(o),Render(u)),t$presentation$title=='Original')
})
check('data.table reference mutation isolation',{
 d<-data.table(x=c(1,2,3));t<-Table(d);before<-Render(t);d[,x:=999];stopifnot(identical(Render(t),before))
})
check('Uncertainty with explicit estimate format',{
 t<-Table(data.table(estimate=1.25,lo=1.1,hi=1.4),UncertaintyStyleParams=UncertaintyStyleParams('estimate','lo','hi',digits=2L),ColumnStyleParams=ColumnStyleParams('estimate',digits=2L))
 stopifnot(grepl('1.25 (1.10, 1.40)',Render(t),fixed=TRUE))
})
base<-Table(data.table(a=1:2,b=c('one','two')));Save(base,file.path(p,'r-base.json'))
for (kind in c('version','short_column','logical_type','duplicate_order','unknown_type','extra_column')) {
 parsed<-jsonlite::fromJSON(file.path(p,'r-base.json'),simplifyVector=FALSE)
 if(kind=='version')parsed$version<-'999'
 if(kind=='short_column')parsed$columns$b<-list('one')
 if(kind=='logical_type')parsed$types$a<-'logical'
 if(kind=='duplicate_order')parsed$order<-list('a','a','b')
 if(kind=='unknown_type')parsed$types$a<-'fiction'
 if(kind=='extra_column')parsed$columns$omitted<-list(3L,4L)
 target<-file.path(p,paste0('r-malformed-',kind,'.json'))
 writeLines(jsonlite::toJSON(parsed,auto_unbox=TRUE,null='null'),target)
 check(paste('Open refuses',kind),{e<-tryCatch(Open(target),error=function(e)e);stopifnot(inherits(e,'error'))})
}
check('Open refuses duplicate JSON keys',{
 txt<-paste(readLines(file.path(p,'r-base.json')),collapse='\n');txt<-sub('"a":[1,2]','"a":[1,2],"a":[9,9]',txt,fixed=TRUE);writeLines(txt,file.path(p,'r-duplicate.json'));e<-tryCatch(Open(file.path(p,'r-duplicate.json')),error=function(e)e);stopifnot(inherits(e,'error'))
})
writeLines(jsonlite::toJSON(results,auto_unbox=TRUE,pretty=TRUE), 'tableengine-audit/source/audit/scientific/r-results.json')
print(results)
check('Governed wide integer projection preserves supplied values',{
 t<-Open(file.path(p,'authoring-wide.json'));projected<-project_authoring(t)
 stopifnot(identical(unlist(projected$columns$x),c('2147483648','9007199254740993')))
})
extract_marks<-function(t){h<-Render(t);s<-strsplit(strsplit(h,'id="te-grid-payload">',fixed=TRUE)[[1]][2],'</script>',fixed=TRUE)[[1]][1];z<-jsonlite::fromJSON(s);if(!length(z$marks))integer() else z$marks$row}
check('Integer column eq double-valued threshold',{
 t<-Table(data.table(x=1:3),ConditionalStyleParams=ConditionalStyleParams('x','eq',2,fill='#FF0000'));stopifnot(identical(extract_marks(t),2L))
})
check('Wide integer conditional comparison is numeric',{
 t<-Open(file.path(p,'conditional-wide.json'));t<-Update(t,ConditionalStyleParams=ConditionalStyleParams('x','gt',2,fill='#FF0000'));stopifnot(identical(extract_marks(t),c(2L,3L)))
})
writeLines(jsonlite::toJSON(results,auto_unbox=TRUE,pretty=TRUE), 'tableengine-audit/source/audit/scientific/r-results.json')
print(tail(results,3))
