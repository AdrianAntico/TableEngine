\name{Table}
\alias{Table}
\alias{Update}
\alias{Inspect}
\alias{Render}
\alias{Theme}
\alias{Save}
\alias{Open}
\alias{Export}
\alias{TitleStyle}
\alias{TextStyle}
\alias{ColumnStyle}
\alias{HeaderStyle}
\alias{HeaderPath}
\alias{CellStyle}
\alias{ConditionalStyle}
\alias{FootnoteStyle}
\alias{AnnotationStyle}
\alias{UncertaintyStyle}
\alias{HierarchyStyle}
\alias{Authoring}
\alias{theme_names}
\alias{theme_tokens}
\alias{table_defaults}
\alias{authoring_document}
\alias{replace_authoring}
\alias{project_authoring}
\alias{values_digest}
\alias{presentation_gallery}
\title{Tables, presentation, and value identity}
\description{
Build a table from a data.table or a named list of atomics, configure it with typed styles, and save the canonical document. Omitted arguments inherit. \code{NULL} clears. \code{values_digest} is the SHA-256 of the admitted values and does not change when only the presentation changes.
}
\usage{
Table(data, Theme = "nocturne", title = NULL, subtitle = NULL, caption = NULL,
  density = "comfortable", footnotes = NULL, TitleStyle, TextStyle, ColumnStyle,
  HeaderPath, HeaderStyle, CellStyle, ConditionalStyle, FootnoteStyle,
  AnnotationStyle, UncertaintyStyle, HierarchyStyle, Authoring = NULL)
Update(table, data, Theme, title, subtitle, caption, density, TitleStyle,
  TextStyle, ColumnStyle, HeaderPath, HeaderStyle, CellStyle, ConditionalStyle,
  FootnoteStyle, AnnotationStyle, UncertaintyStyle, HierarchyStyle)
Inspect(table)
Render(table)
Theme(name = "nocturne", extends, TitleStyle, TextStyle, ColumnStyle, HeaderStyle)
Save(table, path)
Open(path)
Export(table, path, format = "html")
TitleStyle(text, subtext, fontSize, fontFamily, fontWeight, color, backgroundColor)
TextStyle(fontFamily, fontSize, color)
ColumnStyle(column, digits, percent, scientific, date, grouping, width, align,
  header, fontFamily, fontSize, color, currency, group)
HeaderPath(column, level)
HeaderStyle(column, fill, color, fontSize, fontWeight, align)
CellStyle(row, column, fill, color, note)
ConditionalStyle(column, comparison, value, fill, color, clear = FALSE)
FootnoteStyle(text, marker)
AnnotationStyle(text, column)
UncertaintyStyle(estimate, lower, upper, digits)
HierarchyStyle(column)
Authoring(id, key, grain, lineage, qualifications, coverage = "complete",
  field = NULL, document_id = "table")
theme_names()
theme_tokens(name = "nocturne")
table_defaults()
authoring_document(table)
replace_authoring(table, authored)
project_authoring(table)
values_digest(table)
presentation_gallery(output)
}
\details{
\code{Save} writes canonical JSON and \code{Open} reads it back. Finite binary64 values, including negative zero, round-trip. Integers that fit in a JSON number stay numbers. Larger integers are exact decimal text, not approximate doubles. \code{percent} or \code{scientific} on an integer that cannot be formatted exactly raises \code{INTEGER_RANGE}.

POSIXct values keep fractional seconds and the column time zone. Dates use \code{YYYY-MM-DD}.

\code{Theme} names one of the 32 pinned themes. A derived theme copies tokens and does not rewrite the catalog. \code{presentation_gallery} writes one HTML page per theme.
}
\keyword{documentation}
