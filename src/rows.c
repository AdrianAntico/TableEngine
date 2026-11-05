#define R_NO_REMAP
#include <R.h>
#include <Rinternals.h>
#include <R_ext/Altrep.h>
#include <R_ext/Utils.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* Column-backed rows. Elt builds one typed row. The vectors stay resident. */

static R_altrep_class_t te_rows_class;

#define TE_FIELDS 0
#define TE_KEY 1
#define TE_ID_TYPE 2
#define TE_ID_RAW 3
#define TE_ID_REASON 4
#define TE_TYPES 5
#define TE_RAWS 6
#define TE_REASONS 7
/* Caches live in the payload. Subassignment restores attributes after Set_elt. */
#define TE_COLUMN_FP 8
#define TE_ROW_MARKER 9
#define TE_SLOTS 10

static const char *te_chars(SEXP x) {
  return Rf_translateCharUTF8(x);
}

static SEXP te_chr(const char *text) {
  return Rf_mkCharCE(text, CE_UTF8);
}

static SEXP te_scalar_string(SEXP chars) {
  SEXP out = PROTECT(Rf_allocVector(STRSXP, 1));
  SET_STRING_ELT(out, 0, chars);
  UNPROTECT(1);
  return out;
}

static SEXP te_data1(SEXP x) {
  return R_altrep_data1(x);
}

static R_xlen_t te_rows_length(SEXP x) {
  return XLENGTH(VECTOR_ELT(te_data1(x), TE_ID_TYPE));
}

static int te_has_reason(SEXP reason, R_xlen_t i) {
  return reason != R_NilValue && STRING_ELT(reason, i) != NA_STRING;
}

static SEXP te_cell(SEXP type, SEXP raw, SEXP reason, R_xlen_t i) {
  int with_reason = te_has_reason(reason, i);
  const char *kind = te_chars(STRING_ELT(type, i));
  int raw_null = STRING_ELT(raw, i) == NA_STRING || strcmp(kind, "missing") == 0 || strcmp(kind, "suppressed") == 0;
  SEXP cell = PROTECT(Rf_allocVector(VECSXP, with_reason ? 3 : 2));
  SEXP names = PROTECT(Rf_allocVector(STRSXP, with_reason ? 3 : 2));
  SET_STRING_ELT(names, 0, te_chr("raw"));
  if (raw_null) SET_VECTOR_ELT(cell, 0, R_NilValue);
  else SET_VECTOR_ELT(cell, 0, te_scalar_string(STRING_ELT(raw, i)));
  if (with_reason) {
    SET_STRING_ELT(names, 1, te_chr("reason"));
    SET_VECTOR_ELT(cell, 1, te_scalar_string(STRING_ELT(reason, i)));
    SET_STRING_ELT(names, 2, te_chr("type"));
    SET_VECTOR_ELT(cell, 2, te_scalar_string(STRING_ELT(type, i)));
  } else {
    SET_STRING_ELT(names, 1, te_chr("type"));
    SET_VECTOR_ELT(cell, 1, te_scalar_string(STRING_ELT(type, i)));
  }
  Rf_setAttrib(cell, R_NamesSymbol, names);
  UNPROTECT(2);
  return cell;
}

static SEXP te_rows_elt(SEXP x, R_xlen_t i) {
  SEXP over = R_altrep_data2(x);
  if (over != R_NilValue && VECTOR_ELT(over, i) != R_NilValue) return VECTOR_ELT(over, i);
  SEXP data = te_data1(x);
  SEXP fields = VECTOR_ELT(data, TE_FIELDS);
  R_xlen_t nfield = XLENGTH(fields);
  SEXP values = PROTECT(Rf_allocVector(VECSXP, nfield));
  SEXP value_names = PROTECT(Rf_allocVector(STRSXP, nfield));
  SEXP types = VECTOR_ELT(data, TE_TYPES);
  SEXP raws = VECTOR_ELT(data, TE_RAWS);
  SEXP reasons = VECTOR_ELT(data, TE_REASONS);
  for (R_xlen_t j = 0; j < nfield; j++) {
    SEXP cell = PROTECT(te_cell(VECTOR_ELT(types, j), VECTOR_ELT(raws, j), VECTOR_ELT(reasons, j), i));
    SET_STRING_ELT(value_names, j, STRING_ELT(fields, j));
    SET_VECTOR_ELT(values, j, cell);
    UNPROTECT(1);
  }
  Rf_setAttrib(values, R_NamesSymbol, value_names);
  SEXP row = PROTECT(Rf_allocVector(VECSXP, 2));
  SEXP row_names = PROTECT(Rf_allocVector(STRSXP, 2));
  SET_STRING_ELT(row_names, 0, te_chr("id"));
  SET_STRING_ELT(row_names, 1, te_chr("values"));
  {
    SEXP ident = PROTECT(te_cell(VECTOR_ELT(data, TE_ID_TYPE), VECTOR_ELT(data, TE_ID_RAW), VECTOR_ELT(data, TE_ID_REASON), i));
    SET_VECTOR_ELT(row, 0, ident);
    UNPROTECT(1);
  }
  SET_VECTOR_ELT(row, 1, values);
  Rf_setAttrib(row, R_NamesSymbol, row_names);
  UNPROTECT(4);
  return row;
}

static SEXP te_named(SEXP list, const char *name) {
  SEXP names;
  R_xlen_t i;
  if (TYPEOF(list) != VECSXP) return R_NilValue;
  names = Rf_getAttrib(list, R_NamesSymbol);
  if (names == R_NilValue) return R_NilValue;
  for (i = 0; i < XLENGTH(list); i++) {
    if (strcmp(te_chars(STRING_ELT(names, i)), name) == 0) return VECTOR_ELT(list, i);
  }
  return R_NilValue;
}

static int te_one_string(SEXP value, SEXP *out) {
  if (value == R_NilValue) {
    *out = NA_STRING;
    return 1;
  }
  if (TYPEOF(value) == STRSXP && XLENGTH(value) == 1 && STRING_ELT(value, 0) != NA_STRING) {
    *out = STRING_ELT(value, 0);
    return 1;
  }
  return 0;
}

static SEXP te_writable(SEXP x, SEXP data, int slot) {
  SEXP vec = VECTOR_ELT(data, slot);
  if (MAYBE_REFERENCED(vec)) {
    vec = Rf_duplicate(vec);
    SET_VECTOR_ELT(data, slot, vec);
  }
  return vec;
}

static void te_clear_column_fp(SEXP x) {
  SEXP data = te_data1(x);
  if (XLENGTH(data) > TE_COLUMN_FP) SET_VECTOR_ELT(data, TE_COLUMN_FP, R_NilValue);
  if (XLENGTH(data) > TE_ROW_MARKER) SET_VECTOR_ELT(data, TE_ROW_MARKER, R_NilValue);
}

static void te_mark_dirty(SEXP x) {
  Rf_setAttrib(x, Rf_install("te_rows_dirty"), Rf_ScalarLogical(1));
  te_clear_column_fp(x);
}

static void te_write_cell(SEXP type_vec, SEXP raw_vec, SEXP reason_vec, R_xlen_t i, SEXP cell) {
  SEXP type = te_named(cell, "type");
  SEXP raw = te_named(cell, "raw");
  SEXP reason = te_named(cell, "reason");
  SEXP type_ch, raw_ch, reason_ch;
  if (!te_one_string(type, &type_ch) || type_ch == NA_STRING) Rf_error("SCHEMA cell");
  if (!te_one_string(raw, &raw_ch)) Rf_error("SCHEMA cell");
  if (reason == R_NilValue) reason_ch = NA_STRING;
  else if (!te_one_string(reason, &reason_ch) || reason_ch == NA_STRING) Rf_error("SCHEMA cell");
  SET_STRING_ELT(type_vec, i, type_ch);
  SET_STRING_ELT(raw_vec, i, raw_ch);
  SET_STRING_ELT(reason_vec, i, reason_ch);
}

