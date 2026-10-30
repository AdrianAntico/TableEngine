test_that('canonical document serialization stores owned content-bound results', {
 d=ti_document(list(ti_dataset(data.table::data.table(id=c('a','b'),value=c(1,NA_real_)),id='source',key='id',grain=list('id'),lineage='Synthetic serialization check')),id='table')
 f=getFromNamespace('ti_json','tableintelligence')
 ti_clear_runtime_cache();a=f(d);one=ti_runtime_cache_info();b=f(d);two=ti_runtime_cache_info()
 expect_identical(a,b);expect_gt(one$stores,0);expect_gt(two$hits,one$hits)
 d$sources[[1]]$rows[[1]]$values$value$raw='2';changed=f(d);expect_false(identical(a,changed));expect_identical(jsonlite::fromJSON(a,simplifyVector=FALSE)$sources[[1]]$rows[[1]]$values$value$raw,'1')
 d$sources[[1]]$qualifications=list('Qualification changed');expect_false(identical(changed,f(d)))
 ti_clear_runtime_cache();expect_identical(f(d),f(d))
})
