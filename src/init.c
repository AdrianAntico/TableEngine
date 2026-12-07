#include <R.h>
#include <Rinternals.h>
#include <R_ext/Rdynload.h>

SEXP te_replace_file(SEXP, SEXP);
SEXP te_grid_wire(SEXP);
SEXP te_rows_create(SEXP, SEXP, SEXP, SEXP, SEXP, SEXP);
SEXP te_rows_is(SEXP);
SEXP te_rows_set_cache(SEXP, SEXP, SEXP);
SEXP te_rows_set_key(SEXP, SEXP);
SEXP te_rows_column_fp(SEXP);
SEXP te_rows_set_column_fp(SEXP, SEXP);
SEXP te_rows_marker(SEXP);
SEXP te_rows_set_marker(SEXP, SEXP);
SEXP te_rows_audit(SEXP, SEXP, SEXP);
SEXP te_rows_vectors(SEXP);
SEXP te_rows_subset(SEXP, SEXP);
SEXP te_rows_copy(SEXP);
SEXP te_rows_json_array(SEXP);
SEXP te_extract_uniform_rows(SEXP);
SEXP te_native_balance(void);
SEXP te_native_fail_next(SEXP);
SEXP te_html_simple(SEXP, SEXP, SEXP);
SEXP te_html_join(SEXP);
SEXP te_plain_decimal(SEXP, SEXP);
SEXP te_number_values(SEXP);
SEXP te_system_sha256(SEXP);
SEXP te_decimal_array(SEXP, SEXP);
SEXP te_fixed17_tokens(SEXP);
SEXP te_needs_long_decimal(SEXP);
void te_rows_init(DllInfo *dll);

static const R_CallMethodDef CallEntries[] = {
  {"te_grid_wire", (DL_FUNC) &te_grid_wire, 1},
  {"te_replace_file", (DL_FUNC) &te_replace_file, 2},
  {"te_rows_create", (DL_FUNC) &te_rows_create, 6},
  {"te_rows_is", (DL_FUNC) &te_rows_is, 1},
  {"te_rows_set_cache", (DL_FUNC) &te_rows_set_cache, 3},
  {"te_rows_set_key", (DL_FUNC) &te_rows_set_key, 2},
  {"te_rows_column_fp", (DL_FUNC) &te_rows_column_fp, 1},
  {"te_rows_set_column_fp", (DL_FUNC) &te_rows_set_column_fp, 2},
  {"te_rows_marker", (DL_FUNC) &te_rows_marker, 1},
  {"te_rows_set_marker", (DL_FUNC) &te_rows_set_marker, 2},
  {"te_rows_audit", (DL_FUNC) &te_rows_audit, 3},
  {"te_rows_vectors", (DL_FUNC) &te_rows_vectors, 1},
  {"te_rows_subset", (DL_FUNC) &te_rows_subset, 2},
  {"te_rows_copy", (DL_FUNC) &te_rows_copy, 1},
  {"te_rows_json_array", (DL_FUNC) &te_rows_json_array, 1},
  {"te_extract_uniform_rows", (DL_FUNC) &te_extract_uniform_rows, 1},
  {"te_native_balance", (DL_FUNC) &te_native_balance, 0},
  {"te_native_fail_next", (DL_FUNC) &te_native_fail_next, 1},
  {"te_html_simple", (DL_FUNC) &te_html_simple, 3},
  {"te_html_join", (DL_FUNC) &te_html_join, 1},
  {"te_plain_decimal", (DL_FUNC) &te_plain_decimal, 2},
  {"te_decimal_array", (DL_FUNC) &te_decimal_array, 2},
  {"te_system_sha256", (DL_FUNC) &te_system_sha256, 1},
  {"te_number_values", (DL_FUNC) &te_number_values, 1},
  {"te_needs_long_decimal", (DL_FUNC) &te_needs_long_decimal, 1},
  {"te_fixed17_tokens", (DL_FUNC) &te_fixed17_tokens, 1},
  {NULL, NULL, 0}
};

void R_init_TableEngine(DllInfo *dll) {
  te_rows_init(dll);
  R_registerRoutines(dll, NULL, CallEntries, NULL, NULL);
  R_useDynamicSymbols(dll, FALSE);
}
