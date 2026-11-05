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


def filter_spec(field, value):
    """One equality filter. ``value`` is a scalar or an existing typed cell."""
    return {'field': _ident(field, 'FILTER_FIELD'), 'value': _cell_value(value)}


def branch(id, source, parent_field, member, child_field, fields, column_state=None):
    """One typed member relation. ``column_state`` is a ``column_state()`` object or omitted."""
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


def sort_key(field, descending=False):
    """One window sort key. ``descending`` defaults to false."""
    if type(descending) is not bool:
        raise TableError('ORDER')
    return {'field': _ident(field, 'ORDER'), 'descending': descending}


def window_spec(limit=None, columns=None, sort_key=None):
    """Bounded window. ``limit`` is 1 to 10000. ``sort_key`` contains ``sort_key`` objects. The stored record key remains ``order``."""
    result = {}
    if limit is not None:
        if type(limit) is not int or isinstance(limit, bool) or not 1 <= limit <= 10000:
            raise TableError('WINDOW_BOUND')
        result['limit'] = limit
    if columns is not None:
        result['columns'] = _names(columns, 'PROJECTION')
    if sort_key is not None:
        if isinstance(sort_key, dict) or not isinstance(sort_key, (list, tuple)):
            raise TableError('ORDER')
        compiled = []
        for item in sort_key:
            if not isinstance(item, dict) or set(item) != {'field', 'descending'} or type(item['descending']) is not bool:
                raise TableError('ORDER')
            compiled.append({'field': _ident(item['field'], 'ORDER'), 'descending': item['descending']})
        if len({item['field'] for item in compiled}) != len(compiled):
            raise TableError('ORDER')
        result['order'] = compiled
    return result


def action_spec(id, kind, field=None, value_type=None, nullable=None, choices=None, minimum=None, maximum=None):
    """One read or edit action. Edit constraints are optional and explicit."""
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
        if isinstance(choices, str) or not isinstance(choices, (list, tuple)) or not all(isinstance(c, str) for c in choices):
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


def subtotal(label, values, *, id, authority, scope, qualifications):
    """A supplied aggregate that is not an observation and is not recomputed.

    ``values`` maps field ids to scalars or typed cells. ``id``, ``authority``,
    ``scope``, and ``qualifications`` are required by the source contract.
    """
    if not isinstance(label, str) or not label:
        raise TableError('SUBTOTAL_CONTRACT')
    if not isinstance(authority, str) or not authority or not isinstance(scope, str) or not scope:
        raise TableError('SUBTOTAL_CONTRACT')
    if isinstance(qualifications, str) or not isinstance(qualifications, (list, tuple)) or not all(isinstance(q, str) for q in qualifications):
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
