// Pivot designer ported from ShinyCapabilitiesPrivate b10030ab.
function button(text, fn) {
  const b = document.createElement("button");
  b.textContent = text;
  b.onclick = fn;
  const kind = text.split(" ")[0];
  if (["Up", "Down", "Remove"].includes(kind)) {
    b.setAttribute("aria-label", text);
    b.title = text;
    b.textContent = { Up: "\u2191", Down: "\u2193", Remove: "\u00d7" }[kind];
    b.classList.add("chip-action");
  }
  return b;
}
function markDraft() {
  el("status").dataset.state = "draft";
  el("status").textContent =
    "Draft changes - preview to inspect before applying";
  draftDirty = true;
  previewDirty = !!state?.preview;
  el("commit").disabled = true;
  el("save").disabled = true;
  el("reopen").disabled = true;
  el("draft-status").textContent = previewDirty
    ? "Controls changed after preview. Preview again before Apply."
    : "Draft arrangement - preview before Apply";
}
function shelfFocus(area, field, action) {
  const b = [...el(area).querySelectorAll("button")].find(
    (x) =>
      (x.getAttribute("aria-label") || x.textContent) === action + " " + field,
  );
  (b || el("field")).focus();
}
function dropped(e, area, before) {
  e.preventDefault();
  e.stopPropagation();
  if (requestBusy) return;
  try {
    const x = JSON.parse(e.dataTransfer.getData("text/plain"));
    if (typeof x.field !== "string" || (x.from && !areas.includes(x.from)))
      throw Error("DRAG_SPEC");
    add(x.field, area, x.from, before);
  } catch (err) {
    el("status").dataset.state = "refused";
    el("status").textContent = "Invalid field drop; arrangement unchanged";
  }
}
function shelves() {
  for (const area of areas) {
    const box = el(area);
    const heading = document.createElement("h2");
    heading.textContent = area.charAt(0).toUpperCase() + area.slice(1);
    const count = document.createElement("span");
    count.className = "shelf-count";
    count.textContent = draft[area].length;
    heading.append(count);
    box.replaceChildren(heading);
    box.setAttribute("aria-label", area + " fields");
    draft[area].forEach((f, i) => {
      const chip = document.createElement("div");
      chip.className = "chip";
      chip.dataset.field = f;
      chip.draggable = true;
      chip.ondragover = (e) => {
        e.preventDefault();
        e.stopPropagation();
        chip.classList.add("drag-target");
      };
      chip.ondragleave = () => chip.classList.remove("drag-target");
      chip.ondrop = (e) => dropped(e, area, f);
      chip.ondragstart = (e) =>
        e.dataTransfer.setData(
          "text/plain",
          JSON.stringify({ field: f, from: area }),
        );
      const label = document.createElement("span");
      label.textContent = f;
      chip.append(label);
      for (const [name, delta] of [
        ["Up", -1],
        ["Down", 1],
      ])
        chip.append(
          button(name + " " + f, () => {
            const j = i + delta;
            if (j >= 0 && j < draft[area].length) {
              [draft[area][i], draft[area][j]] = [
                draft[area][j],
                draft[area][i],
              ];
              markDraft();
              shelves();
              shelfFocus(area, f, name);
            }
          }),
        );
      chip.append(
        button("Remove " + f, () => {
          draft[area].splice(i, 1);
          markDraft();
          shelves();
          el("field").focus();
        }),
      );
      if (area === "values") {
        const s = document.createElement("select");
        s.setAttribute("aria-label", "Aggregation for " + f);
        const opts = Array.isArray(state.measures[f])
          ? state.measures[f]
          : [state.measures[f]];
        opts.forEach((m) => s.add(new Option(m.method, m.method)));
        s.value = methods[f] || opts[0].method;
        s.onchange = () => {
          methods[f] = s.value;
          markDraft();
        };
        methods[f] = s.value;
        chip.append(s);
      }
      if (area === "filters") {
        const input = document.createElement("select");
        input.setAttribute("aria-label", "Analytical category for " + f);
        const categories = new Map(
          state.members[f].map((member) => [
            JSON.stringify([member.type, member.raw]),
            member,
          ]),
        );
        for (const [key, value] of categories) {
          input.add(
            new Option(
              value.type === "missing"
                ? "Missing"
                : String(value.raw) + " (" + value.type + ")",
              key,
            ),
          );
        }
        if (filterValues[f])
          input.value = JSON.stringify([
            filterValues[f].type,
            filterValues[f].raw,
          ]);
        if (input.value)
          filterValues[f] = structuredClone(categories.get(input.value));
        input.onchange = () => {
          filterValues[f] = structuredClone(categories.get(input.value));
          markDraft();
        };
        chip.append(input);
      }
      box.append(chip);
    });
    box.ondragover = (e) => {
      e.preventDefault();
      box.classList.add("drop-ready");
    };
    box.ondragleave = (e) => {
      if (!box.contains(e.relatedTarget)) box.classList.remove("drop-ready");
    };
    box.ondrop = (e) => {
      box.classList.remove("drop-ready");
      dropped(e, area);
    };
    if (!draft[area].length) {
      const empty = document.createElement("p");
      empty.className = "shelf-empty";
      empty.textContent = "Drop a declared field here";
      box.append(empty);
    }
  }
  const old = el("order").value;
  el("order").replaceChildren(new Option("Source identity order", ""));
  draft.rows.forEach((f) => el("order").add(new Option(f, f)));
  el("order").value = old;
}
function add(f, area, from, before) {
  if (
    !areas.includes(area) ||
    (from && !areas.includes(from)) ||
    (area === "values" ? !state.measures[f] : !state.dimensions.includes(f))
  ) {
    el("status").dataset.state = "refused";
    el("status").textContent = "Field lacks the required declared role";
    return;
  }
  if (from && !draft[from].includes(f)) {
    el("status").textContent = "Field is not in the source shelf";
    return;
  }
  if (f === before) return;
  if (from) draft[from] = draft[from].filter((x) => x !== f);
  draft[area] = draft[area].filter((x) => x !== f);
  const index = before ? draft[area].indexOf(before) : -1;
  draft[area].splice(index < 0 ? draft[area].length : index, 0, f);
  markDraft();
  shelves();
  shelfFocus(area, f, "Up");
}
function catalog() {
  el("catalog").replaceChildren();
  for (const f of new Set([
    ...state.dimensions,
    ...Object.keys(state.measures),
  ]))
    if (f.toLowerCase().includes(el("search").value.toLowerCase())) {
      const b = button(f, () => {
        el("field").value = f;
        document.querySelector(".keyboard-arrange").open = true;
        el("area").focus();
      });
      b.draggable = true;
      b.ondragstart = (e) =>
        e.dataTransfer.setData("text/plain", JSON.stringify({ field: f }));
      el("catalog").append(b);
    }
}
function leaves(cols) {
  return cols.flatMap((c) => (c.children ? leaves(c.children) : [c]));
}
function renderMeaning(m) {
  el("result-title").textContent = m.plan.presentation.title || "Pivot result";
  const root = el("meaning-summary");
  root.replaceChildren();
  const source = document.createElement("p");
  source.className = "source-line";
  source.textContent =
    "Source: " +
    m.plan.source_identity.id +
    (m.plan.source_identity.revision
      ? " \u00b7 " + m.plan.source_identity.revision
      : "");
  root.append(source);
  for (const q of m.plan.qualifications || []) {
    const p = document.createElement("p");
    p.className = "qualification";
    p.textContent = q;
    root.append(p);
  }
  const list = document.createElement("div");
  list.className = "measure-key";
  for (const measure of m.plan.measure_semantics || []) {
    const item = document.createElement("span");
    const label =
      m.plan.source_field_metadata?.find((f) => f.id === measure.field)
        ?.label || measure.field;
    item.textContent =
      label +
      " \u00b7 " +
      measure.method.replaceAll("_", " ") +
      (measure.output_unit ? " \u00b7 " + measure.output_unit : "");
    item.title = measure.authority + "; " + measure.unit_basis;
    list.append(item);
  }
  root.append(list);
}
function draw(m) {
  state = m;
  previewDirty = false;
  draftDirty = false;
  el("save").disabled = !m.can_save || m.preview || !m.dirty;
  el("reopen").disabled = !m.can_reopen || m.preview || m.dirty;
  el("commit").disabled = !m.preview;
  el("draft-status").textContent = m.preview
    ? "Validated preview - Apply or Discard"
    : "Current arrangement";
  base = m.base_revision ?? m.document.revision;
  if (!m.preview) {
    const l = m.document.layout;
    draft = {
      rows: [...l.rows],
      columns: [...l.columns],
      values: [...l.values],
      filters: l.filters.map((f) => f.field),
    };
    filterValues = Object.fromEntries(l.filters.map((f) => [f.field, f.value]));
    methods = Object.fromEntries(
      l.pivot_contract.measures.map((x) => [x.field, x.method]),
    );
    el("field").replaceChildren();
    [...new Set([...m.dimensions, ...Object.keys(m.measures)])].forEach((f) =>
      el("field").add(new Option(f, f)),
    );
    shelves();
    catalog();
    el("total").checked = l.pivot_contract.totals.some(
      (t) => t.rows_depth === 0 && t.columns_depth === 0,
    );
    el("subtotals").checked = l.pivot_contract.totals.some(
      (t) => t.rows_depth > 0 || t.columns_depth > 0,
    );
    el("axis").value = l.pivot_contract.measure_axis;
    el("order").value = l.pivot_view?.row_order?.[0]?.field || "";
    el("descending").checked = !!l.pivot_view?.row_order?.[0]?.descending;
    el("theme").value = workspaceChoice(m.plan.presentation);
    el("density").value = m.plan.presentation.density;
  }
  document.body.dataset.design = workspaceName(m.plan.presentation);
  document.body.dataset.phase = m.preview ? "preview" : "committed";
  el("result-state").textContent = m.preview
    ? "Provisional preview"
    : (m.dirty ? "Applied, unsaved revision " : "Saved revision ") +
      m.document.revision;
  el("frame").className = "sc-application-frame " + m.plan.presentation.theme;
  el("frame").style.setProperty(
    "--workspace-table-font",
    {
      system: "Segoe UI, system-ui, sans-serif",
      serif: "Georgia, serif",
      mono: "ui-monospace, monospace",
    }[m.plan.presentation.font] || "Segoe UI, system-ui, sans-serif",
  );
  el("frame").style.setProperty(
    "--sc-row-height",
    m.plan.presentation.density === "compact" ? "32px" : "40px",
  );
  const gridText = JSON.stringify(m.grid);
  if (!handle) handle = gridDefinition.mount(el("grid"), m.grid);
  else if (gridText !== lastGridText) gridDefinition.update(handle, m.grid);
  lastGridText = gridText;
  el("column").replaceChildren();
  leaves(m.grid.columns).forEach((c) =>
    el("column").add(new Option(c.headerName, c.field)),
  );
  el("counts").textContent =
    m.plan.hierarchy.visible +
    " visible rows / " +
    m.plan.hierarchy.nodes +
    " hierarchy nodes \u00b7 " +
    m.plan.hierarchy.columns +
    " measure columns";
  renderMeaning(m);
  el("diff").textContent = JSON.stringify(m.diff || [], null, 2);
  el("context").textContent = JSON.stringify(
    {
      qualifications: m.plan.qualifications,
      source: m.plan.source_identity,
      measures: m.document.layout.pivot_contract.measures,
      measure_semantics: m.plan.measure_semantics,
      source_field_metadata: m.plan.source_field_metadata,
    },
    null,
    2,
  );
  el("status").dataset.state = m.preview ? "preview" : "ready";
  el("status").textContent = m.preview
    ? "Validated preview - not yet applied. Review, then Apply or Discard."
    : (m.dirty
        ? "Applied design - save to keep revision "
        : "Current design - revision ") + base;
}
function workspaceChoice(p) {
  return p.theme === "dark"
    ? p.accent === "violet"
      ? "nocturne"
      : "dark"
    : "light";
}
function workspaceName(p) {
  return { light: "studio", dark: "aurora", nocturne: "nocturne" }[
    workspaceChoice(p)
  ];
}
function workspaceStyle() {
  const selected = el("theme").value;
  if (selected === workspaceChoice(state.plan.presentation))
    return {
      theme: state.plan.presentation.theme,
      accent: state.plan.presentation.accent,
    };
  return selected === "nocturne"
    ? { theme: "dark", accent: "violet" }
    : selected === "dark"
      ? { theme: "dark", accent: "teal" }
      : { theme: "light", accent: "blue" };
}
el("toggle-fields").onclick = () => {
  const hide = !document.body.classList.contains("fields-collapsed");
  document.body.classList.toggle("fields-collapsed", hide);
  el("toggle-fields").setAttribute("aria-expanded", String(!hide));
  el("toggle-fields").textContent = hide
    ? "Show field designer"
    : "Hide field designer";
};
el("add").onclick = () => add(el("field").value, el("area").value);
el("move").onclick = () => {
  const f = el("field").value;
  const from = ["rows", "columns"].find((a) => draft[a].includes(f));
  add(f, el("area").value, from);
};
el("search").oninput = catalog;
for (const id of [
  "theme",
  "density",
  "order",
  "descending",
  "subtotals",
  "total",
  "axis",
])
  el(id).addEventListener("change", markDraft);
