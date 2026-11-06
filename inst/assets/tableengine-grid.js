/* TableEngine grid boot. AG Grid Community is the renderer. User text is textContent only. */
(function (global) {
  "use strict";
  var PERSONALITY = {
    studio: { stripe: true, header: "none", track: "0.01em", space: 1 },
    nocturne: { stripe: true, header: "none", track: "0.04em", space: 1 },
    editorial: { stripe: false, header: "uppercase", track: "0.08em", space: 1.05 },
    aurora: { stripe: true, header: "none", track: "0.02em", space: 1 },
    copper: { stripe: false, header: "none", track: "0.03em", space: 1 },
    ink: { stripe: false, header: "uppercase", track: "0.12em", space: 0.96 },
    laboratory: { stripe: true, header: "none", track: "0.01em", space: 0.9 },
    fieldnotes: { stripe: false, header: "none", track: "0", space: 1.05 },
    blueprint: { stripe: true, header: "uppercase", track: "0.06em", space: 0.94 },
    observatory: { stripe: true, header: "none", track: "0.05em", space: 1 },
    clinical: { stripe: false, header: "none", track: "0", space: 1.12 },
    journal: { stripe: false, header: "none", track: "0.01em", space: 1.08 },
    gazette: { stripe: false, header: "uppercase", track: "0.14em", space: 0.92 },
    folio: { stripe: false, header: "none", track: "0.04em", space: 1.06 },
    atlas: { stripe: true, header: "uppercase", track: "0.08em", space: 1 },
    letterpress: { stripe: false, header: "uppercase", track: "0.16em", space: 1.02 },
    "contrast-light": { stripe: false, header: "none", track: "0", space: 1.1 },
    "contrast-dark": { stripe: false, header: "none", track: "0", space: 1.1 },
    signal: { stripe: true, header: "none", track: "0.06em", space: 0.95 },
    vellum: { stripe: false, header: "none", track: "0.02em", space: 1.08 },
    swiss: { stripe: false, header: "uppercase", track: "0.18em", space: 0.9 },
    graphite: { stripe: true, header: "none", track: "0.03em", space: 0.94 },
    silence: { stripe: false, header: "none", track: "0.08em", space: 1.15 },
    porcelain: { stripe: false, header: "none", track: "0.02em", space: 1.04 },
    linen: { stripe: false, header: "none", track: "0", space: 1.08 },
    arctic: { stripe: true, header: "none", track: "0.04em", space: 1 },
    slate: { stripe: true, header: "none", track: "0.03em", space: 0.96 },
    velvet: { stripe: false, header: "none", track: "0.05em", space: 1.06 },
    ember: { stripe: true, header: "none", track: "0.04em", space: 1 },
    circuit: { stripe: true, header: "uppercase", track: "0.1em", space: 0.9 },
    bauhaus: { stripe: true, header: "uppercase", track: "0.12em", space: 1 },
    orchid: { stripe: false, header: "none", track: "0.06em", space: 1.04 }
  };
  var instances = new Map();

  function personalityOf(name) {
    return PERSONALITY[name] || { stripe: false, header: "none", track: "0.02em", space: 1 };
  }

  function parseHex(hex) {
    if (!hex || hex.charAt(0) !== "#") return null;
    var body = hex.slice(1);
    if (body.length === 3) body = body[0] + body[0] + body[1] + body[1] + body[2] + body[2];
    if (body.length !== 6) return null;
    var out = [parseInt(body.slice(0, 2), 16), parseInt(body.slice(2, 4), 16), parseInt(body.slice(4, 6), 16)];
    if (out.some(function (part) { return Number.isNaN(part); })) return null;
    return out;
  }

  function mix(base, ink, amount) {
    var left = parseHex(base);
    var right = parseHex(ink);
    if (!left || !right) return base || ink || "#888888";
    var mixed = left.map(function (channel, index) {
      return Math.round(channel + (right[index] - channel) * amount);
    });
    return "#" + mixed.map(function (channel) {
      return channel.toString(16).padStart(2, "0");
    }).join("");
  }

  function token(style, name, fallback) {
    var value = style.getPropertyValue(name);
    value = value ? value.trim() : "";
    return value || fallback;
  }

  function compareIntegers(left, right) {
    var leftNeg = left.charAt(0) === "-";
    var rightNeg = right.charAt(0) === "-";
    if (leftNeg !== rightNeg) return leftNeg ? -1 : 1;
    var a = leftNeg ? left.slice(1) : left;
    var b = rightNeg ? right.slice(1) : right;
    if (a.length !== b.length) {
      if (leftNeg) return a.length > b.length ? -1 : 1;
      return a.length < b.length ? -1 : 1;
    }
    if (a === b) return 0;
    if (leftNeg) return a < b ? 1 : -1;
    return a < b ? -1 : 1;
  }

  function compareTokens(left, right, mode) {
    var leftMissing = left == null || left === "";
    var rightMissing = right == null || right === "";
    if (leftMissing && rightMissing) return 0;
    if (leftMissing) return 1;
    if (rightMissing) return -1;
    left = String(left);
    right = String(right);
    var integer = /^-?(?:0|[1-9][0-9]*)$/;
    if (mode === "integer" || (integer.test(left) && integer.test(right) && (mode === "number" || mode === "integer"))) {
      return compareIntegers(left, right);
    }
    if (mode === "number") {
      var a = Number(left);
      var b = Number(right);
      if (Number.isFinite(a) && Number.isFinite(b) && a !== b) return a < b ? -1 : 1;
    }
    return left < right ? -1 : left > right ? 1 : 0;
  }

  function MarksHeader() {}
  MarksHeader.prototype.init = function (params) {
    this.params = params;
    this.gui = document.createElement("div");
    this.gui.className = "te-header";
    this.label = document.createElement("span");
    this.label.className = "te-header-label";
    this.gui.appendChild(this.label);
    this.indicator = document.createElement("span");
    this.indicator.className = "te-sort";
    this.indicator.setAttribute("aria-hidden", "true");
    this.gui.appendChild(this.indicator);
    var self = this;
    this.onSortChanged = function () { self.refreshSort(); };
    this.onClick = function (event) {
      if (!self.params.enableSorting) return;
      var target = event.target;
      if (target && target.closest && target.closest(".ag-header-cell-resize, .ag-floating-filter, input, button")) return;
      self.params.progressSort(!!event.shiftKey);
    };
    this.onKey = function (event) {
      if (!self.params.enableSorting) return;
      if (event.key !== "Enter" && event.key !== " ") return;
      var target = event.target;
      if (target && target.closest && target.closest("input, button, .ag-floating-filter")) return;
      event.preventDefault();
      self.params.progressSort(!!event.shiftKey);
    };
    if (params.api && params.api.addEventListener) params.api.addEventListener("sortChanged", this.onSortChanged);
    if (params.eGridHeader) {
      params.eGridHeader.addEventListener("click", this.onClick);
      params.eGridHeader.addEventListener("keydown", this.onKey);
    }
    this.paint(params);
  };
  MarksHeader.prototype.paint = function (params) {
    this.label.textContent = params.displayName || "";
    var marks = params.column.getColDef().teMarks || [];
    marks.forEach(function (marker) {
      var sup = document.createElement("sup");
      sup.className = "te-header-mark";
      sup.textContent = String(marker);
      this.label.appendChild(sup);
    }, this);
    this.refreshSort();
  };
  MarksHeader.prototype.refreshSort = function () {
    var sort = this.params.column.getSort() || "none";
    this.gui.setAttribute("data-sort", sort);
    this.indicator.textContent = sort === "asc" ? "\u2191" : sort === "desc" ? "\u2193" : "";
  };
  MarksHeader.prototype.refresh = function (params) {
    this.params = params;
    this.paint(params);
    return true;
  };
  MarksHeader.prototype.getGui = function () { return this.gui; };
  MarksHeader.prototype.destroy = function () {
    var params = this.params;
    if (params && params.api && this.onSortChanged) params.api.removeEventListener("sortChanged", this.onSortChanged);
    if (params && params.eGridHeader) {
      params.eGridHeader.removeEventListener("click", this.onClick);
      params.eGridHeader.removeEventListener("keydown", this.onKey);
    }
  };

  function renderCell(params) {
    var field = params.colDef.field;
    var cell = params.data && params.data[field];
    var root = document.createElement("span");
    root.className = "te-value";
    if (params.colDef.teTree && params.data) {
      root.classList.add("te-tree");
      if (params.data.depthClass) root.classList.add(params.data.depthClass);
      if (params.data.canExpand) {
        var open = !!params.context.expanded[params.data.id];
        var button = document.createElement("button");
        button.type = "button";
        button.className = "te-expand";
        button.textContent = open ? "\u2212" : "+";
        button.setAttribute("aria-expanded", open ? "true" : "false");
        var label = cell && cell.t ? String(cell.t) : "row";
        button.setAttribute("aria-label", (open ? "Collapse " : "Expand ") + label);
        button.addEventListener("click", function (event) {
          event.preventDefault();
          event.stopPropagation();
          params.context.expanded[params.data.id] = !params.context.expanded[params.data.id];
          params.api.onFilterChanged();
          params.api.refreshCells({ force: true });
        });
        root.appendChild(button);
      }
    }
    if (!cell || cell.k === "m") {
      var missing = document.createElement("span");
      missing.className = "te-missing";
      missing.setAttribute("data-missing", "true");
      missing.setAttribute("aria-label", "missing");
      root.appendChild(missing);
      return root;
    }
    if (cell.k === "s") {
      var suppressed = document.createElement("span");
      suppressed.className = "te-suppressed";
      suppressed.setAttribute("data-suppressed", "true");
      suppressed.textContent = "suppressed";
      root.appendChild(suppressed);
      return root;
    }
    var shown = document.createElement("span");
    if (cell.fill || cell.ink) {
      shown.className = "te-mark";
      if (cell.fill) shown.style.background = cell.fill;
      if (cell.ink) shown.style.color = cell.ink;
    }
    shown.textContent = cell.t == null ? "" : String(cell.t);
    root.appendChild(shown);
    if (cell.note) {
      var note = document.createElement("span");
      note.className = "te-note";
      note.textContent = String(cell.note);
      root.appendChild(note);
    }
    return root;
  }

  function leaf(column, index, payload) {
    var mode = column.mode;
    var numeric = column.numeric === true;
    var interaction = payload.interaction;
    var definition = {
      colId: column.id,
      field: column.field,
      headerName: column.header,
      sortable: interaction.sorting === true,
      filter: interaction.filtering === true ? "agTextColumnFilter" : false,
      floatingFilter: interaction.filtering === true,
      resizable: interaction.resizing === true,
      suppressMovable: interaction.reordering !== true,
      minWidth: column.min,
      maxWidth: column.max,
      headerClass: "te-head-" + index + (numeric ? " te-numeric" : ""),
      headerComponent: MarksHeader,
      teMarks: column.marks || [],
      teTree: payload.tree && payload.tree.field === column.field,
      wrapHeaderText: true,
      autoHeaderHeight: true,
      wrapText: interaction.wrapping === true && payload.layout === "autoHeight",
      autoHeight: interaction.wrapping === true && payload.layout === "autoHeight",
      editable: interaction.editable === true,
      cellRenderer: renderCell,
      cellClass: function (params) {
        var classes = ["te-cell-" + index];
        if (numeric) classes.push("te-number");
        if (column.align) classes.push("te-align-" + column.align);
        var cell = params.data && params.data[column.field];
        if (cell && cell.cls) classes.push(cell.cls);
        return classes;
      },
      valueGetter: function (params) {
        var cell = params.data && params.data[column.field];
        return cell ? cell.t : null;
      },
      valueSetter: function (params) {
        var cell = params.data && params.data[column.field];
        if (!cell) return false;
        cell.t = params.newValue == null ? "" : String(params.newValue);
        cell.k = "v";
        return true;
      },
      comparator: function (left, right, nodeA, nodeB) {
        var a = nodeA && nodeA.data && nodeA.data[column.field];
        var b = nodeB && nodeB.data && nodeB.data[column.field];
        var asort = a && a.s != null ? a.s : (a ? a.t : null);
        var bsort = b && b.s != null ? b.s : (b ? b.t : null);
        return compareTokens(asort, bsort, mode);
      },
      getQuickFilterText: function (params) {
        var cell = params.data && params.data[column.field];
        if (!cell || cell.k === "m") return "";
        if (cell.k === "s") return "suppressed";
        return cell.t == null ? "" : String(cell.t);
      },
      tooltipValueGetter: function (params) {
        var cell = params.data && params.data[column.field];
        if (!cell || cell.t == null || cell.k === "m") return null;
        return String(cell.t);
      }
    };
    if (column.pin) definition.pinned = column.pin;
    if (column.width != null) definition.width = column.width;
    else definition.width = column.min;
    if (column.headerAlign) definition.headerClass += " te-align-" + column.headerAlign;
    return definition;
  }

  function columnTree(payload) {
    var root = [];
    payload.columns.forEach(function (column, index) {
      var cursor = root;
      (column.path || []).forEach(function (label) {
        var last = cursor[cursor.length - 1];
        if (!last || last.headerName !== label || last.field) {
          last = { headerName: label, marryChildren: true, children: [] };
          cursor.push(last);
        }
        cursor = last.children;
      });
      cursor.push(leaf(column, index, payload));
    });
    return root;
  }

  function materialize(payload) {
    var count = payload.count;
    var columns = payload.columns;
    var suppressed = payload.suppressed || {};
    var hidden = {};
    Object.keys(suppressed).forEach(function (id) {
      var set = Object.create(null);
      (suppressed[id] || []).forEach(function (row) { set[row] = true; });
      hidden[id] = set;
    });
    var marks = Object.create(null);
    (payload.marks || []).forEach(function (mark) {
      marks[mark.row + "\n" + mark.column] = mark;
    });
    var extras = Object.create(null);
    (payload.cells || []).forEach(function (cell) {
      extras[cell.row + "\n" + cell.column] = cell;
    });
    var tree = payload.tree;
    var rows = new Array(count);
    for (var index = 0; index < count; index++) {
      var rowNumber = index + 1;
      var row = { id: payload.ids[index] };
      if (tree) {
        row.parent = tree.parent[index];
        row.canExpand = tree.expand[index] === true;
        row.depthClass = "te-depth-" + tree.depth[index];
      }
      for (var columnIndex = 0; columnIndex < columns.length; columnIndex++) {
        var column = columns[columnIndex];
        var text = payload.text[column.id][index];
        var sortValue = payload.sort && payload.sort[column.id] ? payload.sort[column.id][index] : null;
        var kind = "v";
        if (hidden[column.id] && hidden[column.id][rowNumber]) kind = "s";
        else if (text == null) kind = "m";
        var record = { t: text, s: sortValue, k: kind };
        var mark = marks[rowNumber + "\n" + column.id];
        if (mark && kind === "v") {
          if (mark.fill) record.fill = mark.fill;
          if (mark.color) record.ink = mark.color;
        }
        var extra = extras[rowNumber + "\n" + column.id];
        if (extra && kind === "v") {
          record.cls = "te-at-" + rowNumber + "-" + columnIndex;
          if (extra.note) record.note = extra.note;
          if (extra.fill) record.fill = extra.fill;
          if (extra.color) record.ink = extra.color;
        }
        row[column.field] = record;
      }
      rows[index] = row;
    }
    return rows;
  }

  function themeFor(host, payload) {
    var ag = global.agGrid;
    var style = getComputedStyle(host);
    var surface = token(style, "--te-surface", "#ffffff");
    var foreground = token(style, "--te-foreground", "#111111");
    var emphasis = token(style, "--te-emphasis", "#3366cc");
    var look = personalityOf(payload.theme);
    var fontSize = parseFloat(token(style, "--te-font-size", "14")) || 14;
    var radius = parseFloat(token(style, "--te-radius", "0")) || 0;
    var pad = parseFloat(token(style, "--te-pad-x", "12")) || 12;
    var dense = payload.density === "compact" ? 0.82 : 1;
    host.dataset.headerCase = look.header;
    host.style.setProperty("--te-track", look.track);
    var params = {
      backgroundColor: surface,
      foregroundColor: foreground,
      headerBackgroundColor: surface,
      headerTextColor: token(style, "--te-label", foreground),
      oddRowBackgroundColor: look.stripe ? mix(surface, foreground, 0.045) : surface,
      rowHoverColor: mix(surface, foreground, 0.07),
      selectedRowBackgroundColor: mix(surface, emphasis, 0.2),
      accentColor: emphasis,
      borderColor: token(style, "--te-border", foreground),
      browserColorScheme: host.dataset.dark === "true" ? "dark" : "light",
      fontFamily: token(style, "--te-font", "sans-serif"),
      fontSize: fontSize,
      headerFontSize: Math.max(11, Math.round(fontSize * 0.92)),
      headerFontWeight: 600,
      spacing: Math.round((payload.density === "compact" ? 4 : 8) * look.space),
      wrapperBorderRadius: radius,
      borderRadius: Math.max(0, radius - 2),
      cellHorizontalPadding: Math.max(8, Math.round(pad * 0.75))
    };
    return {
      theme: ag.themeQuartz.withParams(params),
      rowHeight: Math.round(fontSize * 2.15 * look.space * dense),
      headerHeight: Math.round(fontSize * 2.35 * look.space * dense)
    };
  }

  function copyText(api, payload) {
    var columns = payload.columns;
    var rows = api.getSelectedRows();
    if (!rows.length) {
      var focused = api.getFocusedCell();
      if (focused) {
        var node = api.getDisplayedRowAtIndex(focused.rowIndex);
        if (node) rows = [node.data];
      }
    }
    var lines = rows.map(function (row) {
      return columns.map(function (column) {
        var cell = row[column.field];
        if (!cell || cell.k === "m") return "";
        if (cell.k === "s") return "suppressed";
        return cell.t == null ? "" : String(cell.t);
      }).join("\t");
    });
    var text = lines.join("\n");
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).catch(function () { fallbackCopy(text); });
    } else fallbackCopy(text);
  }

  function fallbackCopy(text) {
    var area = document.createElement("textarea");
    area.value = text;
    area.setAttribute("readonly", "");
    area.style.position = "fixed";
    area.style.left = "-9999px";
    document.body.appendChild(area);
    area.select();
    try { document.execCommand("copy"); } catch (error) { /* the browser refused the copy */ }
    area.remove();
  }

  function columnMenu(api, button, payload) {
    var menu = document.createElement("div");
    menu.className = "te-columns-menu";
    button.replaceWith(menu);
    menu.appendChild(button);
    var pop = document.createElement("div");
    pop.className = "te-columns-pop";
    pop.hidden = true;
    pop.setAttribute("role", "menu");
    pop.setAttribute("aria-label", "Columns");
    menu.appendChild(pop);
    function refresh() {
      pop.replaceChildren();
      api.getColumns().forEach(function (column) {
        var id = column.getColId();
        var line = document.createElement("div");
        line.className = "te-columns-line";
        var label = document.createElement("label");
        var input = document.createElement("input");
        input.type = "checkbox";
        input.checked = column.isVisible();
        input.disabled = payload.interaction.columnVisibility !== true;
        input.addEventListener("change", function () {
          api.setColumnsVisible([id], input.checked);
        });
        label.appendChild(input);
        label.appendChild(document.createTextNode(column.getColDef().headerName || id));
        line.appendChild(label);
        if (payload.interaction.pinning === true) {
          ["left", null, "right"].forEach(function (side) {
            var pin = document.createElement("button");
            pin.type = "button";
            pin.className = "te-pin";
            pin.textContent = side || "none";
            pin.addEventListener("click", function () { api.setColumnsPinned([id], side); });
            line.appendChild(pin);
          });
        }
        pop.appendChild(line);
      });
    }
    button.addEventListener("click", function () {
      pop.hidden = !pop.hidden;
      button.setAttribute("aria-expanded", pop.hidden ? "false" : "true");
      if (!pop.hidden) {
        refresh();
        pop.style.left = "0";
        pop.style.right = "auto";
        var edge = menu.getBoundingClientRect();
        var width = pop.getBoundingClientRect().width;
        if (edge.left + width > window.innerWidth - 12) {
          pop.style.left = "auto";
          pop.style.right = "0";
        }
      }
    });
    document.addEventListener("pointerdown", function (event) {
      if (!pop.hidden && !pop.contains(event.target) && event.target !== button) {
        pop.hidden = true;
        button.setAttribute("aria-expanded", "false");
      }
    });
  }

  function parentMap(payload) {
    var map = Object.create(null);
    if (!payload.tree) return map;
    var ids = payload.ids || [];
    var parents = payload.tree.parent || [];
    for (var index = 0; index < ids.length; index++) map[ids[index]] = parents[index] || null;
    return map;
  }

  function optionsFor(host, payload, rows) {
    var ag = global.agGrid;
    var look = themeFor(host, payload);
    var expanded = Object.create(null);
    rows.forEach(function (row) { expanded[row.id] = true; });
    var context = { expanded: expanded, parents: parentMap(payload) };
    var interaction = payload.interaction;
    var options = {
      theme: look.theme,
      columnDefs: columnTree(payload),
      rowData: rows,
      context: context,
      getRowId: function (params) { return String(params.data.id); },
      rowHeight: look.rowHeight,
      headerHeight: look.headerHeight,
      animateRows: false,
      suppressAggFuncInHeader: true,
      enableCellTextSelection: true,
      ensureDomOrder: payload.layout === "autoHeight",
      suppressCellFocus: interaction.keyboard !== true,
      domLayout: payload.layout === "autoHeight" ? "autoHeight" : "normal",
      pagination: interaction.pagination === true,
      paginationPageSize: interaction.pageSize,
      overlayNoRowsTemplate: '<span class="te-empty">No rows</span>',
      tooltipShowDelay: 400,
      defaultColDef: { sortable: interaction.sorting === true, resizable: interaction.resizing === true }
    };
    if (interaction.selection && interaction.selection !== "none") {
      var multiple = interaction.selection === "multiple";
      options.rowSelection = {
        mode: multiple ? "multiRow" : "singleRow",
        enableClickSelection: true,
        checkboxes: multiple,
        headerCheckbox: false
      };
    }
    if (payload.tree) {
      options.isExternalFilterPresent = function () { return true; };
      options.doesExternalFilterPass = function (node) {
        var parent = node.data && node.data.parent;
        var guard = 0;
        while (parent) {
          if (context.expanded[parent] === false) return false;
          parent = context.parents[parent] || null;
          if (++guard > 64) return false;
        }
        return true;
      };
    }
    if (payload.layout === "autoHeight" && payload.columns.length <= 8 && payload.count <= 40) {
      options.autoSizeStrategy = { type: "fitGridWidth", defaultMinWidth: 96 };
    }
    return { options: options, context: context };
  }

  function mount(id) {
    var ag = global.agGrid;
    if (!ag || typeof ag.createGrid !== "function" || !ag.themeQuartz) throw new Error("AG_GRID_ASSET");
    if (ag.ModuleRegistry && ag.AllCommunityModule) ag.ModuleRegistry.registerModules([ag.AllCommunityModule]);
    var grid = document.getElementById(id);
    var host = document.getElementById(id + "-host");
    var slot = document.getElementById(id + "-payload");
    if (!grid || !host || !slot) throw new Error("GRID_MOUNT");
    var previous = instances.get(id);
    if (previous) {
      previous.controller.abort();
      if (previous.api && previous.api.destroy) previous.api.destroy();
    }
    var payload = JSON.parse(slot.textContent);
    var rows = materialize(payload);
    var built = optionsFor(host, payload, rows);
    var controller = new AbortController();
    var api = ag.createGrid(grid, built.options);
    instances.set(id, { api: api, controller: controller, payload: payload, context: built.context });
    var search = host.querySelector(".te-search");
    if (search) {
      search.addEventListener("input", function () {
        api.setGridOption("quickFilterText", search.value);
      }, { signal: controller.signal });
    }
    var columns = host.querySelector(".te-columns");
    if (columns) columnMenu(api, columns, payload);
    var copy = host.querySelector(".te-copy");
    if (copy) copy.addEventListener("click", function () { copyText(api, instances.get(id).payload); }, { signal: controller.signal });
    if (payload.print === "fit") {
      window.addEventListener("beforeprint", function () { api.setGridOption("domLayout", "print"); }, { signal: controller.signal });
      window.addEventListener("afterprint", function () {
        api.setGridOption("domLayout", payload.layout === "autoHeight" ? "autoHeight" : "normal");
      }, { signal: controller.signal });
    }
    host.dataset.teReady = "1";
    return api;
  }

  function sameColumns(left, right) {
    if (!left || !right || left.columns.length !== right.columns.length) return false;
    for (var index = 0; index < left.columns.length; index++) {
      if (left.columns[index].id !== right.columns[index].id) return false;
    }
    return true;
  }

  function update(id, payload) {
    var record = instances.get(id);
    if (!record || !sameColumns(record.payload, payload)) return mount(id);
    var api = record.api;
    var selected = [];
    api.forEachNode(function (node) { if (node.isSelected()) selected.push(node.data.id); });
    var state = api.getColumnState();
    var first = api.getFirstDisplayedRowIndex();
    var rows = materialize(payload);
    var existing = new Set();
    api.forEachNode(function (node) { existing.add(node.data.id); });
    var seen = new Set();
    var changed = [];
    var added = [];
    rows.forEach(function (row) {
      seen.add(row.id);
      if (existing.has(row.id)) changed.push(row);
      else added.push(row);
    });
    var removed = [];
    existing.forEach(function (rowId) { if (!seen.has(rowId)) removed.push({ id: rowId }); });
    api.applyTransaction({ update: changed, add: added, remove: removed });
    api.applyColumnState({ state: state, applyOrder: true });
    api.forEachNode(function (node) { node.setSelected(selected.indexOf(node.data.id) !== -1); });
    if (first >= 0) api.ensureIndexVisible(first, "top");
    var host = document.getElementById(id + "-host");
    if (host) api.setGridOption("theme", themeFor(host, payload).theme);
    if (record.context) record.context.parents = parentMap(payload);
    api.onFilterChanged();
    record.payload = payload;
    return api;
  }

  global.TableEngineGrid = {
    mount: mount,
    update: update,
    instances: function () { return instances.size; }
  };
})(typeof globalThis !== "undefined" ? globalThis : window);
