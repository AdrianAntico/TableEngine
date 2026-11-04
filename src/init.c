#include <R.h>
#include <Rinternals.h>
#include <R_ext/Rdynload.h>

SEXP te_replace_file(SEXP, SEXP);

static const R_CallMethodDef CallEntries[] = {
  {"te_replace_file", (DL_FUNC) &te_replace_file, 2},
  {NULL, NULL, 0}
};

void R_init_TableEngine(DllInfo *dll) {
  R_registerRoutines(dll, NULL, CallEntries, NULL, NULL);
  R_useDynamicSymbols(dll, FALSE);
}
