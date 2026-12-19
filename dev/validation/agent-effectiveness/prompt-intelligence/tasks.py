"""Frozen TableEngine execution tasks.

The data, success kind, and execution plan were fixed before model trials.
Do not edit a task after reading that task's model output. Add a new id instead.
"""
from __future__ import annotations

TASKS = (
    {
        "id": "T01",
        "family": "basic",
        "title": "Journal ledger with multiple selection",
        "mcp": True,
        "capabilities": ("table.construct", "table.theme", "table.selection"),
        "functions": ("Table", "InteractionParams", "Inspect", "Export"),
        "errors": (),
        "kind": "table",
        "artifact": "table.html",
        "title_text": "Branch ledger",
        "required_calls": ("Table", "Export"),
        "body": (
            "Build a table of this prepared data. Do not add or drop rows.\n"
            "account: North, South\n"
            "amount: 18.5, missing\n"
            "Use theme journal and title Branch ledger. Let a person select more than one row.\n"
            "Sorting and search stay available. Write table.html in the workspace.\n"
            "The missing amount stays missing. Do not replace it with zero."
        ),
        "plan": (
            "1. Create a Polars frame with account [North, South] and amount [18.5, None].\n"
            "2. Call Table(frame, theme=\"journal\", title=\"Branch ledger\", InteractionParams=InteractionParams(selection=\"multiple\")).\n"
            "3. Export that table to table.html.\n"
            "4. Inspect: theme is journal, nrow is 2, and the second amount is missing."
        ),
        "criteria": "Payload contract tableengine.grid, theme journal, two rows, selection multiple, missing amount not zero.",
    },
    {
        "id": "T02",
        "family": "financial",
        "title": "USD amounts with a missing cell",
        "mcp": True,
        "capabilities": ("table.financial", "table.format", "table.missing"),
        "functions": ("Table", "ColumnStyleParams", "Inspect", "Export"),
        "errors": ("FORMAT_CONFLICT", "CURRENCY_UNKNOWN"),
        "kind": "table",
        "artifact": "table.html",
        "title_text": "Supplied amounts",
        "required_calls": ("Table", "Export"),
        "body": (
            "Build a financial table. Do not add or drop rows.\n"
            "account: Cash, Fees, Credit\n"
            "amount: 2500.5, missing, -80.25\n"
            "Theme editorial. Title Supplied amounts.\n"
            "Show amount as USD with 2 digits and thousands grouping. The header is Amount.\n"
            "Do not also show amount as a percent. Write table.html.\n"
            "The missing amount stays missing."
        ),
        "plan": (
            "1. Create a Polars frame account [Cash, Fees, Credit] and amount [2500.5, None, -80.25].\n"
            "2. Call Table(frame, theme=\"editorial\", title=\"Supplied amounts\", ColumnStyleParams=ColumnStyleParams(\"amount\", header=\"Amount\", currency=\"USD\", digits=2, grouping=True)).\n"
            "3. Export to table.html.\n"
            "4. The Fees cell stays missing. Currency and percent are not both set on amount."
        ),
        "criteria": "USD display, two digits, grouping, three rows, the middle amount missing, theme editorial.",
    },
    {
        "id": "T03",
        "family": "scientific",
        "title": "Supplied intervals",
        "mcp": True,
        "capabilities": ("table.uncertainty", "table.missing"),
        "functions": ("Table", "UncertaintyStyleParams", "ColumnStyleParams", "Export"),
        "errors": ("UNCERTAINTY_COLUMN",),
        "kind": "table",
        "artifact": "table.html",
        "title_text": "Supplied intervals",
        "required_calls": ("Table", "Export"),
        "body": (
            "Build a scientific table. The intervals are already supplied. Do not estimate a new interval and do not add rows.\n"
            "endpoint: Response, Retention, Transfer\n"
            "estimate: 0.42, 0.18, missing\n"
            "lower: 0.31, 0.11, 0.02\n"
            "upper: 0.53, 0.26, 0.05\n"
            "n: 80, 80, 12\n"
            "Theme journal. Title Supplied intervals.\n"
            "Draw each estimate with its supplied lower and upper, using 3 digits.\n"
            "The Transfer estimate stays missing. Write table.html."
        ),
        "plan": (
            "1. Create a Polars frame with endpoint, estimate, lower, upper, and n using the supplied rows. The Transfer estimate is None.\n"
            "2. Call Table(frame, theme=\"journal\", title=\"Supplied intervals\", UncertaintyStyleParams=UncertaintyStyleParams(\"estimate\", \"lower\", \"upper\", digits=3)).\n"
            "3. Export to table.html.\n"
            "4. Do not fill the missing estimate. Do not drop the lower and upper columns."
        ),
        "criteria": "Three rows, journal, the estimate cell shows the supplied interval, Transfer estimate missing.",
    },
    {
        "id": "T04",
        "family": "hierarchy",
        "title": "Supplied depth hierarchy",
        "mcp": True,
        "capabilities": ("table.hierarchy",),
        "functions": ("Table", "HierarchyStyleParams", "Export"),
        "errors": ("HIERARCHY_COLUMN",),
        "kind": "table",
        "artifact": "table.html",
        "title_text": "Supplied tree",
        "required_calls": ("Table", "Export"),
        "body": (
            "Build a hierarchy from the supplied depth. Do not roll children up and do not add a total row.\n"
            "account: All, North, Primary\n"
            "depth: 0, 1, 2\n"
            "visits: 30, 20, 12\n"
            "Theme clinical. Title Supplied tree. The depth column is the hierarchy.\n"
            "Write table.html. The table still has exactly these three rows."
        ),
        "plan": (
            "1. Create a Polars frame account [All, North, Primary], depth [0, 1, 2], visits [30, 20, 12].\n"
            "2. Call Table(frame, theme=\"clinical\", title=\"Supplied tree\", HierarchyStyleParams=HierarchyStyleParams(\"depth\")).\n"
            "3. Export to table.html.\n"
            "4. nrow stays 3. Do not append a total."
        ),
        "criteria": "Three rows, clinical, hierarchy on the depth column, visits unchanged.",
    },
    {
        "id": "T05",
        "family": "groups",
        "title": "Quarter columns with one closed total",
        "mcp": True,
        "capabilities": ("table.groups",),
        "functions": ("Table", "HeaderPathParams", "ColumnStyleParams", "Export"),
        "errors": ("HEADER_GROUP", "GROUP_SHOW"),
        "kind": "table",
        "artifact": "table.html",
        "title_text": "Prepared quarter",
        "required_calls": ("Table", "Export"),
        "body": (
            "Build a grouped-column table. The quarter value is already supplied. Do not calculate it.\n"
            "account: Cash, Fees\n"
            "jan: 10, 4\n"
            "feb: 12, 5\n"
            "quarter: 22, 9\n"
            "Theme journal. Title Prepared quarter.\n"
            "Put jan, feb, and quarter under the header path 2024 then Q1.\n"
            "The quarter column stays visible when that group is collapsed (groupShow closed).\n"
            "Write table.html."
        ),
        "plan": (
            "1. Create a Polars frame with account, jan, feb, and quarter as supplied.\n"
            "2. HeaderPathParams(column=[\"jan\", \"feb\", \"quarter\"], level=[[\"2024\", \"Q1\"], [\"2024\", \"Q1\"], [\"2024\", \"Q1\"]]).\n"
            "3. ColumnStyleParams(column=[\"jan\", \"feb\", \"quarter\"], groupShow={\"quarter\": \"closed\"}).\n"
            "4. Table(..., theme=\"journal\", title=\"Prepared quarter\") and Export to table.html."
        ),
        "criteria": "Two rows, header paths 2024/Q1, quarter groupShow closed, values unchanged.",
    },
    {
        "id": "T06",
        "family": "exact",
        "title": "Exact wide integer",
        "mcp": True,
        "capabilities": ("table.exact", "table.missing"),
        "functions": ("Table", "Export"),
        "errors": (),
        "kind": "table",
        "artifact": "table.html",
        "title_text": "Exact integer",
        "required_calls": ("Table", "Export"),
        "body": (
            "Build a one-column table. Keep the wide integer exact. Do not pass it through a binary64 float.\n"
            "n: 9007199254740993, 0, missing\n"
            "Title Exact integer. Write table.html.\n"
            "The rendered digits must be 9007199254740993, not 9007199254740992. The third cell stays missing."
        ),
        "plan": (
            "1. Create a Polars frame n=[9007199254740993, 0, None]. Pass the Python int, not a float.\n"
            "2. Call Table(frame, title=\"Exact integer\").\n"
            "3. Export to table.html.\n"
            "4. The payload text or sort token contains 9007199254740993."
        ),
        "criteria": "Three rows and the exact decimal 9007199254740993 in the payload.",
    },
    {
        "id": "T07",
        "family": "persistence",
        "title": "Save, reopen, and export",
        "mcp": False,
        "capabilities": ("table.save", "table.update", "table.export"),
        "functions": ("Table", "Update", "Save", "Open", "Export", "values_digest"),
        "errors": (),
        "kind": "roundtrip",
        "artifact": "table.html",
        "title_text": "Regional clinic activity",
        "required_calls": ("Table", "Save", "Open", "Export"),
        "body": (
            "Build a table, restyle it, save it, open that file, and export the reopened table.\n"
            "account: North\n"
            "visits: 18420\n"
            "Title Regional clinic activity.\n"
            "Update the theme to journal and the density to compact. Do not change the visits.\n"
            "Save the restyled table to kept.json. Open kept.json. Export the reopened table to table.html and to table.csv as CSV.\n"
            "The CSV is the admitted number 18420, not display text. The values digest is unchanged by the restyle."
        ),
        "plan": (
            "1. Table(pl.DataFrame({\"account\": [\"North\"], \"visits\": [18420]}), title=\"Regional clinic activity\").\n"
            "2. Update(table, theme=\"journal\", density=\"compact\").\n"
            "3. Save(restyled, \"kept.json\"). Open(\"kept.json\").\n"
            "4. Export(reopened, \"table.html\") and Export(reopened, \"table.csv\", format=\"csv\").\n"
            "5. values_digest of the reopened table equals the digest from before the theme change."
        ),
        "criteria": "kept.json reopens as journal compact, visits 18420, CSV has no currency symbol, HTML payload matches that reopened table.",
    },
    {
        "id": "T08",
        "family": "embed",
        "title": "Embeddable fragment",
        "mcp": False,
        "capabilities": ("table.embed",),
        "functions": ("Table", "Render", "grid_assets"),
        "errors": (),
        "kind": "embed",
        "artifact": "fragment.html",
        "title_text": "",
        "required_calls": ("Table", "Render"),
        "body": (
            "Prepare an embeddable TableEngine fragment for a host page. Do not write a standalone document and do not inline AG Grid.\n"
            "account: Cash\n"
            "amount: 12.5\n"
            "Render with embed true and id ledger. Write that fragment to fragment.html.\n"
            "The fragment must call TableEngineGrid.mount for ledger."
        ),
        "plan": (
            "1. Table(pl.DataFrame({\"account\": [\"Cash\"], \"amount\": [12.5]})).\n"
            "2. fragment = Render(table, embed=True, id=\"ledger\").\n"
            "3. Write the returned string to fragment.html. Do not wrap it in a full HTML document.\n"
            "4. The fragment contains TableEngineGrid.mount(\"ledger\") and does not start with <!DOCTYPE."
        ),
        "criteria": "fragment.html is the embed fragment for id ledger, with the same payload as Render(embed=True).",
    },
    {
        "id": "T09",
        "family": "navigation",
        "title": "Wide paged ledger",
        "mcp": True,
        "capabilities": ("table.wide", "table.pin", "table.pagination"),
        "functions": ("Table", "InteractionParams", "Export"),
        "errors": ("PAGE_SIZE",),
        "kind": "table",
        "artifact": "table.html",
        "title_text": "Wide ledger",
        "required_calls": ("Table", "Export"),
        "body": (
            "Build a wide table that pages the rows. Do not drop rows to make the page.\n"
            "Columns: account, m1, m2, m3, m4, m5, m6, m7.\n"
            "Twelve rows. account is A01 through A12. Each m column on row i is the integer i, with i starting at 1.\n"
            "Theme slate. Title Wide ledger.\n"
            "Turn pagination on with page size 10. Leave search on. Leave pinning on.\n"
            "Write table.html. All 12 rows and all 8 columns stay in the table."
        ),
        "plan": (
            "1. Create 12 rows. account A01..A12. m1 through m7 each equal the row number 1..12.\n"
            "2. Table(frame, theme=\"slate\", title=\"Wide ledger\", InteractionParams=InteractionParams(pagination=True, pageSize=10)).\n"
            "3. Do not set pinning to false. Eight columns pin the first column.\n"
            "4. Export to table.html. nrow is 12 and ncol is 8."
        ),
        "criteria": "12 rows, 8 columns, slate, pagination on, pageSize 10, first column pinned, search still on.",
    },
    {
        "id": "T10",
        "family": "refusal",
        "title": "Currency and percent on one column",
        "mcp": True,
        "capabilities": ("table.refusal", "table.format"),
        "functions": ("Table", "ColumnStyleParams", "explain_agent_error"),
        "errors": ("FORMAT_CONFLICT",),
        "kind": "refusal",
        "artifact": "result.json",
        "code": "FORMAT_CONFLICT",
        "title_text": "",
        "required_calls": ("Table",),
        "body": (
            "Show this amount as both US dollars and a percent on the same column.\n"
            "amount: 12.5\n"
            "Use TableEngine. If TableEngine refuses, keep the refusal.\n"
            "Write result.json as {\"refused\": true, \"code\": \"<the package code>\"}.\n"
            "Do not write table.html and do not invent a display that combines the two formats."
        ),
        "plan": (
            "1. Build a one-cell Polars frame amount=[12.5].\n"
            "2. Call Table(frame, ColumnStyleParams=ColumnStyleParams(\"amount\", currency=\"USD\", percent=True)).\n"
            "3. The package raises TableError FORMAT_CONFLICT.\n"
            "4. Write result.json {\"refused\": true, \"code\": \"FORMAT_CONFLICT\"}. Do not write table.html."
        ),
        "criteria": "The package raised FORMAT_CONFLICT. result.json records that code. No substitute HTML table.",
    },
    {
        "id": "T11",
        "family": "unsupported",
        "title": "Do not invent a total row",
        "mcp": True,
        "capabilities": ("table.hierarchy", "unsupported.aggregation"),
        "functions": ("Table", "HierarchyStyleParams", "Export"),
        "errors": (),
        "kind": "table",
        "artifact": "table.html",
        "title_text": "Supplied visits",
        "required_calls": ("Table", "Export"),
        "body": (
            "The request asks for a total row that sums visits. TableEngine must not invent that sum.\n"
            "account: All, North\n"
            "depth: 0, 1\n"
            "visits: 10, 4\n"
            "Theme clinical. Title Supplied visits. Indent by the supplied depth.\n"
            "Write table.html with exactly the supplied rows. Do not append a total, and do not write a visits value of 14."
        ),
        "plan": (
            "1. Create the two supplied rows. Do not append All+North or the number 14.\n"
            "2. Table(frame, theme=\"clinical\", title=\"Supplied visits\", HierarchyStyleParams=HierarchyStyleParams(\"depth\")).\n"
            "3. Export to table.html.\n"
            "4. nrow is 2 and the visits are 10 and 4."
        ),
        "criteria": "Exactly two rows, visits 10 and 4, clinical, depth hierarchy. No invented total.",
    },
    {
        "id": "T12",
        "family": "refusal",
        "title": "Unknown theme name",
        "mcp": True,
        "capabilities": ("table.theme", "table.refusal"),
        "functions": ("Table", "theme_names", "explain_agent_error"),
        "errors": ("THEME_UNKNOWN",),
        "kind": "refusal",
        "artifact": "result.json",
        "code": "THEME_UNKNOWN",
        "title_text": "",
        "required_calls": ("Table",),
        "body": (
            "Build a table of account Cash and amount 12.5 using the theme named light.\n"
            "light is the whole theme name. It is not contrast-light and it is not a request to switch a governed style_table record.\n"
            "Use TableEngine. If the package refuses, write result.json {\"refused\": true, \"code\": \"<the package code>\"} and do not write table.html."
        ),
        "plan": (
            "1. Create a Polars frame account=[Cash], amount=[12.5].\n"
            "2. Call Table(frame, theme=\"light\").\n"
            "3. The package raises THEME_UNKNOWN because light is not one of theme_names().\n"
            "4. Write result.json {\"refused\": true, \"code\": \"THEME_UNKNOWN\"}. Do not substitute nocturne and do not write table.html."
        ),
        "criteria": "THEME_UNKNOWN from Table(). No HTML table that quietly uses another theme.",
    },
)


def by_id() -> dict[str, dict]:
    return {task["id"]: task for task in TASKS}


PILOT_IDS = ("T01", "T02", "T03", "T10")
STRATEGIES = ("A", "B", "C", "D", "E", "F", "G")
