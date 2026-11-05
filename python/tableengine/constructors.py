"""Typed configuration objects. They compile into the existing TableSpec records."""
import copy
import re
from .core import TableError, cell

_ID = re.compile(r'^[A-Za-z_][A-Za-z0-9_-]*\Z')
_FORMATS = {'raw', 'number', 'percent'}
_KINDS = {'scalar', 'status', 'link', 'action', 'editor'}
_ACTIONS = {'read', 'edit'}
_VALUE_TYPES = {'string', 'integer', 'number', 'decimal', 'boolean'}


def _ident(value, code):
    if not isinstance(value, str) or not _ID.fullmatch(value):
        raise TableError(code)
    return value


def _names(values, code):
    if isinstance(values, str) or not isinstance(values, (list, tuple)) or not values:
        raise TableError(code)
    names = [_ident(v, code) for v in values]
    if len(set(names)) != len(names):
        raise TableError(code)
    return list(names)


def _cell_value(value):
    if isinstance(value, dict) and 'type' in value and 'raw' in value:
        return copy.deepcopy(value)
    return cell(value)


def field(*, unit=None, uncertainty=None, qualifications=None, format=None, definition=None, cell_kind=None, cell_action=None, href_field=None):
    """Field properties other than id and label. The column name supplies identity.

    format is raw, number, or percent. cell_kind is scalar, status, link, action,
    or editor. Qualifications are strings. Uncertainty is the supplied statement,
    not an estimated interval.
    """
    result = {}
    if unit is not None:
        if not isinstance(unit, str):
            raise TableError('FIELD_UNIT')
        result['unit'] = unit
    if uncertainty is not None:
        if not isinstance(uncertainty, str):
            raise TableError('FIELD_UNCERTAINTY')
        result['uncertainty'] = uncertainty
    if qualifications is not None:
        if isinstance(qualifications, str) or not isinstance(qualifications, (list, tuple)) or not all(isinstance(q, str) for q in qualifications):
            raise TableError('FIELD_QUALIFICATIONS')
        result['qualifications'] = list(qualifications)
    if format is not None:
        if format not in _FORMATS:
            raise TableError('FIELD_FORMAT')
        result['format'] = format
    if definition is not None:
        if not isinstance(definition, str):
            raise TableError('FIELD_DEFINITION')
        result['definition'] = definition
    if cell_kind is not None or cell_action is not None or href_field is not None:
        if cell_kind not in _KINDS:
            raise TableError('CELL_KIND')
        contract = {'kind': cell_kind}
        if cell_action is not None:
            contract['action'] = _ident(cell_action, 'CELL_ACTION')
        if href_field is not None:
            contract['href_field'] = _ident(href_field, 'LINK_FIELD')
        result['cell'] = contract
    return result


def _text_ids(value, code):
    """One string or one string per record. Names are not a second address."""
    if isinstance(value, str):
        return [_ident(value, code)]
    if isinstance(value, (list, tuple)) and value and all(isinstance(item, str) for item in value):
        names = [_ident(item, code) for item in value]
        if len(set(names)) != len(names):
            raise TableError(code)
        return names
    raise TableError(code)


def _broadcast_exact(count, value, code, predicate):
    """A scalar broadcasts. A list must contain one accepted value per record."""
    if predicate(value):
        return [value] * count
    if isinstance(value, (list, tuple)) and not isinstance(value, str) and len(value) == count and all(predicate(item) for item in value):
        return list(value)
    raise TableError(code)


def _exact_optional(count, value, code, predicate):
    """None omits every record. One scalar is legal for one record. A list matches the record count and may contain None."""
    if value is None:
        return [None] * count
    if count == 1 and predicate(value):
        return [value]
    if isinstance(value, (list, tuple)) and not isinstance(value, str) and len(value) == count and all(item is None or predicate(item) for item in value):
        return list(value)
    raise TableError(code)


def _optional_broadcast(count, value, code, predicate):
    """None omits every record. A scalar is copied. A sequence matches the record count, and None omits that record."""
    if value is None:
        return [None] * count
    if predicate(value):
        return [value] * count
    if isinstance(value, (list, tuple)) and not isinstance(value, str) and len(value) == count and all(item is None or predicate(item) for item in value):
        return list(value)
    raise TableError(code)


def filter_spec(field, value):
    """Equality filters. One field takes one value. Several fields take one value each, in order."""
    if isinstance(field, str):
        return {'field': _ident(field, 'FILTER_FIELD'), 'value': _cell_value(value)}
    names = _text_ids(field, 'FILTER_FIELD')
    if not isinstance(value, (list, tuple)) or isinstance(value, str) or len(value) != len(names):
        raise TableError('TARGET_LENGTH')
    return [{'field': name, 'value': _cell_value(item)} for name, item in zip(names, value)]


