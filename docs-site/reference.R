args <- commandArgs(trailingOnly = TRUE)
options(useFancyQuotes = FALSE)
escape <- function(s) {
  s <- gsub("&", "&amp;", s, fixed = TRUE)
  s <- gsub("<", "&lt;", s, fixed = TRUE)
  gsub(">", "&gt;", s, fixed = TRUE)
}
dir.create(args[[2]], recursive = TRUE, showWarnings = FALSE)
for (path in list.files(args[[1]], pattern = "\\.Rd$", full.names = TRUE)) {
  topic <- tools::file_path_sans_ext(basename(path))
  lines <- capture.output(tools::Rd2txt(path, options = list(underline_titles = FALSE, width = 92)))
  lines <- gsub(".\b", "", lines)
  writeLines(c(
    "<!doctype html><html lang='en'><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>",
    paste0("<title>", escape(topic), " · TableEngine</title>"),
    "<style>body{max-width:80ch;margin:3rem auto;padding:0 1rem;font:16px system-ui}pre{white-space:pre-wrap;overflow-wrap:anywhere;line-height:1.5}</style>",
    "<a href='../reference/r.html'>R function reference</a>",
    "<pre>",
    escape(lines),
    "</pre></html>"
  ), file.path(args[[2]], paste0(topic, ".html")), useBytes = TRUE)
}
