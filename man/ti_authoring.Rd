\name{ti_recommend}
\alias{ti_recommend}
\alias{ti_propose}
\alias{ti_propose_branch}
\alias{ti_commit_proposal}
\title{Declared field semantics and guarded authoring proposals}
\description{Recommend executable supplied-value representations from explicit roles, preview a guarded change, and commit against the same document revision. No analytical rule is inferred.}
\usage{
ti_recommend(document, goal, field_roles)
ti_propose(document, expected_revision, operation_id, changes = NULL, action = "set")
ti_propose_branch(document, branch_id, changes, expected_revision, operation_id)
ti_commit_proposal(document, proposal)
}
\arguments{
\item{document}{A validated TableSpec.}
\item{goal}{inspect, compare or explore.}
\item{field_roles}{Named list of existing field IDs to dimension, row, column, measure or parent.}
\item{expected_revision}{Current design revision.}
\item{operation_id}{Stable idempotent command identity.}
\item{changes}{Explicit layout changes, or changes within one existing relation.}
\item{action}{set, unset, undo or redo.}
\item{branch_id}{Stable ID of an existing relation.}
\item{proposal}{Portable proposal returned by ti_propose or ti_propose_branch.}
}
\value{Recommendations, a reviewable proposal, or a new document; inputs remain unchanged.}
\details{Commit refuses stale revisions and changed base fingerprints. Checksum is not authentication. Owners retain analytical calculations and transaction authority. Read the installed INTENT-AUTHORING.md guide.}
