#define R_NO_REMAP
#include <R.h>
#include <Rinternals.h>
#include <stdlib.h>
#include <string.h>
#include <stdio.h>

/* R has already rounded the magnitude with %.11e. Convert that decimal
   representation in one pass, retaining the existing [-4,12) fixed range. */
SEXP te_plain_decimal(SEXP scientific, SEXP negative) {
    if (TYPEOF(scientific) != STRSXP || TYPEOF(negative) != LGLSXP ||
        XLENGTH(scientific) != XLENGTH(negative)) Rf_error("Invalid decimal columns");
    R_xlen_t n = XLENGTH(scientific);
    SEXP result = PROTECT(Rf_allocVector(STRSXP, n));
    for (R_xlen_t i = 0; i < n; i++) {
        const char *source = CHAR(STRING_ELT(scientific, i));
        char digits[16], text[40];
        size_t count = 0, pos = 0;
        while (*source && *source != 'e') {
            if (*source != '.') {
                if (*source < '0' || *source > '9' || count == sizeof(digits))
                    Rf_error("Invalid decimal mantissa");
                digits[count++] = *source;
            }
            source++;
        }
        if (*source != 'e' || !count) Rf_error("Invalid decimal exponent");
        char *end;
        long exponent = strtol(source + 1, &end, 10);
        if (end == source + 1 || *end || exponent < -324 || exponent > 308)
            Rf_error("Invalid decimal exponent");
        while (count > 1 && digits[count - 1] == '0') count--;
        if (LOGICAL(negative)[i]) text[pos++] = '-';
        if (exponent >= -4 && exponent < 12) {
            if (exponent < 0) {
                text[pos++] = '0';
                text[pos++] = '.';
                for (long k = -1; k > exponent; k--) text[pos++] = '0';
                memcpy(text + pos, digits, count);
                pos += count;
            } else {
                size_t whole = (size_t) exponent + 1;
                for (size_t k = 0; k < whole; k++) text[pos++] = k < count ? digits[k] : '0';
                if (count > whole) {
                    text[pos++] = '.';
                    memcpy(text + pos, digits + whole, count - whole);
                    pos += count - whole;
                }
            }
        } else {
            text[pos++] = digits[0];
            if (count > 1) {
                text[pos++] = '.';
                memcpy(text + pos, digits + 1, count - 1);
                pos += count - 1;
            }
            pos += (size_t) snprintf(text + pos, sizeof(text) - pos, "e%+03ld", exponent);
        }
        SET_STRING_ELT(result, i, Rf_mkCharLen(text, (int) pos));
        if ((i & 65535) == 0) R_CheckUserInterrupt();
    }
    UNPROTECT(1);
    return result;
}