static void te_rows_set_elt_real(SEXP x, R_xlen_t i, SEXP row) {
  SEXP data, values, fields, id_cell, types, raws, reasons;
  R_xlen_t j, nfield;
  data = te_data1(x);
  if (MAYBE_REFERENCED(data)) {
    data = Rf_duplicate(data);
    R_set_altrep_data1(x, data);
  }
  id_cell = te_named(row, "id");
  values = te_named(row, "values");
  fields = VECTOR_ELT(data, TE_FIELDS);
  nfield = XLENGTH(fields);
  if (TYPEOF(row) != VECSXP || id_cell == R_NilValue || TYPEOF(values) != VECSXP) {
    SEXP over = R_altrep_data2(x);
    R_xlen_t n = te_rows_length(x);
    if (over == R_NilValue || MAYBE_REFERENCED(over)) {
      SEXP fresh = PROTECT(Rf_allocVector(VECSXP, n));
      if (over != R_NilValue) {
        for (j = 0; j < n; j++) SET_VECTOR_ELT(fresh, j, VECTOR_ELT(over, j));
      }
      R_set_altrep_data2(x, fresh);
      over = fresh;
      UNPROTECT(1);
    }
    SET_VECTOR_ELT(over, i, row);
    te_mark_dirty(x);
    return;
  }
  types = VECTOR_ELT(data, TE_TYPES);
  raws = VECTOR_ELT(data, TE_RAWS);
  reasons = VECTOR_ELT(data, TE_REASONS);
  if (MAYBE_REFERENCED(types)) { types = Rf_duplicate(types); SET_VECTOR_ELT(data, TE_TYPES, types); }
  if (MAYBE_REFERENCED(raws)) { raws = Rf_duplicate(raws); SET_VECTOR_ELT(data, TE_RAWS, raws); }
  if (MAYBE_REFERENCED(reasons)) { reasons = Rf_duplicate(reasons); SET_VECTOR_ELT(data, TE_REASONS, reasons); }
  te_write_cell(te_writable(x, data, TE_ID_TYPE), te_writable(x, data, TE_ID_RAW), te_writable(x, data, TE_ID_REASON), i, id_cell);
  for (j = 0; j < nfield; j++) {
    SEXP cell = te_named(values, te_chars(STRING_ELT(fields, j)));
    SEXP type_vec, raw_vec, reason_vec;
    if (cell == R_NilValue) Rf_error("ROW_IDENTITY");
    type_vec = VECTOR_ELT(types, j);
    raw_vec = VECTOR_ELT(raws, j);
    reason_vec = VECTOR_ELT(reasons, j);
    if (MAYBE_REFERENCED(type_vec)) { type_vec = Rf_duplicate(type_vec); SET_VECTOR_ELT(types, j, type_vec); }
    if (MAYBE_REFERENCED(raw_vec)) { raw_vec = Rf_duplicate(raw_vec); SET_VECTOR_ELT(raws, j, raw_vec); }
    if (MAYBE_REFERENCED(reason_vec)) { reason_vec = Rf_duplicate(reason_vec); SET_VECTOR_ELT(reasons, j, reason_vec); }
    te_write_cell(type_vec, raw_vec, reason_vec, i, cell);
  }
  {
    SEXP over = R_altrep_data2(x);
    if (over != R_NilValue) SET_VECTOR_ELT(over, i, R_NilValue);
  }
  te_mark_dirty(x);
}

static SEXP te_rows_duplicate(SEXP x, Rboolean deep) {
  SEXP d1 = PROTECT(Rf_duplicate(te_data1(x)));
  SEXP d2 = R_altrep_data2(x) == R_NilValue ? R_NilValue : PROTECT(Rf_duplicate(R_altrep_data2(x)));
  SEXP out = PROTECT(R_new_altrep(te_rows_class, d1, d2));
  (void) deep;
  DUPLICATE_ATTRIB(out, x);
  UNPROTECT(d2 == R_NilValue ? 2 : 3);
  return out;
}

SEXP te_rows_copy(SEXP rows) {
  if (!R_altrep_inherits(rows, te_rows_class)) Rf_error("SCHEMA: row");
  return te_rows_duplicate(rows, TRUE);
}

static SEXP te_rows_state(SEXP x) {
  SEXP state = PROTECT(Rf_allocVector(VECSXP, 2));
  SET_VECTOR_ELT(state, 0, te_data1(x));
  SET_VECTOR_ELT(state, 1, R_altrep_data2(x));
  UNPROTECT(1);
  return state;
}

static SEXP te_rows_unserialize(SEXP class, SEXP state) {
  if (TYPEOF(state) != VECSXP || XLENGTH(state) != 2) Rf_error("te_rows state");
  return R_new_altrep(te_rows_class, VECTOR_ELT(state, 0), VECTOR_ELT(state, 1));
}

static SEXP te_rows_extract(SEXP x, SEXP indx, SEXP call) {
  R_xlen_t n, i;
  SEXP out;
  if (TYPEOF(indx) == REALSXP) {
    SEXP conv = PROTECT(Rf_allocVector(INTSXP, XLENGTH(indx)));
    for (i = 0; i < XLENGTH(indx); i++) {
      double v = REAL(indx)[i];
      INTEGER(conv)[i] = (R_FINITE(v) && v <= INT_MAX && v >= INT_MIN) ? (int) v : NA_INTEGER;
    }
    out = te_rows_extract(x, conv, call);
    UNPROTECT(1);
    return out;
  }
  if (TYPEOF(indx) != INTSXP) return NULL;
  n = XLENGTH(indx);
  out = PROTECT(Rf_allocVector(VECSXP, n));
  for (i = 0; i < n; i++) {
    int at = INTEGER(indx)[i];
    if (at == NA_INTEGER || at <= 0 || (R_xlen_t) at > te_rows_length(x)) SET_VECTOR_ELT(out, i, R_NilValue);
    else {
      SEXP elt = PROTECT(te_rows_elt(x, (R_xlen_t) at - 1));
      SET_VECTOR_ELT(out, i, elt);
      UNPROTECT(1);
    }
  }
  UNPROTECT(1);
  return out;
}

static SEXP te_na_strings(R_xlen_t n) {
  SEXP out = PROTECT(Rf_allocVector(STRSXP, n));
  R_xlen_t i;
  for (i = 0; i < n; i++) SET_STRING_ELT(out, i, NA_STRING);
  UNPROTECT(1);
  return out;
}

static SEXP te_new_rows(SEXP key, SEXP fields, SEXP id_type, SEXP id_raw, SEXP types, SEXP raws) {
  R_xlen_t n = XLENGTH(id_type);
  R_xlen_t nfield = XLENGTH(fields);
  R_xlen_t j;
  SEXP data = PROTECT(Rf_allocVector(VECSXP, TE_SLOTS));
  SEXP reasons = PROTECT(Rf_allocVector(VECSXP, nfield));
  if (TYPEOF(key) != STRSXP || XLENGTH(key) != 1) Rf_error("KEY_REQUIRED");
  if (TYPEOF(fields) != STRSXP || TYPEOF(types) != VECSXP || TYPEOF(raws) != VECSXP) Rf_error("SCHEMA: row");
  if (XLENGTH(types) != nfield || XLENGTH(raws) != nfield || XLENGTH(id_raw) != n) Rf_error("SCHEMA: row");
  for (j = 0; j < nfield; j++) {
    if (TYPEOF(VECTOR_ELT(types, j)) != STRSXP || XLENGTH(VECTOR_ELT(types, j)) != n) Rf_error("SCHEMA: row");
    if (TYPEOF(VECTOR_ELT(raws, j)) != STRSXP || XLENGTH(VECTOR_ELT(raws, j)) != n) Rf_error("SCHEMA: row");
    SET_VECTOR_ELT(reasons, j, te_na_strings(n));
  }
  SET_VECTOR_ELT(data, TE_FIELDS, fields);
  SET_VECTOR_ELT(data, TE_KEY, key);
  SET_VECTOR_ELT(data, TE_ID_TYPE, id_type);
  SET_VECTOR_ELT(data, TE_ID_RAW, id_raw);
  SET_VECTOR_ELT(data, TE_ID_REASON, te_na_strings(n));
  SET_VECTOR_ELT(data, TE_TYPES, types);
  SET_VECTOR_ELT(data, TE_RAWS, raws);
  SET_VECTOR_ELT(data, TE_REASONS, reasons);
  SET_VECTOR_ELT(data, TE_COLUMN_FP, R_NilValue);
  SET_VECTOR_ELT(data, TE_ROW_MARKER, R_NilValue);
  SEXP out = PROTECT(R_new_altrep(te_rows_class, data, R_NilValue));
  UNPROTECT(3);
  return out;
}

SEXP te_rows_create(SEXP key, SEXP fields, SEXP id_type, SEXP id_raw, SEXP types, SEXP raws) {
  return te_new_rows(key, fields, id_type, id_raw, types, raws);
}

SEXP te_rows_is(SEXP rows) {
  return Rf_ScalarLogical(R_altrep_inherits(rows, te_rows_class));
}

SEXP te_rows_set_key(SEXP rows, SEXP key) {
  SEXP data;
  if (!R_altrep_inherits(rows, te_rows_class)) Rf_error("SCHEMA: row");
  if (TYPEOF(key) != STRSXP || XLENGTH(key) != 1 || STRING_ELT(key, 0) == NA_STRING) Rf_error("KEY_REQUIRED");
  data = te_data1(rows);
  if (MAYBE_REFERENCED(data)) {
    data = Rf_duplicate(data);
    R_set_altrep_data1(rows, data);
  }
  SET_VECTOR_ELT(data, TE_KEY, key);
  te_clear_column_fp(rows);
  return rows;
}

