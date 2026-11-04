"""Representative TableEngine timings. Not a universal performance claim."""
import ctypes, json, time
from ctypes import wintypes
from pathlib import Path
import polars as pl
import tableengine as te


class _ProcessMemoryCounters(ctypes.Structure):
    _fields_ = [
        ('cb', wintypes.DWORD),
        ('PageFaultCount', wintypes.DWORD),
        ('PeakWorkingSetSize', ctypes.c_size_t),
        ('WorkingSetSize', ctypes.c_size_t),
        ('QuotaPeakPagedPoolUsage', ctypes.c_size_t),
        ('QuotaPagedPoolUsage', ctypes.c_size_t),
        ('QuotaPeakNonPagedPoolUsage', ctypes.c_size_t),
        ('QuotaNonPagedPoolUsage', ctypes.c_size_t),
        ('PagefileUsage', ctypes.c_size_t),
        ('PeakPagefileUsage', ctypes.c_size_t),
    ]


def process_memory():
    """Working set and process-lifetime peak. Not part of the timed section."""
    counters = _ProcessMemoryCounters()
    counters.cb = ctypes.sizeof(_ProcessMemoryCounters)
    current = ctypes.windll.kernel32.GetCurrentProcess
    current.restype = wintypes.HANDLE
    info = ctypes.windll.psapi.GetProcessMemoryInfo
    info.argtypes = [wintypes.HANDLE, ctypes.POINTER(_ProcessMemoryCounters), wintypes.DWORD]
    info.restype = wintypes.BOOL
    if not info(current(), ctypes.byref(counters), counters.cb):
        raise OSError('GetProcessMemoryInfo failed')
    return counters.WorkingSetSize, counters.PeakWorkingSetSize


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
    _, save_s = once(lambda: te.save_document(pivoted, path))
    reopened, load_s = once(lambda: te.load_document(path))
    assert reopened == pivoted
    assert plan['pivot']
    working_set, peak_working_set = process_memory()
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
        'working_set_bytes': working_set,
        'peak_working_set_bytes': peak_working_set,
    }


def summarize(samples):
    ordered = sorted(samples)
    mid = ordered[len(ordered) // 2]
    return {'trials': samples, 'min': ordered[0], 'median': mid, 'max': ordered[-1]}


def repeated(rows, output, trials=3):
    cold = []
    warm = []
    for trial in range(trials):
        te.clear_runtime_cache()
        cold_dir = output / f'cold-{rows}-{trial}'
        warm_dir = output / f'warm-{rows}-{trial}'
        cold_dir.mkdir(parents=True, exist_ok=True)
        warm_dir.mkdir(parents=True, exist_ok=True)
        cold.append(measure(rows, cold_dir))
        warm.append(measure(rows, warm_dir))
    keys = [key for key in cold[0] if key.endswith('_s')]
    memory_keys = ['working_set_bytes', 'peak_working_set_bytes']
    return {
        'rows': rows,
        'cold': {key: summarize([sample[key] for sample in cold]) for key in keys},
        'warm': {key: summarize([sample[key] for sample in warm]) for key in keys},
        'cold_memory': {key: summarize([sample[key] for sample in cold]) for key in memory_keys},
        'warm_memory': {key: summarize([sample[key] for sample in warm]) for key in memory_keys},
        'pivot_cells': cold[-1]['pivot_cells'],
        'missing_source_cells': cold[-1]['missing_source_cells'],
        'memory_note': 'working_set_bytes is the process working set after the trial. peak_working_set_bytes is the process lifetime peak and is not reset between trials.',
    }


if __name__ == '__main__':
    out = Path(__import__('sys').argv[1])
    out.mkdir(parents=True, exist_ok=True)
    report = [repeated(1000, out), repeated(20000, out), repeated(100000, out)]
    (out / 'performance.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps(report, indent=2))
