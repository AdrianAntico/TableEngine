#define R_NO_REMAP
#include <R.h>
#include <Rinternals.h>
#ifdef _WIN32
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <bcrypt.h>
#endif

/* Hash exactly the already encoded UTF-8 JSON bytes. Leave failure and
   non-Windows hosts on the existing digest::digest SHA-256 implementation. */
SEXP te_system_sha256(SEXP text) {
#ifdef _WIN32
    SEXP json = STRING_ELT(text, 0);
    BCRYPT_ALG_HANDLE algorithm = NULL;
    BCRYPT_HASH_HANDLE hash = NULL;
    unsigned char bytes[32];
    NTSTATUS status = BCryptOpenAlgorithmProvider(&algorithm, BCRYPT_SHA256_ALGORITHM, NULL, 0);
    if (status >= 0)
        status = BCryptCreateHash(algorithm, &hash, NULL, 0, NULL, 0, 0);
    if (status >= 0)
        status = BCryptHashData(hash, (PUCHAR)CHAR(json), (ULONG)LENGTH(json), 0);
    if (status >= 0)
        status = BCryptFinishHash(hash, bytes, sizeof(bytes), 0);
    if (hash) BCryptDestroyHash(hash);
    if (algorithm) BCryptCloseAlgorithmProvider(algorithm, 0);
    if (status >= 0) {
        static const char hex[] = "0123456789abcdef";
        char out[65];
        for (int i = 0; i < 32; i++) {
            out[2*i] = hex[bytes[i] >> 4];
            out[2*i+1] = hex[bytes[i] & 15];
        }
        out[64] = '\0';
        return Rf_mkString(out);
    }
#endif
    return R_NilValue;
}
