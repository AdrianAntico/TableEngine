// Wire the recovered designer to the owner session and the installed Community grid.
const el = (id) => document.getElementById(id);
const areas = ["rows", "columns", "values", "filters"];
let state, base, handle, draft;
let methods = {},
  filterValues = {},
  lastGridText = null;
let requestBusy = false,
  draftDirty = false,
  previewDirty = false;

function gridTheme(dark) {
  return agGrid.themeQuartz.withParams(
    dark
      ? {
          backgroundColor: "#101A2E",
          foregroundColor: "#EDF5FF",
          headerBackgroundColor: "#1A2942",
          borderColor: "#35445E",
          accentColor: "#63D5FF",
        }
      : {
          backgroundColor: "#FFFFFF",
          foregroundColor: "#172D4A",
          headerBackgroundColor: "#F0F5FC",
          borderColor: "#CCD9E9",
          accentColor: "#2458A6",
        },
  );
}

function nativeColumn(definition) {
  if (definition.children) {
    return {
      groupId: definition.groupId,
      headerName: definition.headerName,
      children: definition.children.map(nativeColumn),
    };
  }
  const { field, colId, headerName, width, pinned, sortable } = definition;
  const column = {
    field,
    colId,
    headerName,
    width,
    pinned,
    sortable,
    cellDataType: false,
    filter: "agTextColumnFilter",
    resizable: true,
  };
  if (definition.scNumeric) column.cellClass = "sc-grid-number";
  if (definition.scTree)
    column.cellRenderer = (params) => {
      const root = document.createElement("span");
      root.className = "pivot-tree-cell";
      root.style.paddingInlineStart = params.data.__depth * 14 + "px";
      if (params.data.__can_expand) {
        const toggle = document.createElement("button");
        toggle.type = "button";
        toggle.textContent = params.data.__expanded ? "−" : "+";
        toggle.setAttribute("aria-expanded", String(params.data.__expanded));
        toggle.setAttribute(
          "aria-label",
          (params.data.__expanded ? "Collapse " : "Expand ") + params.value,
        );
        toggle.dataset.pivotNode = params.data[".sc_row_id"];
        toggle.onclick = () =>
          request("toggle", { id: toggle.dataset.pivotNode });
        root.append(toggle);
      }
      root.append(document.createTextNode(params.value));
      return root;
    };
  return column;
}

function gridRowHeight() {
  return {compact: 32, comfortable: 40, spacious: 48}[state.plan.presentation.density] ?? 40;
}

const gridDefinition = {
  mount(element, grid) {
    return agGrid.createGrid(element, {
      columnDefs: grid.columns.map(nativeColumn),
      rowData: grid.rows,
      getRowId: (row) => row.data[".sc_row_id"],
      getRowClass: (params) =>
        params.data.scope === "supplied/computed subtotal"
          ? "sc-subtotal"
          : undefined,
      animateRows: false,
      suppressMovableColumns: true,
      rowHeight: gridRowHeight(),
      pagination: true,
      paginationPageSize: 20,
      paginationPageSizeSelector: [20, 40, 60],
      suppressCellFocus: false,
      enableCellTextSelection: true,
      theme: gridTheme(state.plan.presentation.theme === "dark"),
    });
  },
  update(api, grid) {
    api.updateGridOptions({
      columnDefs: grid.columns.map(nativeColumn),
      rowData: grid.rows,
      rowHeight: gridRowHeight(),
      theme: gridTheme(state.plan.presentation.theme === "dark"),
    });
    api.applyColumnState({
      state: leaves(grid.columns).map((column) => ({
        colId: column.colId,
        width: column.width,
        pinned: column.pinned ?? null,
      })),
    });
  },
};

async function request(action, extra = {}) {
  const status = el("status");
  if (requestBusy) return;
  if (action === "commit" && (!state.preview || previewDirty || draftDirty)) {
    status.textContent = "Preview the current controls before applying.";
    return;
  }
  if (draftDirty && !["preview", "cancel"].includes(action)) {
    status.textContent = "Preview or discard your field changes first.";
    return;
  }
  requestBusy = true;
  const focus = document.activeElement;
  const main = document.querySelector("main");
  main.inert = true;
  main.setAttribute("aria-busy", "true");
  status.dataset.state = "busy";
  status.textContent = "Updating pivot";
  try {
    const command = {
      action,
      expected_revision: base,
      operation_id: crypto.randomUUID(),
      preview_id: state.preview_id,
      ...extra,
    };
    if (action === "preview")
      Object.assign(command, {
        rows: draft.rows,
        columns: draft.columns,
        values: draft.values,
        methods,
        filters: draft.filters.map((field) => ({
          field,
          value: filterValues[field],
        })),
        subtotals: el("subtotals").checked,
        total: el("total").checked,
        measure_axis: el("axis").value,
        row_order: el("order").value
          ? [{ field: el("order").value, descending: el("descending").checked }]
          : [],
        style: { ...workspaceStyle(), density: el("density").value },
      });
    const response = await fetch("./", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ kind: "pivot", command }),
    });
    const message = await response.json();
    if (!response.ok || !message.ok)
      throw new Error(message.message || "The pivot request was refused.");
    const keepDraft = action === "preview";
    draw(message.model);
    if (action === "save") status.textContent = "Saved revision " + base;
    if (action === "reopen")
      status.textContent = "Reopened saved revision " + base;
    if (!keepDraft && action === "toggle") {
      main.inert = false;
      document
        .querySelector('[data-pivot-node="' + CSS.escape(extra.id) + '"]')
        ?.focus();
    }
  } catch (error) {
    status.dataset.state = "refused";
    status.textContent = error.message;
  } finally {
    requestBusy = false;
    main.inert = false;
    main.removeAttribute("aria-busy");
    if (focus?.isConnected && !focus.disabled)
      focus.focus({ preventScroll: true });
    if (focus?.disabled && action === "commit" && !el("save").disabled)
      el("save").focus({ preventScroll: true });
  }
}