def _one_branch(id, source, parent_field, member, child_field, fields, column_state):
    result = {
        'id': _ident(id, 'BRANCH_ID'),
        'source': _ident(source, 'BRANCH_SOURCE'),
        'parent_field': _ident(parent_field, 'BRANCH_SOURCE'),
        'member': _cell_value(member),
        'child_field': _ident(child_field, 'CHILD_SCHEMA'),
        'fields': _names(fields, 'CHILD_SCHEMA'),
    }
    if column_state is not None:
        if not isinstance(column_state, dict):
            raise TableError('BRANCH_WIDTH_FIELD')
        result['column_state'] = copy.deepcopy(column_state)
    return result


def branch(id, source, parent_field, member, child_field, fields, column_state=None):
    """Typed member relations. One id is one branch. Several ids take one member, child field list, and optional column state each.

    A source, parent field, or child field may be one name shared by every branch.
    ``column_state`` is one ``column_state()`` for one branch, or one per branch when several are named. It is not copied onto every branch.
    """
    if isinstance(id, str):
        return _one_branch(id, source, parent_field, member, child_field, fields, column_state)
    ids = _text_ids(id, 'BRANCH_ID')
    count = len(ids)
    sources = _broadcast_exact(count, source, 'BRANCH_SOURCE', lambda item: isinstance(item, str))
    parents = _broadcast_exact(count, parent_field, 'BRANCH_SOURCE', lambda item: isinstance(item, str))
    children = _broadcast_exact(count, child_field, 'CHILD_SCHEMA', lambda item: isinstance(item, str))
    if not isinstance(member, (list, tuple)) or isinstance(member, str) or len(member) != count:
        raise TableError('TARGET_LENGTH')
    if not isinstance(fields, (list, tuple)) or len(fields) != count or any(isinstance(item, str) or not isinstance(item, (list, tuple)) for item in fields):
        raise TableError('CHILD_SCHEMA')
    if column_state is None:
        states = [None] * count
    elif isinstance(column_state, (list, tuple)) and len(column_state) == count:
        states = list(column_state)
    else:
        raise TableError('TARGET_LENGTH')
    return [
        _one_branch(ids[i], sources[i], parents[i], member[i], children[i], fields[i], states[i])
        for i in range(count)
    ]


def header(id, label, fields):
    """A leaf header spanning contiguous fields in column order."""
    if not isinstance(label, str) or not label:
        raise TableError('HEADER_SHAPE')
    return {'id': _ident(id, 'HEADER_ID'), 'label': label, 'fields': _names(fields, 'HEADER_FIELD')}


def header_group(id, label, children):
    """A header whose children are ``header`` or ``header_group`` objects."""
    if not isinstance(label, str) or not label:
        raise TableError('HEADER_SHAPE')
    if isinstance(children, dict) or not isinstance(children, (list, tuple)) or not children:
        raise TableError('HEADER_SHAPE')
    compiled = []
    for child in children:
        if not isinstance(child, dict) or 'id' not in child or 'label' not in child or ('fields' in child) == ('children' in child):
            raise TableError('HEADER_SHAPE')
        compiled.append(copy.deepcopy(child))
    return {'id': _ident(id, 'HEADER_ID'), 'label': label, 'children': compiled}


def column_state(order=None, pinned=None, widths=None, formats=None):
    """Column order, pins, widths, and display formats.

    Widths are integers of at least 40. Formats are raw, number, or percent.
    Omitted arguments are left unset.
    """
    result = {}
    if order is not None:
        result['order'] = _names(order, 'COLUMN_ORDER')
    if pinned is not None:
        result['pinned'] = _names(pinned, 'COLUMN_PIN') if pinned else []
        if pinned and len(result['pinned']) != len(pinned):
            raise TableError('COLUMN_PIN')
    if widths is not None:
        if not isinstance(widths, dict) or not widths:
            raise TableError('COLUMN_WIDTH')
        cleaned = {}
        for name, width in widths.items():
            _ident(name, 'COLUMN_WIDTH')
            if type(width) is not int or isinstance(width, bool) or width < 40:
                raise TableError('COLUMN_WIDTH')
            cleaned[name] = width
        result['widths'] = cleaned
    if formats is not None:
        if not isinstance(formats, dict):
            raise TableError('COLUMN_FORMAT')
        cleaned = {}
        for name, fmt in formats.items():
            _ident(name, 'COLUMN_FORMAT')
            if fmt not in _FORMATS:
                raise TableError('COLUMN_FORMAT')
            cleaned[name] = fmt
        result['formats'] = cleaned
    return result


