\name{TableEngine-api}
\alias{layout_options}
\alias{source_field_options}
\alias{command}
\alias{propose}
\alias{discover}
\alias{recommend}
\title{TableEngine public arguments}
\description{
Construct, revise, and reopen a table through named arguments. \code{layout_options}, \code{source_field_options}, and \code{style_options} return accepted values, defaults, and constraints from the document and presentation schemas.
}
\details{
\code{command} and \code{propose} accept every layout key as its own argument: source, mode, rows, columns, values, filters, detail, controls, branches, parent_field, headers, column_state, window, pinned_rows, presentation, pivot_contract, pivot_view, and views. \code{changes} is the persisted operation record replayed by \code{commit_proposal}. Pass layout arguments or \code{changes}, not both.

\code{discover} takes boolean intent flags and optional row, column, value, parent, and branch shelves. \code{recommend} takes goal \code{inspect}, \code{compare}, or \code{explore} and field-id arguments \code{dimensions}, \code{rows}, \code{columns}, \code{measures}, and \code{parent}.

Modes are records, grouped, pivot, hierarchy, property, comparison, and sectioned. See SIGNATURES.md for the implemented inventory and the constructor names that are proposed and not implemented.
}
