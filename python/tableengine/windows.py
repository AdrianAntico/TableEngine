"""Bounded record windows over an explicit immutable source revision.

The frame is Polars, or pandas when that extra is installed.
No aggregation. This provider is in-process; transports are SC/host-owned.
"""
import copy,hashlib,threading,time
import polars as pl
from .core import TableError,canonical,cell

class WindowSource:
    def __init__(self, frame, *, source_id, revision, key, grain, qualifications, max_window=1000, include_index=False):
        from .frames import as_polars
        converted = as_polars(frame, include_index=include_index)
        if converted is None:
            raise TableError('POLARS_REQUIRED')
        frame = converted
        if key not in frame.columns or frame[key].null_count() or frame[key].n_unique()!=frame.height:raise TableError('ROW_IDENTITY')
        if not isinstance(revision,str) or not revision or not grain or not set(grain)<=set(frame.columns):raise TableError('SOURCE_CONTRACT')
        if type(max_window)!=int or not 1<=max_window<=10000:raise TableError('WINDOW_BOUND')
        from .table import _own_frame
        self._frame=_own_frame(frame);self.source_id=source_id;self.revision=revision;self.key=key
        self.grain=copy.deepcopy(grain);self.qualifications=copy.deepcopy(qualifications);self.max_window=max_window
        self._queries={};self._lock=threading.RLock();self.metrics={'queries':0,'windows':0,'query_seconds':0.0,'window_seconds':0.0}

    def describe(self):
        types={}
        for name,dtype in self._frame.schema.items():
            kind='boolean' if dtype==pl.Boolean else 'string' if dtype==pl.String else 'integer' if dtype.is_integer() else 'number' if dtype.is_float() else None
            if kind is None:raise TableError('WINDOW_FIELD_TYPE')
            types[name]=kind
        return copy.deepcopy(dict(source_id=self.source_id,revision=self.revision,key=self.key,grain=self.grain,qualifications=self.qualifications,max_window=self.max_window,full_count=self._frame.height,types=types))

    def query(self, *, order, filters=None, columns=None):
        """Compile deterministic filtering/sort once, retain only bounded query count."""
        filters=copy.deepcopy(filters or []);columns=list(columns or self._frame.columns)
        if not set(columns)<=set(self._frame.columns) or len(set(columns))!=len(columns):raise TableError('PROJECTION')
        if self.key not in columns:columns.insert(0,self.key)
        normalized=[]
        for item in order:
            if set(item)!={'field','descending'} or item['field'] not in self._frame.columns or type(item['descending'])!=bool:raise TableError('ORDER')
            normalized.append(copy.deepcopy(item))
        if len({x['field'] for x in normalized})!=len(normalized):raise TableError('ORDER')
        if self.key not in [x['field'] for x in normalized]:normalized.append({'field':self.key,'descending':False})
        spec={'source_id':self.source_id,'source_revision':self.revision,'order':normalized,'filters':filters,'columns':columns}
        query_id=hashlib.sha256(canonical(spec).encode()).hexdigest()
        with self._lock:
            if query_id not in self._queries:
                if len(self._queries)>=16:raise TableError('QUERY_CAPACITY: release an unused query')
                start=time.perf_counter();frame=self._frame
                for f in filters:
                    if set(f)!={'field','value'} or f['field'] not in frame.columns:raise TableError('FILTER')
                    value=f['value'];dtype=frame.schema[f['field']]
                    if value is None:expr=pl.col(f['field']).is_null()
                    else:
                        # Reject coercion across semantic scalar kinds.
                        if type(value)==bool and dtype!=pl.Boolean:raise TableError('FILTER_TYPE')
                        if type(value)==str and dtype!=pl.String:raise TableError('FILTER_TYPE')
                        if type(value)==int and not dtype.is_integer():raise TableError('FILTER_TYPE')
                        if type(value)==float and not dtype.is_float():raise TableError('FILTER_TYPE')
                        if type(value) not in (bool,str,int,float):raise TableError('FILTER_TYPE')
                        cell(value);expr=pl.col(f['field'])==value
                    frame=frame.filter(expr)
                frame=frame.sort([x['field'] for x in normalized],descending=[x['descending'] for x in normalized],nulls_last=True).select(columns)
                self._queries[query_id]=(spec,frame);self.metrics['queries']+=1;self.metrics['query_seconds']+=time.perf_counter()-start
            count=self._queries[query_id][1].height
        return copy.deepcopy(dict(query_id=query_id,**spec,count=count,count_kind='exact',max_window=self.max_window))

    def retained_queries(self):
        with self._lock:return list(self._queries)

    def release(self,query_id):
        with self._lock:self._queries.pop(query_id,None)

    def window(self, *, query_id, source_revision, request_id, offset=0, limit=100, cancelled=None):
        if source_revision!=self.revision:raise TableError('STALE_SOURCE')
        if type(offset)!=int or offset<0 or type(limit)!=int or not 1<=limit<=self.max_window:raise TableError('WINDOW_BOUND')
        if not isinstance(request_id,str) or not request_id:raise TableError('REQUEST_ID')
        if cancelled is not None and cancelled.is_set():raise TableError('CANCELLED')
        start=time.perf_counter()
        with self._lock:
            if query_id not in self._queries:raise TableError('UNKNOWN_QUERY')
            spec,frame=self._queries[query_id]
            rows=[{'id':cell(r[self.key]),'values':{f:cell(v) for f,v in r.items()}} for r in frame.slice(offset,limit).to_dicts()]
            self.metrics['windows']+=1;self.metrics['window_seconds']+=time.perf_counter()-start
        if cancelled is not None and cancelled.is_set():raise TableError('CANCELLED')
        return dict(query_id=query_id,source_revision=self.revision,request_id=request_id,offset=offset,limit=limit,rows=rows,count=frame.height,count_kind='exact',has_more=offset+len(rows)<frame.height,grain=copy.deepcopy(self.grain),qualifications=copy.deepcopy(self.qualifications),order=copy.deepcopy(spec['order']))

class WindowSession:
    """Host-facing latest-request gate. Session state is never saved in TableSpec."""
    def __init__(self):self._sequence=0;self._pending=None;self.current=None;self._lock=threading.RLock()
    def begin(self,query):
        with self._lock:
            self._sequence+=1;self._pending=(query['query_id'],query['source_revision'],str(self._sequence))
            return dict(query_id=self._pending[0],source_revision=self._pending[1],request_id=self._pending[2])
    def cancel(self):
        with self._lock:self._pending=None
    def accept(self,response):
        with self._lock:
            if self._pending!=(response.get('query_id'),response.get('source_revision'),response.get('request_id')):return False
            if len(response.get('rows',[]))>response.get('limit',0):raise TableError('WINDOW_BOUND')
            self.current=copy.deepcopy(response);self._pending=None;return True
