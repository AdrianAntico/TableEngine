"""Column-backed resident rows.

Typed row objects are built when an operation addresses one row. Construction,
validation, canonical text, and pivot aggregation read the columns.
"""
import hashlib, json, math, re


def _fail(code):
    from .core import TableError
    raise TableError(code)


def _same(type_, raw, reason, want):
    if not isinstance(want, dict):
        return False
    if type_ != want.get('type') or raw != want.get('raw'):
        return False
    if 'reason' in want:
        return reason == want.get('reason')
    return reason is None


class _CellView:
    def __init__(self, rows, index, field, ident=False):
        self._rows = rows
        self._index = index
        self._field = field
        self._ident = ident

    def to_cell(self):
        if self._ident:
            reason = None if self._rows.id_reason is None else self._rows.id_reason[self._index]
            cell = {'type': self._rows.id_type[self._index], 'raw': self._rows.id_raw[self._index]}
        else:
            types, raws, reasons = self._rows.columns[self._field]
            reason = None if reasons is None else reasons[self._index]
            cell = {'type': types[self._index], 'raw': raws[self._index]}
        if reason is not None:
            cell['reason'] = reason
        return cell

    def __getitem__(self, key):
        return self.to_cell()[key]

    def get(self, key, default=None):
        return self.to_cell().get(key, default)

    def __setitem__(self, key, value):
        cell = self.to_cell()
        cell[key] = value
        self._rows.write_cell(self._index, self._field, cell, ident=self._ident)

    def __eq__(self, other):
        if isinstance(other, _CellView):
            other = other.to_cell()
        return self.to_cell() == other

    def __deepcopy__(self, memo):
        import copy
        return copy.deepcopy(self.to_cell(), memo)

    def __repr__(self):
        return repr(self.to_cell())


class _ValuesView:
    def __init__(self, rows, index):
        self._rows = rows
        self._index = index

    def __getitem__(self, field):
        if field not in self._rows.columns:
            raise KeyError(field)
        return _CellView(self._rows, self._index, field, ident=False)

    def __setitem__(self, field, value):
        if field not in self._rows.columns:
            _fail('ROW_SCHEMA')
        self._rows.write_cell(self._index, field, value, ident=False)

    def __eq__(self, other):
        if isinstance(other, _ValuesView):
            other = other.to_dict()
        return self.to_dict() == other

    def __iter__(self):
        return iter(self._rows.columns)

    def __len__(self):
        return len(self._rows.columns)

    def keys(self):
        return self._rows.columns.keys()

    def to_dict(self):
        return {field: self._rows.cell_dict(field, self._index) for field in self._rows.columns}

    def __deepcopy__(self, memo):
        import copy
        return copy.deepcopy(self.to_dict(), memo)


class _RowView:
    def __init__(self, rows, index):
        self._rows = rows
        self._index = index

    def __getitem__(self, key):
        if key == 'id':
            return _CellView(self._rows, self._index, None, ident=True)
        if key == 'values':
            return _ValuesView(self._rows, self._index)
        raise KeyError(key)

    def __setitem__(self, key, value):
        if key == 'id':
            self._rows.write_cell(self._index, self._rows.key, value, ident=True)
            return
        if key == 'values':
            if not isinstance(value, dict):
                _fail('ROW_SCHEMA')
            for field in self._rows.columns:
                if field not in value:
                    _fail('ROW_SCHEMA')
                self._rows.write_cell(self._index, field, value[field], ident=False)
            return
        _fail('ROW_SCHEMA')

    def __eq__(self, other):
        if isinstance(other, _RowView):
            other = other.to_row()
        return self.to_row() == other

    def __len__(self):
        return 2

    def to_row(self):
        return self._rows.row_dict(self._index)

    def __deepcopy__(self, memo):
        import copy
        return copy.deepcopy(self.to_row(), memo)

    def __repr__(self):
        return repr(self.to_row())