static SEXP te_cache_get(SEXP rows, int slot) {
  SEXP data, fp;
  if (!R_altrep_inherits(rows, te_rows_class)) Rf_error("SCHEMA: row");
  data = te_data1(rows);
  if (XLENGTH(data) <= slot) return R_NilValue;
  fp = VECTOR_ELT(data, slot);
  if (TYPEOF(fp) != STRSXP || XLENGTH(fp) != 1 || STRING_ELT(fp, 0) == NA_STRING) return R_NilValue;
  return fp;
}

static SEXP te_cache_set(SEXP rows, int slot, SEXP fp) {
  SEXP data;
  if (!R_altrep_inherits(rows, te_rows_class)) Rf_error("SCHEMA: row");
  if (TYPEOF(fp) != STRSXP || XLENGTH(fp) != 1 || STRING_ELT(fp, 0) == NA_STRING) Rf_error("SCHEMA: row");
  data = te_data1(rows);
  if (XLENGTH(data) <= slot) Rf_error("SCHEMA: row");
  SET_VECTOR_ELT(data, slot, fp);
  return rows;
}

SEXP te_rows_column_fp(SEXP rows) {
  return te_cache_get(rows, TE_COLUMN_FP);
}

SEXP te_rows_set_column_fp(SEXP rows, SEXP fp) {
  return te_cache_set(rows, TE_COLUMN_FP, fp);
}

SEXP te_rows_marker(SEXP rows) {
  return te_cache_get(rows, TE_ROW_MARKER);
}

SEXP te_rows_set_marker(SEXP rows, SEXP marker) {
  return te_cache_set(rows, TE_ROW_MARKER, marker);
}

SEXP te_rows_set_cache(SEXP rows, SEXP payload, SEXP fp) {
  if (!R_altrep_inherits(rows, te_rows_class)) Rf_error("SCHEMA: row");
  Rf_setAttrib(rows, Rf_install("te_rows_json"), payload);
  Rf_setAttrib(rows, Rf_install("te_row_fp"), fp);
  Rf_setAttrib(rows, Rf_install("te_rows_dirty"), Rf_ScalarLogical(0));
  return rows;
}

SEXP te_rows_vectors(SEXP rows) {
  SEXP data, out, names, types, raws, reasons, fields, type_out, raw_out, reason_out;
  R_xlen_t j, nfield;
  if (!R_altrep_inherits(rows, te_rows_class)) Rf_error("SCHEMA: row");
  data = te_data1(rows);
  fields = VECTOR_ELT(data, TE_FIELDS);
  nfield = XLENGTH(fields);
  out = PROTECT(Rf_allocVector(VECSXP, 10));
  names = PROTECT(Rf_allocVector(STRSXP, 10));
  type_out = PROTECT(Rf_allocVector(VECSXP, nfield));
  raw_out = PROTECT(Rf_allocVector(VECSXP, nfield));
  reason_out = PROTECT(Rf_allocVector(VECSXP, nfield));
  types = VECTOR_ELT(data, TE_TYPES);
  raws = VECTOR_ELT(data, TE_RAWS);
  reasons = VECTOR_ELT(data, TE_REASONS);
  for (j = 0; j < nfield; j++) {
    SET_VECTOR_ELT(type_out, j, VECTOR_ELT(types, j));
    SET_VECTOR_ELT(raw_out, j, VECTOR_ELT(raws, j));
    SET_VECTOR_ELT(reason_out, j, VECTOR_ELT(reasons, j));
  }
  Rf_setAttrib(type_out, R_NamesSymbol, fields);
  Rf_setAttrib(raw_out, R_NamesSymbol, fields);
  Rf_setAttrib(reason_out, R_NamesSymbol, fields);
  SET_VECTOR_ELT(out, 0, VECTOR_ELT(data, TE_KEY));
  SET_VECTOR_ELT(out, 1, fields);
  SET_VECTOR_ELT(out, 2, VECTOR_ELT(data, TE_ID_TYPE));
  SET_VECTOR_ELT(out, 3, VECTOR_ELT(data, TE_ID_RAW));
  SET_VECTOR_ELT(out, 4, VECTOR_ELT(data, TE_ID_REASON));
  SET_VECTOR_ELT(out, 5, type_out);
  SET_VECTOR_ELT(out, 6, raw_out);
  SET_VECTOR_ELT(out, 7, reason_out);
  SET_VECTOR_ELT(out, 8, Rf_ScalarInteger((int) te_rows_length(rows)));
  {
    SEXP over = R_altrep_data2(rows);
    int any_over = 0;
    if (over != R_NilValue) {
      for (j = 0; j < XLENGTH(over); j++) {
        if (VECTOR_ELT(over, j) != R_NilValue) { any_over = 1; break; }
      }
    }
    SET_VECTOR_ELT(out, 9, Rf_ScalarLogical(any_over));
  }
  {
    const char *labels[] = {"key", "fields", "id_type", "id_raw", "id_reason", "types", "raws", "reasons", "n", "overrides"};
    for (j = 0; j < 10; j++) SET_STRING_ELT(names, j, te_chr(labels[j]));
  }
  Rf_setAttrib(out, R_NamesSymbol, names);
  UNPROTECT(5);
  return out;
}

SEXP te_rows_subset(SEXP rows, SEXP index) {
  SEXP data, fields, types, raws, reasons, id_type, id_raw, id_reason;
  SEXP new_types, new_raws, new_reasons, new_id_type, new_id_raw, new_id_reason;
  R_xlen_t n, j, k, nfield;
  if (!R_altrep_inherits(rows, te_rows_class) || TYPEOF(index) != INTSXP) Rf_error("SCHEMA: row");
  data = te_data1(rows);
  n = XLENGTH(index);
  nfield = XLENGTH(VECTOR_ELT(data, TE_FIELDS));
  fields = VECTOR_ELT(data, TE_FIELDS);
  types = VECTOR_ELT(data, TE_TYPES);
  raws = VECTOR_ELT(data, TE_RAWS);
  reasons = VECTOR_ELT(data, TE_REASONS);
  new_types = PROTECT(Rf_allocVector(VECSXP, nfield));
  new_raws = PROTECT(Rf_allocVector(VECSXP, nfield));
  new_reasons = PROTECT(Rf_allocVector(VECSXP, nfield));
  new_id_type = PROTECT(Rf_allocVector(STRSXP, n));
  new_id_raw = PROTECT(Rf_allocVector(STRSXP, n));
  new_id_reason = PROTECT(Rf_allocVector(STRSXP, n));
  id_type = VECTOR_ELT(data, TE_ID_TYPE);
  id_raw = VECTOR_ELT(data, TE_ID_RAW);
  id_reason = VECTOR_ELT(data, TE_ID_REASON);
  for (k = 0; k < n; k++) {
    int at = INTEGER(index)[k];
    if (at == NA_INTEGER || at <= 0 || (R_xlen_t) at > XLENGTH(id_type)) Rf_error("ROW_IDENTITY");
    SET_STRING_ELT(new_id_type, k, STRING_ELT(id_type, at - 1));
    SET_STRING_ELT(new_id_raw, k, STRING_ELT(id_raw, at - 1));
    SET_STRING_ELT(new_id_reason, k, STRING_ELT(id_reason, at - 1));
  }
  for (j = 0; j < nfield; j++) {
    SEXP type_vec = PROTECT(Rf_allocVector(STRSXP, n));
    SEXP raw_vec = PROTECT(Rf_allocVector(STRSXP, n));
    SEXP reason_vec = PROTECT(Rf_allocVector(STRSXP, n));
    for (k = 0; k < n; k++) {
      int at = INTEGER(index)[k];
      SET_STRING_ELT(type_vec, k, STRING_ELT(VECTOR_ELT(types, j), at - 1));
      SET_STRING_ELT(raw_vec, k, STRING_ELT(VECTOR_ELT(raws, j), at - 1));
      SET_STRING_ELT(reason_vec, k, STRING_ELT(VECTOR_ELT(reasons, j), at - 1));
    }
    SET_VECTOR_ELT(new_types, j, type_vec);
    SET_VECTOR_ELT(new_raws, j, raw_vec);
    SET_VECTOR_ELT(new_reasons, j, reason_vec);
    UNPROTECT(3);
  }
  {
    SEXP created = te_new_rows(VECTOR_ELT(data, TE_KEY), fields, new_id_type, new_id_raw, new_types, new_raws);
    SEXP created_data = te_data1(created);
    SET_VECTOR_ELT(created_data, TE_REASONS, new_reasons);
    SET_VECTOR_ELT(created_data, TE_ID_REASON, new_id_reason);
    UNPROTECT(6);
    return created;
  }
}

/* Same acceptance rules as the resident cell checker. A fault code is the
   earliest check that any cell fails. "columnar shape" asks R to walk rows. */

static int te_allowed_kind(const char *k) {
  return strcmp(k, "missing") == 0 || strcmp(k, "string") == 0 || strcmp(k, "integer") == 0 ||
    strcmp(k, "decimal") == 0 || strcmp(k, "number") == 0 || strcmp(k, "boolean") == 0 ||
    strcmp(k, "suppressed") == 0;
}

