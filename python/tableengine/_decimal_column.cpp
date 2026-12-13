#define PY_SSIZE_T_CLEAN
#include <Python.h>
#include <cfenv>
#include <cmath>
#include <cstring>
#include <string>
#include <new>
#include <stdexcept>

// Append the shortest of the 15 and 17 significant-digit general tokens that
// round-trips x. PyOS_double_to_string is the formatter behind format(x, ".15g"),
// so the bytes match _number_token on every platform without depending on
// floating-point std::to_chars/std::from_chars (unavailable before macOS 26).
// Returns false with a Python exception set only when allocation fails.
static bool append_general(std::string &out, double x, bool *delegate) {
    char *token = PyOS_double_to_string(x, 'g', 15, 0, nullptr);
    if (token == nullptr) return false;
    char *end = nullptr;
    const double parsed = PyOS_string_to_double(token, &end, nullptr);
    if (PyErr_Occurred() || end == nullptr || *end != '\0') {
        PyMem_Free(token);
        PyErr_Clear();
        *delegate = true;
        return true;
    }
    if (parsed != x) {
        PyMem_Free(token);
        token = PyOS_double_to_string(x, 'g', 17, 0, nullptr);
        if (token == nullptr) return false;
    }
    try {
        out.append(token, std::strlen(token));
    } catch (...) {
        PyMem_Free(token);
        throw;
    }
    PyMem_Free(token);
    return true;
}

// Produce the same general-format 15/17 significant digits as _number_token.
// In the bounded fixed-notation range the token needs no exponent
// normalization or special-value handling. Delegate other columns to Python.
static PyObject *encode(PyObject *, PyObject *items) {
    if ((!PyList_CheckExact(items) && !PyTuple_CheckExact(items)) ||
        std::fegetround() != FE_TONEAREST) Py_RETURN_NONE;
    const Py_ssize_t n = PySequence_Fast_GET_SIZE(items);
    PyObject **values = PySequence_Fast_ITEMS(items);
    try {
        std::string out("[");
        for (Py_ssize_t i = 0; i < n; ++i) {
            if (i) out += ',';
            if (values[i] == Py_None) {
                out += "null";
                continue;
            }
            if (!PyFloat_CheckExact(values[i])) Py_RETURN_NONE;
            double x = PyFloat_AS_DOUBLE(values[i]);
            double a = std::fabs(x);
            if (a == 0) {
                out += std::signbit(x) ? "-0.0" : "0";
                continue;
            }
            if (!(a >= 1e-4 && a < 1e15)) Py_RETURN_NONE;
            bool delegate = false;
            if (!append_general(out, x, &delegate)) return nullptr;
            if (delegate) Py_RETURN_NONE;
        }
        out += ']';
        return PyUnicode_DecodeASCII(out.data(), static_cast<Py_ssize_t>(out.size()), nullptr);
    } catch (const std::bad_alloc &) {
        return PyErr_NoMemory();
    } catch (const std::length_error &) {
        return PyErr_NoMemory();
    }
}

static PyMethodDef methods[] = {
    {"encode", encode, METH_O, "Encode a fixed-notation float column or return None."},
    {nullptr, nullptr, 0, nullptr}
};
static PyModuleDef module = {PyModuleDef_HEAD_INIT, "_decimal_column", nullptr, -1, methods};
PyMODINIT_FUNC PyInit__decimal_column(void) { return PyModule_Create(&module); }
