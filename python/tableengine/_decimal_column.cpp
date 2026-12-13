#define PY_SSIZE_T_CLEAN
#include <Python.h>
#include <cmath>
#include <cstring>
#include <string>
#include <new>
#include <stdexcept>

// Append the shortest of the 15 and 17 significant-digit general tokens that
// round-trips x. PyOS_double_to_string is the formatter behind format(x, ".15g"),
// so the bytes match _number_token on every platform without depending on
// floating-point std::to_chars/std::from_chars (unavailable before macOS 26).
static bool append_general(std::string &out, double x) {
    char *token = PyOS_double_to_string(x, 'g', 15, 0, nullptr);
    if (token == nullptr) return false;
    char *end = nullptr;
    const double parsed = PyOS_string_to_double(token, &end, nullptr);
    if (PyErr_Occurred() || end == nullptr || *end != '\0') {
        PyMem_Free(token);
        if (!PyErr_Occurred()) PyErr_SetString(PyExc_RuntimeError, "Invalid decimal token");
        return false;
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

// None means this is not a float column. Nonfinite floats are errors.
static PyObject *encode(PyObject *, PyObject *items) {
    if (!PyList_CheckExact(items) && !PyTuple_CheckExact(items)) Py_RETURN_NONE;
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
            if (!std::isfinite(x)) {
                PyErr_SetString(PyExc_ValueError, "NONFINITE");
                return nullptr;
            }
            if (x == 0) {
                out += std::signbit(x) ? "-0.0" : "0";
            } else if (!append_general(out, x)) {
                return nullptr;
            }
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
    {"encode", encode, METH_O, "Encode nullable floats or return None for other column types."},
    {nullptr, nullptr, 0, nullptr}
};
static PyModuleDef module = {PyModuleDef_HEAD_INIT, "_decimal_column", nullptr, -1, methods};
PyMODINIT_FUNC PyInit__decimal_column(void) { return PyModule_Create(&module); }