static int te_integer_text(const char *s) {
  if (*s == '-') s++;
  if (*s == '0') return s[1] == '\0';
  if (*s < '1' || *s > '9') return 0;
  s++;
  while (*s >= '0' && *s <= '9') s++;
  return *s == '\0';
}

static int te_number_text(const char *s) {
  if (*s == '+' || *s == '-') s++;
  if (*s == '.') {
    s++;
    if (*s < '0' || *s > '9') return 0;
    while (*s >= '0' && *s <= '9') s++;
  } else if (*s >= '0' && *s <= '9') {
    while (*s >= '0' && *s <= '9') s++;
    if (*s == '.') {
      s++;
      while (*s >= '0' && *s <= '9') s++;
    }
  } else return 0;
  if (*s == 'e' || *s == 'E') {
    s++;
    if (*s == '+' || *s == '-') s++;
    if (*s < '0' || *s > '9') return 0;
    while (*s >= '0' && *s <= '9') s++;
  }
  return *s == '\0';
}

static const char *te_stable_text(SEXP s) {
  if (s == NA_STRING) return NULL;
  if (Rf_getCharCE(s) == CE_UTF8) return CHAR(s);
  {
    const char *p = CHAR(s);
    while (*p) {
      if ((unsigned char) *p > 127) return Rf_translateCharUTF8(s);
      p++;
    }
  }
  return CHAR(s);
}

static int te_same_text(SEXP a, SEXP b) {
  const char *left, *right;
  char *owned;
  size_t n;
  if (a == b) return 1;
  if (a == NA_STRING || b == NA_STRING) return 0;
  if (Rf_getCharCE(a) == Rf_getCharCE(b)) return strcmp(CHAR(a), CHAR(b)) == 0;
  left = te_stable_text(a);
  if (left == NULL) return 0;
  n = strlen(left);
  owned = (char *) R_alloc(n + 1, 1);
  memcpy(owned, left, n + 1);
  right = te_stable_text(b);
  return right != NULL && strcmp(owned, right) == 0;
}

static uint64_t te_fnv(const char *s) {
  uint64_t h = 14695981039346656037ULL;
  if (s == NULL) return h;
  while (*s) {
    h ^= (unsigned char) *s++;
    h *= 1099511628211ULL;
  }
  return h;
}

static uint64_t te_hash_text(SEXP s) {
  if (s == NA_STRING) return 0x9e3779b97f4a7c15ULL;
  return te_fnv(te_stable_text(s));
}

/* Identity tokens match .ti_make_tokens: a missing raw or reason is "". */
static const char *te_token_text(SEXP s) {
  if (s == NA_STRING) return "";
  return te_stable_text(s);
}

static int te_same_token(SEXP a, SEXP b) {
  const char *left, *right;
  char *owned;
  size_t n;
  if (a == b) return 1;
  if (a != NA_STRING && b != NA_STRING && Rf_getCharCE(a) == Rf_getCharCE(b))
    return strcmp(CHAR(a), CHAR(b)) == 0;
  left = te_token_text(a);
  if (left == NULL) return 0;
  n = strlen(left);
  owned = (char *) R_alloc(n + 1, 1);
  memcpy(owned, left, n + 1);
  right = te_token_text(b);
  return right != NULL && strcmp(owned, right) == 0;
}

static uint64_t te_hash_token(SEXP s) {
  if (s == NA_STRING) return te_fnv("");
  return te_fnv(te_stable_text(s));
}

static int te_cell_fault(SEXP type, SEXP raw, SEXP reason, R_xlen_t i) {
  SEXP type_ch = STRING_ELT(type, i);
  const char *kind_text;
  char kind[16];
  int raw_null, reason_null, missing, suppressed;
  size_t n;
  if (type_ch == NA_STRING) return 1;
  kind_text = te_stable_text(type_ch);
  n = strlen(kind_text);
  if (n == 0 || n >= sizeof kind || !te_allowed_kind(kind_text)) return 1;
  memcpy(kind, kind_text, n + 1);
  raw_null = STRING_ELT(raw, i) == NA_STRING;
  reason_null = STRING_ELT(reason, i) == NA_STRING;
  missing = strcmp(kind, "missing") == 0;
  suppressed = strcmp(kind, "suppressed") == 0;
  if (missing && !raw_null) return 2;
  if (suppressed) {
    const char *rs = reason_null ? "" : te_stable_text(STRING_ELT(reason, i));
    if (!raw_null || reason_null || rs == NULL || rs[0] == '\0') return 3;
  }
  if (!missing && !suppressed && !reason_null) return 4;
  if (missing && !reason_null) return 5;
  if (!missing && !suppressed && raw_null) return 6;
  if (strcmp(kind, "integer") == 0 && (raw_null || !te_integer_text(te_stable_text(STRING_ELT(raw, i))))) return 7;
  if ((strcmp(kind, "decimal") == 0 || strcmp(kind, "number") == 0) &&
      (raw_null || !te_number_text(te_stable_text(STRING_ELT(raw, i))))) return 8;
  if (strcmp(kind, "number") == 0) {
    char *end = NULL;
    double value = R_strtod(te_stable_text(STRING_ELT(raw, i)), &end);
    if (!R_FINITE(value)) return 9;
  }
  if (strcmp(kind, "boolean") == 0) {
    const char *rs = raw_null ? "" : te_stable_text(STRING_ELT(raw, i));
    if (raw_null || (strcmp(rs, "true") != 0 && strcmp(rs, "false") != 0)) return 10;
  }
  return 0;
}

static const char *te_fault_code(int fault) {
  switch (fault) {
    case 1: return "SCHEMA cell";
    case 2: return "MISSING_RAW";
    case 3: return "SUPPRESSION_CONTRACT";
    case 4: return "UNEXPECTED_REASON";
    case 5: return "UNEXPECTED_REASON";
    case 6: return "RAW_TEXT_REQUIRED";
    case 7: return "INTEGER_RAW";
    case 8: return "NUMBER_RAW";
    case 9: return "NUMBER_RAW";
    case 10: return "BOOLEAN_RAW";
    default: return "SCHEMA cell";
  }
}

static int te_column_fault(SEXP type, SEXP raw, SEXP reason, R_xlen_t n) {
  int worst = 0;
  R_xlen_t i;
  if (TYPEOF(type) != STRSXP || TYPEOF(raw) != STRSXP || TYPEOF(reason) != STRSXP) return 1;
  if (XLENGTH(type) != n || XLENGTH(raw) != n || XLENGTH(reason) != n) return 1;
  for (i = 0; i < n; i++) {
    int fault = te_cell_fault(type, raw, reason, i);
    if (fault != 0 && (worst == 0 || fault < worst)) worst = fault;
  }
  return worst;
}

static int te_field_at(SEXP fields, SEXP name, R_xlen_t *out) {
  R_xlen_t j;
  for (j = 0; j < XLENGTH(fields); j++) {
    if (te_same_text(STRING_ELT(fields, j), name)) {
      *out = j;
      return 1;
    }
  }
  return 0;
}

