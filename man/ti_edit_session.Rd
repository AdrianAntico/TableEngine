\name{ti_edit_session}
\alias{ti_edit_session}
\title{Validate an edit intent and explicitly call its owner}
\description{Create a guarded edit session for a registered field and typed row identity. The owner callback, not TableIntelligence, commits data changes.}
\usage{ti_edit_session(document, source_id, row_id, field, action_id,
 expected_source_revision, operation_id)}
\arguments{
\item{document}{Validated resident TableSpec with registered edit actions.}
\item{source_id}{Source identity.}
\item{row_id}{Exact typed row identity, for example ti_cell("001").}
\item{field}{Registered editable field.}
\item{action_id}{Symbolic edit action bound to the field.}
\item{expected_source_revision}{Authoritative source revision expected by the caller.}
\item{operation_id}{Unique operation identity for owner correlation and idempotency.}
}
\value{A session with propose(value), cancel(), commit(handler), and state() methods.}
\details{Propose validates representation without writing data. Commit calls the explicitly supplied owner and validates its correlated receipt. Conflict and rejection are explicit outcomes; exceptions leave uncertain state and must not be blindly retried. Accepted commits require an authoritative SC refresh before new data appears in the document. Layout undo does not roll back an owner transaction.}
\examples{
system.file("examples/owner-workflow.R", package="tableintelligence")
system.file("doc/OWNER-WORKFLOW.md", package="tableintelligence")
ti_studio_capabilities()$owner_editing
}
