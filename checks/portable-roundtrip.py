"""Python to R to Python, then R to Python to R, for one supplied document."""
import hashlib, json, subprocess, sys
from pathlib import Path
import polars as pl

def main(python_target, r_library, output, rscript):
    target = Path(python_target).resolve()
    sys.path.insert(0, str(target))
    import tableengine as te
    assert Path(te.__file__).resolve().is_relative_to(target)
    out = Path(output).resolve()
    out.mkdir(parents=True)
    source = te.dataset(
        pl.DataFrame({
            'id': ['a1', 'a2'],
            'region': ['North', 'South'],
            'note': ['line "one"', 'line\ntwo'],
            'amount': pl.Series([0, None], dtype=pl.Int64),
            'signed': [-0.0, 0.0],
        }),
        id='observations', key='id', grain=['id'], lineage=['Round-trip owner r1'],
        qualifications=['Zero, missing, escaped text, and signed zero stay distinct.'],
        field_metadata={'amount': te.field(unit='visits', definition='Supplied count.')},
    )
    py_path = out / 'python-document.json'
    te.save_document(te.document([source], id='roundtrip'), py_path)
    r_file = out / 'roundtrip.R'
    r_file.write_text(
        "args <- commandArgs(TRUE)\n"
        ".libPaths(c(args[[1]], .libPaths()))\n"
        "library(TableEngine)\n"
        "out <- args[[2]]\n"
        "loaded <- load_document(file.path(out, 'python-document.json'))\n"
        "stopifnot(loaded$sources[[1]]$rows[[1]]$values$amount$raw == '0')\n"
        "stopifnot(loaded$sources[[1]]$rows[[1]]$values$amount$type == 'integer')\n"
        "stopifnot(loaded$sources[[1]]$rows[[2]]$values$amount$type == 'missing')\n"
        "stopifnot(is.null(loaded$sources[[1]]$rows[[2]]$values$amount$raw))\n"
        "stopifnot(loaded$sources[[1]]$rows[[1]]$values$signed$raw == '-0')\n"
        "stopifnot(loaded$sources[[1]]$rows[[2]]$values$signed$raw == '0')\n"
        "stopifnot(grepl(intToUtf8(10L), loaded$sources[[1]]$rows[[2]]$values$note$raw, fixed=TRUE))\n"
        "save_document(loaded, file.path(out, 'r-reopened.json'))\n"
        "origin <- dataset(data.table::data.table(id=c('a1','a2'), region=c('North','South'), note=c('line \"one\"', paste0('line', intToUtf8(10L), 'two')), amount=c(0L, NA_integer_), signed=c(-0, 0)),\n"
        "  id='observations', key='id', grain='id', lineage='Round-trip owner r1',\n"
        "  qualifications='Zero, missing, escaped text, and signed zero stay distinct.',\n"
        "  field_metadata=list(amount=field(unit='visits', definition='Supplied count.')))\n"
        "made <- document(list(origin), id='roundtrip')\n"
        "save_document(made, file.path(out, 'r-document.json'))\n"
        "digest_con <- file(file.path(out, 'r-digests.txt'), open='wb')\n"
        "writeLines(c(portable_digest(loaded), portable_digest(made)), digest_con, sep='\\n', useBytes=TRUE)\n"
        "close(digest_con)\n"
        "choices <- recommend(made, 'compare', rows='region', measures='amount')\n"
        "jsonlite::write_json(choices, file.path(out, 'r-recommendations.json'), auto_unbox=TRUE, null='null')\n"
        "cat('PASS R round trip\\n')\n",
        encoding='utf-8')
    subprocess.run([rscript, str(r_file), str(Path(r_library).resolve()), str(out)], check=True)
    original = te.load_document(py_path)
    assert te.load_document(out / 'r-reopened.json') == original
    assert (out / 'python-document.json').read_bytes() == (out / 'r-reopened.json').read_bytes()
    r_document = te.load_document(out / 'r-document.json')
    te.save_document(r_document, out / 'python-reopened-r.json')
    assert r_document['sources'][0]['rows'][0]['values']['signed']['raw'] == '-0'
    assert r_document['sources'][0]['rows'][1]['values']['amount']['type'] == 'missing'
    assert (out / 'r-document.json').read_bytes() == (out / 'python-reopened-r.json').read_bytes()
    parsed = json.loads((out / 'r-recommendations.json').read_text(encoding='utf-8'))
    for item in parsed['recommendations']:
        for shelf in ('rows', 'columns', 'values'):
            assert isinstance(item['field_usage'][shelf], list), shelf
    def file_digest(path):
        body = path.read_bytes()
        assert body.endswith(b'\n') and b'\r' not in body
        return hashlib.sha256(body[:-1]).hexdigest()
    r_digests = (out / 'r-digests.txt').read_text(encoding='utf-8').splitlines()
    assert r_digests[0] == te.portable_digest(original) == file_digest(py_path)
    assert r_digests[1] == te.portable_digest(r_document) == file_digest(out / 'r-document.json')
    print(json.dumps({'python_to_r_to_python': True, 'r_to_python_to_r': True, 'bytes_equal': True, 'shelves_are_arrays': True, 'portable_digest_equal': True}))

if __name__ == '__main__':
    main(*sys.argv[1:5])