SEXP te_rows_audit(SEXP rows, SEXP key, SEXP fields) {
  SEXP data, store_fields, over, slots, types, raws, reasons;
  SEXP id_type, id_raw, id_reason, key_type, key_raw, key_reason;
  R_xlen_t n, nfield, i, j, slot_n, mask, key_at;
  int *table;
  int worst = 0;
  if (!R_altrep_inherits(rows, te_rows_class)) Rf_error("columnar shape");
  if (TYPEOF(key) != STRSXP || XLENGTH(key) != 1 || STRING_ELT(key, 0) == NA_STRING) Rf_error("ROW_IDENTITY");
  if (TYPEOF(fields) != STRSXP) Rf_error("columnar shape");
  data = te_data1(rows);
  over = R_altrep_data2(rows);
  if (over != R_NilValue) {
    for (j = 0; j < XLENGTH(over); j++) {
      if (VECTOR_ELT(over, j) != R_NilValue) Rf_error("columnar shape");
    }
  }
  store_fields = VECTOR_ELT(data, TE_FIELDS);
  n = XLENGTH(VECTOR_ELT(data, TE_ID_TYPE));
  if (n > 2147483647) Rf_error("columnar shape");
  for (j = 0; j < XLENGTH(fields); j++) {
    R_xlen_t ignore;
    if (STRING_ELT(fields, j) == NA_STRING || !te_field_at(store_fields, STRING_ELT(fields, j), &ignore)) Rf_error("columnar shape");
  }
  {
    R_xlen_t ignore;
    if (!te_field_at(fields, STRING_ELT(key, 0), &ignore)) Rf_error("ROW_IDENTITY");
  }
  id_type = VECTOR_ELT(data, TE_ID_TYPE);
  id_raw = VECTOR_ELT(data, TE_ID_RAW);
  id_reason = VECTOR_ELT(data, TE_ID_REASON);
  for (i = 0; i < n; i++) {
    const char *kind = STRING_ELT(id_type, i) == NA_STRING ? NULL : te_stable_text(STRING_ELT(id_type, i));
    if (kind != NULL && (strcmp(kind, "missing") == 0 || strcmp(kind, "suppressed") == 0)) Rf_error("ROW_IDENTITY");
  }
  if (!te_field_at(store_fields, STRING_ELT(key, 0), &key_at)) Rf_error("ROW_IDENTITY");
  types = VECTOR_ELT(data, TE_TYPES);
  raws = VECTOR_ELT(data, TE_RAWS);
  reasons = VECTOR_ELT(data, TE_REASONS);
  key_type = VECTOR_ELT(types, key_at);
  key_raw = VECTOR_ELT(raws, key_at);
  key_reason = VECTOR_ELT(reasons, key_at);
  slot_n = 1;
  while (slot_n < n * 2) slot_n <<= 1;
  slots = PROTECT(Rf_allocVector(INTSXP, slot_n));
  table = INTEGER(slots);
  memset(table, 0, sizeof(int) * (size_t) slot_n);
  mask = slot_n - 1;
  for (i = 0; i < n; i++) {
    uint64_t h = te_hash_text(STRING_ELT(id_type, i));
    R_xlen_t slot;
    h ^= te_hash_token(STRING_ELT(id_raw, i)) + 0x9e3779b97f4a7c15ULL + (h << 6) + (h >> 2);
    h ^= te_hash_token(STRING_ELT(id_reason, i)) + 0x9e3779b97f4a7c15ULL + (h << 6) + (h >> 2);
    if (!te_same_text(STRING_ELT(id_type, i), STRING_ELT(key_type, i)) ||
        !te_same_token(STRING_ELT(id_raw, i), STRING_ELT(key_raw, i)) ||
        !te_same_token(STRING_ELT(id_reason, i), STRING_ELT(key_reason, i))) {
      UNPROTECT(1);
      Rf_error("ROW_IDENTITY");
    }
    slot = (R_xlen_t) (h & mask);
    for (;;) {
      int found = table[slot];
      if (found == 0) {
        table[slot] = (int) i + 1;
        break;
      }
      if (te_same_text(STRING_ELT(id_type, i), STRING_ELT(id_type, found - 1)) &&
          te_same_token(STRING_ELT(id_raw, i), STRING_ELT(id_raw, found - 1)) &&
          te_same_token(STRING_ELT(id_reason, i), STRING_ELT(id_reason, found - 1))) {
        UNPROTECT(1);
        Rf_error("ROW_IDENTITY");
      }
      slot = (slot + 1) & mask;
    }
  }
  UNPROTECT(1);
  worst = te_column_fault(id_type, id_raw, id_reason, n);
  if (worst != 0) Rf_error("%s", te_fault_code(worst));
  nfield = XLENGTH(fields);
  for (j = 0; j < nfield; j++) {
    R_xlen_t at = 0;
    int fault;
    if (!te_field_at(store_fields, STRING_ELT(fields, j), &at)) Rf_error("columnar shape");
    fault = te_column_fault(VECTOR_ELT(types, at), VECTOR_ELT(raws, at), VECTOR_ELT(reasons, at), n);
    if (fault != 0) Rf_error("%s", te_fault_code(fault));
  }
  return R_NilValue;
}

void te_rows_init(DllInfo *dll) {
  te_rows_class = R_make_altlist_class("te_rows", "TableEngine", dll);
  R_set_altrep_Length_method(te_rows_class, te_rows_length);
  R_set_altlist_Elt_method(te_rows_class, te_rows_elt);
  R_set_altlist_Set_elt_method(te_rows_class, te_rows_set_elt_real);
  R_set_altrep_Duplicate_method(te_rows_class, te_rows_duplicate);
  R_set_altrep_Serialized_state_method(te_rows_class, te_rows_state);
  R_set_altrep_Unserialize_method(te_rows_class, te_rows_unserialize);
  R_set_altvec_Extract_subset_method(te_rows_class, te_rows_extract);
}

/* JSON row-array extractor. Uniform source rows become column stores.
   Anything else stays in the text for jsonlite. */

static int te_skip_ws(const unsigned char *s, size_t n, size_t *i) {
  while (*i < n) {
    unsigned char c = s[*i];
    if (c == ' ' || c == '\n' || c == '\r' || c == '\t') (*i)++;
    else break;
  }
  return *i < n;
}

/* Encoder and extractor scratch share one malloc pool. te_guard drains it
   when the .Call returns and when Rf_error longjmps. Early te_xfree calls
   only drop a buffer before the next scan step. */

#define TE_MAGIC 0x54456E6753616665ULL

typedef struct TePool TePool;

typedef struct TeBlk {
  uint64_t magic;
  struct TeBlk *prev;
  struct TeBlk *next;
  TePool *pool;
  size_t bytes;
  size_t pad;
} TeBlk;

struct TePool {
  TeBlk *head;
  TePool *outer;
};

static TePool *te_current = NULL;
static size_t te_live_blocks = 0;
static size_t te_live_bytes = 0;
static int te_unwinding = 0;

static void te_xfree(void *p) {
  TeBlk *h;
  TePool *pool;
  if (!p) return;
  h = ((TeBlk *) p) - 1;
  if (h->magic != TE_MAGIC) {
    if (te_unwinding) return;
    Rf_error("native balance");
  }
  pool = h->pool;
  if (h->prev) h->prev->next = h->next;
  else if (pool) pool->head = h->next;
  if (h->next) h->next->prev = h->prev;
  h->magic = 0;
  te_live_blocks--;
  te_live_bytes -= h->bytes;
  free(h);
}

static int te_alloc_budget = -1;

static int te_take_alloc(void) {
  if (te_alloc_budget < 0) return 1;
  if (te_alloc_budget == 0) return 0;
  te_alloc_budget--;
  return 1;
}

static void *te_xalloc(size_t bytes) {
  TeBlk *h;
  if (!te_current || bytes > SIZE_MAX - sizeof(TeBlk)) return NULL;
  if (!te_take_alloc()) return NULL;
  h = (TeBlk *) malloc(sizeof(TeBlk) + bytes);
  if (!h) return NULL;
  h->magic = TE_MAGIC;
  h->prev = NULL;
  h->next = te_current->head;
  h->pool = te_current;
  h->bytes = bytes;
  h->pad = 0;
  if (te_current->head) te_current->head->prev = h;
  te_current->head = h;
  te_live_blocks++;
  te_live_bytes += bytes;
  return (void *) (h + 1);
}

static void *te_xrealloc(void *p, size_t bytes) {
  TeBlk *h, *g;
  size_t old;
  if (!p) return te_xalloc(bytes);
  if (bytes > SIZE_MAX - sizeof(TeBlk)) return NULL;
  h = ((TeBlk *) p) - 1;
  if (h->magic != TE_MAGIC) {
    if (te_unwinding) return NULL;
    Rf_error("native balance");
  }
  if (!te_take_alloc()) return NULL;
  old = h->bytes;
  g = (TeBlk *) realloc(h, sizeof(TeBlk) + bytes);
  if (!g) return NULL;
  if (g != h) {
    if (g->prev) g->prev->next = g;
    else if (g->pool) g->pool->head = g;
    if (g->next) g->next->prev = g;
  }
  te_live_bytes = te_live_bytes - old + bytes;
  g->bytes = bytes;
  return (void *) (g + 1);
}

static void te_pool_clean(void *data, Rboolean jump) {
  TePool *pool = (TePool *) data;
  (void) jump;
  te_unwinding++;
  while (pool->head) {
    TeBlk *h = pool->head;
    if (h->magic != TE_MAGIC) break;
    te_xfree((void *) (h + 1));
    if (pool->head == h) break;
  }
  te_unwinding--;
  te_current = pool->outer;
  te_alloc_budget = -1;
}

typedef struct {
  SEXP (*fn)(SEXP);
  SEXP arg;
} TeCall;

static SEXP te_guard_body(void *data) {
  TeCall *call = (TeCall *) data;
  return call->fn(call->arg);
}

static SEXP te_guard(SEXP (*fn)(SEXP), SEXP arg) {
  TePool pool;
  TeCall call;
  SEXP cont, out;
  cont = PROTECT(R_MakeUnwindCont());
  memset(&pool, 0, sizeof pool);
  pool.outer = te_current;
  te_current = &pool;
  call.fn = fn;
  call.arg = arg;
  out = R_UnwindProtect(te_guard_body, &call, te_pool_clean, &pool, cont);
  UNPROTECT(1);
  return out;
}

SEXP te_native_fail_next(SEXP n) {
  if (TYPEOF(n) != INTSXP || XLENGTH(n) != 1 || INTEGER(n)[0] == NA_INTEGER || INTEGER(n)[0] < 0)
    Rf_error("SCHEMA: row");
  te_alloc_budget = INTEGER(n)[0];
  return R_NilValue;
}

