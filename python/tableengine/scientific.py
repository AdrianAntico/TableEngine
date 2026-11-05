"""Supplied annotations; no scientific aggregation or suppression inference."""
import copy
from .core import TableError,_scalar,canonical

def suppressed(reason):
    c=dict(type='suppressed',raw=None,reason=reason);_scalar(c);return c

def annotate_source(source, *, suppressions=None, subtotal=None):
    s=copy.deepcopy(source)
    for item in suppressions or []:
        if item['field']==s['key']:raise TableError('IDENTITY_SUPPRESSION')
        matches=[r for r in s['rows'] if r['id']==item['row_id']]
        if len(matches)!=1 or item['field'] not in matches[0]['values']:raise TableError('SUPPRESSION_TARGET')
        matches[0]['values'][item['field']]=suppressed(item['reason'])
    if subtotal is not None:
        from .core import _record_list
        s['subtotals']=_record_list(subtotal, lambda item: isinstance(item, dict) and 'id' in item and 'values' in item and 'constructor' not in item, 'SUBTOTAL_CONTRACT')
    validate_annotations(s);return s

def validate_annotations(s):
    ids=set();fields={f['id'] for f in s['fields']}
    for total in s.get('subtotals',[]):
        if total['id'] in ids or not total['values'] or not set(total['values'])<=fields:raise TableError('SUBTOTAL_CONTRACT')
        ids.add(total['id'])
        for c in total['values'].values():_scalar(c)

def validate_pins(s,l):
    pins=l.get('pinned_rows') or []
    if not pins: return
    if 'remote' in s or l['mode'] not in ('records','grouped','sectioned'):raise TableError('PINNED_ROWS_RESIDENT_RECORDS_REQUIRED')
    identities={canonical(r['id']) for r in s['rows']}
    for pin in pins:
        _scalar(pin)
        if canonical(pin) not in identities:raise TableError('UNKNOWN_PINNED_ROW')
