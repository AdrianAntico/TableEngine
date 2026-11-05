"""Bounded content-addressed runtime reuse; never persisted or caller-certified."""
import copy, hashlib, json, threading
from collections import OrderedDict

_lock=threading.RLock()
_entries=OrderedDict()
_bytes=0
_stats={'hits':0,'misses':0,'stores':0,'evictions':0}
_MAX_BYTES=32*1024*1024
_MAX_ENTRIES=128

def _plain(x):
    t=type(x)
    if t in (str,int,float,bool,type(None)):return True
    # Governed documents use dict and list subclasses so mutation can invalidate a receipt.
    if isinstance(x,list):return all(_plain(v) for v in x)
    if isinstance(x,dict):return all(type(k) is str and _plain(v) for k,v in x.items())
    return False

def key(value):
    # JSON-equivalent exotic Python types must not inherit a validation receipt.
    if not _plain(value):return None
    try:return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
    except (ValueError,TypeError,OverflowError):return None

def get(kind,identity):
    if identity is None:return None
    with _lock:
        k=(kind,identity)
        if k not in _entries:
            _stats['misses']+=1;return None
        _stats['hits']+=1;_entries.move_to_end(k)
        # Immutable bytes are the owned snapshot. Every reader gets a new object.
        return json.loads(_entries[k])

def put(kind,identity,value):
    global _bytes
    if identity is None or not _plain(value):return
    payload=json.dumps(value,ensure_ascii=False,allow_nan=False,separators=(',',':')).encode()
    if len(payload)>_MAX_BYTES:return
    with _lock:
        k=(kind,identity)
        if k in _entries:_bytes-=len(_entries.pop(k))
        while _entries and (_bytes+len(payload)>_MAX_BYTES or len(_entries)>=_MAX_ENTRIES):
            _,old=_entries.popitem(last=False);_bytes-=len(old);_stats['evictions']+=1
        _entries[k]=payload;_bytes+=len(payload);_stats['stores']+=1

def clear_runtime_cache():
    """Forget process-local prepared results; saved documents remain unchanged."""
    global _bytes
    with _lock:
        _entries.clear();_bytes=0
        for k in _stats:_stats[k]=0
    from . import core
    core._forget_identity()

def runtime_cache_info():
    with _lock:
        info=dict(_stats,entries=len(_entries),bytes=_bytes,max_entries=_MAX_ENTRIES,max_bytes=_MAX_BYTES)
    from . import core
    info.update(core.identity_cache_info())
    return info
