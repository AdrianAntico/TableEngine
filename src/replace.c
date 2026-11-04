#define R_NO_REMAP
#include <R.h>
#include <Rinternals.h>
#ifdef _WIN32
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#else
#include <stdio.h>
#endif

SEXP te_replace_file(SEXP source, SEXP dest) {
  if (TYPEOF(source) != STRSXP || TYPEOF(dest) != STRSXP || LENGTH(source) != 1 || LENGTH(dest) != 1)
    return Rf_ScalarLogical(0);
  const char *src = Rf_translateCharUTF8(STRING_ELT(source, 0));
  const char *dst = Rf_translateCharUTF8(STRING_ELT(dest, 0));
#ifdef _WIN32
  int ns = MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, src, -1, NULL, 0);
  int nd = MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, dst, -1, NULL, 0);
  if (ns <= 0 || nd <= 0) return Rf_ScalarLogical(0);
  wchar_t *ws = (wchar_t *) R_alloc((size_t) ns, sizeof(wchar_t));
  wchar_t *wd = (wchar_t *) R_alloc((size_t) nd, sizeof(wchar_t));
  MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, src, -1, ws, ns);
  MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, dst, -1, wd, nd);
  BOOL ok = MoveFileExW(ws, wd, MOVEFILE_REPLACE_EXISTING | MOVEFILE_WRITE_THROUGH);
  return Rf_ScalarLogical(ok ? 1 : 0);
#else
  return Rf_ScalarLogical(rename(src, dst) == 0);
#endif
}
