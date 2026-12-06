#define PY_SSIZE_T_CLEAN
#include <Python.h>
#include <charconv>
#include <cfenv>
#include <cmath>
#include <string>
#include <new>
#include <stdexcept>

// Produce the same general-format 15/17 significant digits as _number_token.
// In the bounded fixed-notation range charconv needs no locale, exponent
// normalization, or special-value handling. Delegate other columns to Python.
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
            char buf[64];
            auto token = std::to_chars(buf, buf + sizeof(buf), x,
                                       std::chars_format::general, 15);
            if (token.ec != std::errc{}) Py_RETURN_NONE;
            double parsed;
            auto parse = std::from_chars(buf, token.ptr, parsed);
            if (parse.ec != std::errc{} || parse.ptr != token.ptr) Py_RETURN_NONE;
            if (parsed != x) {
                token = std::to_chars(buf, buf + sizeof(buf), x,
                                      std::chars_format::general, 17);
                if (token.ec != std::errc{}) Py_RETURN_NONE;
            }
            out.append(buf, token.ptr);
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
