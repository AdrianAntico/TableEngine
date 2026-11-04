"""Representative TableEngine timings. Not a universal performance claim."""
import json
import time
from pathlib import Path
import polars as pl
import tableengine as te


def once(fn):
    start = time.perf_counter()
    value = fn()
    return value, time.perf_counter() - start


def measure(rows, output):
    frame = pl.DataFrame({
        'id': [f'r{i}' for i in range(rows)],
        'region': ['North' if i % 2 == 0 else 'South' for i in range(rows)],
        'period': ['2024' if i % 3 else '2025' for i in range(rows)],
        'amount': [None if i % 17 == 0 else i % 50 for i in range(rows)],
    })
    source, build_s = once(lambda: te.dataset(
        frame, id='bench', key='id', grain=['id'], lineage=['Synthetic benchmark r1'],
        qualifications=['Supplied values. Missing is not zero.'],
        field_metadata={'amount': {'unit': 'visits', 'definition': 'Supplied count'}},
    ))
    document, document_s = once(lambda: te.document([source], id='bench'))
    edited, edit_s = once(lambda: te.command(
        document, expected_revision=0, operation_id='group', mode='grouped', rows=['region'],
    ))
    measure = te.pivot_measure('amount', 'sum', authority='Benchmark owner authorized a sum', missing='exclude')
    proposal, pivot_propose_s = once(lambda: te.propose_pivot(
        edited, rows=['region'], columns=['period'], measures=[measure],
        expected_revision=edited['revision'], operation_id='pivot', rows_are_disjoint=True,
        totals=[{'rows_depth': 0, 'columns_depth': 0}],
    ))
    pivoted, pivot_commit_s = once(lambda: te.commit_proposal(edited, proposal))
    plan, preview_s = once(lambda: te.preview(pivoted))
    path = output / f'bench-{rows}.json'
    _, save_s = once(lambda: te.save(pivoted, path))
    reopened, load_s = once(lambda: te.load(path))
    assert reopened == pivoted
    assert plan['pivot']
    return {
        'rows': rows,
        'build_s': build_s,
        'document_s': document_s,
        'edit_s': edit_s,
        'pivot_propose_s': pivot_propose_s,
        'pivot_commit_s': pivot_commit_s,
        'preview_s': preview_s,
        'save_s': save_s,
        'reopen_s': load_s,
        'pivot_cells': len(plan['pivot']),
        'missing_source_cells': sum(row['values']['amount']['type'] == 'missing' for row in source['rows']),
    }


if __name__ == '__main__':
    out = Path(__import__('sys').argv[1])
    out.mkdir(parents=True, exist_ok=True)
    te.clear_runtime_cache()
    report = [measure(1000, out), measure(20000, out), measure(100000, out)]
    print(json.dumps(report, indent=2))
