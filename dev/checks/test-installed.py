from pathlib import Path
import sys
root=Path(__file__).resolve().parents[2];target=Path(sys.argv[1]).resolve();temporary=Path(sys.argv[2]).resolve()
if temporary.exists():raise FileExistsError(temporary)
# Test the active installation. Injecting a checkout can mask a broken wheel.
from importlib.machinery import EXTENSION_SUFFIXES
# A pip --target installation has its own metadata beside the package.
if any(target.glob("tableengine-*.dist-info")):
    sys.path.insert(0,str(target))
import tableengine,pytest
import tableengine._decimal_column as native
assert Path(native.__file__).resolve().parent == Path(tableengine.__file__).resolve().parent
assert any(native.__file__.endswith(ext) for ext in EXTENSION_SUFFIXES)
assert Path(tableengine.__file__).resolve().is_relative_to(target)
print('Testing installed TableEngine:',tableengine.__file__)
raise SystemExit(pytest.main([str(root/'tests'),'-q','-p','no:cacheprovider','--basetemp',str(temporary)]))
