#define R_NO_REMAP
#include <stdint.h>
#include <limits.h>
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
            Rf_isObject(cell) || XLENGTH(cell) != 1) {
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
static int te_fixed_digits(double value, int precision, char *text) {
    double magnitude = fabs(value);
    if (!(magnitude >= 16 && magnitude < 1e12)) return 0;
    uint64_t whole = (uint64_t)magnitude;
    double fraction = magnitude - (double)whole;
    if (fraction < 0.001 || fraction > 0.999) return 0;

    char reverse[12];
    int width = 0;
    for (uint64_t v = whole; v; v /= 10)
        reverse[width++] = (char)('0' + v % 10);
    /* At a power of ten the legacy digit count depends on log10. */
    if (reverse[width-1] == '1' && whole % 10 == 0) {
        int j = 0;
        while (j < width-1 && reverse[j] == '0') j++;
        if (j == width-1) return 0;
    }
    int pos = 0;
    if (value < 0) text[pos++] = '-';
    for (int j = width; j > 0; j--) text[pos++] = reverse[j-1];
    text[pos++] = '.';
    static const double half_unit[] = {
        .5, .05, .005, 5e-4, 5e-5, 5e-6, 5e-7, 5e-8, 5e-9,
        5e-10, 5e-11, 5e-12, 5e-13, 5e-14, 5e-15, 5e-16
    };
    for (int remaining = precision-width-1; remaining >= 0; remaining--) {
        double raw = fraction * 10;
        double half = half_unit[remaining];
        double adjusted = raw + half;
        int digit = (int)adjusted;
        /* The host's final tie correction is 1e-14 of the adjustment.
           1e-12 also covers successive multiply/divide rounding. */
        double error = half * 1e-12 + 16 * DBL_EPSILON * (1 + raw);
        if (digit >= 10 || adjusted - digit <= error ||
            digit + 1 - adjusted <= error) return 0;
        text[pos++] = (char)('0' + digit);
        if (digit >= raw) break;
        fraction = raw - digit;
    }
    while (text[pos-1] == '0') pos--;
    if (text[pos-1] == '.') pos--;
    return pos;
}

SEXP te_fixed17_tokens(SEXP values) {
    if (TYPEOF(values) != REALSXP) Rf_error("Expected a double column");
    R_xlen_t n = XLENGTH(values);
    SEXP result = PROTECT(Rf_allocVector(STRSXP, n));
    int nearest = fegetround() == FE_TONEAREST && FLT_RADIX == 2 && DBL_MANT_DIG == 53;
    for (R_xlen_t i = 0; i < n; i++) {
        if ((i & 65535) == 0) R_CheckUserInterrupt();
        char text[24];
        int len = nearest ? te_fixed_digits(REAL(values)[i], 17, text) : 0;
        SET_STRING_ELT(result, i, len ? Rf_mkCharLen(text, len) : NA_STRING);
    }
    UNPROTECT(1);
    return result;
}

/* Encode both the short round-trip test and the selected spelling into the
   final array. Uncertain values go back to the existing R formatter together. */
typedef struct {
    char text[24];
    unsigned char len;
} te_decimal_cell;

static int te_cell_token(double x, char *text) {
    if (ISNA(x)) { memcpy(text, "null", 4); return 4; }
    if (!R_FINITE(x)) Rf_error("NONFINITE");
    if (x == 0 && signbit(x)) { memcpy(text, "-0.0", 4); return 4; }
    double a = fabs(x);
    if (a <= INT_MAX && a == (double)(unsigned int)a) {
        unsigned int v = (unsigned int)a;
        char reverse[10];
        int k = 0, pos = 0;
        do { reverse[k++] = (char)('0' + v % 10); v /= 10; } while (v);
        if (x < 0) text[pos++] = '-';
        while (k) text[pos++] = reverse[--k];
        return pos;
    }
    if (!(a >= 16 && a < 1e12)) return 0;
    /* Every possible fixed 15g spelling is an integer on this decimal grid.
       In this range R_strtod5 accumulates its <=15 digits and its power-of-ten
       divisor exactly, then divides and rounds to double. Twice binary64
       epsilon covers that rounding and the error in our scaled multiplication.
       Outside this band even the nearest grid point cannot parse back to x. */
    static const double powers[] = {
        1., 10., 100., 1000., 1e4, 1e5, 1e6, 1e7, 1e8, 1e9,
        1e10, 1e11, 1e12, 1e13
    };
    int width = 2;
    while (a >= powers[width]) width++;
    long double scaled = (long double)a * powers[15 - width];
    long double delta = scaled - (uint64_t)scaled;
    long double tolerance = scaled * (DBL_EPSILON + 2 * LDBL_EPSILON);
    if (delta <= tolerance || 1 - delta <= tolerance) {
        int len = te_fixed_digits(x, 15, text);
        if (!len) return 0;
        text[len] = '\0';
        if (R_strtod(text, NULL) == x) return len;
    }
    return te_fixed_digits(x, 17, text);
}

SEXP te_decimal_array(SEXP values, SEXP fallback) {
    if (TYPEOF(values) != REALSXP || fegetround() != FE_TONEAREST ||
        FLT_RADIX != 2 || DBL_MANT_DIG != 53) return R_NilValue;
    R_xlen_t n = XLENGTH(values);
    if (!n || n > INT_MAX / 25) return R_NilValue;
    te_decimal_cell *cells = (te_decimal_cell *)R_alloc(n, sizeof(*cells));
    R_xlen_t missing = 0;
    size_t size = n + 1; /* brackets and commas */
    for (R_xlen_t i = 0; i < n; i++) {
        if ((i & 65535) == 0) R_CheckUserInterrupt();
        cells[i].len = te_cell_token(REAL(values)[i], cells[i].text);
        if (!cells[i].len) missing++;
        size += cells[i].len;
    }
    if (missing > n / 2) return R_NilValue;
    SEXP extra = R_NilValue;
    if (missing) {
        SEXP exceptions = PROTECT(Rf_allocVector(REALSXP, missing));
        R_xlen_t j = 0;
        for (R_xlen_t i = 0; i < n; i++)
            if (!cells[i].len) REAL(exceptions)[j++] = REAL(values)[i];
        SEXP call = PROTECT(Rf_lang2(fallback, exceptions));
        extra = PROTECT(Rf_eval(call, R_BaseEnv));
        if (TYPEOF(extra) != STRSXP || XLENGTH(extra) != missing)
            Rf_error("Invalid decimal fallback result");
        for (j = 0; j < missing; j++) size += LENGTH(STRING_ELT(extra, j));
    }
    if (size > INT_MAX) Rf_error("Decimal array exceeds maximum R string length");
    char *buffer = R_alloc(size + 1, 1), *at = buffer;
    *at++ = '[';
    R_xlen_t j = 0;
    for (R_xlen_t i = 0; i < n; i++) {
        if (i) *at++ = ',';
        const char *token = cells[i].text;
        int len = cells[i].len;
        if (!len) {
            SEXP str = STRING_ELT(extra, j++);
            token = CHAR(str);
            len = LENGTH(str);
        }
        memcpy(at, token, len);
        at += len;
    }
    *at++ = ']';
    *at = '\0';
    SEXP result = PROTECT(Rf_ScalarString(Rf_mkCharLen(buffer, (int)size)));
    UNPROTECT(missing ? 4 : 1);
    return result;
}