SEXP te_native_balance(void) {
  SEXP out = PROTECT(Rf_allocVector(REALSXP, 2));
  SEXP names = PROTECT(Rf_allocVector(STRSXP, 2));
  REAL(out)[0] = (double) te_live_blocks;
  REAL(out)[1] = (double) te_live_bytes;
  SET_STRING_ELT(names, 0, te_chr("blocks"));
  SET_STRING_ELT(names, 1, te_chr("bytes"));
  Rf_setAttrib(out, R_NamesSymbol, names);
  UNPROTECT(2);
  return out;
}

static int te_append(char **buf, size_t *len, size_t *cap, unsigned char c) {
  if (*len == SIZE_MAX || *len + 1 >= *cap) {
    size_t next;
    char *grown;
    if (*len == SIZE_MAX || *cap > SIZE_MAX / 2) return 0;
    next = (*cap < 64) ? 64 : (*cap * 2);
    grown = (char *) te_xrealloc(*buf, next);
    if (!grown) return 0;
    *buf = grown;
    *cap = next;
  }
  (*buf)[(*len)++] = (char) c;
  return 1;
}

static int te_append_utf8(char **buf, size_t *len, size_t *cap, unsigned int cp) {
  if (cp <= 0x7F) return te_append(buf, len, cap, (unsigned char) cp);
  if (cp <= 0x7FF) {
    return te_append(buf, len, cap, (unsigned char) (0xC0 | (cp >> 6))) &&
           te_append(buf, len, cap, (unsigned char) (0x80 | (cp & 0x3F)));
  }
  if (cp <= 0xFFFF) {
    return te_append(buf, len, cap, (unsigned char) (0xE0 | (cp >> 12))) &&
           te_append(buf, len, cap, (unsigned char) (0x80 | ((cp >> 6) & 0x3F))) &&
           te_append(buf, len, cap, (unsigned char) (0x80 | (cp & 0x3F)));
  }
  return te_append(buf, len, cap, (unsigned char) (0xF0 | (cp >> 18))) &&
         te_append(buf, len, cap, (unsigned char) (0x80 | ((cp >> 12) & 0x3F))) &&
         te_append(buf, len, cap, (unsigned char) (0x80 | ((cp >> 6) & 0x3F))) &&
         te_append(buf, len, cap, (unsigned char) (0x80 | (cp & 0x3F)));
}

static int te_append_text(char **buf, size_t *len, size_t *cap, const char *text) {
  while (*text) {
    if (!te_append(buf, len, cap, (unsigned char) *text)) return 0;
    text++;
  }
  return 1;
}

static int te_json_escape(char **buf, size_t *len, size_t *cap, const char *text) {
  const unsigned char *p = (const unsigned char *) text;
  while (*p) {
    unsigned char c = *p++;
    const char *esc = NULL;
    if (c == '\\') esc = "\\\\";
    else if (c == '"') esc = "\\\"";
    else if (c == '\b') esc = "\\b";
    else if (c == '\f') esc = "\\f";
    else if (c == '\n') esc = "\\n";
    else if (c == '\r') esc = "\\r";
    else if (c == '\t') esc = "\\t";
    else if (c < 0x20 && (c <= 7 || c == 11 || c >= 14)) {
      char hex[8];
      hex[0] = '\0';
      snprintf(hex, sizeof hex, "\\u%04x", c);
      if (!te_append_text(buf, len, cap, hex)) return 0;
      continue;
    }
    if (esc) {
      if (!te_append_text(buf, len, cap, esc)) return 0;
    } else if (!te_append(buf, len, cap, c)) return 0;
  }
  return 1;
}

static int te_json_cell(char **buf, size_t *len, size_t *cap, SEXP type, SEXP raw, SEXP reason, R_xlen_t i) {
  const char *kind_ptr = te_chars(STRING_ELT(type, i));
  char kind[32];
  size_t kind_n = strlen(kind_ptr);
  if (kind_n >= sizeof kind) return 0;
  memcpy(kind, kind_ptr, kind_n + 1);
  if (!te_append_text(buf, len, cap, "{\"raw\":")) return 0;
  if (STRING_ELT(raw, i) == NA_STRING) {
    if (!te_append_text(buf, len, cap, "null")) return 0;
  } else {
    if (!te_append(buf, len, cap, '"')) return 0;
    if (!te_json_escape(buf, len, cap, te_chars(STRING_ELT(raw, i)))) return 0;
    if (!te_append(buf, len, cap, '"')) return 0;
  }
  if (te_has_reason(reason, i)) {
    if (!te_append_text(buf, len, cap, ",\"reason\":\"")) return 0;
    if (!te_json_escape(buf, len, cap, te_chars(STRING_ELT(reason, i)))) return 0;
    if (!te_append(buf, len, cap, '"')) return 0;
  }
  if (!te_append_text(buf, len, cap, ",\"type\":\"")) return 0;
  if (!te_json_escape(buf, len, cap, kind)) return 0;
  return te_append_text(buf, len, cap, "\"}");
}

static int te_field_less(const char *a, const char *b) {
  return strcmp(a, b) < 0;
}

static SEXP te_rows_json_body(SEXP rows) {
  SEXP data, fields, types, raws, reasons, id_type, id_raw, id_reason;
  char *buf = NULL;
  size_t len = 0, cap = 0;
  R_xlen_t n, j, nfield, i;
  int *order = NULL;
  char **names = NULL;
  if (!R_altrep_inherits(rows, te_rows_class)) Rf_error("SCHEMA: row");
  data = te_data1(rows);
  fields = VECTOR_ELT(data, TE_FIELDS);
  nfield = XLENGTH(fields);
  n = te_rows_length(rows);
  if (nfield < 1) Rf_error("FIELD_GRAIN");
  if ((size_t) nfield > SIZE_MAX / sizeof(char *) || (size_t) nfield > SIZE_MAX / sizeof(int)) Rf_error("SCHEMA: row");
  names = (char **) te_xalloc((size_t) nfield * sizeof(char *));
  order = (int *) te_xalloc((size_t) nfield * sizeof(int));
  if (!names || !order) Rf_error("SCHEMA: row");
  for (j = 0; j < nfield; j++) {
    const char *nm = te_chars(STRING_ELT(fields, j));
    size_t nlen = strlen(nm);
    names[j] = (char *) te_xalloc(nlen + 1);
    if (!names[j]) Rf_error("SCHEMA: row");
    memcpy(names[j], nm, nlen + 1);
    order[j] = (int) j;
  }
  for (j = 1; j < nfield; j++) {
    int key = order[j];
    R_xlen_t k = j;
    while (k > 0 && te_field_less(names[key], names[order[k - 1]])) {
      order[k] = order[k - 1];
      k--;
    }
    order[k] = key;
  }
  types = VECTOR_ELT(data, TE_TYPES);
  raws = VECTOR_ELT(data, TE_RAWS);
  reasons = VECTOR_ELT(data, TE_REASONS);
  id_type = VECTOR_ELT(data, TE_ID_TYPE);
  id_raw = VECTOR_ELT(data, TE_ID_RAW);
  id_reason = VECTOR_ELT(data, TE_ID_REASON);
  for (i = 0; i < n; i++) {
    if (i && !te_append(&buf, &len, &cap, ',')) Rf_error("SCHEMA: row");
    if (!te_append_text(&buf, &len, &cap, "{\"id\":")) Rf_error("SCHEMA: row");
    if (!te_json_cell(&buf, &len, &cap, id_type, id_raw, id_reason, i)) Rf_error("SCHEMA: row");
    if (!te_append_text(&buf, &len, &cap, ",\"values\":{")) Rf_error("SCHEMA: row");
    for (j = 0; j < nfield; j++) {
      int at = order[j];
      if (j && !te_append(&buf, &len, &cap, ',')) Rf_error("SCHEMA: row");
      if (!te_append(&buf, &len, &cap, '"')) Rf_error("SCHEMA: row");
      if (!te_json_escape(&buf, &len, &cap, names[at])) Rf_error("SCHEMA: row");
      if (!te_append_text(&buf, &len, &cap, "\":")) Rf_error("SCHEMA: row");
      if (!te_json_cell(&buf, &len, &cap, VECTOR_ELT(types, at), VECTOR_ELT(raws, at), VECTOR_ELT(reasons, at), i)) Rf_error("SCHEMA: row");
    }
    if (!te_append(&buf, &len, &cap, '}')) Rf_error("SCHEMA: row");
    if (!te_append(&buf, &len, &cap, '}')) Rf_error("SCHEMA: row");
  }
  if (len > INT_MAX) Rf_error("SCHEMA: row");
  {
    SEXP out = PROTECT(Rf_mkCharLenCE(buf ? buf : "", (int) len, CE_UTF8));
    SEXP wrapped = PROTECT(Rf_ScalarString(out));
    UNPROTECT(2);
    return wrapped;
  }
}