def _one_sort_key(field, descending):
    if type(descending) is not bool:
        raise TableError('ORDER')
    return {'field': _ident(field, 'ORDER'), 'descending': descending}


def sort_key(field, descending=False):
    """Window sort keys. One field is one key. Several fields take one descending flag each.

    ``descending=False`` applies to every key. ``descending=[False]`` is one flag and must match a single field.
    """
    names = _text_ids(field, 'ORDER')
    flags = _broadcast_exact(len(names), descending, 'ORDER', lambda item: type(item) is bool)
    return _one_sort_key(names[0], flags[0]) if len(names) == 1 else [_one_sort_key(name, flag) for name, flag in zip(names, flags)]


def _sort_keys(sort_key):
    """One compiled key, or the keys already produced by ``sort_key``."""
    if isinstance(sort_key, dict) and set(sort_key) == {'field', 'descending'} and type(sort_key['descending']) is bool:
        keys = [sort_key]
    elif isinstance(sort_key, (list, tuple)) and not isinstance(sort_key, dict):
        keys = list(sort_key)
    else:
        raise TableError('ORDER')
    compiled = []
    for item in keys:
        if not isinstance(item, dict) or set(item) != {'field', 'descending'} or type(item['descending']) is not bool:
            raise TableError('ORDER')
        compiled.append({'field': _ident(item['field'], 'ORDER'), 'descending': item['descending']})
    if len({item['field'] for item in compiled}) != len(compiled):
        raise TableError('ORDER')
    return compiled


def window_spec(limit=None, columns=None, sort_key=None):
    """Bounded window. ``limit`` is 1 to 10000. ``sort_key`` is one ``sort_key()`` result. The stored record key remains ``order``."""
    result = {}
    if limit is not None:
        if type(limit) is not int or isinstance(limit, bool) or not 1 <= limit <= 10000:
            raise TableError('WINDOW_BOUND')
        result['limit'] = limit
    if columns is not None:
        result['columns'] = _names(columns, 'PROJECTION')
    if sort_key is not None:
        result['order'] = _sort_keys(sort_key)
    return result


def _one_action(id, kind, field, value_type, nullable, choices, minimum, maximum):
    result = {'id': _ident(id, 'ACTION_ID'), 'kind': kind}
    if kind not in _ACTIONS:
        raise TableError('ACTION_KIND')
    if field is not None:
        result['field'] = _ident(field, 'EDIT_BINDING')
    if value_type is not None:
        if value_type not in _VALUE_TYPES:
            raise TableError('ACTION_VALUE')
        result['value_type'] = value_type
    if nullable is not None:
        if type(nullable) is not bool:
            raise TableError('ACTION_VALUE')
        result['nullable'] = nullable
    if choices is not None:
        if isinstance(choices, str) or not isinstance(choices, (list, tuple)) or not all(isinstance(item, str) for item in choices):
            raise TableError('ACTION_VALUE')
        result['choices'] = list(choices)
    if minimum is not None:
        if isinstance(minimum, bool) or not isinstance(minimum, (int, float)):
            raise TableError('ACTION_VALUE')
        result['minimum'] = minimum
    if maximum is not None:
        if isinstance(maximum, bool) or not isinstance(maximum, (int, float)):
            raise TableError('ACTION_VALUE')
        result['maximum'] = maximum
    if minimum is not None and maximum is not None and minimum > maximum:
        raise TableError('ACTION_VALUE')
    if (minimum is not None or maximum is not None) and value_type != 'number':
        raise TableError('BOUND_TYPE')
    if kind == 'edit' and (field is None or value_type is None or nullable is None):
        raise TableError('EDIT_CONTRACT')
    return result


def _action_choices(count, choices):
    if choices is None:
        return [None] * count
    if count == 1:
        return [choices]
    if not isinstance(choices, (list, tuple)) or isinstance(choices, str) or len(choices) != count:
        raise TableError('ACTION_VALUE')
    aligned = []
    for item in choices:
        if item is not None and (isinstance(item, str) or not isinstance(item, (list, tuple)) or not all(isinstance(part, str) for part in item)):
            raise TableError('ACTION_VALUE')
        aligned.append(None if item is None else list(item))
    return aligned