class ColumnRows(list):
    """Resident rows stored as parallel typed columns. The list itself stays empty."""

    def __init__(self, key, columns, id_type, id_raw, id_reason=None):
        super().__init__()
        self.key = key
        self.columns = columns
        self.id_type = id_type
        self.id_raw = id_raw
        self.id_reason = id_reason
        self._n = len(id_type)
        self._clock = None
        self._dirty = False
        self._token = None
        self._marker = None
        self._reductions = None

    @classmethod
    def from_state(cls, key, columns, id_type, id_raw, id_reason):
        copied = {name: (list(types), list(raws), None if reasons is None else list(reasons)) for name, (types, raws, reasons) in columns.items()}
        return cls(key, copied, list(id_type), list(id_raw), None if id_reason is None else list(id_reason))

    @classmethod
    def from_decoded(cls, rows, key):
        """Fold already-parsed row objects into columns and drop the object graph."""
        if not rows or not isinstance(rows[0], dict):
            return rows
        sample = rows[0]
        values = sample.get('values')
        ident = sample.get('id')
        if not isinstance(values, dict) or not isinstance(ident, dict) or key not in values:
            return rows
        fields = list(values)
        n = len(rows)
        types = {field: [None] * n for field in fields}
        raws = {field: [None] * n for field in fields}
        reasons = {field: [None] * n for field in fields}
        saw = {field: False for field in fields}
        id_type = [None] * n
        id_raw = [None] * n
        id_reason = [None] * n
        saw_id = False
        for index, row in enumerate(rows):
            if not isinstance(row, dict):
                return rows
            cell = row.get('id')
            got = row.get('values')
            if not isinstance(cell, dict) or not isinstance(got, dict):
                return rows
            id_type[index] = cell.get('type')
            id_raw[index] = cell.get('raw')
            if 'reason' in cell:
                saw_id = True
                id_reason[index] = cell.get('reason')
            for field in fields:
                item = got.get(field)
                if not isinstance(item, dict):
                    return rows
                types[field][index] = item.get('type')
                raws[field][index] = item.get('raw')
                if 'reason' in item:
                    saw[field] = True
                    reasons[field][index] = item.get('reason')
        columns = {field: (types[field], raws[field], reasons[field] if saw[field] else None) for field in fields}
        return cls(key, columns, id_type, id_raw, id_reason if saw_id else None)

    @classmethod
    def from_frame(cls, frame, key):
        import polars as pl
        from .core import TableError, cell
        columns = {}
        for name in frame.columns:
            columns[name] = _parts(frame.get_column(name), pl, cell, TableError)
        if key not in columns:
            raise TableError('KEY_REQUIRED')
        types, raws, reasons = columns[key]
        return cls(key, columns, list(types), list(raws), None if reasons is None else list(reasons))

    def __reduce__(self):
        return (ColumnRows.from_state, (self.key, self.columns, self.id_type, self.id_raw, self.id_reason))

    def __deepcopy__(self, memo):
        cloned = ColumnRows.from_state(self.key, self.columns, self.id_type, self.id_raw, self.id_reason)
        memo[id(self)] = cloned
        return cloned

    def __len__(self):
        return self._n

    def __iter__(self):
        for index in range(self._n):
            yield _RowView(self, index)

    def __getitem__(self, index):
        if isinstance(index, slice):
            return [self.row_dict(i) for i in range(*index.indices(self._n))]
        if isinstance(index, int):
            if index < 0:
                index += self._n
            if index < 0 or index >= self._n:
                raise IndexError(index)
            return _RowView(self, index)
        _fail('SCHEMA: row')

    def __setitem__(self, index, value):
        if not isinstance(index, int):
            _fail('SCHEMA: row')
        if index < 0:
            index += self._n
        if not isinstance(value, dict) or 'id' not in value or 'values' not in value:
            _fail('SCHEMA: row')
        self.write_cell(index, self.key, value['id'], ident=True)
        for field in self.columns:
            if field not in value['values']:
                _fail('ROW_SCHEMA')
            self.write_cell(index, field, value['values'][field], ident=False)

    def __eq__(self, other):
        if isinstance(other, ColumnRows):
            return self.content_token() == other.content_token() and self.key == other.key
        if isinstance(other, list):
            return len(other) == self._n and all(self.row_dict(i) == other[i] for i in range(self._n))
        return NotImplemented

    def append(self, value):
        _fail('SCHEMA: row')

    def extend(self, values):
        _fail('SCHEMA: row')

    def _touch(self):
        self._dirty = True
        self._token = None
        self._marker = None
        self._reductions = None
        clock = self._clock
        if clock is not None:
            clock[0] += 1

    def write_cell(self, index, field, cell, ident=False):
        if not isinstance(cell, dict) or 'type' not in cell or 'raw' not in cell:
            _fail('SCHEMA: cell')
        type_ = cell['type']
        raw = cell['raw']
        reason = cell.get('reason', None)
        if ident or field == self.key:
            self.id_type[index] = type_
            self.id_raw[index] = raw
            self.id_reason = _write_reason(self.id_reason, self._n, index, reason)
            field = self.key
        types, raws, reasons = self.columns[field]
        types[index] = type_
        raws[index] = raw
        reasons = _write_reason(reasons, self._n, index, reason)
        self.columns[field] = (types, raws, reasons)
        if field == self.key and not ident:
            self.id_type[index] = type_
            self.id_raw[index] = raw
            self.id_reason = _write_reason(self.id_reason, self._n, index, reason)
        self._touch()

    def cell_dict(self, field, index):
        types, raws, reasons = self.columns[field]
        cell = {'type': types[index], 'raw': raws[index]}
        if reasons is not None and reasons[index] is not None:
            cell['reason'] = reasons[index]
        return cell

    def row_dict(self, index):
        ident = {'type': self.id_type[index], 'raw': self.id_raw[index]}
        if self.id_reason is not None and self.id_reason[index] is not None:
            ident['reason'] = self.id_reason[index]
        return {'id': ident, 'values': {field: self.cell_dict(field, index) for field in self.columns}}

    def materialize(self):
        return [self.row_dict(i) for i in range(self._n)]

    def content_token(self):
        if self._token is not None:
            return self._token
        digest = hashlib.sha256()
        digest.update(self.key.encode())
        digest.update(b'\0')
        digest.update(str(self._n).encode())
        _hash_seq(digest, self.id_type)
        _hash_seq(digest, self.id_raw)
        _hash_seq(digest, self.id_reason)
        for name in sorted(self.columns):
            types, raws, reasons = self.columns[name]
            digest.update(name.encode())
            _hash_seq(digest, types)
            _hash_seq(digest, raws)
            _hash_seq(digest, reasons)
        self._token = digest.digest()
        return self._token

    def json_array(self):
        n = self._n
        if n == 0:
            return '[]'
        fields = sorted(self.columns)
        id_json = _cells_json(self.id_type, self.id_raw, self.id_reason)
        columns = [_cells_json(*self.columns[field]) for field in fields]
        prefixes = [json.dumps(field, ensure_ascii=False) + ':' for field in fields]
        nfield = len(fields)
        bits = []
        append = bits.append
        for index in range(n):
            if index:
                append(',')
            append('{"id":')
            append(id_json[index])
            append(',"values":{')
            for pos in range(nfield):
                if pos:
                    append(',')
                append(prefixes[pos])
                append(columns[pos][index])
            append('}}')
        return '[' + ''.join(bits) + ']'

    def validate_cells(self, fields, key):
        from .core import TableError, _joined_fails, _INT_LINE, _NUM_LINE
        if key not in self.columns or self.key != key or list(self.columns) != list(fields):
            # Field identity is the column set. Stored order follows the frame, not the shelf.
            if key not in self.columns or self.key != key or set(self.columns) != set(fields):
                raise TableError('ROW_IDENTITY')
        types, raws, reasons = self.columns[key]
        if self.id_type != types or self.id_raw != raws or not _reason_columns_equal(self.id_reason, reasons):
            raise TableError('ROW_IDENTITY')
        seen = set()
        for type_, raw in zip(self.id_type, self.id_raw):
            if type_ in ('missing', 'suppressed') or (type_, raw) in seen:
                raise TableError('ROW_IDENTITY')
            seen.add((type_, raw))
        integers = []
        numbers = []
        _collect(self.id_type, self.id_raw, self.id_reason, integers, numbers)
        for field in fields:
            _collect(*self.columns[field], integers, numbers)
        if _joined_fails(integers, _INT_LINE):
            raise TableError('INTEGER_RAW')
        if _joined_fails([raw for _, raw in numbers], _NUM_LINE):
            raise TableError('NUMBER_RAW')
        for kind, raw in numbers:
            if kind != 'number':
                continue
            try:
                if not math.isfinite(float(raw)):
                    raise ValueError()
            except Exception:
                raise TableError('NUMBER_RAW')

    def require_unique(self, fields):
        seen = set()
        cols = [self.columns[field] for field in fields]
        for index in range(self._n):
            token = tuple((cols[j][0][index], cols[j][1][index]) for j in range(len(fields)))
            if token in seen:
                _fail('PIVOT_DUPLICATE_GRAIN')
            seen.add(token)

    def any_equal(self, field, want):
        types, raws, reasons = self.columns[field]
        for index in range(self._n):
            reason = None if reasons is None else reasons[index]
            if _same(types[index], raws[index], reason, want):
                return True
        return False

    def where(self, filters):
        keep = [True] * self._n
        for spec in filters:
            types, raws, reasons = self.columns[spec['field']]
            want = spec['value']
            for index in range(self._n):
                if not keep[index]:
                    continue
                reason = None if reasons is None else reasons[index]
                if not _same(types[index], raws[index], reason, want):
                    keep[index] = False
        return self.take([index for index, flag in enumerate(keep) if flag])

    def take(self, indexes):
        def pick(values):
            return None if values is None else [values[index] for index in indexes]
        columns = {name: (pick(types), pick(raws), pick(reasons)) for name, (types, raws, reasons) in self.columns.items()}
        return ColumnRows(self.key, columns, pick(self.id_type), pick(self.id_raw), pick(self.id_reason))

    def marker(self):
        cached = self._marker
        if cached is not None:
            return cached
        digest = hashlib.sha256()
        for type_, raw in zip(self.id_type, self.id_raw):
            digest.update(str(type_ or '').encode())
            digest.update(b'\x1f')
            if raw is not None:
                digest.update(str(raw).encode())
            digest.update(b'\n')
        cached = digest.hexdigest()
        self._marker = cached
        return cached

    def scope_keys(self, dims):
        from .core import canonical
        n = self._n
        if not dims:
            key = canonical([])
            return [key] * n, {key: {}}
        cols = [self.columns[field] for field in dims]
        raws = []
        uniform = True
        for types, values, reasons in cols:
            if reasons is not None or not types or any(kind != types[0] for kind in types):
                uniform = False
                break
            raws.append(values)
        keys = [None] * n
        reps = {}
        cache = {}
        width = len(dims)
        if uniform:
            if width == 1:
                column = raws[0]
                field = dims[0]
                for index in range(n):
                    token = column[index]
                    hit = cache.get(token)
                    if hit is None:
                        cells = [self.cell_dict(field, index)]
                        hit = canonical(cells)
                        cache[token] = hit
                        reps[hit] = {field: cells[0]}
                    keys[index] = hit
                return keys, reps
            if width == 2:
                left, right = raws
                first, second = dims
                for index in range(n):
                    token = (left[index], right[index])
                    hit = cache.get(token)
                    if hit is None:
                        cells = [self.cell_dict(first, index), self.cell_dict(second, index)]
                        hit = canonical(cells)
                        cache[token] = hit
                        reps[hit] = {first: cells[0], second: cells[1]}
                    keys[index] = hit
                return keys, reps
            for index in range(n):
                token = tuple(raws[j][index] for j in range(width))
                hit = cache.get(token)
                if hit is None:
                    cells = [self.cell_dict(field, index) for field in dims]
                    hit = canonical(cells)
                    cache[token] = hit
                    reps[hit] = {field: cells[pos] for pos, field in enumerate(dims)}
                keys[index] = hit
            return keys, reps
        for index in range(n):
            token = tuple((cols[j][0][index], cols[j][1][index], None if cols[j][2] is None else cols[j][2][index]) for j in range(width))
            hit = cache.get(token)
            if hit is None:
                cells = [self.cell_dict(field, index) for field in dims]
                hit = canonical(cells)
                cache[token] = hit
                reps[hit] = {field: cells[pos] for pos, field in enumerate(dims)}
            keys[index] = hit
        return keys, reps

    def reduction_frame(self, fields, method):
        cache = self._reductions
        if cache is None:
            cache = {}
            self._reductions = cache
        signature = (tuple(fields), method)
        cached = cache.get(signature)
        if cached is not None:
            return cached
        n = self._n
        state = [0] * n
        cols = [[None] * n for _ in fields]
        distinct = method == 'distinct_count'
        canons = [None] * n if distinct else None
        series = [self.columns[name] for name in fields]
        width = len(fields)
        counting = method in ('count', 'distinct_count')
        limit = 9007199254740992
        for index in range(n):
            suppressed = False
            missing = False
            kinds = [None] * width
            for j in range(width):
                kind = series[j][0][index]
                kinds[j] = kind
                if kind == 'suppressed':
                    suppressed = True
                elif kind == 'missing':
                    missing = True
            if suppressed:
                state[index] = 2
                continue
            if missing:
                state[index] = 1
                continue
            if counting:
                if distinct:
                    canons[index] = json.dumps(self.cell_dict(fields[0], index), sort_keys=True, separators=(',', ':'), ensure_ascii=False)
                continue
            bad = False
            big = False
            numbers = [None] * width
            for pos, kind in enumerate(kinds):
                raw = series[pos][1][index]
                if kind == 'integer':
                    iv = int(raw)
                    if iv > limit or iv < -limit:
                        big = True
                        break
                    numbers[pos] = float(iv)
                elif kind == 'number':
                    numbers[pos] = float(raw)
                else:
                    bad = True
                    break
            if big:
                state[index] = 4
            elif bad:
                state[index] = 3
            else:
                for pos, number in enumerate(numbers):
                    cols[pos][index] = number
        cached = (state, cols, canons)
        cache[signature] = cached
        return cached


