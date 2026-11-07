# Error recovery

Read the package message. Then call `explain_agent_error(message)`.

The result names the code, why it was refused, accepted values when those are known, another supported call when one exists, and an example id. `known: false` means the code is not in the agent index. Do not invent a meaning for it. Do not replace a refused call with a successful empty table.

| Class | What happened |
| --- | --- |
| wrong_type | The value has the wrong shape or type. |
| unknown_field | The field is not accepted. |
| unsupported_capability | The product does not do that. |
| invalid_target | The column, theme, path, or comparison is not accepted. |
| scientific_ambiguity | The call would invent a measurement. |
| unauthorized | The revision, path, or authority does not allow the write. |
| missing_dependency | R, bit64, or the MCP extra is absent. |
| rendering_failure | An asset or the pinned catalog does not match. |

`FORMAT_CONFLICT` means currency and percent share a column. Use two columns. `THEME_UNKNOWN` means the name is not in `theme_names()`. `SPEC_FIELD` and `PATH_REFUSED` come from the agent runner, which accepts data rather than code and writes only a single file name inside the workspace.