SEXP te_rows_json_array(SEXP rows) {
  return te_guard(te_rows_json_body, rows);
}

static int te_hex(unsigned char c) {
  if (c >= '0' && c <= '9') return c - '0';
  if (c >= 'a' && c <= 'f') return c - 'a' + 10;
  if (c >= 'A' && c <= 'F') return c - 'A' + 10;
  return -1;
}

static int te_parse_string(const unsigned char *s, size_t n, size_t *i, char **buf, size_t *len, size_t *cap, int keep) {
  if (*i >= n || s[*i] != '"') return 0;
  (*i)++;
  if (keep) *len = 0;
  while (*i < n) {
    unsigned char c = s[(*i)++];
    if (c == '"') {
      /* te_append leaves one free byte, so the kept text is a C string. */
      if (keep && *buf && *len < *cap) (*buf)[*len] = '\0';
      return 1;
    }
    if (c == '\\') {
      unsigned char e;
      if (*i >= n) return 0;
      e = s[(*i)++];
      if (e == 'u') {
        unsigned int cp = 0;
        int h, k;
        for (k = 0; k < 4; k++) {
          if (*i >= n) return 0;
          h = te_hex(s[(*i)++]);
          if (h < 0) return 0;
          cp = (cp << 4) | (unsigned int) h;
        }
        if (keep && !te_append_utf8(buf, len, cap, cp)) return 0;
      } else if (keep) {
        unsigned char out = e;
        if (e == 'b') out = '\b';
        else if (e == 'f') out = '\f';
        else if (e == 'n') out = '\n';
        else if (e == 'r') out = '\r';
        else if (e == 't') out = '\t';
        if (!te_append(buf, len, cap, out)) return 0;
      }
    } else if (keep) {
      if (!te_append(buf, len, cap, c)) return 0;
    }
  }
  return 0;
}

typedef struct {
  const unsigned char *s;
  size_t n;
  size_t i;
  int fill;
  R_xlen_t row;
  R_xlen_t nrows;
  int nfield;
  char **names;
  SEXP id_type, id_raw, id_reason, types, raws, reasons, fields;
  char *decode;
  size_t decode_len, decode_cap;
} Parse;

static int te_decode(Parse *p) {
  p->decode_len = 0;
  if (!te_parse_string(p->s, p->n, &p->i, &p->decode, &p->decode_len, &p->decode_cap, 1)) return 0;
  if (p->decode) p->decode[p->decode_len] = '\0';
  return 1;
}

static int te_key_is(Parse *p, const char *literal) {
  size_t save = p->i;
  if (!te_decode(p)) return 0;
  if (strcmp(p->decode ? p->decode : "", literal) != 0) {
    p->i = save;
    return 0;
  }
  return 1;
}

static int te_expect(Parse *p, unsigned char c) {
  if (!te_skip_ws(p->s, p->n, &p->i) || p->s[p->i] != c) return 0;
  p->i++;
  return 1;
}

static int te_parse_cell(Parse *p, int field_at, int is_id) {
  int saw_type = 0, saw_raw = 0, saw_reason = 0;
  SEXP type_ch = NA_STRING, raw_ch = NA_STRING, reason_ch = NA_STRING;
  if (!te_expect(p, '{')) return 0;
  if (!te_skip_ws(p->s, p->n, &p->i)) return 0;
  if (p->s[p->i] == '}') return 0;
  while (1) {
    size_t key_at = p->i;
    int which = 0;
    if (te_key_is(p, "type")) which = 1;
    else { p->i = key_at; if (te_key_is(p, "raw")) which = 2;
    else { p->i = key_at; if (te_key_is(p, "reason")) which = 3; else return 0; } }
    if (!te_expect(p, ':')) return 0;
    if (!te_skip_ws(p->s, p->n, &p->i)) return 0;
    if (which == 1 || which == 3) {
      if (!te_decode(p)) return 0;
      if (p->fill) {
        SEXP ch = Rf_mkCharLenCE(p->decode ? p->decode : "", (int) p->decode_len, CE_UTF8);
        if (which == 1) type_ch = ch; else reason_ch = ch;
      }
      if (which == 1) saw_type = 1; else saw_reason = 1;
    } else if (p->s[p->i] == 'n' && p->i + 4 <= p->n && memcmp(p->s + p->i, "null", 4) == 0) {
      p->i += 4;
      saw_raw = 1;
      raw_ch = NA_STRING;
    } else {
      if (!te_decode(p)) return 0;
      saw_raw = 1;
      if (p->fill) raw_ch = Rf_mkCharLenCE(p->decode ? p->decode : "", (int) p->decode_len, CE_UTF8);
    }
    if (!te_skip_ws(p->s, p->n, &p->i)) return 0;
    if (p->s[p->i] == ',') { p->i++; te_skip_ws(p->s, p->n, &p->i); continue; }
    if (p->s[p->i] == '}') { p->i++; break; }
    return 0;
  }
  if (!saw_type || !saw_raw) return 0;
  if (p->fill) {
    if (is_id) {
      SET_STRING_ELT(p->id_type, p->row, type_ch);
      SET_STRING_ELT(p->id_raw, p->row, raw_ch);
      SET_STRING_ELT(p->id_reason, p->row, saw_reason ? reason_ch : NA_STRING);
    } else {
      SET_STRING_ELT(VECTOR_ELT(p->types, field_at), p->row, type_ch);
      SET_STRING_ELT(VECTOR_ELT(p->raws, field_at), p->row, raw_ch);
      SET_STRING_ELT(VECTOR_ELT(p->reasons, field_at), p->row, saw_reason ? reason_ch : NA_STRING);
    }
  }
  return 1;
}

static int te_field_index(Parse *p, const char *name, int *is_new) {
  int j;
  char **grown;
  char *copy;
  size_t nlen;
  *is_new = 0;
  for (j = 0; j < p->nfield; j++) {
    if (strcmp(p->names[j], name) == 0) return j;
  }
  if (p->fill || p->nrows > 0) return -1;
  *is_new = 1;
  if ((size_t) p->nfield >= SIZE_MAX / sizeof(char *) - 1) return -1;
  grown = (char **) te_xrealloc(p->names, (size_t) (p->nfield + 1) * sizeof(char *));
  if (!grown) return -1;
  p->names = grown;
  nlen = strlen(name);
  copy = (char *) te_xalloc(nlen + 1);
  if (!copy) return -1;
  memcpy(copy, name, nlen + 1);
  p->names[p->nfield] = copy;
  return p->nfield++;
}

static int te_parse_values(Parse *p) {
  int count = 0;
  if (!te_expect(p, '{')) return 0;
  if (!te_skip_ws(p->s, p->n, &p->i)) return 0;
  if (p->s[p->i] == '}') return 0;
  while (1) {
    int is_new = 0;
    int at;
    if (!te_decode(p)) return 0;
    at = te_field_index(p, p->decode ? p->decode : "", &is_new);
    if (at < 0) return 0;
    if (!te_expect(p, ':') || !te_parse_cell(p, at, 0)) return 0;
    count++;
    if (!te_skip_ws(p->s, p->n, &p->i)) return 0;
    if (p->s[p->i] == ',') { p->i++; te_skip_ws(p->s, p->n, &p->i); continue; }
    if (p->s[p->i] == '}') { p->i++; break; }
    return 0;
  }
  return count == p->nfield;
}

static int te_parse_row(Parse *p) {
  int saw_id = 0, saw_values = 0;
  if (!te_expect(p, '{')) return 0;
  if (!te_skip_ws(p->s, p->n, &p->i)) return 0;
  while (1) {
    size_t key_at;
    if (!te_skip_ws(p->s, p->n, &p->i)) return 0;
    key_at = p->i;
    if (te_key_is(p, "id")) {
      if (saw_id || !te_expect(p, ':') || !te_parse_cell(p, -1, 1)) return 0;
      saw_id = 1;
    } else {
      p->i = key_at;
      if (te_key_is(p, "values")) {
        if (saw_values || !te_expect(p, ':') || !te_parse_values(p)) return 0;
        saw_values = 1;
      } else return 0;
    }
    if (!te_skip_ws(p->s, p->n, &p->i)) return 0;
    if (p->s[p->i] == ',') { p->i++; continue; }
    if (p->s[p->i] == '}') { p->i++; break; }
    return 0;
  }
  return saw_id && saw_values;
}

static void te_free_names(Parse *p) {
  int j;
  if (p->names) {
    for (j = 0; j < p->nfield; j++) te_xfree(p->names[j]);
    te_xfree(p->names);
    p->names = NULL;
  }
  te_xfree(p->decode);
  p->decode = NULL;
  p->decode_len = 0;
  p->decode_cap = 0;
}

