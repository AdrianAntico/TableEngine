#define R_NO_REMAP
#include <stdint.h>
#include <float.h>
#include <fenv.h>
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

/* Fixed notation only. Above 16 a binary64 fractional remainder has at most
   48 binary places. Multiplying it by 10 and subtracting its integer digit
   are exact in binary64 (each step also removes one denominator bit).
   The only uncertainty is the half-unit adjustment before a digit is taken.
   R's Windows formatter perturbs it for ties. Accept a digit only when the
   floor is invariant over an envelope covering that perturbation and the
   floating-point additions. The caller formats every ambiguous value in R. */
static SEXP te_fixed17(double value) {
    double magnitude = fabs(value);
    if (!(magnitude >= 16 && magnitude < 1e12)) return NA_STRING;
    uint64_t whole = (uint64_t)magnitude;
    double fraction = magnitude - (double)whole;
    if (fraction < 0.001 || fraction > 0.999) return NA_STRING;

    char reverse[12], text[24];
    int width = 0;
    for (uint64_t v = whole; v; v /= 10)
        reverse[width++] = (char)('0' + v % 10);
    /* At a power of ten the legacy digit count depends on log10. */
    if (reverse[width-1] == '1' && whole % 10 == 0) {
        int j = 0;
        while (j < width-1 && reverse[j] == '0') j++;
        if (j == width-1) return NA_STRING;
    }
    int pos = 0;
    if (value < 0) text[pos++] = '-';
    for (int j = width; j > 0; j--) text[pos++] = reverse[j-1];
    text[pos++] = '.';
    static const double half_unit[] = {
        .5, .05, .005, 5e-4, 5e-5, 5e-6, 5e-7, 5e-8, 5e-9,
        5e-10, 5e-11, 5e-12, 5e-13, 5e-14, 5e-15, 5e-16
    };
    for (int remaining = 17-width-1; remaining >= 0; remaining--) {
        double raw = fraction * 10;
        double half = half_unit[remaining];
        double adjusted = raw + half;
        int digit = (int)adjusted;
        /* The host's final tie correction is 1e-14 of the adjustment.
           1e-12 also covers successive multiply/divide rounding. */
        double error = half * 1e-12 + 16 * DBL_EPSILON * (1 + raw);
        if (digit >= 10 || adjusted - digit <= error ||
            digit + 1 - adjusted <= error) return NA_STRING;
        text[pos++] = (char)('0' + digit);
        if (digit >= raw) break;
        fraction = raw - digit;
    }
    while (text[pos-1] == '0') pos--;
    if (text[pos-1] == '.') pos--;
    return Rf_mkCharLen(text, pos);
}

SEXP te_fixed17_tokens(SEXP values) {
    if (TYPEOF(values) != REALSXP) Rf_error("Expected a double column");
    R_xlen_t n = XLENGTH(values);
    SEXP result = PROTECT(Rf_allocVector(STRSXP, n));
    int nearest = fegetround() == FE_TONEAREST && FLT_RADIX == 2 && DBL_MANT_DIG == 53;
    for (R_xlen_t i = 0; i < n; i++) {
        if ((i & 65535) == 0) R_CheckUserInterrupt();
        SET_STRING_ELT(result, i, nearest ? te_fixed17(REAL(values)[i]) : NA_STRING);
    }
    UNPROTECT(1);
    return result;
}
