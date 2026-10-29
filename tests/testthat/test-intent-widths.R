library(tableintelligence)
testthat::test_that('scoped widths preserve branches and guarded continuation', {
 root=dirname(Sys.getenv('TI_CORPUS'));stopifnot(nzchar(Sys.getenv('TI_CORPUS')))
 d=ti_load(file.path(root,'demos/collaboration.json'))
 p=ti_propose_branch(d,'north_support',list(column_state=list(widths=list(support=280L))),d$revision,'width-test')
 x=ti_commit_proposal(d,p)
 testthat::expect_identical(x$sources,d$sources)
 testthat::expect_identical(x$layout$branches[[2]],d$layout$branches[[2]])
 testthat::expect_equal(ti_preview(x)$branches[[1]]$column_state$widths$support,280L)
 testthat::expect_equal(ti_commit_proposal(x,p),x)
 testthat::expect_error(ti_propose_branch(d,'north_support',list(column_state=list(widths=list(support=39L))),d$revision,'bad'),'SCHEMA')
 testthat::expect_error(ti_propose_branch(d,'north_support',list(column_state=list(widths=list(baseline=280L))),d$revision,'wrong'),'BRANCH_WIDTH_FIELD')
 u=ti_command(x,x$revision,'undo-width',action='undo');r=ti_command(u,u$revision,'redo-width',action='redo')
 testthat::expect_equal(r$layout,x$layout)
 pending=ti_propose_branch(d,'north_support',list(fields=list('qualification','support')),d$revision,'pending')
 testthat::expect_error(ti_commit_proposal(x,pending),'STALE_REVISION')
})

testthat::test_that('duplicate coordinates explain aggregation authority', {
 root=dirname(Sys.getenv('TI_CORPUS'));d=ti_load(file.path(root,'demos/scientific.json'))
 duplicate=d$sources[[1]]$rows[[1]];duplicate$id=list(type='string',raw='duplicate');duplicate$values[[d$sources[[1]]$key]]=duplicate$id
 d$sources[[1]]$rows=append(d$sources[[1]]$rows,list(duplicate))
 result=ti_recommend(d,'compare',list(period='row',status='column',estimate='measure'))
 pivot=Filter(function(x)x$representation=='pivot',result$recommendations)[[1]]
 testthat::expect_identical(pivot$reason_unavailable,'AGGREGATE_REQUIRED: duplicate pivot coordinate; supply authoritative aggregates')
 testthat::expect_false(pivot$executable)
})