def _write_reason(reasons, n, index, reason):
    if reason is None and reasons is None:
        return None
    if reasons is None:
        reasons = [None] * n
    reasons[index] = reason
    if all(item is None for item in reasons):
        return None
    return reasons


def _reason_columns_equal(left, right):
    if left is None and right is None:
        return True
    if left is None:
        return all(item is None for item in right)
    if right is None:
        return all(item is None for item in left)
    return left == right


def _hash_seq(digest, values):
    digest.update(b'\0')
    if values is None:
        digest.update(b'-')
        return
    for item in values:
        digest.update(b'\x1e' if item is None else str(item).encode())
        digest.update(b'\n')


def _parts(series, pl, cell, error):
    dtype = series.dtype
    if dtype == pl.Boolean:
        types, raws = [], []
        for value in series.to_list():
            if value is None:
                types.append('missing')
                raws.append(None)
            else:
                types.append('boolean')
                raws.append('true' if value else 'false')
        return types, raws, None
    if getattr(dtype, 'is_integer', lambda: False)():
        raws = series.cast(pl.Utf8).to_list()
        return ['missing' if value is None else 'integer' for value in raws], raws, None
    if getattr(dtype, 'is_float', lambda: False)():
        types, raws = [], []
        for value in series.to_list():
            if value is None:
                types.append('missing')
                raws.append(None)
            elif not math.isfinite(value):
                raise error('NONFINITE')
            else:
                types.append('number')
                raws.append(format(value, '.17g'))
        return types, raws, None
    if dtype == pl.Utf8 or dtype == getattr(pl, 'String', pl.Utf8):
        raws = series.to_list()
        return ['missing' if value is None else 'string' for value in raws], raws, None
    types, raws, reasons = [], [], []
    saw = False
    for value in series.to_list():
        encoded = cell(value)
        types.append(encoded['type'])
        raws.append(encoded['raw'])
        reason = encoded.get('reason')
        reasons.append(reason)
        saw = saw or reason is not None
    return types, raws, reasons if saw else None


