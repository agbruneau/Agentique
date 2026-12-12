// =========================================================================
// VUE 1 : MindMap Thématique & Interrelations (Horizontale / Radiale)
// =========================================================================

function initMindMapView(ctx) {
  var idx = ctx.idx;
  var state = ctx.state;

  function byId(id) {
    return (ctx.dom && typeof ctx.dom.byId === "function")
      ? ctx.dom.byId(id)
      : document.getElementById(id);
  }

  function qsa(sel, root) {
    if (ctx.dom && typeof ctx.dom.qsa === "function") return ctx.dom.qsa(sel, root);
    var scope = root || document;
    return (scope && typeof scope.querySelectorAll === "function")
      ? Array.from(scope.querySelectorAll(sel))
      : [];
  }

  function showTip(ev, html) {
    if (ctx.ui && typeof ctx.ui.showTooltip === "function") ctx.ui.showTooltip(ev, html);
  }

  function hideTip() {
    if (ctx.ui && typeof ctx.ui.hideTooltip === "function") ctx.ui.hideTooltip();
  }

  function syncLegendVisibility() {
    if (typeof ctx.syncLegendUI === "function") {
      ctx.syncLegendUI();
      return;
    }
    var leg = byId("mm-legend");
    var tog = byId("mm-legend-toggle");
    var grid = byId("mm-legend-grid");
    var collapsed = Boolean(state.mmLegendCollapsed);
    if (leg) leg.classList.toggle("collapsed", collapsed);
    if (tog) tog.setAttribute("aria-expanded", collapsed ? "false" : "true");
    if (grid && grid.style) grid.style.display = collapsed ? "none" : "grid";
  }

  function getDashArray(dashPattern) {
    if (dashPattern === "dashed") return "6,4";
    if (dashPattern === "dotted") return "2,4";
    if (dashPattern === "dashdot") return "8,3,2,3";
    return null;
  }

  function renderLegend() {
    var legendGrid = byId("mm-legend-grid");
    if (!legendGrid) return;
    clearElement(legendGrid);

    var fRel = byId("f-rel");
    var activeRel = state.filters && state.filters.relationType ? state.filters.relationType : "";

    (idx.relationTypes || []).forEach(function (rt) {
      var color = getRelColor(rt.type_id);
      var isAct = Boolean(activeRel && activeRel === rt.type_id);
      var item = document.createElement("button");
      item.type = "button";
      item.className = "legend-item" + (isAct ? " active" : "");
      item.setAttribute("data-rel-filter", rt.type_id);
      item.setAttribute("aria-pressed", isAct ? "true" : "false");
      item.setAttribute("title", "Filtrer par : " + rt.label);

      var swatchSvg = createSvgEl("svg", {
        class: "legend-swatch-svg",
        viewBox: "0 0 20 8",
        width: "20",
        height: "8",
        style: { flexShrink: "0", display: "block" },
        "aria-hidden": "true"
      });
      var lineAttrs = {
        x1: "1",
        y1: "4",
        x2: "19",
        y2: "4",
        stroke: color,
        "stroke-width": "2.6",
        "stroke-linecap": "round"
      };
      var dash = getDashArray(rt.dash_pattern);
      if (dash) lineAttrs["stroke-dasharray"] = dash;
      swatchSvg.appendChild(createSvgEl("line", lineAttrs));

      var labelSpan = document.createElement("span");
      labelSpan.textContent = rt.label;

      item.appendChild(swatchSvg);
      item.appendChild(labelSpan);

      item.addEventListener("click", function () {
        var nextType = (state.filters.relationType === rt.type_id) ? "" : rt.type_id;
        state.filters.relationType = nextType;
        if (fRel) fRel.value = nextType;
        if (typeof ctx.applyFiltersAndRefresh === "function") {
          ctx.applyFiltersAndRefresh();
        } else {
          if (typeof ctx.syncFiltersToggleUI === "function") ctx.syncFiltersToggleUI();
          renderMindMap(false);
        }
        renderLegend();
      });

      legendGrid.appendChild(item);
    });

    syncLegendVisibility();
  }

  function syncMindMapHoverHighlight() {
    var svg = byId("mm-svg");
    if (!svg || typeof svg.querySelectorAll !== "function") return;
    var centerId = state.hoveredNodeId || (state.selectedKind === "theme" ? state.selectedId : null);

    svg.querySelectorAll("path.mm-edge").forEach(function (p) {
      var s = p.getAttribute("data-vis-src");
      var t = p.getAttribute("data-vis-tgt");
      var touches = Boolean(centerId && (s === centerId || t === centerId));
      p.classList.toggle("highlighted", touches);
      p.classList.toggle("soft-dimmed", Boolean(centerId && !touches));
    });

    svg.querySelectorAll("text.mm-edge-mult").forEach(function (b) {
      var s = b.getAttribute("data-vis-src");
      var t = b.getAttribute("data-vis-tgt");
      var touches = Boolean(centerId && (s === centerId || t === centerId));
      var keepFull = touches || b.getAttribute("data-always-full") === "1";
      b.classList.toggle("highlighted", keepFull);
    });
  }

  function toggleMindMapNode(nodeId, autoFit) {
    if (!nodeId) return;
    var kids = idx.childrenByParent[nodeId] || [];
    if (kids.length === 0) return;
    var expanding = !state.mmExpanded.has(nodeId);
    if (expanding) state.mmExpanded.add(nodeId);
    else state.mmExpanded.delete(nodeId);
    renderMindMap(Boolean(autoFit));
    if (typeof ctx.announceSr === "function") {
      var node = idx.nodeById[nodeId];
      var title = node ? node.title : nodeId;
      ctx.announceSr((expanding ? "Branche dépliée : " : "Branche repliée : ") + title);
    }
  }

  function setMindMapDepth(depthLevel) {
    var lvl = Math.max(1, Math.min(5, Number(depthLevel) || 2));
    if (typeof ctx.applyMindMapDepth === "function") {
      ctx.applyMindMapDepth(lvl);
    } else {
      var maxExpandDepth = lvl - 1;
      state.mmDepth = lvl;
      state.mmExpanded = new Set();
      idx.nodes.forEach(function (n) {
        if (n.depth < maxExpandDepth) state.mmExpanded.add(n.node_id);
      });
      qsa("[data-mm-depth]").forEach(function (b) {
        b.classList.toggle("active", Number(b.getAttribute("data-mm-depth")) === lvl);
      });
    }
    renderMindMap(true);
  }

  function setMindMapLayout(layoutMode) {
    var mode = layoutMode === "radial" ? "radial" : "horizontal";
    state.mmLayout = mode;
    qsa("[data-mm-layout]").forEach(function (b) {
      b.classList.toggle("active", b.getAttribute("data-mm-layout") === mode);
    });
    renderMindMap(true);
  }

  function expandLinkedTargets() {
    if (state.selectedKind !== "theme" || !state.selectedId) return;
    var seedThemes = collectDescendantThemeIds(idx, state.selectedId);
    var filt = (typeof ctx.getFilteredData === "function")
      ? ctx.getFilteredData()
      : filterNodesAndRelations(idx, state.filters);
    var allowedSet = filt.active ? filt.matchingNodeIds : null;

    var reveal = (typeof ctx.revealThemeNode === "function")
      ? ctx.revealThemeNode
      : function (nid) {
          var cur = idx.nodeById[nid];
          while (cur && cur.parent_id) {
            state.mmExpanded.add(cur.parent_id);
            cur = idx.nodeById[cur.parent_id];
          }
        };

    var revealedCount = 0;
    seedThemes.forEach(function (tid) {
      if (allowedSet && !allowedSet.has(tid)) return;
      reveal(tid);
      var rels = (idx.outRelations[tid] || []).concat(idx.inRelations[tid] || []);
      rels.forEach(function (r) {
        if (filt.active && state.filters.relationType && r.type !== state.filters.relationType) return;
        if (!allowedSet || (allowedSet.has(r.source) && allowedSet.has(r.target))) {
          reveal(r.source);
          reveal(r.target);
          revealedCount++;
        }
      });
    });

    renderMindMap(true);
    if (typeof ctx.announceSr === "function") {
      ctx.announceSr("Cibles liées dépliées (" + revealedCount + " lien(s) parcouru(s)).");
    }
  }

  function renderMindMap(autoFit) {
    var svg = byId("mm-svg");
    if (!svg || !idx.rootNode) return;

    if (typeof ctx.syncExpandLinkedBtn === "function") {
      ctx.syncExpandLinkedBtn();
    } else {
      var expBtn = byId("mm-expand-linked-btn");
      if (expBtn) expBtn.disabled = !(state.selectedKind === "theme" && state.selectedId);
    }

    var filtered = (typeof ctx.getFilteredData === "function")
      ? ctx.getFilteredData()
      : filterNodesAndRelations(idx, state.filters);
    if (typeof ctx.updateFilterStatus === "function") ctx.updateFilterStatus(filtered);

    var theme = getActiveTheme();
    var isDark = theme !== "light";
    var accentBright = isDark ? "#D6284F" : "#8F0F2B";
    var rootFill = isDark ? "#2E0C17" : "#FCE7ED";
    var rootStroke = accentBright;
    var badgeTextColor = isDark ? "#0A080C" : "#FFFFFF";

    var NODE_W = state.mmLayout === "radial" ? 186 : 238;
    var NODE_H = 44;
    var radialStep = Math.max(290, Math.min(480, state.mmExpanded.size * 18 + 250));
    var layoutRes = state.mmLayout === "radial"
      ? computeRadialTreeLayout(idx.rootNode.node_id, function (nid) { return idx.childrenByParent[nid] || []; }, state.mmExpanded, radialStep)
      : computeHorizontalTreeLayout(idx.rootNode.node_id, function (nid) { return idx.childrenByParent[nid] || []; }, state.mmExpanded, NODE_W, 92, 54);

    state.mmLastPositions = layoutRes.positions;
    var visibleSet = new Set(layoutRes.visibleIds);
    var bundles = state.mmShowEdges ? projectRelationsToVisible(filtered.relations, visibleSet, idx.nodeById) : [];

    var activeCenterId = state.hoveredNodeId || (state.selectedKind === "theme" ? state.selectedId : null);

    var statsEl = byId("mm-stats-pill") || byId("mm-stats");
    if (statsEl) {
      var nVis = layoutRes.visibleIds.length;
      var projCount = bundles.filter(function (b) { return b.projected; }).length;
      statsEl.textContent =
        nVis + (nVis <= 1 ? " nœud visible · " : " nœuds visibles · ") +
        bundles.length + (bundles.length <= 1 ? " lien (" : " liens (") +
        projCount + (projCount <= 1 ? " projeté)" : " projetés)");
    }

    // Nettoyage atomique SVG
    clearElement(svg);

    var defs = createSvgEl("defs");
    (idx.relationTypes || []).forEach(function (rt) {
      var relColor = getRelColor(rt.type_id);
      var marker = createSvgEl("marker", {
        id: "arrow-" + rt.type_id,
        viewBox: "0 0 10 10",
        refX: "9",
        refY: "5",
        markerWidth: "6",
        markerHeight: "6",
        orient: "auto-start-reverse"
      });
      marker.appendChild(createSvgEl("path", {
        d: "M 0 1 L 10 5 L 0 9 z",
        fill: relColor
      }));
      defs.appendChild(marker);
    });
    svg.appendChild(defs);

    var gRoot = createSvgEl("g", { class: "viewport-root" });
    svg.appendChild(gRoot);

    // 1. Branches structurelles de l'arbre
    var gBranches = createSvgEl("g", { class: "mm-branches-layer" });
    layoutRes.edges.forEach(function (e) {
      var p1 = layoutRes.positions[e.from];
      var p2 = layoutRes.positions[e.to];
      if (!p1 || !p2) return;
      var childNode = idx.nodeById[e.to];
      var branchColor = childNode && childNode.depth === 0
        ? accentBright
        : getNodeColor(childNode, idx);
      var dPath;
      if (state.mmLayout === "horizontal") {
        var x1 = p1.x + NODE_W / 2;
        var y1 = p1.y;
        var x2 = p2.x - NODE_W / 2;
        var y2 = p2.y;
        var mx = (x1 + x2) / 2;
        dPath = "M " + x1.toFixed(1) + " " + y1.toFixed(1) + " C " + mx.toFixed(1) + " " + y1.toFixed(1) + ", " + mx.toFixed(1) + " " + y2.toFixed(1) + ", " + x2.toFixed(1) + " " + y2.toFixed(1);
      } else {
        dPath = "M " + p1.x.toFixed(1) + " " + p1.y.toFixed(1) + " Q " + (p1.x * 0.5 + p2.x * 0.5).toFixed(1) + " " + (p1.y * 0.5 + p2.y * 0.5).toFixed(1) + ", " + p2.x.toFixed(1) + " " + p2.y.toFixed(1);
      }
      gBranches.appendChild(createSvgEl("path", {
        class: "mm-branch",
        stroke: branchColor,
        d: dPath
      }));
    });
    gRoot.appendChild(gBranches);

    // 2. Calque dynamique d'interrelations (courbes de Bézier + projection intelligente)
    var gEdges = createSvgEl("g", { class: "mm-edges-layer" });
    bundles.forEach(function (b, idxB) {
      var p1 = layoutRes.positions[b.visSource];
      var p2 = layoutRes.positions[b.visTarget];
      if (!p1 || !p2) return;
      var rt = idx.relTypeById[b.type] || { label: b.type, dash_pattern: "solid" };
      var relColor = getRelColor(b.type);
      var touchesActive = Boolean(activeCenterId && (b.visSource === activeCenterId || b.visTarget === activeCenterId));

      var cls = "mm-edge";
      if (touchesActive) cls += " highlighted";
      else if (activeCenterId) cls += " soft-dimmed";

      var dx = p2.x - p1.x;
      var dy = p2.y - p1.y;
      var dist = Math.sqrt(dx * dx + dy * dy) || 1;
      var bend = Math.min(180, Math.max(45, dist * 0.25)) + ((idxB % 3) - 1) * 18;
      var nx = -dy / dist;
      var ny = dx / dist;
      var cx = (p1.x + p2.x) / 2 + nx * bend;
      var cy = (p1.y + p2.y) / 2 + ny * bend;

      var edgeAttrs = {
        class: cls,
        "data-vis-src": b.visSource,
        "data-vis-tgt": b.visTarget,
        stroke: relColor,
        "marker-end": "url(#arrow-" + b.type + ")",
        d: "M " + p1.x.toFixed(1) + " " + p1.y.toFixed(1) + " Q " + cx.toFixed(1) + " " + cy.toFixed(1) + ", " + p2.x.toFixed(1) + " " + p2.y.toFixed(1)
      };
      var dash = getDashArray(rt.dash_pattern);
      if (dash) edgeAttrs["stroke-dasharray"] = dash;

      var path = createSvgEl("path", edgeAttrs);
      path.addEventListener("mouseenter", function (ev) {
        var n1 = idx.nodeById[b.visSource];
        var n2 = idx.nodeById[b.visTarget];
        var firstRel = b.relations[0];
        showTip(ev,
          '<strong style="color:' + escapeHtml(relColor) + ';">' + escapeHtml(rt.label) + " (" + b.relations.length + ")</strong><br/>" +
          prdInlineHtml(n1 ? n1.title : b.visSource) + " → " + prdInlineHtml(n2 ? n2.title : b.visTarget) +
          (b.projected ? '<br/><em>Projection sur ancêtre visible</em>' : "") +
          (firstRel ? '<br/><span style="color:var(--text-muted);">' + prdInlineHtml(truncate(firstRel.justification, 130)) + "</span>" : "")
        );
      });
      path.addEventListener("mouseleave", hideTip);
      path.addEventListener("click", function (ev) {
        if (ev && ev.stopPropagation) ev.stopPropagation();
        if (b.relations[0] && ctx.ui && typeof ctx.ui.selectRelation === "function") {
          ctx.ui.selectRelation(b.relations[0]);
        }
      });
      gEdges.appendChild(path);

      if (b.relations.length > 1) {
        var mx = 0.25 * p1.x + 0.5 * cx + 0.25 * p2.x;
        var my = 0.25 * p1.y + 0.5 * cy + 0.25 * p2.y;
        var alwaysFull = bundles.length <= 60;
        var badgeAttrs = {
          class: "mm-edge-mult" + ((touchesActive || alwaysFull) ? " highlighted" : ""),
          "data-vis-src": b.visSource,
          "data-vis-tgt": b.visTarget,
          x: mx.toFixed(1),
          y: my.toFixed(1),
          fill: relColor,
          "font-size": "10",
          "font-weight": "700",
          "text-anchor": "middle"
        };
        if (alwaysFull) badgeAttrs["data-always-full"] = "1";
        gEdges.appendChild(createSvgEl("text", badgeAttrs, "×" + b.relations.length));
      }
    });
    gRoot.appendChild(gEdges);

    // 3. Nœuds MindMap (hiérarchie visuelle depth 0 / 1 / 2–4)
    var gNodes = createSvgEl("g", { class: "mm-nodes-layer" });
    layoutRes.visibleIds.forEach(function (nid) {
      var n = idx.nodeById[nid];
      var pos = layoutRes.positions[nid];
      if (!n || !pos) return;

      var depth = n.depth != null ? n.depth : 2;
      var domainColor = depth === 0
        ? accentBright
        : (n.domain_id ? getDomainColor(n.domain_id) : getNodeColor(n, idx));
      var kids = idx.childrenByParent[nid] || [];
      var isExpanded = state.mmExpanded.has(nid);
      var hiddenDesc = !isExpanded ? (idx.descendantCount[nid] || kids.length) : 0;
      var isMatched = !filtered.active || filtered.visibleBranchIds.has(nid) || depth === 0;
      var isSelected = state.selectedKind === "theme" && state.selectedId === nid;

      var isMemoireNode = Boolean(depth > 0 && isMemoireWork(n));
      var cls = "mm-node";
      if (isSelected) cls += " selected";
      if (isMemoireNode) cls += " mm-node-memoire";
      if (filtered.active && filtered.matchingNodeIds.has(nid)) cls += " matched";
      if (filtered.active && !isMatched) cls += " dimmed";

      var g = createSvgEl("g", {
        class: cls,
        "data-node-id": nid,
        "data-depth": String(depth),
        "data-ouvrage": isMemoireNode ? "memoire" : "compendium",
        "data-filter-dim": (filtered.active && !isMatched) ? "1" : "0",
        role: "button",
        tabindex: "0",
        "aria-label": (isMemoireNode ? "[Mémoire] " : "") + (n.domain_id && depth === 1 ? n.domain_id + " · " : "") + n.title,
        transform: "translate(" + (pos.x - NODE_W / 2).toFixed(1) + "," + (pos.y - NODE_H / 2).toFixed(1) + ")"
      });

      var rectAttrs = {
        class: "mm-node-box",
        width: String(NODE_W),
        height: String(NODE_H),
        rx: "8",
        ry: "8",
        stroke: isSelected ? accentBright : (depth === 0 ? rootStroke : domainColor)
      };
      if (depth === 0) {
        rectAttrs.fill = rootFill;
        rectAttrs["stroke-width"] = isSelected ? "2.6" : "2";
      } else if (isSelected) {
        rectAttrs["stroke-width"] = "2.6";
      }
      g.appendChild(createSvgEl("rect", rectAttrs));

      // Barre gauche couleur domaine (5 px sur racine et domaines, 4 px sur niveaux 2-4)
      var barW = depth <= 1 ? "5" : "4";
      g.appendChild(createSvgEl("rect", {
        class: "mm-node-accent",
        x: "0",
        y: "0",
        width: barW,
        height: String(NODE_H),
        rx: "3",
        fill: depth === 0 ? accentBright : domainColor
      }));

      // Pastille ID domaine contrastée pour depth === 1 (D01..D12) ou repère cerise [M] pour Mémoire
      var titleX = 13;
      var maxTitleChars = state.mmLayout === "radial" ? 23 : 33;
      if (depth === 1 && n.domain_id) {
        var pillW = 30;
        g.appendChild(createSvgEl("rect", {
          class: "mm-domain-pill",
          x: "11",
          y: "7",
          width: String(pillW),
          height: "15",
          rx: "4",
          fill: domainColor
        }));
        g.appendChild(createSvgEl("text", {
          class: "mm-domain-pill-text",
          x: String(11 + pillW / 2),
          y: "14.8",
          fill: badgeTextColor,
          "font-size": "9",
          "font-weight": "700",
          "text-anchor": "middle",
          "dominant-baseline": "central"
        }, n.domain_id));
        titleX = 46;
        maxTitleChars = state.mmLayout === "radial" ? 18 : 27;
      } else if (isMemoireNode) {
        var memPillW = 24;
        g.appendChild(createSvgEl("rect", {
          class: "mm-memoire-pill",
          x: "10",
          y: "7",
          width: String(memPillW),
          height: "15",
          rx: "4",
          fill: rootFill,
          stroke: accentBright,
          "stroke-width": "1"
        }));
        g.appendChild(createSvgEl("text", {
          class: "mm-memoire-pill-text",
          x: String(10 + memPillW / 2),
          y: "14.8",
          fill: isDark ? "#FF7597" : "#8F0F2B",
          "font-size": "8.5",
          "font-weight": "700",
          "text-anchor": "middle",
          "dominant-baseline": "central"
        }, "[M]"));
        titleX = 38;
        maxTitleChars = state.mmLayout === "radial" ? 19 : 28;
      }

      g.appendChild(createSvgEl("text", {
        class: "mm-node-title",
        x: String(titleX),
        y: "19"
      }, truncate(n.title, maxTitleChars)));

      var nodeSecsMm = (Array.isArray(n.parts_present) && n.parts_present.length) ? n.parts_present : (n.tomes_present || []);
      var subInfo = n.node_kind === "theme"
        ? (nodeSecsMm.join(",") + " · " + (n.relation_degree || ((idx.outRelations[nid] || []).length + (idx.inRelations[nid] || []).length)) + " rel.")
        : ((kids.length > 0 ? kids.length + " branches · " : "") + (idx.descendantCount[nid] || 0) + " élém.");
      g.appendChild(createSvgEl("text", {
        class: "mm-node-sub",
        x: "13",
        y: "35"
      }, truncate(subInfo, state.mmLayout === "radial" ? 27 : 36)));

      // Pastille (+N) ou (−) cliquable et clavier-accessible
      if (kids.length > 0) {
        var labelTxt = isExpanded ? "−" : "+" + hiddenDesc;
        var pw = isExpanded ? 18 : Math.max(24, labelTxt.length * 7 + 8);
        var tx = NODE_W + 2;
        var ty = NODE_H / 2;

        var toggleG = createSvgEl("g", {
          class: "mm-toggle-btn",
          role: "button",
          tabindex: "0",
          "aria-expanded": isExpanded ? "true" : "false",
          "aria-label": (isExpanded ? "Replier " : "Déplier ") + n.title + " (" + hiddenDesc + ")"
        });
        toggleG.appendChild(createSvgEl("rect", {
          class: "mm-toggle-circle",
          x: String(tx - pw / 2 + 6),
          y: String(ty - 10),
          width: String(pw),
          height: "20",
          rx: "10"
        }));
        toggleG.appendChild(createSvgEl("text", {
          class: "mm-toggle-text",
          x: String(tx + 6),
          y: String(ty)
        }, labelTxt));

        toggleG.addEventListener("click", function (ev) {
          if (ev && ev.stopPropagation) ev.stopPropagation();
          toggleMindMapNode(nid, false);
        });
        toggleG.addEventListener("keydown", function (ev) {
          if (isImeComposing(ev)) return;
          if (ev.key === "Enter" || ev.key === " ") {
            if (ev.preventDefault) ev.preventDefault();
            if (ev.stopPropagation) ev.stopPropagation();
            toggleMindMapNode(nid, false);
          }
        });
        g.appendChild(toggleG);
      }

      g.addEventListener("click", function (ev) {
        if (ev && ev.stopPropagation) ev.stopPropagation();
        if (ctx.ui && typeof ctx.ui.selectThemeNode === "function") {
          ctx.ui.selectThemeNode(nid, false);
        }
      });
      g.addEventListener("keydown", function (ev) {
        if (isImeComposing(ev)) return;
        if (ev.key === "Enter" || ev.key === " ") {
          if (ev.preventDefault) ev.preventDefault();
          if (ev.stopPropagation) ev.stopPropagation();
          if (ctx.ui && typeof ctx.ui.selectThemeNode === "function") {
            ctx.ui.selectThemeNode(nid, false);
          }
        }
      });
      g.addEventListener("dblclick", function (ev) {
        if (ev && ev.stopPropagation) ev.stopPropagation();
        toggleMindMapNode(nid, false);
      });
      g.addEventListener("mouseenter", function (ev) {
        state.hoveredNodeId = nid;
        syncMindMapHoverHighlight();
        var hasMemOcc = Array.isArray(n.ouvrages_present) && n.ouvrages_present.indexOf("memoire") !== -1;
        var tipBadge = isMemoireNode
          ? '<span class="work-badge work-badge-memoire">Mémoire</span> '
          : (hasMemOcc && depth > 0 ? '<span class="work-badge work-badge-memoire">+ Mémoire</span> ' : "");
        showTip(ev, tipBadge + "<strong>" + prdInlineHtml(n.title) + "</strong><br/><span style='color:var(--text-muted);'>" + prdInlineHtml(truncate(n.summary, 150)) + "</span>");
      });
      g.addEventListener("mouseleave", function () {
        state.hoveredNodeId = null;
        syncMindMapHoverHighlight();
        hideTip();
      });

      gNodes.appendChild(g);
    });
    gRoot.appendChild(gNodes);

    if (autoFit) {
      if (ctx.ui && typeof ctx.ui.fitViewport === "function") ctx.ui.fitViewport("mm");
      state.mmHasFitted = true;
    } else if (ctx.ui && typeof ctx.ui.applyViewportTransform === "function") {
      ctx.ui.applyViewportTransform("mm");
    }
  }

  ctx.views.renderMindMap = renderMindMap;
  ctx.views.syncMindMapHoverHighlight = syncMindMapHoverHighlight;
  ctx.views.expandLinkedTargets = expandLinkedTargets;
  ctx.views.renderLegend = renderLegend;
  ctx.views.setMindMapDepth = setMindMapDepth;
  ctx.views.setMindMapLayout = setMindMapLayout;
  ctx.views.toggleMindMapNode = toggleMindMapNode;
}
