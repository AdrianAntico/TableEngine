from pathlib import Path
import sys

from setuptools import Extension, setup
from setuptools.command.build_ext import build_ext


class OptionalExtension(build_ext):
    def build_extensions(self):
        super().build_extensions()
        # The wheel tag is chosen before this command runs. Drop a failed
        # optional extension so the wheel stays pure instead of claiming a
        # platform that has no compiled module.
        built = []
        for ext in self.distribution.ext_modules or []:
            if Path(self.get_ext_fullpath(ext.name)).exists() or not ext.optional:
                built.append(ext)
        self.distribution.ext_modules = built
        if not built:
            wheel = self.distribution.get_command_obj("bdist_wheel", create=False)
            if wheel is not None:
                wheel.root_is_pure = True


setup(
    cmdclass={"build_ext": OptionalExtension},
    ext_modules=[Extension(
        "tableengine._decimal_column",
        sources=["python/tableengine/_decimal_column.cpp"],
        language="c++",
        extra_compile_args=["/std:c++17"] if sys.platform == "win32" else ["-std=c++17"],
        optional=True,
    )],
)