def _collect(types, raws, reasons, integers, numbers):
    from .core import TableError
    allowed = {'missing', 'string', 'integer', 'decimal', 'number', 'boolean', 'suppressed'}
    for index, type_ in enumerate(types):
        raw = raws[index]
        reason = None if reasons is None else reasons[index]
        if type_ not in allowed:
            raise TableError('SCHEMA: cell')
        if type_ == 'suppressed':
            if raw is not None or not isinstance(reason, str) or not reason:
                raise TableError('SUPPRESSION_CONTRACT')
            continue
        if reason is not None:
            raise TableError('UNEXPECTED_REASON')
        if type_ == 'missing':
            if raw is not None:
                raise TableError('MISSING_RAW')
            continue
        if not isinstance(raw, str):
            raise TableError('RAW_TEXT_REQUIRED')
        if type_ == 'integer':
            integers.append(raw)
        elif type_ in ('decimal', 'number'):
            numbers.append((type_, raw))
        elif type_ == 'boolean' and raw not in ('true', 'false'):
            raise TableError('BOOLEAN_RAW')


_ESCAPE_RE = re.compile(r'[\x00-\x1f"\\]')
_TYPE_QUOTED = {
    'missing': '"missing"',
    'string': '"string"',
    'integer': '"integer"',
    'decimal': '"decimal"',
    'number': '"number"',
    'boolean': '"boolean"',
    'suppressed': '"suppressed"',
}


