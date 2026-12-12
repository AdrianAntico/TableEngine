\name{SlideExportParams}
\alias{SlideExportParams}
\title{How one table is placed on a slide}
\description{
\code{fallback} is \code{"picture"} or \code{"refuse"}. \code{values} is \code{"display"} or
\code{"exact"}. \code{title} and \code{caption} draw the table's own title and caption.
\code{NULL} is not a reset here; omit the argument to keep the default.
}
\usage{
SlideExportParams(fallback = "picture", picture = NULL, title = FALSE,
    caption = FALSE, alt_text = NULL, values = "display", sidecar = TRUE)
}
\arguments{
\item{fallback, picture, title, caption, alt_text, values, sidecar}{Slide options.}
}
\value{
A slide-export object.
}
\seealso{
\code{\link[=PptxFrameParams]{PptxFrameParams()}}, \code{\link[=AddToSlide]{AddToSlide()}}
}