for (const a of [
  "preview",
  "commit",
  "cancel",
  "undo",
  "redo",
  "save",
  "reopen",
])
  el(a).onclick = () => request(a);
window.addEventListener("sc-pivot-toggle", (e) =>
  request("toggle", { id: e.detail.id }),
);
el("apply-column").onclick = () => {
  const id = el("column").value;
  const columns = (state.document.layout.pivot_view?.columns || []).filter(
    (c) => c.id !== id,
  );
  columns.push({
    id,
    width: Number(el("width").value),
    pinned: el("pin").value || null,
  });
  request("columns", { columns });
};
el("keep-widths").onclick = () => {
  if (state?.preview || draftDirty) {
    el("status").textContent =
      "Apply or discard the draft before keeping grid widths";
    return;
  }
  const observed = handle?.getColumnState();
  if (!Array.isArray(observed)) {
    el("status").textContent = "Resize or pin a grid column first";
    return;
  }
  const allowed = new Set(leaves(state.grid.columns).map((c) => c.field));
  const columns = observed
    .filter((c) => allowed.has(c.colId))
    .map((c) => ({
      id: c.colId,
      width: Math.round(c.width),
      pinned: c.pinned || null,
    }));
  request("columns", { columns });
};
el("grid").addEventListener("focusin", (event) => {
  const cell = event.target.closest(".ag-cell");
  if (!cell) return;
  const column = leaves(state.grid.columns).find(
    (c) => c.field === cell.getAttribute("col-id"),
  );
  el("cell-inspector").textContent =
    (column?.headerName || "Cell") + ": " + cell.textContent;
});

// The host supplies the bounded initial view.
draw(JSON.parse(el("pivot-state").textContent));
addEventListener("pagehide", () => handle?.destroy(), { once: true });