def _quote_json(text):
    if isinstance(text, str) and _ESCAPE_RE.search(text) is None:
        return '"' + text + '"'
    return json.dumps(text, ensure_ascii=False, allow_nan=False)


def _raws_are_plain(raws):
    """True when every raw can be wrapped in quotes without JSON escaping."""
    parts = []
    for raw in raws:
        if raw is None or raw == '':
            continue
        if not isinstance(raw, str):
            return False
        parts.append(raw)
    return _ESCAPE_RE.search(''.join(parts)) is None


def _cells_json(types, raws, reasons):
    n = len(types)
    out = [None] * n
    quote = _quote_json
    known = _TYPE_QUOTED.get
    plain = _raws_are_plain(raws)
    plain_reason = reasons is None or _raws_are_plain(reasons)
    if reasons is None:
        for index in range(n):
            type_json = known(types[index])
            if type_json is None:
                type_json = quote(types[index])
            raw = raws[index]
            if raw is None:
                out[index] = '{"raw":null,"type":' + type_json + '}'
            elif isinstance(raw, str):
                raw_json = '"' + raw + '"' if plain else quote(raw)
                out[index] = '{"raw":' + raw_json + ',"type":' + type_json + '}'
            else:
                out[index] = json.dumps(
                    {'raw': raw, 'type': types[index]},
                    sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False,
                )
        return out
    for index in range(n):
        raw = raws[index]
        reason = reasons[index]
        type_name = types[index]
        type_json = known(type_name)
        if type_json is None:
            type_json = quote(type_name)
        if isinstance(type_name, str) and (raw is None or isinstance(raw, str)) and (reason is None or isinstance(reason, str)):
            raw_json = 'null' if raw is None else ('"' + raw + '"' if plain else quote(raw))
            if reason is None:
                out[index] = '{"raw":' + raw_json + ',"type":' + type_json + '}'
            else:
                reason_json = '"' + reason + '"' if plain_reason else quote(reason)
                out[index] = '{"raw":' + raw_json + ',"reason":' + reason_json + ',"type":' + type_json + '}'
        else:
            cell = {'raw': raw, 'type': type_name}
            if reason is not None:
                cell['reason'] = reason
            out[index] = json.dumps(cell, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False)
    return out


