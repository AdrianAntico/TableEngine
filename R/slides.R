# PowerPoint slides. R validates the arguments, saves the table, and runs the
# installed Python writer. The manifest records executor "python".

.te_slides_integer <- function(value, name) {
  if (is.null(value) || is.logical(value) || !is.numeric(value) || length(value) != 1L || is.na(value) || value != as.integer(value)) {
    stop(sprintf("SLIDES_FRAME: frame frame: %s must be an integer EMU", name), call.=FALSE)
  }
  as.integer(value)
}

#' Component box in English Metric Units.
#'
#' `width` and `height` are greater than zero. `left` and `top` are zero or
#' greater. Floats, logicals, and `NULL` raise `SLIDES_FRAME`.
#'
#' @param left,top,width,height Integer EMU.
#' @return A frame object.
#' @usage PptxFrameParams(left, top, width, height)
#' @seealso [SlideExportParams()], [AddToSlide()]
PptxFrameParams <- function(left, top, width, height) {
  left <- .te_slides_integer(left, "left")
  top <- .te_slides_integer(top, "top")
  width <- .te_slides_integer(width, "width")
  height <- .te_slides_integer(height, "height")
  if (left < 0L || top < 0L) stop("SLIDES_FRAME: frame frame: left and top must be zero or positive", call.=FALSE)
  if (width <= 0L || height <= 0L) stop("SLIDES_FRAME: frame frame: width and height must be positive", call.=FALSE)
  list(constructor="PptxFrameParams", left=left, top=top, width=width, height=height)
}

#' How one table is placed on a slide.
#'
#' `fallback` is `"picture"` or `"refuse"`. `values` is `"display"` or
#' `"exact"`. `title` and `caption` draw the table's own title and caption.
#' `NULL` is not a reset here; omit the argument to keep the default.
#'
#' @param fallback,picture,title,caption,alt_text,values,sidecar Slide options.
#' @return A slide-export object.
#' @usage SlideExportParams(fallback = "picture", picture = NULL, title = FALSE, caption = FALSE, alt_text = NULL, values = "display", sidecar = TRUE)
#' @seealso [PptxFrameParams()], [AddToSlide()]
SlideExportParams <- function(fallback="picture", picture=NULL, title=FALSE, caption=FALSE, alt_text=NULL, values="display", sidecar=TRUE) {
  if (!is.character(fallback) || length(fallback) != 1L || !(fallback %in% c("picture", "refuse"))) stop("SLIDES_UNSUPPORTED: options fallback: must be picture or refuse", call.=FALSE)
  if (!is.character(values) || length(values) != 1L || !(values %in% c("display", "exact"))) stop("SLIDES_UNSUPPORTED: options values: must be display or exact", call.=FALSE)
  if (!is.logical(title) || length(title) != 1L || is.na(title)) stop("SLIDES_UNSUPPORTED: options title: must be true or false", call.=FALSE)
  if (!is.logical(caption) || length(caption) != 1L || is.na(caption)) stop("SLIDES_UNSUPPORTED: options caption: must be true or false", call.=FALSE)
  if (!is.logical(sidecar) || length(sidecar) != 1L || is.na(sidecar)) stop("SLIDES_UNSUPPORTED: options sidecar: must be true or false", call.=FALSE)
  if (!is.null(picture) && (!is.character(picture) || length(picture) != 1L || !nzchar(picture))) stop("SLIDES_PICTURE_REQUIRED: options picture: path must be a non-empty string", call.=FALSE)
  if (!is.null(alt_text) && (!is.character(alt_text) || length(alt_text) != 1L)) stop("SLIDES_TEXT_XML: options alt_text: must be a string", call.=FALSE)
  list(constructor="SlideExportParams", fallback=fallback, picture=picture, title=isTRUE(title), caption=isTRUE(caption), alt_text=alt_text, values=values, sidecar=isTRUE(sidecar))
}

#' An existing PowerPoint file and a 0-based slide index.
#'
#' @param path File path.
#' @param index 0-based slide index.
#' @return A slide-target object.
#' @usage SlideTargetParams(path, index)
#' @seealso [AddToSlide()]
SlideTargetParams <- function(path, index) {
  if (!is.character(path) || length(path) != 1L || !nzchar(path)) stop("SLIDES_TARGET: slide path: must be a file path", call.=FALSE)
  if (is.logical(index) || !is.numeric(index) || length(index) != 1L || is.na(index) || index != as.integer(index) || index < 0) stop("SLIDES_TARGET: slide index: must be a 0-based integer", call.=FALSE)
  list(constructor="SlideTargetParams", path=path, index=as.integer(index))
}

