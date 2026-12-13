import sys

from setuptools import Extension, setup

# The accelerator is required. A compiler failure stops the build instead of
# producing a pure wheel that claims a platform without its compiled module.
setup(
    ext_modules=[Extension(
        "tableengine._decimal_column",
        sources=["python/tableengine/_decimal_column.cpp"],
        language="c++",
        extra_compile_args=["/std:c++17"] if sys.platform == "win32" else ["-std=c++17"],
        optional=False,
    )],
)
