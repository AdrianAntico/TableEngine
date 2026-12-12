// Fast path for the grid's plain display values. All other R classes and
// number formats stay with the canonical jsonlite writer.
#define R_NO_REMAP
#include <Rinternals.h>
#include <Rversion.h>
#include <algorithm>
#include <cmath>
#include <cstring>
#include <numeric>
#include <string>
#include <vector>

namespace {
bool quoted(std::string& out, SEXP value) {
    if (value == NA_STRING) return false;
    const char* text = CHAR(value);
    out += '"';
    for (const unsigned char* p = reinterpret_cast<const unsigned char*>(text); *p; ++p) {
        if (*p < 32 || *p > 126 || *p == '\\') return false;
        if (*p == '"') out += "\\\"";
        else if (*p == '<') out += "\\u003c";
        else out += static_cast<char>(*p);
    }
    out += '"';
    return true;
}

bool only_names(SEXP x) {
#if R_VERSION >= R_Version(4, 6, 0)
    const R_xlen_t count = R_getAttribCount(x);
    return count == 0 || (count == 1 && R_hasAttrib(x, R_NamesSymbol));
#else
    SEXP attrs = ATTRIB(x);
    return attrs == R_NilValue || (TAG(attrs) == R_NamesSymbol && CDR(attrs) == R_NilValue);
#endif
}

bool only_asis(SEXP x) {
#if R_VERSION >= R_Version(4, 6, 0)
    if (R_getAttribCount(x) != 1 || !R_hasAttrib(x, R_ClassSymbol)) return false;
#else
    SEXP attrs = ATTRIB(x);
    if (attrs == R_NilValue || TAG(attrs) != R_ClassSymbol || CDR(attrs) != R_NilValue) return false;
#endif
    SEXP cls = Rf_getAttrib(x, R_ClassSymbol);
    return TYPEOF(cls) == STRSXP && XLENGTH(cls) == 1 &&
           std::strcmp(CHAR(STRING_ELT(cls, 0)), "AsIs") == 0;
}

bool has_attributes(SEXP x) {
#if R_VERSION >= R_Version(4, 6, 0)
    return R_getAttribCount(x) != 0;
#else
    return ATTRIB(x) != R_NilValue;
#endif
}

bool encode(std::string& out, SEXP x, unsigned depth) {
    if (depth > 64) return false;
    if (x == R_NilValue) { out += "null"; return true; }
    const int type = TYPEOF(x);
    if (type != VECSXP && type != STRSXP && type != LGLSXP &&
        type != INTSXP && type != REALSXP) return false;
    const R_xlen_t n = XLENGTH(x);
    if (type == VECSXP) {
        if (!only_names(x)) return false;
        SEXP names = Rf_getAttrib(x, R_NamesSymbol);
        const bool named = names != R_NilValue;
        std::vector<R_xlen_t> order;
        if (named) {
            order.resize(n);
            std::iota(order.begin(), order.end(), static_cast<R_xlen_t>(0));
            for (R_xlen_t i = 0; i < n; ++i) {
                SEXP name = STRING_ELT(names,i);
                if (name == NA_STRING || !*CHAR(name)) return false;
            }
            std::sort(order.begin(), order.end(), [names](R_xlen_t a, R_xlen_t b) {
                return std::strcmp(CHAR(STRING_ELT(names,a)), CHAR(STRING_ELT(names,b))) < 0;
            });
        }
        out += named ? '{' : '[';
        for (R_xlen_t i = 0; i < n; ++i) {
            if (i) out += ',';
            R_xlen_t at = named ? order[i] : i;
            if (named) {
                SEXP name = STRING_ELT(names,at);
                if (i && !std::strcmp(CHAR(name),CHAR(STRING_ELT(names,order[i-1])))) return false;
                if (!quoted(out,name)) return false;
                out += ':';
            }
            if (!encode(out,VECTOR_ELT(x,at),depth+1)) return false;
        }
        out += named ? '}' : ']';
        return true;
    }

    bool array = n != 1;
    if (has_attributes(x)) {
        if (!only_asis(x)) return false;
        array = true;
    }
    if (array) out += '[';
    for (R_xlen_t i = 0; i < n; ++i) {
        if (i) out += ',';
        if (type == STRSXP) {
            if (!quoted(out,STRING_ELT(x,i))) return false;
        } else if (type == LGLSXP) {
            int v = LOGICAL_ELT(x,i);
            if (v == NA_LOGICAL) return false;
            out += v ? "true" : "false";
        } else if (type == INTSXP) {
            int v = INTEGER_ELT(x,i);
            if (v == NA_INTEGER) return false;
            out += std::to_string(v);
        } else {
            double v = REAL_ELT(x,i);
            if (!std::isfinite(v) || std::fabs(v)>9999 || v!=std::trunc(v) ||
                (v==0 && std::signbit(v))) return false;
            out += std::to_string(static_cast<int>(v));
        }
    }
    if (array) out += ']';
    return true;
}
}

extern "C" SEXP te_grid_wire(SEXP value) {
    try {
        std::string out;
        if (!encode(out,value,0)) return R_NilValue;
        return Rf_mkString(out.c_str());
    } catch (...) {}
    Rf_error("Unable to encode table grid");
}