def try_extract(text):
    """Replace uniform row arrays above 4,000 rows with column stores.

    Anything else returns None and the caller parses the original text.
    """
    if '"rows"' not in text:
        return None
    try:
        shell, stores = _scan_rows(text)
    except Exception:
        return None
    if not stores:
        return None
    return {'text': shell, 'stores': stores}


def _scan_rows(text):
    n = len(text)
    i = 0
    spans = []
    stores = []
    while i < n:
        if text[i] != '"':
            i += 1
            continue
        decoded, after = _parse_string(text, i)
        if decoded == 'rows':
            j = _skip_ws(text, after)
            if j < n and text[j] == ':':
                j = _skip_ws(text, j + 1)
                if j < n and text[j] == '[':
                    end, store = _try_array(text, j)
                    if store is not None:
                        spans.append((j, end))
                        stores.append(store)
                        i = end
                        continue
        i = after
    if not stores:
        return None, []
    pieces = []
    cursor = 0
    for index, (start, end) in enumerate(spans):
        pieces.append(text[cursor:start])
        pieces.append('["TIROWS%08d"]' % (index + 1))
        cursor = end
    pieces.append(text[cursor:])
    return ''.join(pieces), stores


def _skip_ws(text, i):
    n = len(text)
    while i < n and text[i] in ' \n\r\t':
        i += 1
    return i


