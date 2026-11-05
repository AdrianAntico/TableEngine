#define R_NO_REMAP
#include <R.h>
#include <Rinternals.h>
#include <R_ext/Utils.h>
#include <string.h>
#include <stdint.h>

/* HTML serialization of prepared columns. Formatting stays in R.
   Cell text is escaped in the same order as .te_escape: & < > ".
   Apostrophes are left unchanged. The result is UTF-8.
   A body that cannot fit in one CHARSXP is R_NilValue; R joins chunks. */

enum { TE_HTML_MAX = 2147483646 }; /* INT_MAX - 1 */

static const char TE_TR_A[] = "<tr>";
static const char TE_TR_B[] = "</tr>";
static const char TE_TD_NUM[] = "<td class=\"te-number\"";
static const char TE_TD_ANY[] = "<td";
static const char TE_TD_NUM_MISS[] = "<td class=\"te-number te-missing\"";
static const char TE_TD_MISS[] = "<td class=\"te-missing\"";
static const char TE_MISS_TAIL[] = " data-missing=\"true\" aria-label=\"missing\"></td>";
static const char TE_TD_GT[] = ">";
static const char TE_TD_END[] = "</td>";

typedef struct {
  char *out;
  SEXP raw;
  size_t used;
  int counting;
  int overflow;
} TeHtml;

typedef struct {
  const char *ptr;
  size_t len;
} TeSpan;

static int te_put(TeHtml *b, const char *s, size_t n) {
  if (b->overflow) return 0;
  if (n == 0) return 1;
  if (b->used > SIZE_MAX - n || b->used + n > (size_t) TE_HTML_MAX) {
    b->overflow = 1;
    return 0;
  }
  if (!b->counting) memcpy(b->out + b->used, s, n);
  b->used += n;
  return 1;
}

static int te_cstr(TeHtml *b, const char *s) {
  return te_put(b, s, strlen(s));
}

static int te_span(TeHtml *b, const TeSpan *span) {
  return te_put(b, span->ptr, span->len);
}

static int te_escape(TeHtml *b, const char *s) {
  const char *start = s;
  for (; *s; s++) {
    const char *rep = NULL;
    size_t rn = 0;
    if (*s == '&') { rep = "&amp;"; rn = 5; }
    else if (*s == '<') { rep = "&lt;"; rn = 4; }
    else if (*s == '>') { rep = "&gt;"; rn = 4; }
    else if (*s == '"') { rep = "&quot;"; rn = 6; }
    if (rep) {
      if (s > start && !te_put(b, start, (size_t) (s - start))) return 0;
      if (!te_put(b, rep, rn)) return 0;
      start = s + 1;
    }
  }
  if (s > start) return te_put(b, start, (size_t) (s - start));
  return 1;
}

static int te_columns(SEXP texts, R_xlen_t *nrow, R_xlen_t *ncol) {
  R_xlen_t j, n, p;
  if (TYPEOF(texts) != VECSXP) return 0;
  p = XLENGTH(texts);
  if (p < 1) return 0;
  if (TYPEOF(VECTOR_ELT(texts, 0)) != STRSXP) return 0;
  n = XLENGTH(VECTOR_ELT(texts, 0));
  for (j = 0; j < p; j++) {
    SEXP col = VECTOR_ELT(texts, j);
    if (TYPEOF(col) != STRSXP || XLENGTH(col) != n) return 0;
  }
  *nrow = n;
  *ncol = p;
  return 1;
}

static void te_pause(TeHtml *b, R_xlen_t row) {
  size_t done;
  if (row == 0 || (row & 65535) != 0) return;
  done = b->used;
  R_CheckUserInterrupt();
  if (!b->counting && b->raw != R_NilValue) b->out = (char *) RAW(b->raw);
  b->used = done;
}

static int te_ascii_or_utf8(SEXP chr, const char **ptr, size_t *len) {
  const char *p;
  size_t n, i;
  cetype_t enc;
  if (chr == NA_STRING) {
    *ptr = "";
    *len = 0;
    return 1;
  }
  enc = Rf_getCharCE(chr);
  p = CHAR(chr);
  n = (size_t) XLENGTH(chr);
  if (enc != CE_UTF8) {
    for (i = 0; i < n; i++) if ((unsigned char) p[i] >= 128) return 0;
  }
  *ptr = p;
  *len = n;
  return 1;
}

static int te_copy_styles(SEXP styles, R_xlen_t ncol, TeSpan *out) {
  R_xlen_t j;
  size_t total = 1;
  char *block, *cursor;
  for (j = 0; j < ncol; j++) {
    const char *p;
    size_t n;
    if (!te_ascii_or_utf8(STRING_ELT(styles, j), &p, &n)) return 0;
    if (total > SIZE_MAX - n - 1) return 0;
    total += n + 1;
    out[j].ptr = p;
    out[j].len = n;
  }
  block = (char *) R_alloc(total, 1);
  cursor = block;
  for (j = 0; j < ncol; j++) {
    if (out[j].len) memcpy(cursor, CHAR(STRING_ELT(styles, j)), out[j].len);
    cursor[out[j].len] = '\0';
    out[j].ptr = cursor;
    cursor += out[j].len + 1;
  }
  return 1;
}

