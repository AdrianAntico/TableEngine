(() => {
  const engine = window.TableEngineGrid;
  const active = new Map();
  const dark = () => document.body.dataset.mdColorScheme === "slate" ||
    document.documentElement.dataset.theme === "dark";

  function mount(box) {
    const id = box.dataset.grid;
    const host = box.querySelector(".te-grid-host");
    const view = box.querySelector(".dt-view");
    const source = box.querySelector(".dt-source");
    const rows = [...source.querySelectorAll("tr")].filter(row => row.querySelector("td"));
    const slot = box.querySelector('[type="application/json"]');
    const spec = JSON.parse(slot.textContent);
    const previous = active.get(box);
    const state = previous?.getColumnState();
    const search = host.querySelector(".te-search")?.value;
    spec.dark = dark();
    spec.theme = spec.dark ? "nocturne" : "studio";
    host.dataset.dark = String(spec.dark);
    host.dataset.theme = spec.theme;
    slot.textContent = JSON.stringify(spec);
    view.hidden = false;
    try {
      const api = engine.mount(id);
      // Preserve authored links, code and figures by stable source ID, even after sorting.
      const originals = new Map(spec.ids.map((key, i) => [key, rows[i]]));
      const columns = api.getColumnDefs().map((col, index) => {
        const component = {...col, flex: 1, minWidth: 112, maxWidth: 2000,
          wrapText: true, autoHeight: true};
        if (rows.some(row => row.cells[index].childElementCount)) {
          component.cellRenderer = params => {
            const cell = originals.get(params.node.id).cells[index];
            const content = document.createElement("div");
            content.className = "dt-rich";
            for (const child of cell.childNodes) content.append(child.cloneNode(true));
            return content;
          };
        }
        return component;
      });
      api.setGridOption("columnDefs", columns);
      if (state) api.applyColumnState({state, applyOrder: true});
      if (search) api.setGridOption("quickFilterText", search);
      active.set(box, api);
      source.hidden = true;
      box.dataset.renderer = "TableEngine";
    } catch (error) {
      view.hidden = true;
      source.hidden = false;
      throw error;
    }
  }

  const observer = new IntersectionObserver(entries => {
    for (const item of entries) if (item.isIntersecting) {
      observer.unobserve(item.target);
      mount(item.target);
    }
  }, {rootMargin: "360px"});
  document.querySelectorAll(".doc-grid").forEach(box => observer.observe(box));
  let mode = dark();
  const appearance = new MutationObserver(() => {
    if (mode === dark()) return;
    mode = dark();
    active.forEach((_, box) => mount(box));
  });
  for (const target of [document.body, document.documentElement])
    appearance.observe(target, {attributes: true, attributeFilter: ["data-md-color-scheme", "data-theme"]});
})();