static int te_count_array(Parse *p) {
  p->fill = 0;
  p->nfield = 0;
  p->names = NULL;
  p->nrows = 0;
  if (!te_expect(p, '[')) return 0;
  if (!te_skip_ws(p->s, p->n, &p->i)) return 0;
  if (p->s[p->i] == ']') { p->i++; return 1; }
  if (p->s[p->i] != '{') return 0;
  while (1) {
    if (!te_parse_row(p)) return 0;
    p->nrows++;
    if (!te_skip_ws(p->s, p->n, &p->i)) return 0;
    if (p->s[p->i] == ',') { p->i++; te_skip_ws(p->s, p->n, &p->i); continue; }
    if (p->s[p->i] == ']') { p->i++; break; }
    return 0;
  }
  return 1;
}

static int te_fill_array(Parse *p) {
  R_xlen_t n = p->nrows;
  int j;
  p->fill = 1;
  p->row = 0;
  p->fields = PROTECT(Rf_allocVector(STRSXP, p->nfield));
  p->id_type = PROTECT(Rf_allocVector(STRSXP, n));
  p->id_raw = PROTECT(Rf_allocVector(STRSXP, n));
  p->id_reason = PROTECT(te_na_strings(n));
  p->types = PROTECT(Rf_allocVector(VECSXP, p->nfield));
  p->raws = PROTECT(Rf_allocVector(VECSXP, p->nfield));
  p->reasons = PROTECT(Rf_allocVector(VECSXP, p->nfield));
  for (j = 0; j < p->nfield; j++) {
    SET_STRING_ELT(p->fields, j, Rf_mkCharCE(p->names[j], CE_UTF8));
    SET_VECTOR_ELT(p->types, j, Rf_allocVector(STRSXP, n));
    SET_VECTOR_ELT(p->raws, j, Rf_allocVector(STRSXP, n));
    SET_VECTOR_ELT(p->reasons, j, te_na_strings(n));
  }
  if (!te_expect(p, '[')) { UNPROTECT(7); return 0; }
  te_skip_ws(p->s, p->n, &p->i);
  while (1) {
    if (!te_parse_row(p)) { UNPROTECT(7); return 0; }
    p->row++;
    if (!te_skip_ws(p->s, p->n, &p->i)) { UNPROTECT(7); return 0; }
    if (p->s[p->i] == ',') { p->i++; te_skip_ws(p->s, p->n, &p->i); continue; }
    if (p->s[p->i] == ']') { p->i++; break; }
    UNPROTECT(7);
    return 0;
  }
  return 1;
}

static SEXP te_try_array(const unsigned char *s, size_t n, size_t *i) {
  Parse count;
  Parse fill;
  size_t start = *i;
  SEXP key, store, data;
  int key_at = -1;
  int j;
  memset(&count, 0, sizeof(count));
  count.s = s;
  count.n = n;
  count.i = start;
  if (!te_count_array(&count) || count.nrows <= 4000 || count.nfield < 1) {
    te_free_names(&count);
    return R_NilValue;
  }
  memset(&fill, 0, sizeof(fill));
  fill.s = s;
  fill.n = n;
  fill.i = start;
  fill.nrows = count.nrows;
  fill.nfield = count.nfield;
  fill.names = count.names; /* count owns this table; do not free it from fill */
  if (!te_fill_array(&fill)) {
    te_xfree(fill.decode);
    fill.decode = NULL;
    te_free_names(&count);
    return R_NilValue;
  }
  *i = fill.i;
  for (j = 0; j < fill.nfield; j++) {
    if (strcmp(count.names[j], "id") == 0) key_at = j;
  }
  if (key_at < 0) key_at = 0;
  key = PROTECT(Rf_allocVector(STRSXP, 1));
  SET_STRING_ELT(key, 0, STRING_ELT(fill.fields, key_at));
  store = te_new_rows(key, fill.fields, fill.id_type, fill.id_raw, fill.types, fill.raws);
  data = te_data1(store);
  SET_VECTOR_ELT(data, TE_REASONS, fill.reasons);
  SET_VECTOR_ELT(data, TE_ID_REASON, fill.id_reason);
  UNPROTECT(8); /* fill's 7 plus key. store holds the vectors. */
  te_xfree(fill.decode);
  fill.decode = NULL;
  te_free_names(&count);
  return store;
}

static SEXP te_extract_impl(SEXP text) {
  const unsigned char *s;
  size_t n, i;
  int spans_n = 0, spans_cap = 0, k;
  size_t *starts = NULL, *ends = NULL;
  SEXP stores;
  PROTECT_INDEX stores_pi;
  SEXP out, names;
  char *shell = NULL;
  size_t shell_len = 0, shell_cap = 0, cursor = 0;
  if (TYPEOF(text) != STRSXP || XLENGTH(text) != 1) return R_NilValue;
  s = (const unsigned char *) Rf_translateCharUTF8(STRING_ELT(text, 0));
  n = strlen((const char *) s);
  PROTECT_WITH_INDEX(stores = Rf_allocVector(VECSXP, 0), &stores_pi);
  for (i = 0; i < n; ) {
    unsigned char c = s[i];
    if (c == '"') {
      size_t after = i;
      char *decoded = NULL;
      size_t dlen = 0, dcap = 0;
      int is_rows;
      if (!te_parse_string(s, n, &after, &decoded, &dlen, &dcap, 1)) {
        te_xfree(decoded);
        UNPROTECT(1);
        return R_NilValue;
      }
      is_rows = decoded && strcmp(decoded, "rows") == 0;
      te_xfree(decoded);
      if (is_rows) {
        size_t j = after;
        if (te_skip_ws(s, n, &j) && s[j] == ':') {
          j++;
          if (te_skip_ws(s, n, &j) && s[j] == '[') {
            size_t end = j;
            SEXP store = PROTECT(te_try_array(s, n, &end));
            if (store != R_NilValue) {
              SEXP grown;
              if (spans_n == spans_cap) {
                int next_cap = spans_cap == 0 ? 4 : spans_cap * 2;
                size_t *grown_starts, *grown_ends;
                if (spans_cap > INT_MAX / 2) {
                  UNPROTECT(2);
                  return R_NilValue;
                }
                grown_starts = (size_t *) te_xrealloc(starts, (size_t) next_cap * sizeof(size_t));
                grown_ends = (size_t *) te_xrealloc(ends, (size_t) next_cap * sizeof(size_t));
                if (!grown_starts || !grown_ends) {
                  if (grown_starts) starts = grown_starts;
                  if (grown_ends) ends = grown_ends;
                  UNPROTECT(2);
                  return R_NilValue;
                }
                starts = grown_starts;
                ends = grown_ends;
                spans_cap = next_cap;
              }
              starts[spans_n] = j;
              ends[spans_n] = end;
              grown = PROTECT(Rf_allocVector(VECSXP, spans_n + 1));
              for (k = 0; k < spans_n; k++) SET_VECTOR_ELT(grown, k, VECTOR_ELT(stores, k));
              SET_VECTOR_ELT(grown, spans_n, store);
              REPROTECT(grown, stores_pi);
              stores = grown;
              UNPROTECT(2);
              spans_n++;
              i = end;
              continue;
            }
            UNPROTECT(1);
          }
        }
      }
      i = after;
      continue;
    }
    i++;
  }
  if (spans_n == 0) {
    UNPROTECT(1);
    return R_NilValue;
  }
  cursor = 0;
  for (k = 0; k < spans_n; k++) {
    char marker[32];
    size_t m;
    int written = snprintf(marker, sizeof(marker), "[\"TIROWS%08d\"]", k + 1);
    for (m = cursor; m < starts[k]; m++) {
      if (!te_append(&shell, &shell_len, &shell_cap, s[m])) {
        UNPROTECT(1);
        return R_NilValue;
      }
    }
    for (m = 0; m < (size_t) written; m++) {
      if (!te_append(&shell, &shell_len, &shell_cap, (unsigned char) marker[m])) {
        UNPROTECT(1);
        return R_NilValue;
      }
    }
    cursor = ends[k];
  }
  for (i = cursor; i < n; i++) {
    if (!te_append(&shell, &shell_len, &shell_cap, s[i])) {
      UNPROTECT(1);
      return R_NilValue;
    }
  }
  if (!te_append(&shell, &shell_len, &shell_cap, 0)) {
    UNPROTECT(1);
    return R_NilValue;
  }
  out = PROTECT(Rf_allocVector(VECSXP, 2));
  names = PROTECT(Rf_allocVector(STRSXP, 2));
  SET_STRING_ELT(names, 0, te_chr("text"));
  SET_STRING_ELT(names, 1, te_chr("stores"));
  SET_VECTOR_ELT(out, 0, Rf_mkString(shell));
  SET_VECTOR_ELT(out, 1, stores);
  Rf_setAttrib(out, R_NamesSymbol, names);
  UNPROTECT(3);
  return out;
}

SEXP te_extract_uniform_rows(SEXP text) {
  return te_guard(te_extract_impl, text);
}
