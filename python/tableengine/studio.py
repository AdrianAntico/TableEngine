"""Public adapter entry point; UI and transport remain owned by ShinyCapabilities."""
import copy
from .core import validate,TableError

def studio_capabilities():
    return {'owner_editing':{'python_session':'tableengine.EditSession','r_session':'TableEngine::edit_session','python_example':'python -m tableengine.owner_workflow_example --adapter-root PATH --output NEW_DIRECTORY','r_example':'system.file("examples/owner-workflow.R", package="TableEngine")','python_guide':'importlib.resources.files("tableengine").joinpath("OWNER-WORKFLOW.md")','r_guide':'system.file("doc/OWNER-WORKFLOW.md", package="TableEngine")','native_r_host':'sc_pivot_studio(document, save_path, adapter_root, dimensions, measure_catalog, owner_handler=handler, refresh_handler=refresh)','python_host':'server(document, path, *, dimensions, measure_catalog, owner_handler=None, refresh_handler=None) in host.py; pivot Refresh admits an owner snapshot through sc-owned-studio/refresh.py after the chart iframe acknowledges','records_python_host':'sc-owned-studio/records.py:server(document, path, *, owner_handler=None, refresh_handler=None)','records_r_host':'sc_records_studio(document, save_path, adapter_root, owner_handler=handler, refresh_handler=refresh)','owner_responsibility':'Authorization, durable idempotency, operation-status lookup and authoritative source snapshots; example owner is in-memory only'},'bounded':{'entry':'window_document / window_fetch / window_studio','python_adapter':'sc-owned-studio/bounded_host.py:server','r_adapter':'sc_window_studio in sc-owned-studio/bounded-host.R','scope':'Bounded records; explicit native source resolver; no remote aggregation'},'owner':'ShinyCapabilities','python_entry':'tableengine.studio(document, adapter=server, save_path=path)','python_adapter':'host.py:server','r_entry':'sc_pivot_studio(document, save_path, adapter_root, dimensions, measure_catalog)','r_source':'pivot-host.R','r_reopen':'reopen is a host action on the save_path file; sc_pivot_studio and sc_records_studio do not use a separate reopen function','r_records_entry':'sc_records_studio(document, save_path, adapter_root)','r_records_source':'sc-owned-studio/records.R','python_records_adapter':'sc-owned-studio/records.py:server','neutral_r_entry':'TableEngine::studio(document, adapter, save_path)','availability':'Local SC-owned adapters; canonical installation pending','native_r_features':['pivot_preview_apply','pivot_undo_redo','supplied_pivot_matrix','pivot_column_width_and_pin','hierarchy_toggle','records_grouped_mode','records_source_cell_edit','records_preview','records_undo_redo','revision_guarded_owner_refresh','save_reopen'],'limitations':['Grouped records and source-cell edits are the records host, not controls on the pivot page','Python pivot refresh waits for chart acknowledgement before adopting an owner snapshot; R pivot refresh records the expected chart sequence and does not block on that acknowledgement','edits and refresh require explicit owner callbacks; incompatible source/schema/history changes refuse refresh','adapter_root explicitly identifies the verified SC-owned source bundle','data mutations require an explicit owner callback']}

def studio(document, *, adapter, save_path, owner_handler=None, refresh_handler=None):
    """Open the same saved TableSpec through an explicitly supplied UI adapter.

    The adapter owns server lifetime and rendering. Pass owner_handler and
    refresh_handler only when that adapter accepts them. The private pivot
    host accepts both. Its Refresh control admits the owner snapshot through
    RefreshGate and does not authorize an edit by itself.
    """
    validate(document)
    if not callable(adapter):raise TableError('STUDIO_ADAPTER_REQUIRED')
    forwarded={}
    if owner_handler is not None:forwarded['owner_handler']=owner_handler
    if refresh_handler is not None:forwarded['refresh_handler']=refresh_handler
    return adapter(copy.deepcopy(document),save_path,**forwarded)