static int te_simple_row(TeHtml *b, SEXP texts, SEXP numeric, const TeSpan *styles, R_xlen_t row, R_xlen_t ncol) {
  R_xlen_t j;
  const int *flags = LOGICAL(numeric);
  if (!te_cstr(b, TE_TR_A)) return 0;
  for (j = 0; j < ncol; j++) {
    SEXP chr = STRING_ELT(VECTOR_ELT(texts, j), row);
    int number = flags[j] == TRUE;
    if (chr == NA_STRING) {
      if (!te_cstr(b, number ? TE_TD_NUM_MISS : TE_TD_MISS)) return 0;
      if (!te_span(b, &styles[j])) return 0;
      if (!te_cstr(b, TE_MISS_TAIL)) return 0;
    } else {
      if (!te_cstr(b, number ? TE_TD_NUM : TE_TD_ANY)) return 0;
      if (!te_span(b, &styles[j])) return 0;
      if (!te_cstr(b, TE_TD_GT)) return 0;
      if (!te_escape(b, Rf_translateCharUTF8(chr))) return 0;
      if (!te_cstr(b, TE_TD_END)) return 0;
    }
  }
  return te_cstr(b, TE_TR_B);
}

static int te_fill_simple(TeHtml *b, SEXP texts, SEXP numeric, const TeSpan *styles, R_xlen_t nrow, R_xlen_t ncol) {
  R_xlen_t i;
  for (i = 0; i < nrow; i++) {
    te_pause(b, i);
    if (!te_simple_row(b, texts, numeric, styles, i, ncol)) return 0;
  }
  return !b->overflow;
}

static int te_join_cell(TeHtml *b, SEXP chr) {
  const char *text;
  size_t n = 0;
  if (chr == NA_STRING) return te_cstr(b, "NA");
  if (Rf_getCharCE(chr) == CE_UTF8) return te_put(b, CHAR(chr), (size_t) XLENGTH(chr));
  if (te_ascii_or_utf8(chr, &text, &n)) return te_put(b, text, n);
  return te_cstr(b, Rf_translateCharUTF8(chr));
}

static int te_join_row(TeHtml *b, SEXP cells, R_xlen_t row, R_xlen_t ncol) {
  R_xlen_t j;
  if (!te_cstr(b, TE_TR_A)) return 0;
  for (j = 0; j < ncol; j++) {
    if (!te_join_cell(b, STRING_ELT(VECTOR_ELT(cells, j), row))) return 0;
  }
  return te_cstr(b, TE_TR_B);
}

static int te_fill_join(TeHtml *b, SEXP cells, R_xlen_t nrow, R_xlen_t ncol) {
  R_xlen_t i;
  for (i = 0; i < nrow; i++) {
    te_pause(b, i);
    if (!te_join_row(b, cells, i, ncol)) return 0;
  }
  return !b->overflow;
}

static SEXP te_string(SEXP raw, size_t n) {
  SEXP ch = PROTECT(Rf_mkCharLenCE((const char *) RAW(raw), (int) n, CE_UTF8));
  SEXP out = Rf_ScalarString(ch);
  UNPROTECT(1);
  return out;
}

SEXP te_html_simple(SEXP texts, SEXP numeric, SEXP styles) {
  TeHtml b;
  TeSpan *spans;
  SEXP raw, out;
  R_xlen_t nrow = 0, ncol = 0;
  size_t need;
  memset(&b, 0, sizeof b);
  b.counting = 1;
  b.raw = R_NilValue;
  if (!te_columns(texts, &nrow, &ncol)) return R_NilValue;
  if (TYPEOF(numeric) != LGLSXP || XLENGTH(numeric) != ncol) return R_NilValue;
  if (TYPEOF(styles) != STRSXP || XLENGTH(styles) != ncol) return R_NilValue;
  spans = (TeSpan *) R_alloc((size_t) ncol, sizeof(TeSpan));
  if (!te_copy_styles(styles, ncol, spans)) return R_NilValue;
  if (!te_fill_simple(&b, texts, numeric, spans, nrow, ncol)) return R_NilValue;
  need = b.used;
  raw = PROTECT(Rf_allocVector(RAWSXP, (R_xlen_t) need));
  memset(&b, 0, sizeof b);
  b.out = (char *) RAW(raw);
  b.raw = raw;
  if (!te_fill_simple(&b, texts, numeric, spans, nrow, ncol) || b.used != need) {
    UNPROTECT(1);
    return R_NilValue;
  }
  out = te_string(raw, need);
  UNPROTECT(1);
  return out;
}

SEXP te_html_join(SEXP cells) {
  TeHtml b;
  SEXP raw, out;
  R_xlen_t nrow = 0, ncol = 0;
  size_t need;
  memset(&b, 0, sizeof b);
  b.counting = 1;
  b.raw = R_NilValue;
  if (!te_columns(cells, &nrow, &ncol)) return R_NilValue;
  if (!te_fill_join(&b, cells, nrow, ncol)) return R_NilValue;
  need = b.used;
  raw = PROTECT(Rf_allocVector(RAWSXP, (R_xlen_t) need));
  memset(&b, 0, sizeof b);
  b.out = (char *) RAW(raw);
  b.raw = raw;
  if (!te_fill_join(&b, cells, nrow, ncol) || b.used != need) {
    UNPROTECT(1);
    return R_NilValue;
  }
  out = te_string(raw, need);
  UNPROTECT(1);
  return out;
}