def _parse_string(text, i):
    if text[i] != '"':
        raise ValueError('string')
    i += 1
    out = []
    n = len(text)
    while i < n:
        c = text[i]
        i += 1
        if c == '"':
            return ''.join(out), i
        if c == '\\':
            e = text[i]
            i += 1
            if e == 'u':
                cp = int(text[i:i + 4], 16)
                i += 4
                out.append(chr(cp))
            elif e == 'b':
                out.append('\b')
            elif e == 'f':
                out.append('\f')
            elif e == 'n':
                out.append('\n')
            elif e == 'r':
                out.append('\r')
            elif e == 't':
                out.append('\t')
            else:
                out.append(e)
        else:
            out.append(c)
    raise ValueError('string')


def _try_array(text, start):
    """Parse one rows array. Return (end, ColumnRows) or (start, None)."""
    count = _Parser(text, start)
    if not count.count_array() or count.nrows <= 4000 or count.nfield < 1:
        return start, None
    fill = _Parser(text, start)
    fill.names = count.names
    fill.nfield = count.nfield
    fill.nrows = count.nrows
    if not fill.fill_array():
        return start, None
    key = 'id' if 'id' in fill.names else fill.names[0]
    columns = {name: (fill.types[name], fill.raws[name], _blank_reason(fill.reasons[name])) for name in fill.names}
    store = ColumnRows(key, columns, fill.id_type, fill.id_raw, _blank_reason(fill.id_reason))
    return fill.i, store


def _blank_reason(values):
    if all(item is None for item in values):
        return None
    return values


