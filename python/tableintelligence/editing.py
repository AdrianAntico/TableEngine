"""Separate data-mutation intent; no layout undo and no implicit external writes."""
import copy,threading
from decimal import Decimal
from .core import TableError,validate,_scalar,canonical

class EditSession:
    def __init__(self,document,*,source_id,row_id,field,action_id,expected_source_revision,operation_id):
        validate(document)
        source=next((s for s in document['sources'] if s['id']==source_id),None)
        if not source or source.get('revision')!=expected_source_revision:raise TableError('STALE_SOURCE')
        row=next((r for r in source['rows'] if r['id']==row_id),None)
        action=next((a for a in document.get('actions',[]) if a['id']==action_id),None)
        descriptor=next((f for f in source['fields'] if f['id']==field),None)
        if not row or not action or action['kind']!='edit' or action.get('field')!=field or not descriptor or descriptor.get('cell')!={'kind':'editor','action':action_id}:raise TableError('EDIT_BINDING')
        if not isinstance(operation_id,str) or not operation_id:raise TableError('OPERATION_ID')
        self._action=copy.deepcopy(action);self._intent=dict(source_id=source_id,source_revision=expected_source_revision,row_id=copy.deepcopy(row_id),field=field,action_id=action_id,operation_id=operation_id,previous=copy.deepcopy(row['values'][field]))
        self._value=None;self._state='empty';self._receipt=None;self._lock=threading.Lock()
    @property
    def state(self):return self._state
    def propose(self,value):
        with self._lock:
            if self._state not in ('empty','draft'):raise TableError('EDIT_STATE')
            _scalar(value);canonical(value)
            if set(value)!={'type','raw'}:raise TableError('EDIT_VALUE')
            if value['type']=='missing':
                if not self._action['nullable']:raise TableError('EDIT_NULL')
            elif value['type']!=self._action['value_type']:raise TableError('EDIT_TYPE')
            else:
                if 'choices' in self._action and value['raw'] not in self._action['choices']:raise TableError('EDIT_CHOICE')
                for bound,op in [('minimum',lambda a,b:a<b),('maximum',lambda a,b:a>b)]:
                    if bound in self._action and op(Decimal(value['raw']),Decimal(str(self._action[bound]))):raise TableError('EDIT_RANGE')
            self._value=copy.deepcopy(value);self._state='draft';return copy.deepcopy(dict(self._intent,value=self._value))
    def cancel(self):
        with self._lock:
            if self._state not in ('empty','draft','cancelled'):raise TableError('EDIT_STATE')
            self._state='cancelled';self._value=None
    def commit(self,handler):
        """Explicit authorized callback owns revision checks and durable idempotency."""
        with self._lock:
            if self._state=='committed':return copy.deepcopy(self._receipt)
            if self._state!='draft':raise TableError('EDIT_STATE')
            self._state='committing';intent=copy.deepcopy(dict(self._intent,value=self._value))
            # Bind correlation before exposing a disposable copy to owner code.
            operation_id=self._intent['operation_id']
        try:
            receipt=copy.deepcopy(handler(intent))
            if not isinstance(receipt,dict) or receipt.get('operation_id')!=operation_id or receipt.get('status') not in ('committed','conflict','rejected'):raise TableError('OWNER_RECEIPT')
            if receipt['status']=='committed' and (not isinstance(receipt.get('source_revision'),str) or not receipt['source_revision']):raise TableError('OWNER_REVISION')
            with self._lock:self._receipt=copy.deepcopy(receipt);self._state=receipt['status']
            return copy.deepcopy(receipt)
        except Exception:
            with self._lock:self._state='uncertain'
            raise
