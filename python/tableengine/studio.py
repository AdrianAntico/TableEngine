"""Public adapter entry point; UI and transport remain owned by ShinyCapabilities."""
import copy
from .core import validate,TableError

def studio_capabilities():
    return {'owner_editing':{'python_session':'tableengine.EditSession','r_session':'TableEngine::edit_session','python_example':'python -m tableengine.owner_workflow_example --adapter-root PATH --output NEW_DIRECTORY','r_example':'system.file("examples/owner-workflow.R", package="TableEngine")','python_guide':'importlib.resources.files("tableengine").joinpath("OWNER-WORKFLOW.md")','r_guide':'system.file("doc/OWNER-WORKFLOW.md", package="TableEngine")','native_r_host':'sc_table_studio(..., owner_handler=handler, refresh_handler=refresh)','python_host':'server(document, path, *, dimensions, measure_catalog, owner_handler=None, refresh_handler=None); the Refresh control admits an owner snapshot through sc-owned-studio/refresh.py','owner_responsibility':'Authorization, durable idempotency, operation-status lookup and authoritative source snapshots; example owner is in-memory only'},'bounded':{'entry':'window_document / window_fetch / window_studio','python_adapter':'sc-owned-studio/bounded_host.py:server','r_adapter':'sc_window_studio in sc-owned-studio/bounded-host.R','scope':'Bounded records; explicit native source resolver; no remote aggregation'},'owner':'ShinyCapabilities','python_entry':'tableengine.studio(document, adapter=server, save_path=path)','python_adapter':'host.py:server','r_entry':'sc_table_studio(document, save_path, adapter_root)','r_source':'sc-owned-studio/studio.R','r_reopen':'sc_table_studio_reopen(save_path, adapter_root)','neutral_r_entry':'TableEngine::studio(document, adapter, save_path)','availability':'Local SC-owned adapters; canonical installation pending','native_r_features':['recursive_header_controls','native_pointer_order_resize','record_group_section_pinning','native_property_comparison','native_grouped_sectioned','contextual_drill_back','linked_detail_selection','owner_edit_controls','revision_guarded_owner_refresh','native_column_order_controls','top_level_header_controls','detail_branch_creation_controls','record_preview','supplied_pivot_matrix','keyboard_treegrid','grouped_headers','saved_column_order','typed_parent_selection','separate_detail_grain','preview_apply','undo_redo','revision_archive_restore'],'limitations':['navigation/selection are session state; pinning/pointer layout applies to record, grouped and sectioned tables; edits and refresh require explicit owner callbacks; incompatible source/schema/history changes refuse refresh','adapter_root explicitly identifies the verified SC-owned source bundle','data mutations require an explicit owner callback']}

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