.te_slides_python <- function() {
  env <- Sys.getenv("TABLEENGINE_PYTHON", "")
  if (nzchar(env)) return(env)
  py3 <- Sys.which("python3")
  if (nzchar(py3)) return(py3)
  py <- Sys.which("python")
  if (nzchar(py)) return(py)
  stop("SLIDES_UNAVAILABLE: install tableengine[slides]", call.=FALSE)
}

.te_slides_json <- function(value) jsonlite::toJSON(value, auto_unbox=TRUE, null="null", digits=NA)

.te_slides_run <- function(command, component, target, index=NULL, frame=NULL, options=NULL) {
  python <- .te_slides_python()
  saved <- tempfile("te-component-", fileext=".json")
  on.exit(unlink(saved), add=TRUE)
  Save(component, saved)
  args <- c("-m", "tableengine.slides", command, "--component", saved, "--target", target)
  if (!is.null(index)) args <- c(args, "--index", as.character(index))
  if (!is.null(frame)) args <- c(args, "--frame", .te_slides_json(frame))
  if (!is.null(options)) args <- c(args, "--options", .te_slides_json(options))
  args <- shQuote(args)
  out <- tempfile("te-slides-out-")
  err <- tempfile("te-slides-err-")
  status <- system2(python, args, stdout=out, stderr=err)
  text <- paste(readLines(out, warn=FALSE, encoding="UTF-8"), collapse="\n")
  errors <- paste(readLines(err, warn=FALSE, encoding="UTF-8"), collapse="\n")
  unlink(c(out, err))
  if (!identical(status, 0L)) {
    message <- if (nzchar(errors)) errors else text
    if (!nzchar(message)) message <- "SLIDES_UNAVAILABLE: install tableengine[slides]"
    stop(message, call.=FALSE)
  }
  jsonlite::fromJSON(text, simplifyVector=FALSE)
}

#' Add one native table to an existing slide.
#'
#' R checks the arguments, writes the table with [Save()], and runs
#' `python -m tableengine.slides add`. The returned manifest has
#' `executor` `"python"`.
#'
#' @param component A table from [Table()].
#' @param slide A [SlideTargetParams()] object.
#' @param PptxFrameParams A [PptxFrameParams()] object.
#' @param SlideExportParams A [SlideExportParams()] object, or `NULL` for the defaults.
#' @return The slide manifest.
#' @seealso [Export()], [PptxFrameParams()]
AddToSlide <- function(component, slide, PptxFrameParams, SlideExportParams=NULL) {
  if (!is.list(component) || !identical(component$constructor, "Table")) stop("UPDATE_OBJECT", call.=FALSE)
  if (!is.list(slide) || !identical(slide$constructor, "SlideTargetParams")) stop("SLIDES_TARGET: slide slide: pass SlideTargetParams", call.=FALSE)
  if (!is.list(PptxFrameParams) || !identical(PptxFrameParams$constructor, "PptxFrameParams")) stop("SLIDES_FRAME: frame frame: pass PptxFrameParams", call.=FALSE)
  PptxFrameParams(PptxFrameParams$left, PptxFrameParams$top, PptxFrameParams$width, PptxFrameParams$height)
  SlideTargetParams(slide$path, slide$index)
  if (!is.null(SlideExportParams)) {
    if (!is.list(SlideExportParams) || !identical(SlideExportParams$constructor, "SlideExportParams")) stop("SLIDES_UNSUPPORTED: options SlideExportParams: pass SlideExportParams", call.=FALSE)
    do.call(SlideExportParams, SlideExportParams[setdiff(names(SlideExportParams), "constructor")])
  }
  .te_slides_run("add", component, slide$path, slide$index, PptxFrameParams, SlideExportParams)
}

.te_export_pptx <- function(table, path, frame, options) {
  if (!is.null(frame)) {
    if (!is.list(frame) || !identical(frame$constructor, "PptxFrameParams")) stop("SLIDES_FRAME: frame frame: pass PptxFrameParams", call.=FALSE)
    PptxFrameParams(frame$left, frame$top, frame$width, frame$height)
  }
  if (!is.null(options)) {
    if (!is.list(options) || !identical(options$constructor, "SlideExportParams")) stop("SLIDES_UNSUPPORTED: options SlideExportParams: pass SlideExportParams", call.=FALSE)
    do.call(SlideExportParams, options[setdiff(names(options), "constructor")])
  }
  .te_slides_run("export", table, path, frame=frame, options=options)
}