def action_spec(id, kind, field=None, value_type=None, nullable=None, choices=None, minimum=None, maximum=None):
    """Read or edit actions. One id is one action. Several ids take one kind, binding, and constraint each.

    A kind, value type, nullable flag, or numeric bound may be shared. ``None`` in that sequence omits the property on that action. A field binding is specific to each action. ``choices`` for several actions is one choice list, or ``None``, per action.
    """
    if isinstance(id, str):
        return _one_action(id, kind, field, value_type, nullable, choices, minimum, maximum)
    ids = _text_ids(id, 'ACTION_ID')
    count = len(ids)
    kinds = _broadcast_exact(count, kind, 'ACTION_KIND', lambda item: isinstance(item, str))
    fields = _exact_optional(count, field, 'EDIT_BINDING', lambda item: isinstance(item, str))
    types = _optional_broadcast(count, value_type, 'ACTION_VALUE', lambda item: isinstance(item, str))
    flags = _optional_broadcast(count, nullable, 'ACTION_VALUE', lambda item: type(item) is bool)
    mins = _optional_broadcast(count, minimum, 'ACTION_VALUE', lambda item: not isinstance(item, bool) and isinstance(item, (int, float)))
    maxes = _optional_broadcast(count, maximum, 'ACTION_VALUE', lambda item: not isinstance(item, bool) and isinstance(item, (int, float)))
    choice_rows = _action_choices(count, choices)
    return [
        _one_action(ids[i], kinds[i], fields[i], types[i], flags[i], choice_rows[i], mins[i], maxes[i])
        for i in range(count)
    ]


def _one_subtotal(label, values, id, authority, scope, qualifications):
    if not isinstance(label, str) or not label:
        raise TableError('SUBTOTAL_CONTRACT')
    if not isinstance(authority, str) or not authority or not isinstance(scope, str) or not scope:
        raise TableError('SUBTOTAL_CONTRACT')
    if isinstance(qualifications, str) or not isinstance(qualifications, (list, tuple)) or not all(isinstance(item, str) for item in qualifications):
        raise TableError('SUBTOTAL_CONTRACT')
    if not isinstance(values, dict) or not values:
        raise TableError('SUBTOTAL_CONTRACT')
    encoded = {_ident(name, 'SUBTOTAL_CONTRACT'): _cell_value(value) for name, value in values.items()}
    return {
        'id': _ident(id, 'SUBTOTAL_CONTRACT'),
        'label': label,
        'authority': authority,
        'scope': scope,
        'qualifications': list(qualifications),
        'values': encoded,
    }


def _qualification_rows(count, qualifications):
    """A list of strings is one shared qualification set. A list of those lists is one set per subtotal."""
    if isinstance(qualifications, str) or not isinstance(qualifications, (list, tuple)) or not qualifications:
        raise TableError('SUBTOTAL_CONTRACT')
    if all(isinstance(item, str) for item in qualifications):
        shared = list(qualifications)
        return [shared for _ in range(count)]
    if len(qualifications) == count and all(isinstance(item, (list, tuple)) and not isinstance(item, str) and item and all(isinstance(part, str) for part in item) for item in qualifications):
        return [list(item) for item in qualifications]
    raise TableError('SUBTOTAL_CONTRACT')


def subtotal(label, values, *, id, authority, scope, qualifications):
    """Supplied aggregates that are not observations and are not recomputed.

    One label is one subtotal: ``values`` maps field ids to scalars or typed cells.
    Several labels take one values map, id, and qualification set each. Authority
    and scope may be shared. ``id``, ``authority``, ``scope``, and ``qualifications``
    are required by the source contract.
    """
    if isinstance(label, str):
        return _one_subtotal(label, values, id, authority, scope, qualifications)
    if not isinstance(label, (list, tuple)) or not label or any(not isinstance(item, str) or not item for item in label):
        raise TableError('SUBTOTAL_CONTRACT')
    labels = list(label)
    count = len(labels)
    ids = _exact_optional(count, id, 'SUBTOTAL_CONTRACT', lambda item: isinstance(item, str))
    if any(item is None for item in ids) or len(set(ids)) != count:
        raise TableError('SUBTOTAL_CONTRACT')
    authorities = _broadcast_exact(count, authority, 'SUBTOTAL_CONTRACT', lambda item: isinstance(item, str) and item)
    scopes = _broadcast_exact(count, scope, 'SUBTOTAL_CONTRACT', lambda item: isinstance(item, str) and item)
    if not isinstance(values, (list, tuple)) or isinstance(values, dict) or len(values) != count:
        raise TableError('SUBTOTAL_CONTRACT')
    rows = _qualification_rows(count, qualifications)
    return [_one_subtotal(labels[i], values[i], ids[i], authorities[i], scopes[i], rows[i]) for i in range(count)]
