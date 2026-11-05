\name{field}
\alias{field}
\alias{filter_spec}
\alias{branch}
\alias{header}
\alias{header_group}
\alias{column_state}
\alias{sort_key}
\alias{window_spec}
\alias{action_spec}
\alias{subtotal}
\title{Typed table configuration}
\description{
Constructors for the configuration objects already stored in a TableSpec. They do not create a second document model. Pass the returned objects to \code{dataset}, \code{command}, \code{propose}, \code{document}, and \code{annotate_source}.
}
\usage{
field(unit = NULL, uncertainty = NULL, qualifications = NULL, format = NULL,
    definition = NULL, cell_kind = NULL, cell_action = NULL, href_field = NULL)
filter_spec(field, value)
branch(id, source, parent_field, member, child_field, fields, column_state = NULL)
header(id, label, fields)
header_group(id, label, children)
column_state(order = NULL, pinned = NULL, widths = NULL, formats = NULL)
sort_key(field, descending = FALSE)
window_spec(limit = NULL, columns = NULL, sort_key = NULL)
action_spec(id, kind, field = NULL, value_type = NULL, nullable = NULL,
    choices = NULL, minimum = NULL, maximum = NULL)
subtotal(label, values, id, authority, scope, qualifications)
}
\arguments{
\item{unit, uncertainty, definition}{Supplied field text. Uncertainty is the supplied statement.}
\item{qualifications}{Character vector. For a subtotal these are the supplied qualifications.}
\item{format}{raw, number, or percent.}
\item{cell_kind}{scalar, status, link, action, or editor.}
\item{cell_action, href_field}{Action id or link field used with \code{cell_kind}.}
\item{field, value}{Filter field id and a scalar or typed cell.}
\item{id, source, parent_field, member, child_field, fields, children, label}{Identifiers and members already used by the document schema.}
\item{column_state, order, pinned, widths, formats}{Column order, pins, integer widths of at least 40, and raw, number, or percent formats.}
\item{descending}{FALSE or TRUE.}
\item{limit, columns, sort_key}{Window limit from 1 to 10000, projected columns, and sort specifications.}
\item{kind}{read or edit.}
\item{value_type, nullable, choices, minimum, maximum}{Explicit edit constraints.}
\item{values}{Named supplied cells or scalars. A subtotal is not an observation.}
\item{authority, scope}{Required supplied-subtotal statements.}
}
\details{
Attaching TableEngine masks \code{stats::filter_spec} as well as \code{base::load_document}, \code{base::save_document}, and \code{base::engine_capabilities}. Call those functions with their package prefix. \code{changes} remains the persisted operation record and does not have to be assembled for these objects.
}
