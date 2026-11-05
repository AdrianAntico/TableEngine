\name{TableEngine-api}
\alias{layout_options}
\alias{source_field_options}
\alias{construction_defaults}
\alias{layout_default_status}
\alias{portable_digest}
\alias{save_document}
\alias{load_document}
\alias{engine_capabilities}
\alias{command}
\alias{propose}
\alias{discover}
\alias{recommend}
\title{TableEngine public arguments}
\description{
Construct, revise, and reopen a table through named arguments. \code{layout_options}, \code{source_field_options}, and \code{style_options} return accepted values, defaults, and constraints from the document and presentation schemas. \code{construction_defaults} lists administrative defaults and the scientific decisions that are never inferred. \code{layout_default_status} compares one document with a fresh layout, lists presentation keys that were supplied, and reports \code{layout.supplied} as \code{explicit_layout}. \code{layout_provenance} is \code{recorded} or \code{absent}. \code{portable_digest} is the SHA-256 of the canonical document text. \code{save_document} and \code{load_document} persist that document. A second save replaces the file. \code{engine_capabilities} is the package inventory. These names do not mask \code{base::save}, \code{base::load}, \code{base::capabilities}, or \code{stats::filter}.
}
\details{
\code{command} and \code{propose} accept every layout key as its own argument: source, mode, rows, columns, values, filters, detail, controls, branches, parent_field, headers, column_state, window, pinned_rows, presentation, pivot_contract, pivot_view, and views. \code{changes} is the persisted operation record replayed by \code{commit_proposal}. Pass layout arguments or \code{changes}, not both.

\code{discover} takes boolean intent flags and optional row, column, value, parent, and branch shelves. \code{recommend} takes goal \code{inspect}, \code{compare}, or \code{explore} and field-id arguments \code{dimensions}, \code{rows}, \code{columns}, \code{measures}, and \code{parent}.

Modes are records, grouped, pivot, hierarchy, property, comparison, and sectioned. See SIGNATURES.md for the implemented inventory and the constructor names that are proposed and not implemented.
}
