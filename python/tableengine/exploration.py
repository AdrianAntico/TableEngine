"""Persistent coordinated views over authoritative computed pivot cells.

This module declares views and selects cells. VI owns chart construction/rendering.
It never reduces cells, infers contributing observations, or fills absent values.
"""
import copy
import hashlib
from .core import TableError, canonical, validate, preview, _MISSING
from .authoring import propose


def exploration_views():
    """Three stable views. Null measure follows the first authorized output measure."""
    return [dict(id='table',kind='table',measure=None,scope='pivot',presentation={}),
            dict(id='bars',kind='bar',measure=None,scope='detail',presentation={}),
            dict(id='matrix',kind='heatmap',measure=None,scope='detail',presentation={})]

def exploration_discover(document):
    validate(document)
    l=document['layout']
    return copy.deepcopy(dict(views=l.get('views') or exploration_views(),kinds=['table','bar','heatmap'],maximum_views=6,required_table_views=1,
        dimensions={'rows':l['rows'],'columns':l['columns']},measures=l['pivot_contract'].get('measures',[]),scope={'table':'pivot','bar':'detail','heatmap':'detail'},
        operations={'inspect':'view_plan','propose':'propose_view','apply':'commit_proposal','history':'command','persist':['save_document','load_document']},
        presentation={'theme':['inherit','studio','aurora','nocturne'],'height':[240,720],'labels':'boolean','title':'1 to 120 characters','orientation':['horizontal','vertical'],'row_order':'heatmap: complete permutation of axis_members.rows ids; [] resets','column_order':'heatmap: complete permutation of axis_members.columns ids; [] resets'},
        boundary='TI selects exact computed cells. Optional VI renders charts. No inferred contributing observation identities.'))


def axis_members(rows, fields):
    members={}
    for coords in rows:
        values=[coords[f] for f in fields]
        key=hashlib.sha256(canonical([fields,values]).encode()).hexdigest()
        members.setdefault(key,dict(id=key,coordinates=copy.deepcopy({f:coords[f] for f in fields})))
    return list(members.values())

def validate_views(views, layout, source=None):
    if not isinstance(views,list) or len(views)>6:raise TableError('VIEW_BOUND')
    ids=set()
    for v in views:
        if not isinstance(v,dict) or set(v)!={'id','kind','measure','scope','presentation'}:raise TableError('VIEW_CONTRACT')
        if not isinstance(v['id'],str) or not v['id'] or len(v['id'])>64 or v['id'] in ids:raise TableError('VIEW_ID')
        ids.add(v['id'])
        if v['kind'] not in ('table','bar','heatmap') or v['scope']!=('pivot' if v['kind']=='table' else 'detail'):raise TableError('VIEW_KIND_SCOPE')
        if v['measure'] is not None and v['measure'] not in layout['values']:raise TableError('VIEW_MEASURE')
        p=v['presentation']
        if not isinstance(p,dict) or not set(p)<={'title','theme','height','labels','orientation','row_order','column_order'}:raise TableError('VIEW_PRESENTATION')
        if v['kind']=='table' and (v['measure'] is not None or not set(p)<={'title','theme'}):raise TableError('VIEW_TABLE_FULL_PIVOT')
        for axis,fields in [('row_order',layout['rows']),('column_order',layout['columns'])]:
            if axis not in p:continue
            order=p[axis]
            if v['kind']!='heatmap' or not isinstance(order,list) or any(not isinstance(x,str) for x in order) or len(set(order))!=len(order):raise TableError('VIEW_ORDER')
            if order and source is not None:
                rows=[r['values'] for r in source['rows'] if all(r['values'][f['field']]==f['value'] for f in layout['filters'])]
                if set(order)!={m['id'] for m in axis_members(rows,fields)}:raise TableError('VIEW_ORDER_PERMUTATION')
        if 'title' in p and (not isinstance(p['title'],str) or not 1<=len(p['title'])<=120):raise TableError('VIEW_TITLE')
        if 'theme' in p and p['theme'] not in ('inherit','studio','aurora','nocturne'):raise TableError('VIEW_THEME')
        if 'height' in p and (type(p['height']) is not int or not 240<=p['height']<=720):raise TableError('VIEW_HEIGHT')
        if 'labels' in p and type(p['labels']) is not bool:raise TableError('VIEW_LABELS')
        if 'orientation' in p and (v['kind']!='bar' or p['orientation'] not in ('horizontal','vertical')):raise TableError('VIEW_ORIENTATION')
    if views and (layout['mode']!='pivot' or not layout.get('pivot_contract')):raise TableError('VIEW_COMPUTED_PIVOT_REQUIRED')
    if views and sum(v['kind']=='table' for v in views)!=1:raise TableError('VIEW_ONE_TABLE_REQUIRED')


