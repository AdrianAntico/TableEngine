#define R_NO_REMAP
#include <stdint.h>
#include <string.h>
#include <math.h>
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

/* Format adjacent grid points without using a second floating-point printer.
   Each positive index has 15 digits; the decimal point follows 'whole' digits. */
static double te_parse_grid_point(uint64_t index, int whole) {
    char digits[15], text[18];
    for (int i = 14; i >= 0; i--) {
        digits[i] = (char)('0' + index % 10);
        index /= 10;
    }
    memcpy(text, digits, whole);
    text[whole] = '.';
    memcpy(text + whole + 1, digits + whole, 15 - whole);
    int end = 16;
    while (text[end - 1] == '0') end--;
    if (text[end - 1] == '.') end--;
    text[end] = '\0';
    return R_strtod(text, NULL);
}

/* A finite number strictly between the parsed values of two consecutive
   15-significant-digit decimals cannot round-trip through %.15g. Keep R's
   own formatter for the final spelling, and for any unproven case. */
SEXP te_needs_long_decimal(SEXP values) {
    if (TYPEOF(values) != REALSXP) Rf_error("Expected a double column");
    static const double powers[] = {
        1., 10., 100., 1000., 10000., 100000., 1000000., 10000000.,
        100000000., 1000000000., 10000000000., 100000000000.,
        1000000000000., 10000000000000., 100000000000000.
    };
    R_xlen_t n = XLENGTH(values);
    SEXP result = PROTECT(Rf_allocVector(LGLSXP, n));
    for (R_xlen_t i = 0; i < n; i++) {
        if ((i & 65535) == 0) R_CheckUserInterrupt();
        LOGICAL(result)[i] = FALSE;
        double x = fabs(REAL(values)[i]);
        if (!(x >= 1 && x < 1e12)) continue;
        int whole = 1;
        while (x >= powers[whole]) whole++;
        uint64_t lower = (uint64_t)(x * powers[15 - whole]);
        if (lower < UINT64_C(100000000000000) || lower >= UINT64_C(999999999999999))
            continue;
        LOGICAL(result)[i] = te_parse_grid_point(lower, whole) < x &&
                             x < te_parse_grid_point(lower + 1, whole);
    }
    UNPROTECT(1);
    return result;
}
