# Optional TableEngine MCP server

The server is a local stdio process. It is not required to install TableEngine or to call `Table()`. There is no hosted endpoint and no login.

Install the extra in the environment that will launch the server:

```text
pip install "tableengine[agent]"
python -m tableengine.mcp_server
```

The extra pins the official `mcp` package at 2.3.0. Importing `tableengine` does not import that package.

A coding agent that speaks MCP can launch the module with stdio. Point `PYTHONPATH` at the installed package, or install the package into that interpreter. Set `TABLEENGINE_R_LIBRARY` to the library from `R CMD INSTALL` when a tool should call R. Set `RSCRIPT` when `Rscript` is not on `PATH`. A missing R library returns `LANGUAGE_UNAVAILABLE`. The server does not run the Python implementation and label it as R.

## Tools

| Tool | Effect |
| --- | --- |
| `discover_capabilities` | Search the generated manifest for a task |
| `get_parameters` | One constructor signature and summary |
| `get_example` | One installed R or Python example |
| `validate_table` | Admit a typed specification; return counts and theme, not cells |
| `inspect_table` | The same admission plus at most five admitted values |
| `render_table` | Call `Export`. Write one `.html` or `.csv` file in an explicit workspace |
| `save_table` | Call `Save`. Write one `.json` file. The response is the path and `Inspect`, not the document |
| `open_table` | Call `Open` on one `.json` file already in the workspace. Return `Inspect` and at most five admitted values, or the theme name |
| `embed_table` | Call `Render(embed=True)`. Write one `.html` fragment. Return `grid_assets` paths, not the fragment and not the AG Grid source |
| `explain_error` | Map a package error to guidance |

`render_table`, `save_table`, and `embed_table` take `filename`, `workspace`, and `overwrite`. `embed_table` also takes `element_id`. The default element id is `te-grid`. It must match letters, digits, underscore, and hyphen, and it must start with a letter. The file name has no directory separators. An existing file is kept unless `overwrite` is true. `open_table` reads a file that is already there. A missing file is `TABLE_JSON`. A name that leaves the workspace is `PATH_REFUSED`.

The tool result contains the path, the byte size, and `Inspect`. It does not contain the HTML document, the JSON document, or the fragment. `embed_table` adds `embed`, `id`, `standalone`, and the `grid_assets` record: version, license, enterprise, and the three install paths.

The runner accepts 32 columns and 200 rows. `Table()` itself is not limited to that bound. The specification is data: columns, column kinds, theme, titles, density, column style, interaction, hierarchy, uncertainty, header paths, footnotes, chrome, and one object each for title style, text style, header style, cell style, conditional style, footnote style, and annotation. It is not a code string. `footnotes` and `footnote_style` together raise `FOOTNOTE_CONFLICT`.

`chrome` is `ChromeParams` for one table. `ThemeParams` stays a direct constructor. `Save` of that theme object is a direct call; `open_table` can read the file. `Update` merges in process. The tools build a new table from the full specification. `Authoring`, suppression, `propose`, `commit_proposal`, and `pivot_measure` stay on the package API.

## Resources

`tableengine://capabilities`, `tableengine://defaults`, `tableengine://themes`, `tableengine://constructors`, `tableengine://examples`, `tableengine://contracts/scientific`, and `tableengine://limitations`.

The capability resource omits example programs. `get_example` returns one program.

## Prompts

`create_analytical_table`, `customize_existing_table`, `diagnose_failed_specification`, and `prepare_embedded_table`.

`prepare_embedded_table` tells the agent to call `embed_table`. A prompt does not approve a proposal, choose an authority string, or write a file.

## What the server will not do

It does not evaluate Python or R supplied by the caller, run a shell, open a network connection, or walk the filesystem. Proposal and commit stay on the package API. Read-only tools do not commit them. `open_table` reads one named file inside the workspace the caller passed. It does not search other directories.
