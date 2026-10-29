.ti_proposal_digest <- function(value) digest::digest(as.character(ti_json(value)),algo='sha256',serialize=FALSE)
ti_propose <- function(document,expected_revision,operation_id,changes=NULL,action='set') {
 ti_validate(document);if(expected_revision!=document$revision)stop('STALE_REVISION')
 request=list(expected_revision=expected_revision,operation_id=operation_id,changes=changes,action=action)
 candidate=do.call(ti_command,c(list(d=document),request))
 binding=list(document_id=document$id,base_revision=document$revision,base_fingerprint=.ti_proposal_digest(document),command=request)
 keys=sort(union(names(document$layout),names(candidate$layout)))
 diff=lapply(Filter(function(k)!ti_equal(document$layout[[k]],candidate$layout[[k]]),keys),function(k)list(field=k,before=document$layout[[k]],after=candidate$layout[[k]]))
 ti_clone(list(version='1',binding=binding,checksum=.ti_proposal_digest(binding),diff=diff,plan=ti_preview(candidate)))
}
ti_commit_proposal <- function(document,proposal) {
 ti_validate(document)
 if(!is.list(proposal)||!setequal(names(proposal),c('version','binding','checksum','diff','plan'))||!identical(proposal$version,'1'))stop('PROPOSAL_FORMAT')
 b=proposal$binding
 if(!is.list(b)||!setequal(names(b),c('document_id','base_revision','base_fingerprint','command'))||!identical(.ti_proposal_digest(b),proposal$checksum))stop('PROPOSAL_CHANGED')
 if(!identical(b$document_id,document$id))stop('PROPOSAL_DOCUMENT')
 request=b$command
 if(!is.list(request)||!setequal(names(request),c('expected_revision','operation_id','changes','action'))||!identical(request$expected_revision,b$base_revision))stop('PROPOSAL_FORMAT')
 if(!is.null(document$operations[[request$operation_id]]))return(do.call(ti_command,c(list(d=document),request)))
 if(b$base_revision!=document$revision)stop('STALE_REVISION')
 if(!identical(b$base_fingerprint,.ti_proposal_digest(document)))stop('PROPOSAL_BASE_CHANGED')
 do.call(ti_command,c(list(d=document),request))
}
ti_propose_branch <- function(document,branch_id,changes,expected_revision,operation_id) {
 ti_validate(document)
 if(!is.list(changes)||!length(changes)||is.null(names(changes))||!all(names(changes)%in%c('source','parent_field','member','child_field','fields','column_state')))stop('BRANCH_CHANGES')
 branches=ti_clone(document$layout$branches);indexes=which(vapply(branches,function(b)identical(b$id,branch_id),logical(1)))
 if(length(indexes)!=1L)stop('BRANCH_ID')
 for(k in names(changes))branches[[indexes]][k]=changes[k]
 ti_propose(document,expected_revision,operation_id,list(branches=branches))
}
