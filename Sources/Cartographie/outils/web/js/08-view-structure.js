// =========================================================================
// VUE 2 : MindMap Structurelle Intégrale (15 sections Compendium · H1–H6)
// =========================================================================

function initStructureView(ctx) {
  var idx = ctx.idx;
  var state = ctx.state;

  function byId(id) {
    return (ctx.dom && typeof ctx.dom.byId === "function")
      ? ctx.dom.byId(id)
      : document.getElementById(id);
  }

  function showTip(ev, html) {
    if (ctx.ui && typeof ctx.ui.showTooltip === "function") ctx.ui.showTooltip(ev, html);
  }

  function hideTip() {
    if (ctx.ui && typeof ctx.ui.hideTooltip === "function") ctx.ui.hideTooltip();
  }

  function isRead(compUnitId) {
    if (typeof ctx.isUnitRead === "function") return ctx.isUnitRead(compUnitId);
    return Boolean(compUnitId && state.readUnits && state.readUnits.has(compUnitId));
  }

  function syncReadProgressBar() {
    if (typeof ctx.updateReadProgressUI === "function") {
      ctx.updateReadProgressUI();
    }
    var prog = (typeof ctx.getReadProgress === "function")
      ? ctx.getReadProgress()
      : (function () {
          var total = idx.chapters ? idx.chapters.length : 42;
          var read = state.readUnits ? state.readUnits.size : 0;
          var pct = total > 0 ? Math.round((read / total) * 100) : 0;
          return { read: read, total: total, pct: pct };
        })();

    var progEl = byId("st-read-progress");
    if (progEl) {
      progEl.textContent = prog.read + " / " + prog.total + " lues";
    }

    var barEl = byId("st-read-bar");
    if (barEl) {
      var fill = (typeof barEl.querySelector === "function")
        ? barEl.querySelector(".read-progress-fill")
        : null;
      if (fill && fill.style) {
        fill.style.width = prog.pct + "%";
        fill.style.inlineSize = prog.pct + "%";
      } else if (barEl.style) {
        barEl.style.width = prog.pct + "%";
        barEl.style.inlineSize = prog.pct + "%";
      }
      if ("value" in barEl && "max" in barEl) {
        barEl.max = prog.total;
        barEl.value = prog.read;
      }
      barEl.setAttribute("aria-valuenow", String(prog.pct));
      barEl.setAttribute("aria-valuemin", "0");
      barEl.setAttribute("aria-valuemax", "100");
    }
  }

  function buildStructVirtualTree() {
    var nodesMap = Object.create(null);
    var childrenMap = Object.create(null);

    nodesMap["STRUCT_ROOT"] = {
      id: "STRUCT_ROOT",
      title: "Interopérabilité et Automatisation Agentique au sein des écosystèmes d'entreprise (15 sections · 42 unités)",
      sub: (idx.structFlat.length || 0) + " sections H1–H6",
      color: getStructNodeColor("root"),
      level: 0,
      kind: "root"
    };

    var filesToShow = state.stFileFilter
      ? idx.structFiles.filter(function (f) { return (f.section_id || f.tome_id) === state.stFileFilter; })
      : idx.structFiles;

    childrenMap["STRUCT_ROOT"] = filesToShow.map(function (f) {
      return "STRUCT_FILE_" + (f.section_id || f.tome_id);
    });

    filesToShow.forEach(function (f) {
      var sid = f.section_id || f.tome_id;
      var fid = "STRUCT_FILE_" + sid;
      nodesMap[fid] = {
        id: fid,
        title: sid + " · " + truncate(f.title || f.filename.replace(/\.md$/, ""), 36),
        sub: f.line_count + " l. · " + f.heading_count + " titres",
        color: getStructNodeColor("section"),
        level: 1,
        kind: "section",
        file: f.file,
        section_id: sid
      };
      childrenMap[fid] = (f.tree || []).map(function (u) { return u.unit_id; });
    });

    idx.structFlat.forEach(function (u) {
      var kind = u.kind || "other";
      nodesMap[u.unit_id] = {
        id: u.unit_id,
        title: u.title,
        sub: "H" + u.level + " · L" + u.line_start + "–L" + u.line_end + " (" + (u.word_count || 0) + " m.)",
        color: getStructNodeColor(kind),
        level: u.level,
        kind: kind,
        unit: u
      };
      childrenMap[u.unit_id] = (u.children || []).map(function (c) { return c.unit_id; });
    });

    return { nodesMap: nodesMap, childrenMap: childrenMap };
  }

  function toggleStructNode(nodeId, autoFit) {
    if (!nodeId) return;
    if (state.stExpanded.has(nodeId)) state.stExpanded.delete(nodeId);
    else state.stExpanded.add(nodeId);
    renderStructureView(Boolean(autoFit));
  }

  function focusStructureUnit(unitId, centerCanvas) {
    if (!unitId) return;
    if (idx.structUnitById && idx.structUnitById[unitId]) {
      if (typeof ctx.isDrawerViewport === "function" && ctx.isDrawerViewport()) {
        state.stShowList = false;
      }
      if (ctx.ui && typeof ctx.ui.selectStructUnit === "function") {
        ctx.ui.selectStructUnit(unitId, centerCanvas !== false);
      } else if (ctx.ui && typeof ctx.ui.selectStructureNode === "function") {
        ctx.ui.selectStructureNode(unitId, centerCanvas !== false);
      }
      return;
    }
    toggleStructNode(unitId, false);
  }

  function renderStructListPane(vTree) {
    var tree = vTree || buildStructVirtualTree();
    var sidebar = byId("st-sidebar");
    var pane = byId("st-list-pane");
    var stBtn = byId("st-toggle-list-btn");
    if (stBtn) {
      stBtn.classList.toggle("active", Boolean(state.stShowList));
      stBtn.setAttribute("aria-expanded", state.stShowList ? "true" : "false");
    }
    if (sidebar) sidebar.classList.toggle("hidden", !state.stShowList);
    if (pane) pane.classList.toggle("hidden", !state.stShowList);
    if (typeof ctx.syncDrawerBackdrops === "function") ctx.syncDrawerBackdrops();

    syncReadProgressBar();
    if (!state.stShowList || !pane) return;

    var fq = normalizeText(state.stTreeFilter || "").trim();
    var rf = state.stReadFilter || "all";
    var visibleFiltered = null;
    if (fq || rf !== "all") {
      visibleFiltered = new Set();
      function collectMatched(id) {
        var item = tree.nodesMap[id];
        if (!item) return false;
        var hay = item.title + " " + item.sub + " " + (item.unit && Array.isArray(item.unit.identifiers) ? item.unit.identifiers.join(" ") : "");
        var textHit = !fq || normalizeText(hay).indexOf(fq) !== -1;
        var cid = item.unit ? item.unit.compendium_unit_id : null;
        var readHit = rf === "all" || (cid && ((rf === "read" && isRead(cid)) || (rf === "unread" && !isRead(cid))));
        var selfHit = textHit && readHit;
        var kids = tree.childrenMap[id] || [];
        var childHit = false;
        for (var i = 0; i < kids.length; i++) {
          if (collectMatched(kids[i])) childHit = true;
        }
        if (selfHit || childHit) {
          visibleFiltered.add(id);
          return true;
        }
        return false;
      }
      collectMatched("STRUCT_ROOT");
    }

    var rows = [];
    function walk(id, depth) {
      if (visibleFiltered && !visibleFiltered.has(id)) return;
      var item = tree.nodesMap[id];
      if (!item) return;
      var kids = tree.childrenMap[id] || [];
      var isExp = (fq || rf !== "all") ? true : state.stExpanded.has(id);
      var isSel = state.selectedKind === "structure" && state.selectedId === id;
      var indent = depth * 12;
      var themesCount = item.unit ? (idx.themesByStructUnit[item.unit.unit_id] || []).length : 0;
      var stLevel = item.unit ? item.unit.level : (item.level != null ? item.level : depth);
      var stPg = item.unit && item.unit.pdf_page_start
        ? ("p. " + item.unit.pdf_page_start + (item.unit.pdf_page_end && item.unit.pdf_page_end !== item.unit.pdf_page_start ? "–" + item.unit.pdf_page_end : ""))
        : "";
      var stCid = item.unit ? item.unit.compendium_unit_id : null;
      var isUnitHead = Boolean(item.unit && (item.unit.kind === "chapter" || item.unit.kind === "liminaire" || item.unit.kind === "annex"));
      var unitIsRead = Boolean(isUnitHead && stCid && isRead(stCid));

      // Badge typographique H1–H6 / SEC / DOC
      var lvlTag = item.unit && item.unit.level ? ("H" + item.unit.level) : (item.kind === "section" ? "SEC" : "DOC");
      var lvlBadge = '<span class="st-level-badge h-badge mono" data-level="' + escapeHtml(lvlTag) + '">' + escapeHtml(lvlTag) + '</span>';

      // Bouton rapide lu / non-lu pour les 42 unités principales
      var readControl = "";
      if (isUnitHead && stCid) {
        readControl =
          '<button type="button" class="unit-read-pill' + (unitIsRead ? " is-read" : " is-unread") + '" data-st-toggle-read="' + escapeHtml(stCid) + '" aria-pressed="' + (unitIsRead ? "true" : "false") + '" title="' + (unitIsRead ? "Marquer comme non lue" : "Marquer comme lue") + '">' +
            (unitIsRead ? "✓ Lu" : "○ À lire") +
          '</button>';
      }

      // Accès direct PDF / MD propres pour chaque unité structurelle
      var quickLinks = "";
      if (item.unit) {
        var mdHref = item.unit.file ? corpusHref(item.unit.file, item.unit.line_start) : "";
        var pdfHref = item.unit.pdf_page_start ? compendiumPdfHref(item.unit.pdf_page_start) : "";
        var linkParts = [];
        if (pdfHref && isSafeRelativeHref(pdfHref)) {
          linkParts.push('<a class="chip-link mono" data-st-ext-link="1" href="' + escapeHtml(pdfHref) + '" target="_blank" rel="noopener" title="Ouvrir le Compendium PDF à la page ' + escapeHtml(item.unit.pdf_page_start) + '">PDF</a>');
        }
        if (mdHref && isSafeRelativeHref(mdHref)) {
          linkParts.push('<a class="chip-link mono" data-st-ext-link="1" href="' + escapeHtml(mdHref) + '" target="_blank" rel="noopener" title="Ouvrir le Compendium Markdown à la ligne ' + escapeHtml(item.unit.line_start || 1) + '">MD</a>');
        }
        if (linkParts.length) {
          quickLinks = '<span class="struct-quick-links">' + linkParts.join("") + '</span>';
        }
      }

      rows.push(
        '<div class="struct-tree-row' + (isSel ? " selected" : "") + (unitIsRead ? " is-read" : "") + '" role="button" tabindex="0" data-st-id="' + escapeHtml(id) + '" data-st-level="' + escapeHtml(stLevel) + '" style="padding-left:' + (6 + indent) + 'px;">' +
          (kids.length > 0
            ? '<button type="button" class="struct-expander" data-st-toggle="' + escapeHtml(id) + '" aria-expanded="' + (isExp ? "true" : "false") + '" aria-label="' + (isExp ? "Replier " : "Déplier ") + escapeHtml(item.title) + '">' + (isExp ? "−" : "+") + '</button>'
            : '<span style="width:18px;display:inline-block;flex-shrink:0;" aria-hidden="true"></span>') +
          '<div style="flex:1;min-width:0;">' +
            '<div class="struct-row-title" style="word-break:break-word;">' + lvlBadge + ' ' + prdInlineHtml(item.title) + ' ' + readControl + '</div>' +
            '<div class="struct-row-meta">' +
              (stPg ? '<span class="mono">' + escapeHtml(stPg) + '</span>' : '') +
              '<span class="mono">' + escapeHtml(item.sub) + '</span>' +
              (themesCount > 0 ? '<span style="color:var(--accent-text);font-weight:600;">' + themesCount + ' thème(s)</span>' : '') +
              quickLinks +
            '</div>' +
          '</div>' +
        '</div>'
      );

      if (isExp && rows.length < 1800) {
        for (var i = 0; i < kids.length; i++) walk(kids[i], depth + 1);
      }
    }
    walk("STRUCT_ROOT", 0);

    pane.innerHTML = rows.length
      ? rows.join("")
      : '<div class="empty-state">Aucun titre H1–H6 ne correspond aux filtres actifs.</div>';

    if (typeof ctx.bindKeyboardActivation === "function") ctx.bindKeyboardActivation(pane);

    if (typeof pane.querySelector === "function") {
      var selRowEl = pane.querySelector(".struct-tree-row.selected");
      if (selRowEl && typeof selRowEl.scrollIntoView === "function") {
        selRowEl.scrollIntoView({ block: "nearest" });
      }
    }

    if (typeof pane.querySelectorAll === "function") {
      pane.querySelectorAll("[data-st-toggle]").forEach(function (btn) {
        btn.addEventListener("click", function (ev) {
          if (ev && ev.stopPropagation) ev.stopPropagation();
          toggleStructNode(btn.getAttribute("data-st-toggle"), false);
        });
      });

      pane.querySelectorAll("[data-st-toggle-read]").forEach(function (btn) {
        btn.addEventListener("click", function (ev) {
          if (ev && ev.stopPropagation) ev.stopPropagation();
          var cid = btn.getAttribute("data-st-toggle-read");
          if (cid && typeof ctx.toggleUnitRead === "function") {
            ctx.toggleUnitRead(cid);
          }
        });
      });

      pane.querySelectorAll("[data-st-ext-link]").forEach(function (lnk) {
        lnk.addEventListener("click", function (ev) {
          if (ev && ev.stopPropagation) ev.stopPropagation();
        });
      });

      pane.querySelectorAll("[data-st-id]").forEach(function (row) {
        row.addEventListener("click", function () {
          var sid = row.getAttribute("data-st-id");
          focusStructureUnit(sid, true);
        });
      });
    }
  }

  function renderStructureView(autoFit) {
    var filtered = (typeof ctx.getFilteredData === "function")
      ? ctx.getFilteredData()
      : filterNodesAndRelations(idx, state.filters);
    if (typeof ctx.updateFilterStatus === "function") ctx.updateFilterStatus(filtered);

    var vTree = buildStructVirtualTree();
    renderStructListPane(vTree);

    var svg = byId("st-svg");
    if (!svg) return;

    var theme = getActiveTheme();
    var isDark = theme !== "light";
    var accentBright = isDark ? "#D6284F" : "#8F0F2B";
    var rootFill = isDark ? "#2E0C17" : "#FCE7ED";

    var NODE_W = 240;
    var NODE_H = 44;
    var layoutRes = computeHorizontalTreeLayout(
      "STRUCT_ROOT",
      function (nid) { return vTree.childrenMap[nid] || []; },
      state.stExpanded,
      NODE_W,
      84,
      56
    );
    state.stLastPositions = layoutRes.positions;

    var statsEl = byId("st-stats-pill") || byId("st-stats");
    if (statsEl) {
      statsEl.textContent =
        layoutRes.visibleIds.length + " nœuds affichés / " + idx.structFlat.length + " titres H1–H6";
    }

    clearElement(svg);
    var gRoot = createSvgEl("g", { class: "viewport-root" });
    svg.appendChild(gRoot);

    layoutRes.edges.forEach(function (e) {
      var p1 = layoutRes.positions[e.from];
      var p2 = layoutRes.positions[e.to];
      if (!p1 || !p2) return;
      var item = vTree.nodesMap[e.to];
      var x1 = p1.x + NODE_W / 2;
      var x2 = p2.x - NODE_W / 2;
      var mx = (x1 + x2) / 2;
      gRoot.appendChild(createSvgEl("path", {
        class: "mm-branch",
        stroke: item ? item.color : getStructNodeColor("other"),
        d: "M " + x1.toFixed(1) + " " + p1.y.toFixed(1) + " C " + mx.toFixed(1) + " " + p1.y.toFixed(1) + ", " + mx.toFixed(1) + " " + p2.y.toFixed(1) + ", " + x2.toFixed(1) + " " + p2.y.toFixed(1)
      }));
    });

    layoutRes.visibleIds.forEach(function (nid) {
      var item = vTree.nodesMap[nid];
      var pos = layoutRes.positions[nid];
      if (!item || !pos) return;
      var kids = vTree.childrenMap[nid] || [];
      var isExp = state.stExpanded.has(nid);
      var isSel = state.selectedKind === "structure" && state.selectedId === nid;
      var depth = item.kind === "root" ? 0 : (item.kind === "section" ? 1 : (item.level != null ? item.level : 2));
      var cid = item.unit ? item.unit.compendium_unit_id : null;
      var unitIsRead = Boolean(cid && isRead(cid) && (item.kind === "chapter" || item.kind === "liminaire" || item.kind === "annex"));

      var g = createSvgEl("g", {
        class: "mm-node" + (isSel ? " selected" : "") + (unitIsRead ? " is-read" : ""),
        "data-depth": String(depth),
        "data-kind": item.kind || "other",
        role: "button",
        tabindex: "0",
        "aria-label": item.title,
        transform: "translate(" + (pos.x - NODE_W / 2).toFixed(1) + "," + (pos.y - NODE_H / 2).toFixed(1) + ")"
      });

      var rectAttrs = {
        class: "mm-node-box",
        width: String(NODE_W),
        height: String(NODE_H),
        rx: "8",
        ry: "8",
        stroke: isSel ? accentBright : (depth === 0 ? accentBright : item.color)
      };
      if (depth === 0) {
        rectAttrs.fill = rootFill;
        rectAttrs["stroke-width"] = isSel ? "2.6" : "2";
      } else if (isSel) {
        rectAttrs["stroke-width"] = "2.6";
      }
      g.appendChild(createSvgEl("rect", rectAttrs));

      // Barre gauche couleur kind/section
      g.appendChild(createSvgEl("rect", {
        class: "mm-node-accent",
        x: "0",
        y: "0",
        width: depth <= 1 ? "5" : "4",
        height: String(NODE_H),
        rx: "3",
        fill: depth === 0 ? accentBright : item.color
      }));

      var prefix = unitIsRead ? "✓ " : "";
      g.appendChild(createSvgEl("text", {
        class: "mm-node-title",
        x: "12",
        y: "18"
      }, truncate(prefix + item.title, 31)));

      g.appendChild(createSvgEl("text", {
        class: "mm-node-sub",
        x: "12",
        y: "34"
      }, truncate(item.sub, 35)));

      if (kids.length > 0) {
        var labelTxt = isExp ? "−" : "+" + kids.length;
        var pw = isExp ? 18 : Math.max(24, labelTxt.length * 7 + 8);
        var tg = createSvgEl("g", {
          class: "mm-toggle-btn",
          role: "button",
          tabindex: "0",
          "aria-expanded": isExp ? "true" : "false",
          "aria-label": (isExp ? "Replier " : "Déplier ") + item.title
        });
        tg.appendChild(createSvgEl("rect", {
          class: "mm-toggle-circle",
          x: String(NODE_W - pw / 2 + 8),
          y: String(NODE_H / 2 - 10),
          width: String(pw),
          height: "20",
          rx: "10"
        }));
        tg.appendChild(createSvgEl("text", {
          class: "mm-toggle-text",
          x: String(NODE_W + 8),
          y: String(NODE_H / 2)
        }, labelTxt));
        tg.addEventListener("click", function (ev) {
          if (ev && ev.stopPropagation) ev.stopPropagation();
          toggleStructNode(nid, false);
        });
        tg.addEventListener("keydown", function (ev) {
          if (isImeComposing(ev)) return;
          if (ev.key === "Enter" || ev.key === " ") {
            if (ev.preventDefault) ev.preventDefault();
            if (ev.stopPropagation) ev.stopPropagation();
            toggleStructNode(nid, false);
          }
        });
        g.appendChild(tg);
      }

      g.addEventListener("click", function (ev) {
        if (ev && ev.stopPropagation) ev.stopPropagation();
        if (item.unit) {
          if (ctx.ui && typeof ctx.ui.selectStructUnit === "function") {
            ctx.ui.selectStructUnit(item.unit.unit_id, false);
          } else if (ctx.ui && typeof ctx.ui.selectStructureNode === "function") {
            ctx.ui.selectStructureNode(item.unit.unit_id, false);
          }
        } else {
          toggleStructNode(nid, false);
        }
      });
      g.addEventListener("keydown", function (ev) {
        if (isImeComposing(ev)) return;
        if (ev.key === "Enter" || ev.key === " ") {
          if (ev.preventDefault) ev.preventDefault();
          if (ev.stopPropagation) ev.stopPropagation();
          if (item.unit && ctx.ui && typeof ctx.ui.selectStructUnit === "function") {
            ctx.ui.selectStructUnit(item.unit.unit_id, false);
          } else {
            toggleStructNode(nid, false);
          }
        }
      });
      g.addEventListener("mouseenter", function (ev) {
        var pgNote = item.unit && item.unit.pdf_page_start ? (" · p. " + item.unit.pdf_page_start) : "";
        var readNote = unitIsRead ? " · ✓ Lue" : "";
        showTip(ev, "<strong>" + prdInlineHtml(item.title) + "</strong><br/><span style='color:var(--text-muted);'>" + escapeHtml(item.sub + pgNote + readNote) + "</span>");
      });
      g.addEventListener("mouseleave", hideTip);

      gRoot.appendChild(g);
    });

    if (autoFit) {
      if (ctx.ui && typeof ctx.ui.fitViewport === "function") ctx.ui.fitViewport("st");
    } else if (ctx.ui && typeof ctx.ui.applyViewportTransform === "function") {
      ctx.ui.applyViewportTransform("st");
    }
  }

  ctx.views.buildStructVirtualTree = buildStructVirtualTree;
  ctx.views.renderStructListPane = renderStructListPane;
  ctx.views.renderStructureList = renderStructListPane;
  ctx.views.renderStructureView = renderStructureView;
  ctx.views.focusStructureUnit = focusStructureUnit;
  ctx.views.toggleStructNode = toggleStructNode;
}
