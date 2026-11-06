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
\arguments{
\item{data}{A data.table, or a named list of atomic columns. Python accepts a Polars frame or the same kind of column dictionary. \code{Update(data=)} replaces the admitted frame. A table built with \code{Authoring} refuses that replacement.}
\item{table}{An object returned by \code{Table}.}
\item{path}{File path for \code{Save}, \code{Open}, or \code{Export}.}
\item{format}{\code{"html"} or \code{"csv"}.}
\item{output}{Directory created by \code{presentation_gallery}. It must not already exist.}
\item{Theme}{A built-in theme name, or the object returned by \code{Theme()}. The 32 names come from \code{theme_names()}. \code{"light"} and \code{"dark"} are not table themes. Omitted means \code{"nocturne"}.}
\item{name}{Theme name. \code{theme_tokens()} also accepts a \code{Theme} object.}
\item{extends}{Parent theme name or \code{Theme} object. The derived theme keeps the parent's background, palette, grid, radius, and padding.}
\item{title, subtitle, caption}{Character strings or \code{NULL}.}
\item{density}{\code{"comfortable"} or \code{"compact"}. The governed document density \code{"spacious"} is not an HTML density.}
\item{footnotes}{Character vector of note text. Numbered from 1. Mutually exclusive with \code{FootnoteStyle}.}
\item{TitleStyle}{Object from \code{TitleStyle()}. \code{text} and \code{subtext} are strings. \code{fontSize} is 12 to 48. \code{fontWeight} is 100 to 900. \code{color} and \code{backgroundColor} are hex colors. \code{NULL} clears one property. \code{Update} merges onto the current title style.}
\item{TextStyle}{Object from \code{TextStyle()}. \code{fontSize} is 10 to 32. \code{Update} merges onto the current body style.}
\item{ColumnStyle}{Object from \code{ColumnStyle()}. One call addresses every named column. \code{column="*"} means every column of the table. A scalar property applies to each targeted column. A named vector changes only the columns it names. An unnamed vector must contain one value per targeted column, in order. \code{digits} is an integer from 0 to 12. \code{percent}, \code{scientific}, \code{date}, and \code{grouping} are \code{TRUE} or \code{FALSE}. \code{width} is an integer from 48 to 1200. \code{align} is \code{"left"}, \code{"right"}, or \code{"center"}. \code{currency} is \code{"USD"}, \code{"EUR"}, or \code{"GBP"}. \code{group} is one header-band label. A list of \code{ColumnStyle} objects is refused. \code{Update} merges by column and does not restyle columns the new call omits.}
\item{HeaderPath}{Object from \code{HeaderPath()}. \code{level} as one string, or one character vector, is the same path for every targeted column, outer group first. A list of paths must contain one path per column. \code{Update(HeaderPath=NULL)} clears paths.}
\item{HeaderStyle}{Object from \code{HeaderStyle()}. Omit \code{column} to style every header. Otherwise the same scalar, named-vector, and unnamed-vector rules as \code{ColumnStyle} apply. \code{fill} and \code{color} are hex colors. \code{fontSize} is 10 to 32. \code{Update} merges by header.}
\item{CellStyle}{Object from \code{CellStyle()}. \code{row} is 1-based. One row with several columns, or several rows with one column, pairs them. Two equal-length vectors pair by position. A cell the call does not name is left alone. A list of \code{CellStyle} objects is refused. \code{Update} merges by row and column.}
\item{ConditionalStyle}{Object from \code{ConditionalStyle()}. \code{comparison} is \code{gt}, \code{gte}, \code{lt}, \code{lte}, \code{eq}, \code{neq}, or \code{between}. \code{between} takes two finite numbers. Words such as \code{significant} or \code{threshold} are refused. \code{clear=TRUE} removes the matching rule. \code{Update} replaces a rule with the same column, comparison, and value.}
\item{FootnoteStyle}{Object from \code{FootnoteStyle()}. \code{text} is one string or one string per note. An omitted marker is numbered. One marker applies only when there is one note. A marker vector must contain one entry per note, and \code{NA} numbers that note. The same marker is not reused. Mutually exclusive with \code{footnotes}. \code{Update} replaces the whole footnote list.}
\item{AnnotationStyle}{Object from \code{AnnotationStyle()}. \code{text} is one string or one string per note. An omitted \code{column} belongs to the table. One column name applies to every note in the call. A list assigns one column per note, and \code{NA} leaves that note on the table. A list of \code{AnnotationStyle} objects is refused. \code{Update} appends. A note with a column is numbered, and that number is drawn on the column header.}
\item{UncertaintyStyle}{Object from \code{UncertaintyStyle()}. \code{estimate}, \code{lower}, and \code{upper} are column names. Bounds are not inferred. \code{digits} is 0 to 12. The estimate cell is drawn as \code{estimate (lower, upper)}. The bound columns stay visible. A missing estimate stays missing. \code{Update} replaces the interval specification.}
\item{HierarchyStyle}{Object from \code{HierarchyStyle()}. \code{column} is a supplied integer depth. Parents are not rolled up. \code{Update} replaces the depth column.}
\item{Authoring}{Object from \code{Authoring()}, a governed document stored beside the table. It is not a presentation style. It does not choose an aggregate.}
\item{text, subtext, fontSize, fontFamily, fontWeight, color, backgroundColor, column, digits, percent, scientific, date, grouping, width, align, header, currency, group, level, fill, row, note, comparison, value, clear, marker, estimate, lower, upper, id, key, grain, lineage, qualifications, coverage, field, document_id, authored}{Arguments of the matching constructor. See the items above for the accepted values. \code{coverage} defaults to \code{"complete"}. \code{document_id} defaults to \code{"table"}.}
}
\details{
The presentation argument name is the constructor name. \code{ColumnStyle=} expects \code{ColumnStyle()}. These objects are not renamed with a \code{Params} suffix. \code{dataset}, \code{document}, \code{propose}, and \code{Authoring} stay domain objects.

Theme column and header styles are defaults. A property on \code{Table} or \code{Update} replaces that property. \code{NULL} clears it. \code{CellStyle} color and fill then replace the column on the named cells. \code{column="*"} means every column of the table. On a theme, \code{*} follows the columns that table has. \code{title} and \code{TitleStyle(text=)} must be the same string when both are supplied.

\code{Save} writes canonical JSON and \code{Open} reads it back. Finite binary64 values, including negative zero, round-trip. Integers that fit in a JSON number stay numbers. Larger integers are exact decimal text, not approximate doubles. \code{percent} or \code{scientific} on an integer that cannot be formatted exactly raises \code{INTEGER_RANGE}.

POSIXct values keep fractional seconds and the column time zone. Dates use \code{YYYY-MM-DD}.

\code{Theme} names one of the 32 pinned themes. A derived theme copies tokens and does not rewrite the catalog. \code{presentation_gallery} writes one HTML page per theme.
}
\keyword{documentation}
