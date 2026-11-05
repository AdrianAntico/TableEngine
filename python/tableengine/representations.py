import copy
from .core import TableError,canonical

def validate_forms(d,sources,l):
    s=sources[l['source']];fields=[f['id'] for f in s['fields']];state=l.get('column_state',{})
    order=state.get('order',fields)
    if set(order)!=set(fields) or len(order)!=len(fields):raise TableError('COLUMN_ORDER: include every source field exactly once')
    for k in ['pinned','widths','formats']:
        if not set(state.get(k,[]))<=set(fields):raise TableError('COLUMN_STATE_FIELD')
    actions={a['id']:a for a in d.get('actions',[])}
    if len(actions)!=len(d.get('actions',[])):raise TableError('ACTION_ID')
    for a in actions.values():
        if a['kind']=='edit' and not all(k in a for k in ['field','value_type','nullable']):raise TableError('EDIT_CONTRACT')
        if 'minimum' in a and 'maximum' in a and a['minimum']>a['maximum']:raise TableError('EDIT_RANGE')
        if ('minimum' in a or 'maximum' in a) and a.get('value_type')!='number':raise TableError('BOUND_TYPE: numeric ranges require IEEE number; use exact choices for other types')
    for f in s['fields']:
        contract=f.get('cell',{'kind':'scalar'});kind=contract['kind']
        if kind in ('action','editor'):
            action=actions.get(contract.get('action'))
            if not action or action['kind']!=('edit' if kind=='editor' else 'read'):raise TableError('UNREGISTERED_ACTION')
            if kind=='editor' and (action['field']!=f['id'] or not s.get('revision')):raise TableError('EDIT_BINDING')
        if kind=='link' and contract.get('href_field') not in fields:raise TableError('LINK_FIELD')
        if kind=='link':
            for r in s['rows']:
                href=r['values'][contract['href_field']]
                if href['type']!='missing' and (href['type']!='string' or not href['raw'].startswith(('https://','http://'))):raise TableError('LINK_SCHEME')
    flatten_headers(l.get('headers',[]),order)
    if l['mode']=='hierarchy':hierarchy_index(s,l.get('parent_field'))
    if l['mode']=='sectioned' and not l['rows']:raise TableError('SECTION_FIELD_REQUIRED')
    if l['mode'] in ('property','comparison') and not l['values']:raise TableError('ATTRIBUTE_FIELDS_REQUIRED')

def flatten_headers(headers,order):
    paths={};ids=set()
    def walk(h,path):
        if h['id'] in ids:raise TableError('HEADER_ID')
        ids.add(h['id'])
        if ('fields' in h)==('children' in h):raise TableError('HEADER_SHAPE')
        if 'children' in h:
            fields=[]
            for child in h['children']:fields+=walk(child,path+[h['label']])
        else:
            fields=h['fields']
            for f in fields:
                if f not in order or f in paths:raise TableError('HEADER_FIELD')
                paths[f]=path+[h['label']]
        positions=[order.index(f) for f in fields]
        if positions!=list(range(min(positions),max(positions)+1)):raise TableError('HEADER_CONTIGUITY')
        return fields
    for h in headers:walk(h,[])
    return paths

def hierarchy_index(s,parent_field):
    if parent_field not in [f['id'] for f in s['fields']]:raise TableError('PARENT_FIELD')
    source_rows=s['rows']
    from .columns import ColumnRows,_cells_json
    if isinstance(source_rows, ColumnRows):
        id_json=_cells_json(source_rows.id_type, source_rows.id_raw, source_rows.id_reason)
        id_seen=set(id_json)
        parent_types, _parent_raws, _parent_reasons=source_rows.columns[parent_field]
        parent_json=_cells_json(parent_types, _parent_raws, _parent_reasons)
        rows={};parents={}
        for index,key in enumerate(id_json):
            rows[key]=source_rows[index]
            parent=None if parent_types[index]=='missing' else parent_json[index]
            parents[key]=parent
            if parent is not None and parent not in id_seen:raise TableError('ORPHAN_PARENT')
    else:
        rows={canonical(r['id']):r for r in source_rows};parents={}
        for key,r in rows.items():
            parent=r['values'][parent_field];parents[key]=None if parent['type']=='missing' else canonical(parent)
            if parents[key] is not None and parents[key] not in rows:raise TableError('ORPHAN_PARENT')
    levels={}
    for key in rows:
        chain=[];cursor=key
        while cursor is not None and cursor not in levels:
            if cursor in chain:raise TableError('HIERARCHY_CYCLE')
            chain.append(cursor);cursor=parents[cursor]
        level=-1 if cursor is None else levels[cursor]
        for node in reversed(chain):level+=1;levels[node]=level
    return rows,parents,levels

def enrich_plan(d,s,l,result,selected,limit):
    fields={f['id']:f for f in s['fields']};order=l.get('column_state',{}).get('order',list(fields))
    result.update(fields=copy.deepcopy(s['fields']),scope=copy.deepcopy(s.get('scope',{})),column_state=copy.deepcopy(l.get('column_state',{})),header_paths=flatten_headers(l.get('headers',[]),order),hierarchy=[],attributes=[],sections=[])
    if l['mode']=='hierarchy':
        rows,parents,levels=hierarchy_index(s,l['parent_field'])
        from .columns import ColumnRows,_cells_json
        if isinstance(selected, ColumnRows):
            selected_ids=set(_cells_json(selected.id_type, selected.id_raw, selected.id_reason))
        else:
            selected_ids={canonical(r['id']) for r in selected}
        children={key:[] for key in rows};roots=[]
        for key,parent in parents.items():
            if parent is None:roots.append(key)
            else:children[parent].append(key)
        stack=list(reversed(roots));ordered=[]
        while stack and len(ordered)<limit:
            key=stack.pop()
            if key in selected_ids:ordered.append(copy.deepcopy(rows[key]))
            if len(ordered)>=limit:break
            stack.extend(reversed(children[key]))
        result['rows']=ordered;shown={canonical(r['id']) for r in result['rows']}
        result['hierarchy']=[dict(row=copy.deepcopy(r),level=levels[canonical(r['id'])],parent_id=copy.deepcopy(rows[parents[canonical(r['id'])]]['id']) if parents[canonical(r['id'])] is not None else None,parent_visible=parents[canonical(r['id'])] is None or parents[canonical(r['id'])] in shown) for r in result['rows']]
    if l['mode'] in ('property','comparison'):
        if l['mode']=='property' and len(selected)>1:raise TableError('PROPERTY_ONE_ENTITY: filter one entity or choose comparison')
        result['attributes']=[dict(field=copy.deepcopy(fields[f]),cells=[dict(entity_id=copy.deepcopy(r['id']),value=copy.deepcopy(r['values'][f])) for r in result['rows']]) for f in l['values']]
    if l['mode']=='sectioned':
        groups={}
        for r in result['rows']:
            members={f:r['values'][f] for f in l['rows']};key=canonical(members)
            groups.setdefault(key,{'members':members,'rows':[]})['rows'].append(copy.deepcopy(r))
        result['sections']=list(groups.values())
    return result
