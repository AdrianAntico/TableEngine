\name{recommend}
\alias{recommend}
\alias{propose}
\alias{propose_branch}
\alias{commit_proposal}
\title{Declared field semantics and guarded authoring proposals}
\description{Recommend executable supplied-value representations from explicit roles, preview a guarded change, and commit against the same document revision. No analytical rule is inferred.}
\usage{
recommend(document, goal, dimensions = character(), rows = character(),
    columns = character(), measures = character(), parent = NULL)
propose(document, expected_revision, operation_id, changes = NULL,
    action = "set", source, mode, rows, columns, values, filter_spec,
    detail, controls, branch, parent_field, headers, column_state,
    window_spec, pinned_rows, table_style, pivot_contract, pivot_view,
    views, header)
propose_branch(document, branch_id, changes = NULL, expected_revision,
    operation_id, source, parent_field, member, child_field, fields,
    column_state)
commit_proposal(document, proposal)
}
\arguments{
\item{document}{A validated TableSpec.}
\item{goal}{inspect, compare or explore.}
\item{dimensions, rows, columns, measures}{Existing field ids. A field may be declared in only one role.}
\item{parent}{One existing field id, or NULL.}
\item{expected_revision}{Current design revision.}
\item{operation_id}{Stable idempotent command identity.}
\item{changes}{Persisted operation record replayed by commit_proposal. Omit it when passing layout arguments.}
\item{action}{set, unset, undo or redo.}
\item{source, mode, values, filter_spec, detail, controls, branch, parent_field, headers, column_state, window_spec, pinned_rows, table_style, pivot_contract, pivot_view, views, header}{Layout arguments. \code{rows} and \code{columns} are the same names on \code{propose}. \code{header} is stored as \code{headers}. Supply layout arguments or changes, not both.}
\item{branch_id}{Stable ID of an existing relation.}
\item{member, child_field, fields}{Arguments of one existing branch.}
\item{proposal}{Portable proposal returned by propose or propose_branch.}
}
\value{Recommendations, a reviewable proposal, or a new document; inputs remain unchanged.}
\details{Commit refuses stale revisions and changed base fingerprints. Checksum is not authentication. Owners retain analytical calculations and transaction authority. Read the installed docs/guides/INTENT-AUTHORING.md guide.}
