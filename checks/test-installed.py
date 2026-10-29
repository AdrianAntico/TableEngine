from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1];target=Path(sys.argv[1]).resolve();temporary=Path(sys.argv[2]).resolve()
if temporary.exists():raise FileExistsError(temporary)
sys.path.insert(0,str(target))
import tableintelligence,pytest
assert Path(tableintelligence.__file__).resolve().is_relative_to(target)
print('Testing installed TI:',tableintelligence.__file__)
raise SystemExit(pytest.main([str(root/'tests'),'-q','-p','no:cacheprovider','--basetemp',str(temporary)]))
