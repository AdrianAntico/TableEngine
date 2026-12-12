from pathlib import Path
import sys
root=Path(__file__).resolve().parents[2];target=Path(sys.argv[1]).resolve();temporary=Path(sys.argv[2]).resolve()
if temporary.exists():raise FileExistsError(temporary)
sys.path.insert(0,str(target))
import tableengine,pytest
assert Path(tableengine.__file__).resolve().is_relative_to(target)
print('Testing installed TableEngine:',tableengine.__file__)
raise SystemExit(pytest.main([str(root/'tests'),'-q','-p','no:cacheprovider','--basetemp',str(temporary)]))