class _Parser:
    def __init__(self, text, i):
        self.text = text
        self.n = len(text)
        self.i = i
        self.fill = False
        self.row = 0
        self.nrows = 0
        self.nfield = 0
        self.names = []
        self.id_type = []
        self.id_raw = []
        self.id_reason = []
        self.types = {}
        self.raws = {}
        self.reasons = {}

    def expect(self, char):
        self.i = _skip_ws(self.text, self.i)
        if self.i >= self.n or self.text[self.i] != char:
            return False
        self.i += 1
        return True

    def key_is(self, literal):
        save = self.i
        try:
            decoded, self.i = _parse_string(self.text, self.i)
        except Exception:
            self.i = save
            return False
        if decoded != literal:
            self.i = save
            return False
        return True

    def count_array(self):
        self.fill = False
        if not self.expect('['):
            return False
        self.i = _skip_ws(self.text, self.i)
        if self.i < self.n and self.text[self.i] == ']':
            self.i += 1
            return True
        if self.i >= self.n or self.text[self.i] != '{':
            return False
        while True:
            if not self.parse_row():
                return False
            self.nrows += 1
            self.i = _skip_ws(self.text, self.i)
            if self.i < self.n and self.text[self.i] == ',':
                self.i += 1
                self.i = _skip_ws(self.text, self.i)
                continue
            if self.i < self.n and self.text[self.i] == ']':
                self.i += 1
                return True
            return False

    def fill_array(self):
        self.fill = True
        self.row = 0
        self.id_type = ['missing'] * self.nrows
        self.id_raw = [None] * self.nrows
        self.id_reason = [None] * self.nrows
        for name in self.names:
            self.types[name] = ['missing'] * self.nrows
            self.raws[name] = [None] * self.nrows
            self.reasons[name] = [None] * self.nrows
        if not self.expect('['):
            return False
        self.i = _skip_ws(self.text, self.i)
        while True:
            if not self.parse_row():
                return False
            self.row += 1
            self.i = _skip_ws(self.text, self.i)
            if self.i < self.n and self.text[self.i] == ',':
                self.i += 1
                self.i = _skip_ws(self.text, self.i)
                continue
            if self.i < self.n and self.text[self.i] == ']':
                self.i += 1
                return True
            return False

    def field_index(self, name):
        if name in self.names:
            return self.names.index(name)
        if self.fill or self.nrows:
            return -1
        self.names.append(name)
        self.nfield += 1
        return self.nfield - 1

    def parse_cell(self, field, is_id):
        saw_type = saw_raw = False
        type_ = raw = reason = None
        if not self.expect('{'):
            return False
        self.i = _skip_ws(self.text, self.i)
        if self.i < self.n and self.text[self.i] == '}':
            return False
        while True:
            save = self.i
            which = 0
            if self.key_is('type'):
                which = 1
            elif self.key_is('raw'):
                which = 2
            elif self.key_is('reason'):
                which = 3
            else:
                self.i = save
                return False
            if not self.expect(':'):
                return False
            self.i = _skip_ws(self.text, self.i)
            if which in (1, 3):
                try:
                    decoded, self.i = _parse_string(self.text, self.i)
                except Exception:
                    return False
                if which == 1:
                    type_ = decoded
                    saw_type = True
                else:
                    reason = decoded
            elif self.text.startswith('null', self.i):
                self.i += 4
                raw = None
                saw_raw = True
            else:
                try:
                    raw, self.i = _parse_string(self.text, self.i)
                except Exception:
                    return False
                saw_raw = True
            self.i = _skip_ws(self.text, self.i)
            if self.i < self.n and self.text[self.i] == ',':
                self.i += 1
                self.i = _skip_ws(self.text, self.i)
                continue
            if self.i < self.n and self.text[self.i] == '}':
                self.i += 1
                break
            return False
        if not saw_type or not saw_raw:
            return False
        if self.fill:
            if is_id:
                self.id_type[self.row] = type_
                self.id_raw[self.row] = raw
                self.id_reason[self.row] = reason
            else:
                self.types[field][self.row] = type_
                self.raws[field][self.row] = raw
                self.reasons[field][self.row] = reason
        return True

    def parse_values(self):
        count = 0
        if not self.expect('{'):
            return False
        self.i = _skip_ws(self.text, self.i)
        if self.i < self.n and self.text[self.i] == '}':
            return False
        while True:
            try:
                name, self.i = _parse_string(self.text, self.i)
            except Exception:
                return False
            if self.field_index(name) < 0:
                return False
            if not self.expect(':') or not self.parse_cell(name, False):
                return False
            count += 1
            self.i = _skip_ws(self.text, self.i)
            if self.i < self.n and self.text[self.i] == ',':
                self.i += 1
                self.i = _skip_ws(self.text, self.i)
                continue
            if self.i < self.n and self.text[self.i] == '}':
                self.i += 1
                break
            return False
        return count == self.nfield

    def parse_row(self):
        saw_id = saw_values = False
        if not self.expect('{'):
            return False
        self.i = _skip_ws(self.text, self.i)
        while True:
            save = self.i
            if self.key_is('id'):
                if saw_id or not self.expect(':') or not self.parse_cell(None, True):
                    return False
                saw_id = True
            else:
                self.i = save
                if self.key_is('values'):
                    if saw_values or not self.expect(':') or not self.parse_values():
                        return False
                    saw_values = True
                else:
                    return False
            self.i = _skip_ws(self.text, self.i)
            if self.i < self.n and self.text[self.i] == ',':
                self.i += 1
                continue
            if self.i < self.n and self.text[self.i] == '}':
                self.i += 1
                break
            return False
        return saw_id and saw_values
