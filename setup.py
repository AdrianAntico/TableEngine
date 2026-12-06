from setuptools import Extension, setup
import sys

setup(ext_modules=[Extension(
    "tableengine._decimal_column",
    sources=["python/tableengine/_decimal_column.cpp"],
    language="c++",
    extra_compile_args=["/std:c++17"] if sys.platform == "win32" else ["-std=c++17"],
    optional=True,
)])
