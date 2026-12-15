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
    this.label.title = params.displayName || "";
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
      var depth = Number(String(params.data.depthClass || "te-depth-0").replace("te-depth-", "")) || 0;
      root.setAttribute("aria-level", String(depth + 1));
      if (params.data.canExpand) {
        var open = !!params.context.expanded[params.data.id];
        var button = document.createElement("button");
        button.type = "button";
        button.className = "te-expand";
        button.textContent = open ? "\u2212" : "+";
        button.setAttribute("aria-expanded", open ? "true" : "false");
        var label = cell && cell.t ? String(cell.t) : "row";
        button.setAttribute("aria-label", (open ? "Collapse " : "Expand ") + label);
        var toggle = function (announceChange) {
          params.context.expanded[params.data.id] = !params.context.expanded[params.data.id];
          var nowOpen = !!params.context.expanded[params.data.id];
          params.api.onFilterChanged();
          params.api.refreshCells({ force: true });
          if (announceChange) {
            var host = params.eGridCell && params.eGridCell.closest(".te-grid-host");
            announce(host, (nowOpen ? "Expanded " : "Collapsed ") + label);
          }
        };
        button.addEventListener("click", function (event) {
          event.preventDefault();
          event.stopPropagation();
          toggle(true);
        });
        button.addEventListener("keydown", function (event) {
          var nowOpen = !!params.context.expanded[params.data.id];
          if (event.key === "ArrowLeft" && nowOpen) toggle(true);
          else if (event.key === "ArrowRight" && !nowOpen) toggle(true);
          else return;
          event.preventDefault();
          event.stopPropagation();
        });
        root.appendChild(button);
      } else {
        var spacer = document.createElement("span");
        spacer.className = "te-expand-spacer";
        spacer.setAttribute("aria-hidden", "true");
        root.appendChild(spacer);
      }
    }
    if (!cell || cell.k === "m") {
      var missing = document.createElement("span");
      missing.className = "te-missing te-cell-text";
      missing.setAttribute("data-missing", "true");
      missing.setAttribute("aria-label", "missing");
      root.appendChild(missing);
      return root;
    }
    if (cell.k === "s") {
      var suppressed = document.createElement("span");
      suppressed.className = "te-suppressed te-cell-text";
      suppressed.setAttribute("data-suppressed", "true");
      suppressed.textContent = "suppressed";
      root.appendChild(suppressed);
      return root;
    }
    var shown = document.createElement("span");
    shown.className = "te-cell-text";
    if (cell.fill || cell.ink) {
      shown.classList.add("te-mark");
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

  function cellText(cell) {
    if (!cell || cell.k === "m") return "";
    if (cell.k === "s") return "suppressed";
    return cell.t == null ? "" : String(cell.t);
  }

  function matchesText(hay, needle, type) {
    hay = String(hay || "").toLowerCase();
    needle = String(needle || "").toLowerCase();
    if (type === "blank") return hay === "";
    if (type === "notBlank") return hay !== "";
    if (type === "equals") return hay === needle;
    if (type === "notEqual") return hay !== needle;
    if (type === "startsWith") return hay.indexOf(needle) === 0;
    if (type === "endsWith") return needle.length ? hay.slice(-needle.length) === needle : true;
    if (type === "notContains") return hay.indexOf(needle) === -1;
    return hay.indexOf(needle) !== -1;
  }

  function columnMatches(row, field, needle, type, children, byId, guard) {
    if (!row) return false;
    if (matchesText(cellText(row[field]), needle, type)) return true;
    if (type === "notContains" || type === "notEqual" || type === "blank" || type === "notBlank") return false;
    if (!children || guard > 64) return false;
    var kids = children[row.id] || [];
    for (var index = 0; index < kids.length; index++) {
      if (columnMatches(byId[kids[index]], field, needle, type, children, byId, guard + 1)) return true;
    }
    return false;
  }

  function leaf(column, index, payload, holder) {
    var mode = column.mode;
    var numeric = column.numeric === true;
    var interaction = payload.interaction;
    var tree = !!(payload.tree && payload.tree.field === column.field);
    var minWidth = column.min;
    if (tree && column.width == null) minWidth = Math.max(minWidth || 0, 220);
    var definition = {
      colId: column.id,
      field: column.field,
      headerName: column.header,
      sortable: interaction.sorting === true,
      filter: interaction.filtering === true ? "agTextColumnFilter" : false,
      floatingFilter: interaction.filtering === true,
      filterParams: {
        textMatcher: function (params) {
          var type = params.filterOption || "contains";
          var needle = params.filterText || "";
          var row = params.data;
          if (!row) return false;
          var tree = holder.bridge && holder.bridge.tree;
          if (!tree) return matchesText(cellText(row[column.field]), needle, type);
          return columnMatches(row, column.field, needle, type, tree.children, tree.byId, 0);
        }
      },
      resizable: interaction.resizing === true,
      suppressMovable: interaction.reordering !== true,
      minWidth: minWidth,
      teTree: tree,
      maxWidth: column.max,
      headerClass: "te-head-" + index + (numeric ? " te-numeric" : ""),
      headerComponent: MarksHeader,
      teMarks: column.marks || [],
      teGroupShow: column.groupShow || "",
      wrapHeaderText: true,
      autoHeaderHeight: true,
      wrapText: interaction.wrapping === true && payload.layout === "autoHeight",
      autoHeight: interaction.wrapping === true && payload.layout === "autoHeight",
      editable: function () {
        return !!(holder && holder.payload && holder.payload.interaction && holder.payload.interaction.editable === true);
      },
      cellRendererSelector: function (params) {
        var cell = params.data && params.data[column.field];
        if (tree || !cell || cell.k === "s" || cell.k === "m" || cell.note || cell.fill || cell.ink) {
          return { component: renderCell };
        }
        // AG Grid renders the formatted string from valueGetter as text.
        return undefined;
      },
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
      comparator: function (left, right, nodeA, nodeB, descending) {
        var a = nodeA && nodeA.data && nodeA.data[column.field];
        var b = nodeB && nodeB.data && nodeB.data[column.field];
        var asort = a && a.s != null ? a.s : (a ? a.t : null);
        var bsort = b && b.s != null ? b.s : (b ? b.t : null);
        // AG Grid reverses the comparator for descending; compensate only for blanks.
        var missingA = asort == null || asort === "";
        var missingB = bsort == null || bsort === "";
        var compared = compareTokens(asort, bsort, mode);
        return missingA !== missingB && descending ? -compared : compared;
      },
      getQuickFilterText: function (params) {
        var cell = params.data && params.data[column.field];
        var own = cellText(cell);
        if (index === 0 && params.data && params.data.descendantText) return own + "\n" + params.data.descendantText;
        return own;
      },
      tooltipValueGetter: function (params) {
        var cell = params.data && params.data[column.field];
        if (!cell || cell.t == null || cell.k === "m") return null;
        return String(cell.t);
      }
    };
    if (column.pin) definition.pinned = column.pin;
    if (column.width != null) definition.width = column.width;
    else definition.flex = 1;
    if (column.headerAlign) definition.headerClass += " te-align-" + column.headerAlign;
    return definition;
  }

  function armGroups(nodes) {
    nodes.forEach(function (node) {
      if (!node.children) return;
      armGroups(node.children);
      var leaves = node.children.filter(function (child) { return !child.children; });
      if (!leaves.length) return;
      var explicitClosed = leaves.some(function (child) { return child.teGroupShow === "closed"; });
      var explicitAlways = leaves.some(function (child) { return child.teGroupShow === "always"; });
      leaves.forEach(function (child) {
        if (child.teGroupShow === "open") child.columnGroupShow = "open";
        else if (child.teGroupShow === "closed") child.columnGroupShow = "closed";
        else if (child.teGroupShow === "always") delete child.columnGroupShow;
      });
      if (leaves.length < 2) {
        delete leaves[0].columnGroupShow;
        return;
      }
      if (explicitClosed || explicitAlways) {
        leaves.forEach(function (child) {
          if (!child.teGroupShow) child.columnGroupShow = "open";
        });
        return;
      }
      // Static band: no groupShow means every column stays visible and the header has no collapse control.
      leaves.forEach(function (child) {
        delete child.columnGroupShow;
      });
    });
  }

  function columnTree(payload, holder) {
    var root = [];
    var serial = 0;
    payload.columns.forEach(function (column, index) {
      var cursor = root;
      var trail = [];
      (column.path || []).forEach(function (label) {
        trail.push(label);
        var last = cursor[cursor.length - 1];
        if (!last || last.headerName !== label || last.field) {
          last = {
            headerName: label,
            groupId: "g" + (serial++) + ":" + trail.join("/"),
            marryChildren: true,
            openByDefault: true,
            children: []
          };
          cursor.push(last);
        }
        cursor = last.children;
      });
      cursor.push(leaf(column, index, payload, holder));
    });
    armGroups(root);
    return root;
  }

  function windowShape(payload) {
    var count = payload.count;
    if (typeof count !== "number" || count < 0 || count !== Math.floor(count)) throw new Error("WINDOW_BOUND");
    var full = payload.fullCount == null ? count : payload.fullCount;
    if (typeof full !== "number" || full < count) throw new Error("WINDOW_BOUND");
    var columns = payload.columns || [];
    for (var index = 0; index < columns.length; index++) {
      var id = columns[index].id;
      var text = payload.text && payload.text[id];
      if (!text || text.length !== count) throw new Error("WINDOW_BOUND");
      if (payload.sort && payload.sort[id] && payload.sort[id].length !== count) throw new Error("WINDOW_BOUND");
    }
    if (payload.ids && payload.ids.length !== count) throw new Error("WINDOW_BOUND");
    if (payload.window && payload.window.materialization === "window" && payload.window.fullCount != null && payload.window.fullCount !== full) {
      throw new Error("WINDOW_BOUND");
    }
    return count;
  }

  function materialize(payload) {
    var count = windowShape(payload);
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
      var row = { id: payload.ids[index], order: index };
      if (tree) {
        row.parent = tree.parent[index] || null;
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

  function indexTree(rows) {
    var children = Object.create(null);
    var byId = Object.create(null);
    rows.forEach(function (row) {
      byId[row.id] = row;
      if (!row.parent) return;
      if (!children[row.parent]) children[row.parent] = [];
      children[row.parent].push(row.id);
    });
    function rowText(row) {
      var parts = [];
      Object.keys(row).forEach(function (key) {
        if (key.charAt(0) !== "c") return;
        var text = cellText(row[key]);
        if (text) parts.push(text);
      });
      return parts.join(" ");
    }
    var memo = Object.create(null);
    function descend(id, guard) {
      if (memo[id] != null) return memo[id];
      if (guard > 64) return "";
      memo[id] = "";
      var blob = (children[id] || []).map(function (kid) {
        var row = byId[kid];
        return row ? rowText(row) + " " + descend(kid, guard + 1) : "";
      }).join(" ");
      memo[id] = blob;
      return blob;
    }
    rows.forEach(function (row) { row.descendantText = descend(row.id, 0); });
    return { children: children, byId: byId };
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
      spacing: Math.round((payload.density === "compact" ? 6 : 8) * look.space),
      wrapperBorderRadius: radius,
      borderRadius: Math.max(0, radius - 2),
      cellHorizontalPadding: Math.max(12, Math.round(pad * 0.85))
    };
    var headerHeight = Math.round(fontSize * 2.45 * look.space * dense);
    return {
      theme: ag.themeQuartz.withParams(params),
      rowHeight: Math.round(fontSize * 2.15 * look.space * dense),
      headerHeight: headerHeight,
      filterHeight: Math.max(52, Math.round(headerHeight * 1.15))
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

  function csvField(text) {
    text = text == null ? "" : String(text);
    if (/[",\n\r]/.test(text)) return '"' + text.replace(/"/g, '""') + '"';
    return text;
  }

  function csvRaw(column, cell) {
    if (!cell || cell.k === "m" || cell.k === "s") return "";
    var raw = column.numeric && cell.s != null ? String(cell.s) : (cell.t == null ? "" : String(cell.t));
    if (!column.numeric && /^[=+\-@\t\r]/.test(raw)) return "'" + raw;
    return raw;
  }

  function visibleColumns(api, payload) {
    var byId = Object.create(null);
    payload.columns.forEach(function (column) { byId[column.id] = column; });
    var columns = api.getAllDisplayedColumns ? api.getAllDisplayedColumns() : [];
    var out = [];
    (columns || []).forEach(function (col) {
      var id = col.getColId ? col.getColId() : "";
      if (byId[id]) out.push(byId[id]);
    });
    return out.length ? out : payload.columns.slice();
  }

  function rowBlob(row, columns) {
    return columns.map(function (column) { return cellText(row[column.field]); }).join(" ");
  }

  function passesFilters(row, columns, model, quick, tree) {
    if (quick) {
      var terms = String(quick).toLowerCase().split(/\s+/).filter(Boolean);
      var blob = (rowBlob(row, columns) + " " + (row.descendantText || "")).toLowerCase();
      for (var index = 0; index < terms.length; index++) {
        if (blob.indexOf(terms[index]) === -1) return false;
      }
    }
    var ids = Object.keys(model || {});
    for (var cursor = 0; cursor < ids.length; cursor++) {
      var column = null;
      for (var scan = 0; scan < columns.length; scan++) if (columns[scan].id === ids[cursor]) column = columns[scan];
      if (!column) continue;
      var spec = model[ids[cursor]] || {};
      function accepts(filter) {
        var conditions = filter.conditions || (filter.condition1 ? [filter.condition1, filter.condition2].filter(Boolean) : null);
        if (conditions) {
          if (filter.operator === "AND") return conditions.every(accepts);
          if (filter.operator === "OR") return conditions.some(accepts);
          throw new Error("FILTER_OPERATOR");
        }
        var type = filter.type || "contains";
        var needle = filter.filter == null ? "" : String(filter.filter);
        if (tree) return columnMatches(row, column.field, needle, type, tree.children, tree.byId, 0);
        return matchesText(cellText(row[column.field]), needle, type);
      }
      if (!accepts(spec)) return false;
    }
    return true;
  }

  function rowsForScope(api, payload, scope, quick) {
    quick = api.getGridOption("quickFilterText") || "";
    var columns = payload.columns;
    var nodes = [];
    api.forEachNode(function (node) { if (node.data) nodes.push(node); });
    var rows = nodes.map(function (node) { return node.data; });
    var tree = payload.tree ? indexTree(rows) : null;
    var wanted = Object.create(null);
    if (scope === "selected") {
      nodes.forEach(function (node) { if (node.isSelected()) wanted[node.data.id] = true; });
    } else if (scope === "filtered") {
      var model = api.getFilterModel() || {};
      rows.forEach(function (row) {
        if (passesFilters(row, columns, model, quick, tree)) wanted[row.id] = true;
      });
    } else {
      rows.forEach(function (row) { wanted[row.id] = true; });
    }
    if (tree) {
      Object.keys(wanted).slice().forEach(function (id) {
        var parent = tree.byId[id] && tree.byId[id].parent;
        var guard = 0;
        while (parent && tree.byId[parent] && guard++ < 64) {
          wanted[parent] = true;
          parent = tree.byId[parent].parent;
        }
      });
    }
    return rows.filter(function (row) { return wanted[row.id]; });
  }

  function buildCsv(columns, rows) {
    var lines = [columns.map(function (column) {
      var header = column.header == null ? column.id : String(column.header);
      if (/^[=+\-@\t\r]/.test(header)) header = "'" + header;
      return csvField(header);
    }).join(",")];
    rows.forEach(function (row) {
      lines.push(columns.map(function (column) { return csvField(csvRaw(column, row[column.field])); }).join(","));
    });
    return lines.join("\n");
  }

  function downloadCsv(filename, text) {
    var blob = new Blob([text], { type: "text/csv;charset=utf-8" });
    var url = URL.createObjectURL(blob);
    var link = document.createElement("a");
    link.href = url;
    link.download = filename;
    link.rel = "noopener";
    document.body.appendChild(link);
    link.click();
    link.remove();
    setTimeout(function () { URL.revokeObjectURL(url); }, 1500);
  }

  function pinnedPixels(api) {
    var total = 0;
    var count = 0;
    (api.getColumns() || []).forEach(function (col) {
      var side = col.getPinned && col.getPinned();
      if (side === "left" || side === "right") {
        total += col.getActualWidth();
        count += 1;
      }
    });
    return { total: total, count: count };
  }

  function tryPin(api, host, id, side) {
    var column = api.getColumn(id);
    var previous = column && column.getPinned ? (column.getPinned() || null) : null;
    api.setColumnsPinned([id], side);
    if (!side) return { ok: true, previous: previous || "none" };
    var grid = host.querySelector(".te-grid");
    var width = grid ? grid.clientWidth : host.clientWidth;
    var used = pinnedPixels(api);
    if (used.count > 1 && used.total > Math.max(160, width * 0.62)) {
      api.setColumnsPinned([id], previous);
      return { ok: false, message: "Pin limit reached. Unpin a column so the table body stays readable.", previous: previous || "none" };
    }
    return { ok: true, previous: previous || "none" };
  }

  function tryHide(api, ids) {
    var visible = (api.getColumns() || []).filter(function (col) { return col.isVisible(); }).map(function (col) { return col.getColId(); });
    var hiding = ids.filter(function (id, index) { return visible.indexOf(id) !== -1 && ids.indexOf(id) === index; });
    var remain = visible.filter(function (id) { return hiding.indexOf(id) === -1; });
    if (remain.length >= 1) {
      if (hiding.length) api.setColumnsVisible(hiding, false);
      return { ok: true, message: "" };
    }
    if (visible.length <= 1) return { ok: false, message: "At least one data column stays visible." };
    var keep = visible[0];
    var reduced = hiding.filter(function (id) { return id !== keep; });
    if (reduced.length) api.setColumnsVisible(reduced, false);
    return { ok: false, message: "At least one data column stays visible." };
  }

  function columnMenu(api, button, payload, host, holder, signal) {
    var menu = button.closest(".te-columns-menu");
    var pop;
    if (!menu) {
      menu = document.createElement("div");
      menu.className = "te-columns-menu";
      button.replaceWith(menu);
      menu.appendChild(button);
      pop = document.createElement("div");
      pop.className = "te-columns-pop";
      pop.hidden = true;
      pop.setAttribute("role", "menu");
      pop.setAttribute("aria-label", "Columns");
      menu.appendChild(pop);
    } else pop = menu.querySelector(".te-columns-pop");
    function refresh() {
      pop.replaceChildren();
      var search = document.createElement("input");
      search.type = "search";
      search.className = "te-column-search";
      search.setAttribute("aria-label", "Find a column");
      search.placeholder = "Find a column";
      pop.appendChild(search);
      var note = document.createElement("div");
      note.className = "te-column-note";
      note.setAttribute("role", "status");
      var actions = document.createElement("div");
      actions.className = "te-columns-actions";
      function action(label, run) {
        var control = document.createElement("button");
        control.type = "button";
        control.textContent = label;
        control.addEventListener("click", run);
        actions.appendChild(control);
        return control;
      }
      action("Show all", function () {
        api.setColumnsVisible((api.getColumns() || []).map(function (col) { return col.getColId(); }), true);
        note.textContent = "";
        refresh();
      });
      action("Hide selected", function () {
        var ids = [];
        pop.querySelectorAll(".te-columns-line").forEach(function (line) {
          var pick = line.querySelector(".te-pick");
          if (pick && pick.checked) ids.push(line.dataset.id);
        });
        if (!ids.length) {
          note.textContent = "Select columns to hide.";
          return;
        }
        var result = tryHide(api, ids);
        note.textContent = result.message || "";
        refresh();
      });
      action("Restore", function () {
        if (!holder.baseline) return;
        api.applyColumnState({ state: holder.baseline.columns, applyOrder: true });
        if (holder.baseline.groups && api.setColumnGroupState) api.setColumnGroupState(holder.baseline.groups);
        note.textContent = "";
        refresh();
      });
      pop.appendChild(actions);
      pop.appendChild(note);
      var lastGroup = "";
      payload.columns.forEach(function (column) {
        var group = (column.path || []).join(" / ");
        if (group && group !== lastGroup) {
          var heading = document.createElement("div");
          heading.className = "te-columns-group";
          heading.dataset.name = group.toLowerCase();
          heading.textContent = group;
          pop.appendChild(heading);
          lastGroup = group;
        }
        var live = api.getColumn(column.id);
        var line = document.createElement("div");
        line.className = "te-columns-line";
        line.dataset.id = column.id;
        line.dataset.name = ((column.header || column.id) + " " + group).toLowerCase();
        if (payload.interaction.columnVisibility === true) {
          var pick = document.createElement("input");
          pick.type = "checkbox";
          pick.className = "te-pick";
          pick.setAttribute("aria-label", "Select " + (column.header || column.id));
          line.appendChild(pick);
        }
        var label = document.createElement("label");
        var shown = document.createElement("input");
        shown.type = "checkbox";
        shown.className = "te-show";
        shown.checked = !live || live.isVisible();
        shown.disabled = payload.interaction.columnVisibility !== true;
        shown.setAttribute("aria-label", "Show " + (column.header || column.id));
        shown.addEventListener("change", function () {
          if (shown.checked) {
            api.setColumnsVisible([column.id], true);
            note.textContent = "";
          } else {
            var result = tryHide(api, [column.id]);
            if (!result.ok) shown.checked = true;
            note.textContent = result.message || "";
          }
        });
        label.appendChild(shown);
        label.appendChild(document.createTextNode(column.header || column.id));
        line.appendChild(label);
        if (payload.interaction.pinning === true) {
          var pin = document.createElement("select");
          pin.className = "te-pin";
          pin.setAttribute("aria-label", "Pin " + (column.header || column.id));
          [["none", "Unpin"], ["left", "Pin left"], ["right", "Pin right"]].forEach(function (pair) {
            var option = document.createElement("option");
            option.value = pair[0];
            option.textContent = pair[1];
            pin.appendChild(option);
          });
          var current = live && live.getPinned ? live.getPinned() : null;
          pin.value = current || "none";
          pin.addEventListener("change", function () {
            var result = tryPin(api, host, column.id, pin.value === "none" ? null : pin.value);
            if (!result.ok) pin.value = result.previous === "left" || result.previous === "right" ? result.previous : "none";
            note.textContent = result.ok ? "" : result.message;
          });
          line.appendChild(pin);
        }
        pop.appendChild(line);
      });
      search.addEventListener("input", function () {
        var query = search.value.trim().toLowerCase();
        var groups = pop.querySelectorAll(".te-columns-group");
        pop.querySelectorAll(".te-columns-line").forEach(function (line) {
          line.hidden = !!query && line.dataset.name.indexOf(query) === -1;
        });
        groups.forEach(function (heading) {
          var sibling = heading.nextElementSibling;
          var visible = false;
          while (sibling && !sibling.classList.contains("te-columns-group")) {
            if (sibling.classList.contains("te-columns-line") && !sibling.hidden) visible = true;
            sibling = sibling.nextElementSibling;
          }
          heading.hidden = !!query && !visible;
        });
      });
    }
    button.addEventListener("click", function () {
      pop.hidden = !pop.hidden;
      button.setAttribute("aria-expanded", pop.hidden ? "false" : "true");
      if (!pop.hidden) {
        refresh();
        var field = pop.querySelector(".te-column-search");
        if (field) field.focus();
        pop.style.left = "0";
        pop.style.right = "auto";
        var edge = menu.getBoundingClientRect();
        var width = pop.getBoundingClientRect().width;
        if (edge.left + width > window.innerWidth - 12) {
          pop.style.left = "auto";
          pop.style.right = "0";
        }
      }
    }, { signal: signal });
    document.addEventListener("pointerdown", function (event) {
      if (!pop.hidden && !pop.contains(event.target) && event.target !== button) {
        pop.hidden = true;
        button.setAttribute("aria-expanded", "false");
      }
    }, { signal: signal });
  }

  var exportSerial = 0;

  function exportScopeName(scope, windowed) {
    if (scope === "all") return windowed ? "Export loaded window rows" : "Export all rows";
    if (scope === "filtered") return "Export filtered rows";
    return "Export selected rows";
  }

  function exportMenu(api, button, payload, host, holder, signal) {
    var menu = button.closest(".te-export-menu");
    var pop;
    if (!menu) {
      menu = document.createElement("div");
      menu.className = "te-export-menu";
      button.replaceWith(menu);
      menu.appendChild(button);
      pop = document.createElement("div");
      pop.className = "te-export-pop";
      pop.hidden = true;
      menu.appendChild(pop);
    } else pop = menu.querySelector(".te-export-pop");
    var serial = ++exportSerial;
    var controls = [];
    var note = document.createElement("p");
    note.id = "te-export-note-" + serial;
    note.textContent = "Visible columns, current order. Numbers use supplied scientific values, not rounded display text. The current page is not the dataset. Formula-like character values receive a leading apostrophe.";
    pop.replaceChildren(note);
    var actions = document.createElement("div");
    actions.className = "te-export-actions";
    actions.id = "te-export-menu-" + serial;
    actions.setAttribute("role", "menu");
    actions.setAttribute("aria-label", "Export CSV");
    actions.setAttribute("aria-describedby", note.id);
    button.setAttribute("aria-controls", actions.id);
    [["all", "All admitted rows"], ["filtered", "Filtered rows"], ["selected", "Selected rows"]].forEach(function (pair) {
      var control = document.createElement("button");
      control.type = "button";
      control.className = "te-export-" + pair[0];
      control.setAttribute("role", "menuitem");
      control.tabIndex = -1;
      control.setAttribute("aria-label", exportScopeName(pair[0], false));
      control.textContent = pair[1];
      var count = document.createElement("span");
      count.className = "te-export-count";
      count.id = "te-export-count-" + serial + "-" + pair[0];
      count.textContent = "";
      control.setAttribute("aria-describedby", count.id);
      control.addEventListener("click", function () {
        var current = holder.payload;
        var search = host.querySelector(".te-search");
        var rows = holder.local ? holder.local.scope(pair[0]) : rowsForScope(api, current, pair[0], search ? search.value : "");
        var text = buildCsv(visibleColumns(api, current), rows);
        holder.lastCsv = text;
        downloadCsv("table.csv", text);
        pop.hidden = true;
        button.setAttribute("aria-expanded", "false");
        button.focus();
      }, { signal: signal });
      controls.push({ button: control, scope: pair[0], label: pair[1], count: count });
      actions.appendChild(control);
      pop.appendChild(count);
    });
    pop.appendChild(actions);
    function enabledItems() {
      return controls.map(function (item) { return item.button; }).filter(function (el) { return !el.disabled; });
    }
    function focusItem(step) {
      var list = enabledItems();
      if (!list.length) {
        button.focus();
        return;
      }
      var index = list.indexOf(document.activeElement);
      if (index < 0) index = step < 0 ? list.length - 1 : 0;
      else index = (index + step + list.length) % list.length;
      list[index].focus();
    }
    function placeMenu() {
      pop.style.left = "0";
      pop.style.right = "auto";
      var edge = menu.getBoundingClientRect();
      var width = pop.getBoundingClientRect().width;
      if (edge.left + width > window.innerWidth - 12) {
        pop.style.left = "auto";
        pop.style.right = "0";
      }
    }
    function openMenu() {
      pop.hidden = false;
      button.setAttribute("aria-expanded", "true");
      refresh();
      placeMenu();
      var list = enabledItems();
      if (list.length) list[0].focus();
    }
    function closeMenu(restore) {
      pop.hidden = true;
      button.setAttribute("aria-expanded", "false");
      if (restore) button.focus();
    }
    function refresh() {
      var search = host.querySelector(".te-search");
      var windowed = holder.payload.window && holder.payload.window.materialization === "window";
      if (windowed) {
        note.textContent = "Visible columns, current order. This file is the loaded window, not rows the host did not send. Numbers use supplied scientific values. Formula-like character values receive a leading apostrophe.";
      }
      controls.forEach(function (item) {
        var count = holder.local ? holder.local.scope(item.scope).length : rowsForScope(api, holder.payload, item.scope, search ? search.value : "").length;
        var label = windowed && item.scope === "all" ? "Loaded window" : item.label;
        item.button.textContent = label + " (" + count + ")";
        item.button.setAttribute("aria-label", exportScopeName(item.scope, windowed));
        item.count.textContent = count === 1 ? "1 row" : count + " rows";
        item.button.disabled = count === 0;
      });
    }
    if (!pop.hidden) refresh();
    ["filterChanged", "selectionChanged", "modelUpdated"].forEach(function (name) {
      var listener = function () { if (!pop.hidden) refresh(); };
      api.addEventListener(name, listener);
      signal.addEventListener("abort", function () { if (!api.isDestroyed()) api.removeEventListener(name, listener); });
    });
    button.addEventListener("click", function () {
      if (pop.hidden) openMenu();
      else closeMenu(false);
    }, { signal: signal });
    button.addEventListener("keydown", function (event) {
      if (event.key === "ArrowDown") {
        event.preventDefault();
        if (pop.hidden) openMenu();
        else focusItem(1);
      } else if (event.key === "Escape" && !pop.hidden) {
        event.preventDefault();
        closeMenu(true);
      }
    }, { signal: signal });
    actions.addEventListener("keydown", function (event) {
      if (event.key === "ArrowDown") {
        event.preventDefault();
        focusItem(1);
      } else if (event.key === "ArrowUp") {
        event.preventDefault();
        focusItem(-1);
      } else if (event.key === "Home") {
        event.preventDefault();
        var first = enabledItems();
        if (first.length) first[0].focus();
      } else if (event.key === "End") {
        event.preventDefault();
        var last = enabledItems();
        if (last.length) last[last.length - 1].focus();
      } else if (event.key === "Escape") {
        event.preventDefault();
        closeMenu(true);
      } else if (event.key === "Tab") {
        closeMenu(false);
      }
    }, { signal: signal });
    document.addEventListener("pointerdown", function (event) {
      if (!pop.hidden && !pop.contains(event.target) && event.target !== button) closeMenu(false);
    }, { signal: signal });
  }

  function groupDepth(payload) {
    var depth = 0;
    (payload.columns || []).forEach(function (column) {
      var size = (column.path || []).length;
      if (size > depth) depth = size;
    });
    return depth;
  }

  function applyViewport(host, api, payload, choice) {
    var grid = host.querySelector(".te-grid");
    if (!grid) return;
    var count = payload.count || 0;
    var numeric = choice == null || choice === "auto" ? null : Number(choice);
    if (payload.interaction.pagination === true) {
      host.dataset.layout = "normal";
      api.setGridOption("domLayout", "normal");
      grid.style.height = "";
      return;
    }
    if (numeric == null) {
      var compact = count <= 18;
      host.dataset.layout = compact ? "autoHeight" : "normal";
      api.setGridOption("domLayout", compact ? "autoHeight" : "normal");
      grid.style.height = "";
      return;
    }
    if (!(count > numeric)) {
      host.dataset.layout = "autoHeight";
      api.setGridOption("domLayout", "autoHeight");
      grid.style.height = "";
      return;
    }
    host.dataset.layout = "normal";
    api.setGridOption("domLayout", "normal");
    var look = themeFor(host, payload);
    var filtering = payload.interaction.filtering === true;
    var chrome = (groupDepth(payload) + 1) * look.headerHeight + (filtering ? look.filterHeight : 0) + 18;
    grid.style.height = Math.round(chrome + numeric * look.rowHeight) + "px";
  }

  function bindHorizontalScroll(host, grid, api, signal) {
    function scrollBar() {
      return grid.querySelector(".ag-body-horizontal-scroll");
    }
    function scroller() {
      return grid.querySelector(".ag-body-horizontal-scroll-viewport");
    }
    function sync() {
      var bar = scrollBar();
      var center = scroller();
      if (!bar || !center) return;
      var overflow = center.scrollWidth > center.clientWidth + 2;
      bar.classList.toggle("te-hscroll-on", overflow);
    }
    // Column widths land after createGrid returns. Coalesce to the next frames,
    // and run once more if a size event arrives while a pass is already queued.
    var pending = false;
    var again = false;
    function later() {
      if (pending) {
        again = true;
        return;
      }
      pending = true;
      var finish = function () {
        pending = false;
        sync();
        if (again) {
          again = false;
          later();
        }
      };
      if (global.requestAnimationFrame) {
        global.requestAnimationFrame(function () {
          global.requestAnimationFrame(finish);
        });
      } else {
        finish();
      }
    }
    if (api.addEventListener) {
      var events = ["columnResized", "displayedColumnsChanged", "gridSizeChanged", "firstDataRendered", "modelUpdated", "virtualColumnsChanged", "columnVisible"];
      for (var index = 0; index < events.length; index++) api.addEventListener(events[index], later);
    }
    var watched = [];
    function watchSize(node) {
      if (!node || !global.ResizeObserver) return;
      if (watched.indexOf(node) >= 0) return;
      watched.push(node);
      var observer = new ResizeObserver(later);
      observer.observe(node);
      signal.addEventListener("abort", function () { observer.disconnect(); });
    }
    function watchColumns() {
      watchSize(grid);
      watchSize(grid.querySelector(".ag-center-cols-container"));
      watchSize(grid.querySelector(".ag-header-container"));
      watchSize(scroller());
    }
    watchColumns();
    if (global.MutationObserver) {
      var mutations = new MutationObserver(function () {
        watchColumns();
        later();
      });
      mutations.observe(grid, { childList: true, subtree: true });
      signal.addEventListener("abort", function () { mutations.disconnect(); });
    }
    later();
    if (global.setTimeout) global.setTimeout(later, 0);
    return sync;
  }

  function setGroupOpen(api, groupId, open) {
    if (!api.getColumnGroupState || !api.setColumnGroupState) return false;
    var found = false;
    var state = api.getColumnGroupState().map(function (item) {
      if (item.groupId === groupId) {
        found = true;
        return { groupId: item.groupId, open: open };
      }
      return { groupId: item.groupId, open: item.open };
    });
    if (!found) return false;
    api.setColumnGroupState(state);
    return true;
  }

  function bindGroupKeys(grid, api, host, signal) {
    grid.addEventListener("keydown", function (event) {
      var key = event.key;
      if (key !== " " && key !== "ArrowLeft" && key !== "ArrowRight") return;
      var header = event.target.closest ? event.target.closest(".ag-header-group-cell") : null;
      if (!header || !grid.contains(header)) return;
      if (!header.querySelector(".ag-header-expand-icon:not(.ag-hidden)")) return;
      var groupId = (header.getAttribute("col-id") || "").replace(/_\d+$/, "");
      var current = null;
      (api.getColumnGroupState ? api.getColumnGroupState() : []).forEach(function (item) {
        if (item.groupId === groupId) current = item;
      });
      if (!current) return;
      var open = current.open !== false;
      if (key === "ArrowRight") {
        if (open) return;
        open = true;
      } else if (key === "ArrowLeft") {
        if (!open) return;
        open = false;
      } else {
        open = !open;
      }
      event.preventDefault();
      event.stopPropagation();
      if (!setGroupOpen(api, groupId, open)) return;
      var label = header.querySelector(".ag-header-group-text");
      announce(host, (open ? "Expanded " : "Collapsed ") + (label ? label.textContent : "column group"));
    }, { signal: signal });
  }

  function bindJump(host, api, payload, signal) {
    var input = host.querySelector(".te-jump");
    if (!input) return;
    var list = document.getElementById(input.getAttribute("list"));
    if (list && !list.children.length) {
      payload.columns.forEach(function (column) {
        var option = document.createElement("option");
        option.value = column.header || column.id;
        list.appendChild(option);
      });
    }
    function go() {
      var query = input.value.trim().toLowerCase();
      if (!query) return;
      var match = null;
      payload.columns.forEach(function (column) {
        if (match) return;
        var header = String(column.header || "").toLowerCase();
        var id = String(column.id || "").toLowerCase();
        if (header === query || id === query) match = column;
      });
      if (!match) {
        payload.columns.forEach(function (column) {
          if (match) return;
          if (String(column.header || column.id).toLowerCase().indexOf(query) !== -1) match = column;
        });
      }
      if (!match) return;
      api.ensureColumnVisible(match.id);
      var displayed = api.getFirstDisplayedRowIndex();
      if (displayed >= 0) api.setFocusedCell(displayed, match.id);
    }
    input.addEventListener("change", go, { signal: signal });
    input.addEventListener("keydown", function (event) {
      if (event.key === "Enter") {
        event.preventDefault();
        go();
      }
    }, { signal: signal });
  }

  function refreshStatus(host, api, payload) {
    var status = host.querySelector(".te-page-status");
    if (!status) return;
    if (!payload.interaction.pagination || !api.paginationGetCurrentPage) {
      status.textContent = "";
      return;
    }
    var page = api.paginationGetCurrentPage() + 1;
    var pages = Math.max(1, api.paginationGetTotalPages());
    var filtered = api.paginationGetRowCount ? api.paginationGetRowCount() : payload.count;
    status.textContent = "Page " + page + " of " + pages + " \u00b7 " + filtered + " rows after filter";
    if (payload.window && payload.window.materialization === "window") {
      status.textContent += " \u00b7 loaded window, not the full " + payload.window.fullCount;
    }
  }

  function isWindowPayload(payload) {
    return !!(payload && payload.window && payload.window.materialization === "window");
  }

  function rememberEdit(holder, event) {
    if (!event || !event.data || !event.colDef || !event.colDef.field) return;
    var rowId = String(event.data.id);
    if (!holder.edits) holder.edits = Object.create(null);
    if (!holder.edits[rowId]) holder.edits[rowId] = Object.create(null);
    holder.edits[rowId][event.colDef.field] = event.newValue == null ? "" : String(event.newValue);
  }

  function applyEdits(rows, edits) {
    if (!edits) return;
    rows.forEach(function (row) {
      var saved = edits[String(row.id)];
      if (!saved) return;
      Object.keys(saved).forEach(function (field) {
        var cell = row[field];
        if (!cell) return;
        cell.t = saved[field];
        cell.k = "v";
      });
    });
  }

  function refreshWindow(host, holder) {
    var spec = holder.payload.window;
    var status = host.querySelector(".te-window-status");
    var prev = host.querySelector(".te-window-prev");
    var next = host.querySelector(".te-window-next");
    if (!spec || spec.materialization !== "window") {
      if (status) status.textContent = "";
      if (prev) prev.disabled = true;
      if (next) next.disabled = true;
      return;
    }
    var end = spec.offset + holder.payload.count;
    if (status) status.textContent = holder.payload.count ? ("Rows " + (spec.offset + 1) + "\u2013" + end + " of " + spec.fullCount + " \u00b7 loaded window") : ("Loaded window of " + spec.fullCount);
    if (prev) prev.disabled = spec.offset <= 0;
    if (next) next.disabled = end >= spec.fullCount;
  }

  function announce(host, text) {
    if (!host) return;
    var live = host.querySelector(".te-live");
    if (!live) {
      live = document.createElement("span");
      live.className = "te-live";
      live.setAttribute("aria-live", "polite");
      host.appendChild(live);
    }
    live.textContent = text;
  }

  function parentMap(payload) {
    var map = Object.create(null);
    if (!payload.tree) return map;
    var ids = payload.ids || [];
    var parents = payload.tree.parent || [];
    for (var index = 0; index < ids.length; index++) map[ids[index]] = parents[index] || null;
    return map;
  }

  function treeOrder(nodes, api, payload) {
    if (!payload.tree || !nodes || !nodes.length) return;
    var byId = Object.create(null);
    nodes.forEach(function (node) { if (node.data) byId[node.data.id] = node; });
    var children = Object.create(null);
    var roots = [];
    nodes.forEach(function (node) {
      if (!node.data) return;
      var parent = node.data.parent;
      if (parent && byId[parent]) {
        if (!children[parent]) children[parent] = [];
        children[parent].push(node);
      } else roots.push(node);
    });
    var fields = Object.create(null);
    payload.columns.forEach(function (column) { fields[column.id] = column; });
    var sort = (api && api.getColumnState ? api.getColumnState() : []).filter(function (col) {
      return col.sort === "asc" || col.sort === "desc";
    });
    function compare(left, right) {
      for (var index = 0; index < sort.length; index++) {
        var spec = sort[index];
        var column = fields[spec.colId];
        if (!column) continue;
        var a = left.data[column.field];
        var b = right.data[column.field];
        var asort = a && a.s != null ? a.s : (a ? a.t : null);
        var bsort = b && b.s != null ? b.s : (b ? b.t : null);
        var missingA = asort == null || asort === "";
        var missingB = bsort == null || bsort === "";
        if (missingA !== missingB) return missingA ? 1 : -1;
        var cmp = compareTokens(asort, bsort, column.mode);
        if (cmp) return spec.sort === "desc" ? -cmp : cmp;
      }
      return (left.data.order || 0) - (right.data.order || 0);
    }
    var ordered = [];
    function flatten(list) {
      list.sort(compare);
      list.forEach(function (node) {
        ordered.push(node);
        if (children[node.data.id]) flatten(children[node.data.id]);
      });
    }
    flatten(roots);
    if (ordered.length === nodes.length) {
      for (var index = 0; index < ordered.length; index++) nodes[index] = ordered[index];
    }
  }

  // Connected, read-only boards can use AG's infinite row model entirely
  // offline. Keep the source columns authoritative, including for export.
  function localSource(holder) {
    const p = holder.payload, n = windowShape(p);
    let signature, filtered, sorted, query = "";
    const columns = new Map(p.columns.map(c => [c.id, c]));
    function rowAt(i) {
      const row = {id:p.ids[i], order:i};
      for (const c of p.columns) {
        const t = p.text[c.id][i];
        row[c.field] = {t, s:p.sort?.[c.id]?.[i] ?? null, k:t==null?"m":"v"};
      }
      return row;
    }
    function predicate(id, filter) {
      const terms = filter.conditions || (filter.condition1 && [filter.condition1,filter.condition2].filter(Boolean));
      if (terms) {
        const tests = terms.map(f => predicate(id, f));
        return filter.operator==="OR" ? i=>tests.some(test=>test(i)) : i=>tests.every(test=>test(i));
      }
      const values = p.text[id], needle = String(filter.filter ?? "").toLowerCase();
      if (filter.type==="equals") return i=>String(values[i] ?? "").toLowerCase()===needle;
      return i=>matchesText(values[i] ?? "", needle, filter.type || "contains");
    }
    function select(model, sort) {
      const sig = JSON.stringify([model, sort, query]);
      if (signature === sig) return;
      const tests = Object.keys(model).map(id=>predicate(id,model[id]));
      const words = query.toLowerCase().split(/\s+/).filter(Boolean);
      let index = null;
      if (tests.length || words.length) {
        index = [];
        outer: for (let i=0;i<n;i++) {
          for (const test of tests) if (!test(i)) continue outer;
          if (words.length) {
            const text = p.columns.map(c=>p.text[c.id][i] ?? "").join(" ").toLowerCase();
            for (const word of words) if (!text.includes(word)) continue outer;
          }
          index.push(i);
        }
      }
      filtered = index;
      sorted = index;
      if (sort.length) {
        sorted = index ? index.slice() : Array.from({length:n},(_,i)=>i);
        sorted.sort((i,j)=>{
          for (const {colId:id,sort:direction} of sort) {
            const value = k=>p.sort?.[id]?.[k] ?? p.text[id][k];
            const a=value(i), b=value(j), result=compareTokens(a,b,columns.get(id).mode);
            if (result) return direction==="desc" && a!=null && b!=null && a!=="" && b!=="" ? -result : result;
          }
          return i-j;
        });
      }
      signature=sig;
    }
    function current() {
      const api=holder.api;
      select(api.getFilterModel(), api.getColumnState().filter(c=>c.sort)
        .sort((a,b)=>a.sortIndex-b.sortIndex).map(c=>({sort:c.sort,colId:c.colId})));
    }
    return {
      source: {getRows(params) {
        select(params.filterModel || {}, params.sortModel || []);
        const total=sorted ? sorted.length : n, rows=[];
        for(let j=params.startRow;j<Math.min(total,params.endRow);j++)
          rows.push(rowAt(sorted ? sorted[j] : j));
        params.successCallback(rows,total);
      }},
      search(text) {
        query=text;
        holder.api.onFilterChanged();
      },
      indices() {
        current();
        return filtered;
      },
      scope(name) {
        current();
        const selected=name==="selected" ? holder.api.getSelectedRows().filter(Boolean).sort((a,b)=>a.order-b.order) : null;
        const ids=name==="filtered" ? filtered : null;
        const length=selected ? selected.length : ids ? ids.length : n;
        return {length,forEach(fn) {
          for(let i=0;i<length;i++) fn(selected ? selected[i] : rowAt(ids ? ids[i] : i));
        }};
      }
    };
  }

  function optionsFor(host, payload, rows, holder) {
    var ag = global.agGrid;
    var look = themeFor(host, payload);
    if (payload.tree) holder.bridge.tree = indexTree(rows);
    var expanded = Object.create(null);
    if (payload.tree) rows.forEach(function (row) { expanded[row.id] = true; });
    var context = { expanded: expanded, parents: parentMap(payload) };
    var interaction = payload.interaction;
    var options = {
      theme: look.theme,
      columnDefs: columnTree(payload, holder),
      rowData: rows,
      context: context,
      getRowId: function (params) { return String(params.data.id); },
      getRowClass: function (params) {
        return params.data && params.data.canExpand ? "te-parent" : undefined;
      },
      rowHeight: look.rowHeight,
      headerHeight: look.headerHeight,
      floatingFiltersHeight: interaction.filtering === true ? look.filterHeight : undefined,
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
      options.postSortRows = function (params) {
        treeOrder(params.nodes, params.api || holder.api, payload);
      };
      options.onCellKeyDown = function (event) {
        if (!event.data || !event.data.canExpand || !event.colDef || !event.colDef.teTree) return;
        var key = event.event.key;
        var open = !!context.expanded[event.data.id];
        if (key === "ArrowRight" && !open) context.expanded[event.data.id] = true;
        else if (key === "ArrowLeft" && open) context.expanded[event.data.id] = false;
        else return;
        event.event.preventDefault();
        holder.api.onFilterChanged();
        holder.api.refreshCells({ force: true });
        var name = cellText(event.data[event.colDef.field]);
        announce(host, (context.expanded[event.data.id] ? "Expanded " : "Collapsed ") + (name || "row"));
      };
    }
    return { options: options, context: context };
  }

  function wire(host, api, payload, holder, signal) {
    var search = host.querySelector(".te-search");
    if (search) {
      search.addEventListener("input", function () {
        if (isWindowPayload(holder.payload)) {
          var request = new CustomEvent("tableengine:search", { bubbles: true, cancelable: true, detail: {
            id: holder.id, reason: "search", offset: 0, limit: holder.windowStride,
            sort: columnSort(api), filter: api.getFilterModel()
          } });
          if (!host.dispatchEvent(request)) return;
        }
        if (holder.local) holder.local.search(search.value);
        else api.setGridOption("quickFilterText", search.value);
        refreshStatus(host, api, payload);
      }, { signal: signal });
    }
    var columns = host.querySelector(".te-columns");
    if (columns) columnMenu(api, columns, payload, host, holder, signal);
    var copy = host.querySelector(".te-copy");
    if (copy) copy.addEventListener("click", function () { copyText(api, holder.payload); }, { signal: signal });
    var exporter = host.querySelector(".te-export");
    if (exporter) exportMenu(api, exporter, payload, host, holder, signal);
    var reset = host.querySelector(".te-reset");
    if (reset) reset.addEventListener("click", function () { resetView(host, api, holder); }, { signal: signal });
    var visible = host.querySelector(".te-visible-rows");
    if (visible) {
      visible.addEventListener("change", function () {
        applyViewport(host, api, holder.payload, visible.value);
        if (holder.syncScroll) holder.syncScroll();
      }, { signal: signal });
    }
    var pageSize = host.querySelector(".te-page-size");
    if (pageSize) {
      pageSize.addEventListener("change", function () {
        api.setGridOption("paginationPageSize", Number(pageSize.value));
        refreshStatus(host, api, holder.payload);
      }, { signal: signal });
    }
    var prev = host.querySelector(".te-window-prev");
    if (prev) prev.addEventListener("click", function () {
      if (prev.disabled) return;
      try { requestWindow(holder.id, { reason: "previous" }); }
      catch (error) { announce(host, error.message); }
    }, { signal: signal });
    var next = host.querySelector(".te-window-next");
    if (next) next.addEventListener("click", function () {
      if (next.disabled) return;
      try { requestWindow(holder.id, { reason: "next" }); }
      catch (error) { announce(host, error.message); }
    }, { signal: signal });
    ["filterChanged", "selectionChanged", "sortChanged", "cellValueChanged", "columnMoved", "columnResized"].forEach(function (name) {
      api.addEventListener(name, function (event) {
        if (name === "cellValueChanged") rememberEdit(holder, event);
        if (holder.ready && !holder.applying && isWindowPayload(holder.payload) && (name === "sortChanged" || name === "filterChanged")) {
          // AG Grid also notifies asynchronously after rowData is replaced.
          // A host query changes only when the actual sort or filter changes.
          var query = windowQuery(api);
          if (query !== holder.windowQuery) {
            holder.windowQuery = query;
            requestWindow(holder.id, { reason: name === "sortChanged" ? "sort" : "filter", offset: holder.payload.window.offset, limit: holder.windowStride });
          }
        }
        host.dispatchEvent(new CustomEvent("tableengine:change", { bubbles: true, detail: { id: host.querySelector(".te-grid").id, reason: name } }));
      });
    });
    bindJump(host, api, payload, signal);
    var grid = host.querySelector(".te-grid");
    if (grid) bindGroupKeys(grid, api, host, signal);
    if (api.addEventListener) {
      var refresh = function () { refreshStatus(host, api, holder.payload); };
      api.addEventListener("paginationChanged", refresh);
      api.addEventListener("filterChanged", refresh);
    }
    window.addEventListener("resize", function () {
      var choice = host.querySelector(".te-visible-rows");
      applyViewport(host, api, holder.payload, choice ? choice.value : holder.payload.interaction.visibleRows);
      if (holder.syncScroll) holder.syncScroll();
    }, { signal: signal });
  }

  function resetControls(host, payload) {
    var search = host.querySelector(".te-search");
    if (search) search.value = "";
    var jump = host.querySelector(".te-jump");
    if (jump) jump.value = "";
    var visible = host.querySelector(".te-visible-rows");
    if (visible) visible.value = String(payload.interaction.visibleRows ?? "auto");
    var pageSize = host.querySelector(".te-page-size");
    if (pageSize) pageSize.value = String(payload.interaction.pageSize);
  }

  function resetView(host, api, holder) {
    var payload = holder.payload;
    if (holder.baseline) {
      api.applyColumnState({ state: holder.baseline.columns, applyOrder: true });
      if (holder.baseline.groups && api.setColumnGroupState) api.setColumnGroupState(holder.baseline.groups);
    }
    api.setFilterModel(null);
    resetControls(host, payload);
    if (holder.local) holder.local.search("");
    else api.setGridOption("quickFilterText", "");
    if (holder.context) {
      Object.keys(holder.context.expanded).forEach(function (id) { holder.context.expanded[id] = true; });
    }
    api.onFilterChanged();
    api.refreshCells({ force: true });
    var choice = payload.interaction.visibleRows == null ? "auto" : String(payload.interaction.visibleRows);
    applyViewport(host, api, payload, choice);
    var pageSize = host.querySelector(".te-page-size");
    if (pageSize) {
      api.setGridOption("paginationPageSize", payload.interaction.pageSize);
    }
    if (payload.interaction.pagination && api.paginationGoToPage) api.paginationGoToPage(0);
    refreshStatus(host, api, payload);
    if (holder.syncScroll) holder.syncScroll();
  }

  var registeredModules = new WeakMap();
  function mount(id, options) {
    var ag = global.agGrid;
    if (!ag || typeof ag.createGrid !== "function" || !ag.themeQuartz) throw new Error("AG_GRID_ASSET");
    if (ag.ModuleRegistry && ag.AllCommunityModule && registeredModules.get(ag.ModuleRegistry) !== ag.AllCommunityModule) {
      ag.ModuleRegistry.registerModules([ag.AllCommunityModule]);
      registeredModules.set(ag.ModuleRegistry, ag.AllCommunityModule);
    }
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
    if (previous && options?.resetControls) resetControls(host, payload);
    var holder = { id: id, api: null, bridge: { tree: null }, payload: payload, baseline: null, context: null, syncScroll: null, lastCsv: "", edits: Object.create(null), ready: false, applying: false };
    if (options?.linkedReader && payload.count >= 50000 && payload.layout === "normal" &&
        !isWindowPayload(payload) && !payload.tree && !payload.interaction.pagination &&
        !payload.interaction.editable && payload.interaction.selection !== "multiple" &&
        payload.print !== "fit" && !payload.cells?.length && !payload.marks?.length &&
        !Object.keys(payload.suppressed || {}).length) holder.local = localSource(holder);
    var rows = holder.local ? [] : materialize(payload);
    var built = optionsFor(host, payload, rows, holder);
    if (holder.local) {
      delete built.options.rowData;
      Object.assign(built.options,{rowModelType:"infinite", datasource:holder.local.source,
        cacheBlockSize:200, maxBlocksInCache:12, infiniteInitialRowCount:payload.count});
    }
    holder.context = built.context;
    var controller = new AbortController();
    var api = ag.createGrid(grid, built.options);
    holder.api = api;
    holder.baseline = {
      columns: api.getColumnState(),
      groups: api.getColumnGroupState ? api.getColumnGroupState() : []
    };
    instances.set(id, holder);
    holder.controller = controller;
    wire(host, api, payload, holder, controller.signal);
    var choice = host.querySelector(".te-visible-rows");
    applyViewport(host, api, payload, choice ? choice.value : payload.interaction.visibleRows);
    holder.syncScroll = bindHorizontalScroll(host, grid, api, controller.signal);
    if (payload.print === "fit") {
      window.addEventListener("beforeprint", function () { api.setGridOption("domLayout", "print"); }, { signal: controller.signal });
      window.addEventListener("afterprint", function () {
        var selected = host.querySelector(".te-visible-rows");
        applyViewport(host, api, payload, selected ? selected.value : payload.interaction.visibleRows);
      }, { signal: controller.signal });
    }
    refreshStatus(host, api, payload);
    refreshWindow(host, holder);
    if (isWindowPayload(payload)) {
      holder.windowQuery = windowQuery(api);
      holder.windowStride = payload.window.limit;
    }
    holder.ready = true;
    host.dataset.teReady = "1";
    host.dataset.teEditable = payload.interaction && payload.interaction.editable === true ? "true" : "false";
    return api;
  }

  function columnSort(api) {
    var state = api.getColumnState ? api.getColumnState() : [];
    var sort = [];
    for (var index = 0; index < state.length; index++) {
      if (state[index].sort === "asc" || state[index].sort === "desc") sort.push({ colId: state[index].colId, sort: state[index].sort });
    }
    return sort;
  }

  function windowQuery(api) {
    return JSON.stringify([columnSort(api), api.getFilterModel() || {}]);
  }

  function requestWindow(id, spec) {
    spec = spec || {};
    var key = id || "te-grid";
    var holder = instances.get(key);
    if (!holder) throw new Error("GRID_NOT_MOUNTED: Mount the table before requesting a window.");
    var current = holder.payload.window || {
      offset: 0,
      limit: holder.payload.count,
      fullCount: holder.payload.fullCount == null ? holder.payload.count : holder.payload.fullCount,
      materialization: "full"
    };
    var limit = spec.limit == null ? current.limit : spec.limit;
    if (spec.limit == null && (!limit || limit < 1)) {
      limit = holder.payload.interaction && holder.payload.interaction.pageSize ? holder.payload.interaction.pageSize : 100;
    }
    var offset = spec.offset == null ? current.offset : spec.offset;
    var reason = spec.reason || "request";
    if (reason === "next" || reason === "previous") {
      if (spec.limit == null && holder.windowStride) limit = holder.windowStride;
      if (reason === "next") offset = current.offset + (current.loadedCount || current.limit || 0);
      else {
        if (!current.offset) throw new Error("WINDOW_BOUND");
        limit = Math.min(limit, current.offset);
        offset = current.offset - limit;
      }
    }
    if (typeof offset !== "number" || typeof limit !== "number" || limit < 1 || offset < 0 || offset >= current.fullCount) throw new Error("WINDOW_BOUND");
    if (offset + limit > current.fullCount) limit = current.fullCount - offset;
    var detail = {
      id: key,
      reason: reason,
      offset: offset,
      limit: limit,
      fullCount: current.fullCount,
      materialization: current.materialization,
      sort: columnSort(holder.api),
      filter: JSON.parse(JSON.stringify(holder.api.getFilterModel ? holder.api.getFilterModel() : {}))
    };
    var host = document.getElementById(key + "-host");
    if (host) host.dispatchEvent(new CustomEvent("tableengine:window", { bubbles: true, detail: detail }));
    return detail;
  }

  function setEditable(id, editable) {
    var key = id || "te-grid";
    var holder = instances.get(key);
    if (!holder) throw new Error("GRID_NOT_MOUNTED: Mount the table before changing editability.");
    if (holder.local && editable) throw Error("Remount with editable columns before editing a linked reader.");
    if (editable !== true && editable !== false) throw new Error("EDITABLE");
    if (holder.api.stopEditing) holder.api.stopEditing(false);
    holder.payload.interaction.editable = editable;
    var host = document.getElementById(key + "-host");
    if (host) {
      host.dataset.teEditable = editable ? "true" : "false";
      host.dispatchEvent(new CustomEvent("tableengine:change", { bubbles: true, detail: { id: key, reason: "editable" } }));
    }
    return holder.api;
  }

  function applyWindow(id, payload, options) {
    var key = id || "te-grid";
    var holder = instances.get(key);
    if (!holder) throw new Error("GRID_NOT_MOUNTED: Mount the table before applying a window.");
    if (!payload || payload.contract !== "tableengine.grid") throw new Error("GRID_PAYLOAD");
    if (!sameColumns(holder.payload, payload)) throw new Error("GRID_COLUMNS");
    var rows = materialize(payload);
    applyEdits(rows, holder.edits);
    var api = holder.api;
    var selected = api.getSelectedNodes().map(function (node) { return String(node.data.id); });
    if (payload.tree) holder.bridge.tree = indexTree(rows);
    else holder.bridge.tree = null;
    holder.applying = true;
    var host = document.getElementById(key + "-host");
    var search = host && host.querySelector(".te-search");
    var update = { rowData: rows };
    if (search && api.getGridOption("quickFilterText") !== search.value) update.quickFilterText = search.value;
    api.updateGridOptions(update);
    // Replacing rowData leaves the column definitions, order and grouping intact.
    selected.forEach(function (rowId) {
      var node = api.getRowNode(rowId);
      if (node && !node.isSelected()) node.setSelected(true);
    });
    holder.payload = payload;
    if (payload.window && payload.window.limit > 0 &&
        (!holder.windowStride || payload.window.offset + payload.count < payload.window.fullCount)) {
      holder.windowStride = payload.window.limit;
    }
    if (holder.context && payload.tree) {
      rows.forEach(function (row) {
        if (holder.context.expanded[row.id] == null) holder.context.expanded[row.id] = true;
      });
      holder.context.parents = parentMap(payload);
    }
    if (host) {
      var choice = host.querySelector(".te-visible-rows");
      // Keep the search field and its viewport stationary while results change.
      // An explicit row-size choice and clearing search still resize the grid.
      var stableViewport = options && options.search && search && search.value && host.dataset.layout === "normal";
      if (!stableViewport)
        applyViewport(host, api, payload, choice ? choice.value : payload.interaction.visibleRows);
      refreshStatus(host, api, payload);
      refreshWindow(host, holder);
      // The grid and its horizontal viewport are observed. Only layout or column
      // changes require reading their widths again.
      if (holder.syncScroll && (!stableViewport || !global.ResizeObserver)) holder.syncScroll();
    }
    holder.applying = false;
    return api;
  }

  function sameColumns(left, right) {
    if (!left || !right || left.columns.length !== right.columns.length) return false;
    for (var index = 0; index < left.columns.length; index++) {
      if (left.columns[index].id !== right.columns[index].id) return false;
    }
    return true;
  }

  // Linked readers replace a complete set of measures, resetting the view.
  // Only the text and sort vectors may vary. Keep the live theme and grid.
  function replaceRows(id, payload) {
    var holder = instances.get(id);
    if (!holder) return false;
    var old = holder.payload, api = holder.api;
    if (holder.local || old.tree || old.interaction.editable || old.interaction.pagination ||
        isWindowPayload(old) || old.bands?.length || old.cells?.length || old.marks?.length) return false;
    function shape(spec) {
      var copy = Object.assign({}, spec);
      delete copy.text;
      delete copy.sort;
      // Captured and regenerated records can serialize keys in different orders.
      return JSON.stringify(copy, function (_, item) {
        if (!item || typeof item !== "object" || Array.isArray(item)) return item;
        var sorted = Object.create(null);
        Object.keys(item).sort().forEach(function (key) { sorted[key] = item[key]; });
        return sorted;
      });
    }
    if (shape(old) !== shape(payload)) return false;
    var host = document.getElementById(id + "-host");
    var choice = host.querySelector(".te-visible-rows");
    var search = host.querySelector(".te-search");
    var jump = host.querySelector(".te-jump");
    var rows = materialize(payload);
    if (api.isAnyFilterPresent() || (search && search.value) || (jump && jump.value) ||
        (choice && choice.value !== String(old.interaction.visibleRows ?? "auto")) ||
        JSON.stringify(api.getColumnState()) !== JSON.stringify(holder.baseline.columns)) {
      resetView(host, api, holder);
    }
    if (api.getSelectedNodes().length) api.deselectAll();
    holder.payload = payload;
    api.applyTransaction({update: rows});
    refreshStatus(host, api, payload);
    return true;
  }

  function update(id, payload) {
    var holder = instances.get(id);
    if (holder?.local) {
      windowShape(payload);
      document.getElementById(id+"-payload").textContent = JSON.stringify(payload);
      return mount(id,{linkedReader:true,resetControls:true});
    }
    if (!holder || !sameColumns(holder.payload, payload)) return mount(id);
    if (isWindowPayload(holder.payload) || isWindowPayload(payload)) return applyWindow(id, payload);
    var api = holder.api;
    var selected = [];
    api.forEachNode(function (node) { if (node.isSelected()) selected.push(node.data.id); });
    var state = api.getColumnState();
    var groups = api.getColumnGroupState ? api.getColumnGroupState() : null;
    var page = payload.interaction.pagination && api.paginationGetCurrentPage ? api.paginationGetCurrentPage() : null;
    var first = api.getFirstDisplayedRowIndex();
    var rows = materialize(payload);
    if (payload.tree) holder.bridge.tree = indexTree(rows);
    else holder.bridge.tree = null;
    var existing = new Set();
    api.forEachNode(function (node) { existing.add(node.data.id); });
    var seen = new Set();
    var changed = [];
    var added = [];
    rows.forEach(function (row) {
      seen.add(row.id);
      if (payload.tree && holder.context && holder.context.expanded[row.id] == null) holder.context.expanded[row.id] = true;
      if (existing.has(row.id)) changed.push(row);
      else added.push(row);
    });
    var removed = [];
    existing.forEach(function (rowId) { if (!seen.has(rowId)) removed.push({ id: rowId }); });
    api.applyTransaction({ update: changed, add: added, remove: removed });
    api.applyColumnState({ state: state, applyOrder: true });
    if (groups && api.setColumnGroupState) api.setColumnGroupState(groups);
    api.forEachNode(function (node) { node.setSelected(selected.indexOf(node.data.id) !== -1); });
    var host = document.getElementById(id + "-host");
    if (host) api.setGridOption("theme", themeFor(host, payload).theme);
    if (holder.context) holder.context.parents = parentMap(payload);
    holder.payload = payload;
    var search = host && host.querySelector(".te-search");
    if (search) api.setGridOption("quickFilterText", search.value);
    api.onFilterChanged();
    if (page != null && api.paginationGoToPage) {
      var pages = api.paginationGetTotalPages();
      api.paginationGoToPage(Math.max(0, Math.min(page, Math.max(0, pages - 1))));
    } else if (first >= 0) api.ensureIndexVisible(first, "top");
    if (host) {
      var choice = host.querySelector(".te-visible-rows");
      applyViewport(host, api, payload, choice ? choice.value : payload.interaction.visibleRows);
      refreshStatus(host, api, payload);
      if (holder.syncScroll) holder.syncScroll();
    }
    return api;
  }

  function inspect(id) {
    var holder = instances.get(id || "te-grid");
    if (!holder) throw new Error("GRID_NOT_MOUNTED: Mount the table before inspecting it.");
    var spec = holder.payload.window || null;
    return {
      totalRows: spec ? spec.fullCount : holder.payload.count,
      loadedRows: holder.payload.count,
      displayedRows: holder.api.getDisplayedRowCount(),
      materialization: spec ? spec.materialization : "full",
      paint: spec ? spec.paint : null,
      window: spec ? { offset: spec.offset, limit: spec.limit, fullCount: spec.fullCount } : null,
      editable: holder.payload.interaction.editable === true,
      selectedIds: holder.api.getSelectedNodes().map(function (node) { return node.data.id; }),
      filters: JSON.parse(JSON.stringify(holder.api.getFilterModel())),
      columns: holder.api.getColumnState()
    };
  }

  function destroy(id) {
    var key = id || "te-grid";
    var holder = instances.get(key);
    if (!holder) return false;
    holder.controller.abort();
    holder.api.destroy();
    instances.delete(key);
    return true;
  }

  // A flat reading view uses exactly the already-formatted cells. The sort
  // vectors, raw export and mutable row model stay with the interactive grid.
  function compactView(payload) {
    if (!payload || payload.contract !== "tableengine.grid" || payload.version !== 1 ||
        payload.window?.materialization !== "full" || payload.count !== payload.fullCount ||
        payload.window.offset !== 0 || !Array.isArray(payload.ids) || payload.ids.length !== payload.count ||
        !payload.count || payload.count > 32 || !payload.columns?.length || payload.columns.length > 12 ||
        payload.tree || payload.aggregation || payload.bands?.length || payload.cells?.length ||
        payload.marks?.length || Object.keys(payload.suppressed || {}).length ||
        payload.interaction?.editable || payload.interaction?.pagination ||
        payload.columns.some(c => c.hidden || c.path?.length || c.groupShow || c.marks?.length ||
          c.headerColor || c.headerFill || c.headerWeight || c.headerSize || c.width || c.align ||
          c.headerAlign || !["text","number"].includes(c.mode) ||
          !Array.isArray(payload.text?.[c.id]) || payload.text[c.id].length !== payload.count)) return null;
    const columns = ["left","","right"].flatMap(pin => payload.columns.filter(c => (c.pin || "") === pin));
    if (columns.length !== payload.columns.length) return null;
    windowShape(payload);
    return {columns, ids:payload.ids, headers:columns.map(c => c.header || c.id),
      rows:payload.ids.map((_, i) => columns.map(c => payload.text[c.id][i]))};
  }

  // The initial, unedited flat row model, for a print reader that has never
  // mounted a grid. Mounted, windowed and hierarchical views use the live API.
  function initialPrintView(payload) {
    if (payload.contract !== "tableengine.grid" || payload.version !== 1 ||
        payload.tree || payload.aggregation || (payload.bands || []).length ||
        payload.window?.materialization !== "full" || payload.count !== payload.fullCount ||
        payload.columns.some(c => c.path?.length || c.groupShow || c.hidden)) return null;
    const cols = ["left", "", "right"].flatMap(pin =>
      payload.columns.filter(column => (column.pin || "") === pin));
    if (cols.length !== payload.columns.length) return null;
    windowShape(payload);
    return {headers: cols.map(c => c.header || c.id),
      rows: payload.ids.map((_, i) => cols.map(c => payload.text[c.id][i]))};
  }

  global.TableEngineGrid = {
    linkedReader: function(id) {
      const holder = instances.get(id || "te-grid");
      return {payload:holder.payload, indices:holder.local && holder.local.indices};
    },
    compactView: compactView,
    initialPrintView: initialPrintView,
    mount: mount,
    update: update,
    replaceRows: replaceRows,
    applyWindow: applyWindow,
    requestWindow: requestWindow,
    setEditable: setEditable,
    inspect: inspect,
    destroy: destroy,
    instances: function () { return instances.size; },
    api: function (id) {
      var holder = instances.get(id || "te-grid");
      return holder ? holder.api : null;
    },
    lastCsv: function (id) {
      var holder = instances.get(id || "te-grid");
      return holder ? holder.lastCsv || "" : "";
    }
  };
})(typeof globalThis !== "undefined" ? globalThis : window);
