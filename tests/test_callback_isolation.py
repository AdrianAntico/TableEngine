import copy
from pathlib import Path
import pytest
import tableengine as ti

def session():
    document=ti.load_document(Path(__file__).resolve().parents[1]/'dev/demos/analytical.json')
    row=ti.cell('north')
    edit=ti.EditSession(document,source_id='allocation',row_id=row,field='annotation',action_id='annotate',expected_source_revision='r1',operation_id='bound')
    value=ti.cell('Checked')
    proposal=edit.propose(value)
    row['raw']='south';value['raw']='changed';proposal['previous']['raw']='changed'
    return edit

def test_callback_cannot_rebind_receipt_identity():
    edit=session();calls=[]
    def owner(intent):
        calls.append(copy.deepcopy(intent));intent['operation_id']='substituted'
        intent['row_id']['raw']='south';intent['source_revision']='r99'
        return dict(status='committed',operation_id=intent['operation_id'],source_revision='r2')
    with pytest.raises(ti.TableError,match='OWNER_RECEIPT'):edit.commit(owner)
    assert edit.state=='uncertain'
    with pytest.raises(ti.TableError,match='EDIT_STATE'):edit.commit(owner)
    assert len(calls)==1 and calls[0]['row_id']==ti.cell('north')
    assert calls[0]['value']==ti.cell('Checked')

def test_callback_inputs_and_receipts_are_disposable_copies():
    edit=session();held={};calls=[]
    def owner(intent):
        calls.append(1);held['intent']=intent
        intent['row_id']['raw']='south';intent['previous']['raw']='changed'
        intent['value']['raw']='changed';intent['field']='other';intent['action_id']='other'
        held['receipt']=dict(status='committed',operation_id='bound',source_revision='r2',details={'ids':['north']})
        return held['receipt']
    result=edit.commit(owner)
    held['receipt']['operation_id']='changed';held['receipt']['details']['ids'].append('south')
    result['status']='rejected';result['details']['ids'].clear()
    retry=edit.commit(owner)
    assert retry==dict(status='committed',operation_id='bound',source_revision='r2',details={'ids':['north']})
    assert calls==[1] and edit.state=='committed'
