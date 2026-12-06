#define R_NO_REMAP
#include <R.h>
#include <Rinternals.h>
#include <R_ext/Utils.h>

/* Unbox ordinary persisted number cells in one pass. Leave unusual numeric
   classes and non-scalar legacy inputs to the original R validation path. */
SEXP te_number_values(SEXP cells) {
    if (TYPEOF(cells) != VECSXP) return R_NilValue;
    R_xlen_t n = XLENGTH(cells);
    SEXP result = PROTECT(Rf_allocVector(REALSXP, n));
    double *out = REAL(result);
    for (R_xlen_t i = 0; i < n; i++) {
        if ((i & 65535) == 0) R_CheckUserInterrupt();
        SEXP cell = VECTOR_ELT(cells, i);
        if (cell == R_NilValue) { out[i] = NA_REAL; continue; }
        if ((TYPEOF(cell) != REALSXP && TYPEOF(cell) != INTSXP) ||
            OBJECT(cell) || XLENGTH(cell) != 1) {
            UNPROTECT(1);
            return R_NilValue;
        }
        if (TYPEOF(cell) == INTSXP && INTEGER(cell)[0] == NA_INTEGER)
            Rf_error("NONFINITE");
        out[i] = TYPEOF(cell) == REALSXP ? REAL(cell)[0] : INTEGER(cell)[0];
        if (!R_FINITE(out[i])) Rf_error("NONFINITE");
    }
    UNPROTECT(1);
    return result;
}
