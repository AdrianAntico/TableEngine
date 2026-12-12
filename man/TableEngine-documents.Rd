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
validate(d, schema = system.file("schema/table.schema.json", package = "TableEngine"))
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
\arguments{
\item{x}{One supplied scalar.}
\item{data}{A data.table. \code{dataset} stores it. \code{window_source} admits a bounded copy.}
\item{id}{Document or dataset identity. The document default is \code{"table"}.}
\item{key}{Unique row-identity column.}
\item{grain}{Column names that state the row grain.}
\item{lineage}{Authoritative source lineage.}
\item{qualifications}{Supplied qualification records. The default is an empty list.}
\item{coverage}{Source coverage. The default is \code{"complete"}.}
\item{field}{Named field semantic metadata.}
\item{revision}{Source revision. \code{NULL} omits it on a dataset.}
\item{scope}{Dataset scope, or the scope of a proposed view.}
\item{sources}{Dataset objects collected by \code{document}.}
\item{action_spec}{Optional governed action attached to a document.}
\item{d}{A document passed to \code{validate} or \code{preview}.}
\item{schema}{JSON schema path. The default is the installed table schema.}
\item{limit}{Maximum preview rows. The default is 100.}
\item{source_id}{Identity of one bounded source.}
\item{max_window}{Largest window the source will return. The default is 1000, and the maximum is 10000.}
\item{document}{A validated TableSpec.}
\item{adapter}{Owner function. \code{studio} calls it with the document and save path.}
\item{save_path}{Local archive destination, interpreted by the adapter.}
\item{owner_handler}{Optional owner callback. Passed through when supplied.}
\item{refresh_handler}{Optional refresh callback. Passed through when supplied.}
\item{view_id}{Identity of the view \code{propose_view} creates or changes.}
\item{expected_revision}{Current design revision.}
\item{operation_id}{Stable idempotent command identity.}
\item{changes}{Persisted view change. Omit it when passing view fields.}
\item{create}{A new view record. Omit it when passing view fields or \code{changes}.}
\item{remove}{\code{TRUE} removes \code{view_id}. The default is \code{FALSE}.}
\item{measure}{Measure field on a view.}
\item{title}{View title.}
\item{theme}{View theme name.}
\item{height}{View height.}
\item{labels}{View labels.}
\item{orientation}{View orientation.}
\item{row_order}{View row order.}
\item{column_order}{View column order.}
\item{kind}{View kind. A table view is required when views are present.}
}
\details{
\code{cell} records one supplied scalar. \code{dataset} binds a data.table to an id, key, grain, lineage, and qualifications. \code{document} collects those sources. \code{window_source} admits a bounded frame. \code{window_session} starts a session over admitted sources. \code{studio} opens the owner host; \code{studio_capabilities} lists the host entry points. Exploration helpers list views, propose one view, and return the current plan.
}
\keyword{documentation}
