"""Neutral table documents. No analytical aggregation or UI runtime ownership."""
from .core import TableError, cell, dataset, document, validate, preview, command, save_document, load_document, engine_capabilities, layout_options, source_field_options, construction_defaults, layout_default_status, portable_digest
from .constructors import field, filter_spec, branch, header, header_group, column_state, sort_key, window_spec, action_spec, subtotal
from .discovery import discover
from .windows import WindowSource, WindowSession
from .editing import EditSession
from .studio import studio, studio_capabilities
__all__ = ['TableError','cell','dataset','document','validate','preview','command','save_document','load_document','engine_capabilities','layout_options','source_field_options','discover','WindowSource','WindowSession','EditSession','studio','studio_capabilities','field','filter_spec','branch','header','header_group','column_state','sort_key','window_spec','action_spec','subtotal']

from .bounded import window_document, window_fetch, window_studio

from .scientific import annotate_source, suppressed

from .recommendation import recommend
from .authoring import propose, propose_branch, commit_proposal
__all__ += ['recommend', 'propose', 'propose_branch', 'commit_proposal']

from .presentation import style_options, table_style, cell_style, resolve_style, propose_style, style_table

__all__ += ["style_options", "table_style", "cell_style", "resolve_style", "propose_style", "style_table"]

from .pivot import pivot_measure, pivot_contract, pivot_discover, propose_pivot

from .pivot import propose_pivot_view

from .reuse import clear_runtime_cache, runtime_cache_info

__all__ += ['clear_runtime_cache','runtime_cache_info']

from .exploration import exploration_views, propose_view, view_plan, exploration_discover
__all__ += ["exploration_views", "propose_view", "view_plan", "exploration_discover"]

from .table import Table, Update, Inspect, Render, ThemeParams, ChromeParams, Save, ArchiveBytes, OpenBytes, Open, Export, TitleStyleParams, TextStyleParams, ColumnStyleParams, HeaderPathParams, HeaderStyleParams, CellStyleParams, ConditionalStyleParams, FootnoteStyleParams, AnnotationStyleParams, UncertaintyStyleParams, HierarchyStyleParams, InteractionParams, DataWindowParams, Authoring, theme_names, theme_tokens, table_defaults, authoring_document, replace_authoring, project_authoring, values_digest, presentation_gallery
from .grid import grid_assets, grid_payload
from .agent import table_discover, agent_manifest, explain_agent_error
__all__ += ["Table", "Update", "Inspect", "Render", "ThemeParams", "ChromeParams", "Save", "ArchiveBytes", "OpenBytes", "Open", "Export", "TitleStyleParams", "TextStyleParams", "ColumnStyleParams", "HeaderPathParams", "HeaderStyleParams", "CellStyleParams", "ConditionalStyleParams", "FootnoteStyleParams", "AnnotationStyleParams", "UncertaintyStyleParams", "HierarchyStyleParams", "InteractionParams", "DataWindowParams", "Authoring", "theme_names", "theme_tokens", "table_defaults", "authoring_document", "replace_authoring", "project_authoring", "values_digest", "presentation_gallery", "grid_assets", "grid_payload"]
from .slides import AddToSlide, PptxFrameParams, SlideExportParams, SlideTargetParams
__all__ += ["AddToSlide", "PptxFrameParams", "SlideExportParams", "SlideTargetParams"]
__all__ += ["table_discover", "agent_manifest", "explain_agent_error"]
__all__ += ["window_document", "window_fetch", "window_studio", "annotate_source", "suppressed", "pivot_measure", "pivot_contract", "pivot_discover", "propose_pivot", "propose_pivot_view", "construction_defaults", "layout_default_status", "portable_digest"]

from .pivot_studio import PivotSession
from .pivot_studio_server import serve_pivot
__all__ += ['PivotSession', 'serve_pivot']

__version__ = engine_capabilities()["package_version"]