def propose_view(document, view_id, *, expected_revision, operation_id, changes=None, create=None, remove=False, measure=_MISSING, title=_MISSING, theme=_MISSING, height=_MISSING, labels=_MISSING, orientation=_MISSING, row_order=_MISSING, column_order=_MISSING, kind=_MISSING, scope=_MISSING):
    """Edit one view while preserving every unrelated descriptor and analytical field.

    Pass measure and presentation properties directly. title is 1–120 characters.
    theme is inherit, studio, aurora, or nocturne. height is an integer from 240
    to 720. labels is boolean. orientation is horizontal or vertical for bars.
    row_order and column_order are complete heatmap permutations, or empty to reset.
    Pass kind to create a view (table, bar, or heatmap). remove=True deletes one view.
    """
    validate(document)
    presentation={k:copy.deepcopy(v) for k,v in dict(title=title,theme=theme,height=height,labels=labels,orientation=orientation,row_order=row_order,column_order=column_order).items() if v is not _MISSING}
    formal=measure is not _MISSING or bool(presentation) or kind is not _MISSING or scope is not _MISSING
    if formal and (changes is not None or create is not None or remove is True):raise TableError('CHANGES_OR_FORMALS')
    if kind is not _MISSING or scope is not _MISSING:
        if kind is _MISSING:raise TableError('VIEW_KIND_SCOPE')
        create=dict(id=view_id,kind=kind,measure=None if measure is _MISSING else copy.deepcopy(measure),scope=scope if scope is not _MISSING else ('pivot' if kind=='table' else 'detail'),presentation=presentation)
    elif formal:
        changes={}
        if measure is not _MISSING:changes['measure']=copy.deepcopy(measure)
        if presentation:changes['presentation']=presentation
    views=copy.deepcopy(document['layout'].get('views') or exploration_views())
    hits=[i for i,v in enumerate(views) if v['id']==view_id]
    if sum((changes is not None,create is not None,remove is True))!=1:raise TableError('VIEW_OPERATION')
    if create is not None:
        if hits or not isinstance(create,dict) or create.get('id')!=view_id:raise TableError('VIEW_ID')
        views.append(copy.deepcopy(create))
    else:
        if len(hits)!=1:raise TableError('VIEW_ID')
        i=hits[0]
        if remove:views.pop(i)
        else:
            if not isinstance(changes,dict) or not changes or not set(changes)<={'measure','presentation'}:raise TableError('VIEW_CHANGES')
            views[i].update(copy.deepcopy(changes))
    return propose(document,expected_revision=expected_revision,operation_id=operation_id,changes={'views':views})


def view_plan(document):
    """Owned exact cell payloads plus inspectable defaults; no renderer implementation."""
    validate(document)
    layout=document['layout'];views=copy.deepcopy(layout.get('views') or exploration_views())
    validate_views(views,layout)
    plan=preview(document,limit=10000)
    if plan.get('truncated') or len(plan.get('pivot',[]))>=10000:raise TableError('VIEW_PARTIAL_PIVOT')
    source=next(s for s in document['sources'] if s['id']==layout['source'])
    fields={f['id']:f for f in source['fields']}
    detail=[c for c in plan['pivot'] if c['kind']!='total']
    if len(detail)>1500:raise TableError('VIEW_CELL_BOUND')
    result=[]
    for v in views:
        measure=v['measure'] or layout['values'][0]
        contract=next(m for m in layout['pivot_contract']['measures'] if m['field']==measure)
        unit=fields[measure].get('unit') if contract['method'] in ('sum','weighted_mean','supplied') else None
        cells=[]
        for c in detail:
            coordinates=copy.deepcopy(c['coordinates'])
            ident=hashlib.sha256(canonical([source['id'],coordinates,measure]).encode()).hexdigest()
            cells.append(dict(id=ident,coordinates=coordinates,value=copy.deepcopy(c['values'][measure]),observation_count=c['observation_count']))
        p=copy.deepcopy(v['presentation']);base=layout.get('presentation',{})
        theme='studio' if base.get('theme','light')=='light' else 'nocturne' if base.get('accent')=='violet' else 'aurora'
        row_count=len({canonical([c['coordinates'][f] for f in layout['rows']]) for c in cells})
        height=min(720,max(360,120+len(cells)*14)) if v['kind']=='bar' else min(720,max(360,180+row_count*20))
        resolved=dict(title=fields[measure].get('label',measure),theme=theme,height=height,labels=len(cells)<=12)
        if v['kind']=='bar':resolved['orientation']='horizontal'
        resolved.update({k:x for k,x in p.items() if not(k=='theme' and x=='inherit')})
        item=dict(id=v['id'],kind=v['kind'],measure=measure,scope='detail',presentation=resolved,overrides=p,
                           defaults_reason='Leaf computed coordinates only; first authorized measure unless overridden; labels for at most 12 cells; stack below 800px.',
                           unit=unit,measure_contract=copy.deepcopy(contract),rows=copy.deepcopy(layout['rows']),columns=copy.deepcopy(layout['columns']),cells=cells)
        if v['kind']=='table':
            item.update(measure=None,scope='pivot',unit=None,measure_contract=None,cells=[],pivot=copy.deepcopy(plan['pivot']),measures=copy.deepcopy(layout['pivot_contract']['measures']))
            item['presentation']={k:x for k,x in resolved.items() if k in ('title','theme')}
            item['presentation']['title']=p.get('title',base.get('title') or 'Pivot result')
            item['defaults_reason']='Full computed pivot, all authorized measures and explicit totals; existing table layout controls remain authoritative.'
        if v['kind']=='heatmap':item['axis_members']={'rows':axis_members([c['coordinates'] for c in cells],layout['rows']),'columns':axis_members([c['coordinates'] for c in cells],layout['columns'])}
        result.append(item)
    return copy.deepcopy(dict(document_id=document['id'],revision=document['revision'],source_id=source['id'],source_revision=source.get('revision'),
                              lineage=source['lineage'],qualifications=source['qualifications'],grain=source['grain'],filters=layout['filters'],views=result,evidenceIds=None))
