\name{cell}
\alias{cell}
\alias{dataset}
\alias{document}
\alias{validate}
\alias{preview}
\alias{window_source}
\alias{window_session}
\alias{studio}
\alias{studio_capabilities}
\alias{exploration_views}
\alias{propose_view}
\alias{view_plan}
\alias{exploration_discover}
\title{Governed documents, windows, and studio entry points}
\description{
Typed cells, datasets, and documents are the governed authoring surface. \code{validate} checks a document. \code{preview} returns the bounded rows for its current layout. Window and studio helpers admit or host that document without taking over the owner application.
}
\usage{
cell(x)
dataset(data, id, key, grain, lineage, qualifications = list(),
  coverage = "complete", field = list(), revision = NULL, scope = NULL)
document(sources, id = "table", action_spec = NULL)
validate(d, schema)
preview(d, limit = 100L)
window_source(data, source_id, revision, key, grain, qualifications = list(),
  max_window = 1000L)
window_session()
studio(document, adapter, save_path, owner_handler = NULL, refresh_handler = NULL)
studio_capabilities()
exploration_views()
propose_view(document, view_id, expected_revision, operation_id, changes = NULL,
  create = NULL, remove = FALSE, measure, title, theme, height, labels,
  orientation, row_order, column_order, kind, scope)
view_plan(document)
exploration_discover(document)
}
\details{
\code{cell} records one supplied scalar. \code{dataset} binds a data.table to an id, key, grain, lineage, and qualifications. \code{document} collects those sources. \code{window_source} admits a bounded frame. \code{window_session} starts a session over admitted sources. \code{studio} opens the owner host; \code{studio_capabilities} lists the host entry points. Exploration helpers list views, propose one view, and return the current plan.
}
\keyword{documentation}
