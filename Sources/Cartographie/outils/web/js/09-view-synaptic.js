// =========================================================================
// VUE 3 : Graphe Synaptique & Plus Court Chemin A -> B
// =========================================================================

function initSynapticView(ctx) {
  var idx = ctx.idx;
  var state = ctx.state;
  var activeForceRunId = 0;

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

  function populatePathSelects() {
    var pStart = byId("path-start");
    var pEnd = byId("path-end");
    if (!pStart || !pEnd) return;

    var prevStart = state.pathStart || pStart.value || "";
    var prevEnd = state.pathEnd || pEnd.value || "";

    clearElement(pStart);
    clearElement(pEnd);

    var optStartEmpty = document.createElement("option");
    optStartEmpty.value = "";
    optStartEmpty.textContent = "Thème A (départ)…";
    pStart.appendChild(optStartEmpty);

    var optEndEmpty = document.createElement("option");
    optEndEmpty.value = "";
    optEndEmpty.textContent = "Thème B (arrivée)…";
    pEnd.appendChild(optEndEmpty);

    var themes = idx.nodes
      .filter(function (n) { return n.node_kind === "theme"; })
      .toSorted(function (a, b) { return (a.title || "").localeCompare(b.title || ""); });

    themes.forEach(function (n) {
      var memPrefix = isMemoireWork(n) ? "[M] " : "";
      var label = memPrefix + (n.domain_id || "") + " · " + truncate(n.title, 42);
      var o1 = document.createElement("option");
      o1.value = n.node_id;
      o1.textContent = label;
      pStart.appendChild(o1);

      var o2 = document.createElement("option");
      o2.value = n.node_id;
      o2.textContent = label;
      pEnd.appendChild(o2);
    });

    if (prevStart) pStart.value = prevStart;
    if (prevEnd) pEnd.value = prevEnd;
  }

  function appendCircularSectorRing(gRoot, themeNodes, domainOrderMap) {
    if (state.syLayout !== "circular" || themeNodes.length < 3) return;

    var radiusSum = 0;
    var radiusCount = 0;
    var sectorsByDom = Object.create(null);

    themeNodes.forEach(function (n) {
      var pos = state.syPositions[n.node_id];
      if (!pos || !n.domain_id) return;
      var r = Math.sqrt(pos.x * pos.x + pos.y * pos.y);
      if (r < 20) return;
      radiusSum += r;
      radiusCount++;
      var ang = Math.atan2(pos.y, pos.x);
      if (ang < -Math.PI / 2 - 1e-6) ang += 2 * Math.PI;
      var entry = sectorsByDom[n.domain_id];
      if (!entry) {
        sectorsByDom[n.domain_id] = {
          domainId: n.domain_id,
          minAng: ang,
          maxAng: ang,
          count: 1
        };
      } else {
        if (ang < entry.minAng) entry.minAng = ang;
        if (ang > entry.maxAng) entry.maxAng = ang;
        entry.count++;
      }
    });

    if (radiusCount === 0) return;
    var ringRadius = radiusSum / radiusCount;
    var arcRadius = ringRadius + 46;
    var labelRadius = arcRadius + 32;
    var labelFontSize = ringRadius > 600 ? "28" : (ringRadius > 420 ? "22" : "16");

    var sectorList = Object.keys(sectorsByDom)
      .map(function (k) { return sectorsByDom[k]; })
      .toSorted(function (a, b) {
        return (domainOrderMap[a.domainId] || 99) - (domainOrderMap[b.domainId] || 99);
      });

    sectorList.forEach(function (sec) {
      var domColor = getDomainColor(sec.domainId);
      var domObj = idx.domainById ? idx.domainById[sec.domainId] : null;
      var domTitle = domObj ? domObj.title : sec.domainId;

      var span = sec.maxAng - sec.minAng;
      var startAng;
      var endAng;
      if (span < 0.04) {
        var midSingle = (sec.minAng + sec.maxAng) / 2;
        startAng = midSingle - 0.045;
        endAng = midSingle + 0.045;
      } else {
        var pad = Math.min(0.022, span * 0.12);
        startAng = sec.minAng - 0.008 + pad;
        endAng = sec.maxAng + 0.008 - pad;
        if (endAng <= startAng) {
          startAng = sec.minAng;
          endAng = sec.maxAng;
        }
      }

      var sweep = endAng - startAng;
      var largeArc = sweep > Math.PI ? 1 : 0;
      var x1 = Math.cos(startAng) * arcRadius;
      var y1 = Math.sin(startAng) * arcRadius;
      var x2 = Math.cos(endAng) * arcRadius;
      var y2 = Math.sin(endAng) * arcRadius;

      var arcStrokeW = ringRadius > 600 ? "7" : "5";
      var arcPath = createSvgEl("path", {
        class: "sy-sector-arc",
        "data-domain-id": sec.domainId,
        d: "M " + x1.toFixed(1) + " " + y1.toFixed(1) + " A " + arcRadius.toFixed(1) + " " + arcRadius.toFixed(1) + " 0 " + largeArc + " 1 " + x2.toFixed(1) + " " + y2.toFixed(1),
        fill: "none",
        stroke: domColor,
        "stroke-width": arcStrokeW,
        "stroke-linecap": "round",
        opacity: "0.85",
        style: {
          strokeWidth: arcStrokeW + "px",
          pointerEvents: "stroke",
          cursor: "pointer"
        }
      });
      arcPath.addEventListener("mouseenter", function (ev) {
        showTip(ev,
          '<strong style="color:' + escapeHtml(domColor) + ';">' + escapeHtml(sec.domainId) + " · " + prdInlineHtml(domTitle) + "</strong><br/>" +
          '<span style="color:var(--text-muted);">' + sec.count + (sec.count <= 1 ? " thème visible" : " thèmes visibles") + "</span>"
        );
      });
      arcPath.addEventListener("mouseleave", hideTip);
      arcPath.addEventListener("click", function (ev) {
        if (ev && ev.stopPropagation) ev.stopPropagation();
        var domNodeId = "DOM_" + sec.domainId;
        if (idx.nodeById[domNodeId] && ctx.ui && typeof ctx.ui.selectThemeNode === "function") {
          ctx.ui.selectThemeNode(domNodeId, false);
        }
      });
      gRoot.appendChild(arcPath);

      var midAng = (startAng + endAng) / 2;
      var lx = Math.cos(midAng) * labelRadius;
      var ly = Math.sin(midAng) * labelRadius;
      var cosM = Math.cos(midAng);
      var anchor = Math.abs(cosM) < 0.22 ? "middle" : (cosM > 0 ? "start" : "end");
      var arcPixelLen = sweep * arcRadius;
      var lblText = (arcPixelLen > 240 && domObj && domObj.title)
        ? (sec.domainId + " · " + truncate(domObj.title, 18))
        : sec.domainId;

      var lbl = createSvgEl("text", {
        class: "sy-sector-label",
        "data-domain-id": sec.domainId,
        x: lx.toFixed(1),
        y: (ly + (Math.sin(midAng) > 0.7 ? 10 : 4)).toFixed(1),
        fill: domColor,
        "font-size": labelFontSize,
        "font-weight": "700",
        "text-anchor": anchor,
        style: {
          fontSize: labelFontSize + "px",
          textAnchor: anchor,
          strokeWidth: ringRadius > 600 ? "6px" : "4px",
          pointerEvents: "auto",
          cursor: "pointer"
        }
      }, lblText);
      lbl.addEventListener("mouseenter", function (ev) {
        showTip(ev,
          '<strong style="color:' + escapeHtml(domColor) + ';">' + escapeHtml(sec.domainId) + " · " + prdInlineHtml(domTitle) + "</strong><br/>" +
          '<span style="color:var(--text-muted);">' + sec.count + (sec.count <= 1 ? " thème visible" : " thèmes visibles") + "</span>"
        );
      });
      lbl.addEventListener("mouseleave", hideTip);
      lbl.addEventListener("click", function (ev) {
        if (ev && ev.stopPropagation) ev.stopPropagation();
        var domNodeId = "DOM_" + sec.domainId;
        if (idx.nodeById[domNodeId] && ctx.ui && typeof ctx.ui.selectThemeNode === "function") {
          ctx.ui.selectThemeNode(domNodeId, false);
        }
      });
      gRoot.appendChild(lbl);
    });
  }

  function renderSynapticElements(svg, themeNodes, visibleRels, seedSet, domainOrderMap, fitNow) {
    var theme = getActiveTheme();
    var isDark = theme !== "light";
    var nodeRingStroke = isDark ? "#0A080C" : "#FFFFFF";
    var pathGold = "#FBBF24";
    var pathGoldGlow = isDark ? "rgba(251, 191, 36, 0.36)" : "rgba(217, 119, 6, 0.34)";
    var selCherry = isDark ? "#D6284F" : "#8F0F2B";

    var pathNodeSet = new Set(state.activePath && state.activePath.found ? state.activePath.nodes : []);
    var pathRelSet = new Set(state.activePath && state.activePath.found ? state.activePath.edges.map(function (e) { return e.relation_id; }) : []);
    var pathHopByRelId = Object.create(null);
    if (state.activePath && state.activePath.found && Array.isArray(state.activePath.hops)) {
      state.activePath.hops.forEach(function (h) {
        if (h.relation && h.relation.relation_id) {
          pathHopByRelId[h.relation.relation_id] = h;
        }
      });
    }

    var statsEl = byId("sy-stats-pill") || byId("sy-stats");
    if (statsEl) {
      statsEl.textContent =
        themeNodes.length + (themeNodes.length <= 1 ? " thème · " : " thèmes · ") +
        visibleRels.length + (visibleRels.length <= 1 ? " arête" : " arêtes");
    }

    clearElement(svg);

    // IMPORTANT : gRoot DOIT rester svg.children[0] (vérifié par test_cartographie.py)
    var gRoot = createSvgEl("g", { class: "viewport-root" });
    svg.appendChild(gRoot);

    // <defs> placé APRÈS gRoot pour que svg.children[0] soit toujours gRoot
    if (pathRelSet.size > 0) {
      var defs = createSvgEl("defs");
      var marker = createSvgEl("marker", {
        id: "sy-path-arrow",
        viewBox: "0 0 10 10",
        refX: "8.5",
        refY: "5",
        markerWidth: "5.5",
        markerHeight: "5.5",
        orient: "auto"
      });
      marker.appendChild(createSvgEl("path", {
        d: "M 0 1 L 10 5 L 0 9 z",
        fill: pathGold
      }));
      defs.appendChild(marker);
      svg.appendChild(defs);
    }

    // 1. Anneau périphérique des 12 secteurs D01–D12 en mode circulaire
    appendCircularSectorRing(gRoot, themeNodes, domainOrderMap);

    // 2. Arêtes (normales d'abord, puis chemin A->B par-dessus)
    var restOp = (visibleRels.length > 140 && pathRelSet.size === 0) ? "0.15" : "0.28";
    var syLines = [];
    var pathRels = [];

    visibleRels.forEach(function (r) {
      if (pathRelSet.has(r.relation_id)) {
        pathRels.push(r);
        return;
      }
      var p1 = state.syPositions[r.source];
      var p2 = state.syPositions[r.target];
      if (!p1 || !p2) return;
      var rt = idx.relTypeById[r.type] || { label: r.type };
      var relColor = getRelColor(r.type);
      var touchesSel = seedSet.size > 0 && (seedSet.has(r.source) || seedSet.has(r.target));

      var baseW = touchesSel ? "2.4" : "1.1";
      var op = pathRelSet.size > 0 ? "0.09" : (touchesSel ? "0.9" : restOp);
      var line = createSvgEl("line", {
        x1: p1.x.toFixed(1),
        y1: p1.y.toFixed(1),
        x2: p2.x.toFixed(1),
        y2: p2.y.toFixed(1),
        "data-src": r.source,
        "data-tgt": r.target,
        "data-is-path": "0",
        stroke: relColor,
        "stroke-width": baseW,
        opacity: op,
        "data-base-op": op,
        "data-base-w": baseW
      });
      if (line.style) line.style.cursor = "pointer";
      line.addEventListener("click", function (ev) {
        if (ev && ev.stopPropagation) ev.stopPropagation();
        if (ctx.ui && typeof ctx.ui.selectRelation === "function") ctx.ui.selectRelation(r);
      });
      line.addEventListener("mouseenter", function (ev) {
        showTip(ev,
          '<strong style="color:' + escapeHtml(relColor) + ';">' + escapeHtml(rt.label) + "</strong><br/>" +
          prdInlineHtml(r.label) + '<br/><span style="color:var(--text-muted);">' + prdInlineHtml(truncate(r.justification, 120)) + "</span>"
        );
      });
      line.addEventListener("mouseleave", hideTip);
      syLines.push(line);
      gRoot.appendChild(line);
    });

    // Arêtes du chemin plus court A->B en ambre/or lumineux #FBBF24 avec halo doux + flèche nette
    pathRels.forEach(function (r) {
      var hop = pathHopByRelId[r.relation_id];
      var fromId = hop ? hop.from : r.source;
      var toId = hop ? hop.to : r.target;
      var p1 = state.syPositions[fromId];
      var p2 = state.syPositions[toId];
      if (!p1 || !p2) return;
      var rt = idx.relTypeById[r.type] || { label: r.type };

      // Raccourcit légèrement l'arrivée pour que la flèche repose nettement sur le bord du nœud cible
      var dx = p2.x - p1.x;
      var dy = p2.y - p1.y;
      var dist = Math.sqrt(dx * dx + dy * dy) || 1;
      var trim = Math.min(18, dist * 0.25);
      var ex = p2.x - (dx / dist) * trim;
      var ey = p2.y - (dy / dist) * trim;

      var halo = createSvgEl("line", {
        class: "sy-path-halo",
        x1: p1.x.toFixed(1),
        y1: p1.y.toFixed(1),
        x2: ex.toFixed(1),
        y2: ey.toFixed(1),
        stroke: pathGoldGlow,
        "stroke-width": "11",
        "stroke-linecap": "round",
        "pointer-events": "none"
      });
      gRoot.appendChild(halo);

      var line = createSvgEl("line", {
        class: "sy-edge-path sy-path-edge",
        x1: p1.x.toFixed(1),
        y1: p1.y.toFixed(1),
        x2: ex.toFixed(1),
        y2: ey.toFixed(1),
        "data-src": r.source,
        "data-tgt": r.target,
        "data-is-path": "1",
        stroke: pathGold,
        "stroke-width": "4.2",
        "stroke-linecap": "round",
        opacity: "1",
        "data-base-op": "1",
        "data-base-w": "4.2",
        "marker-end": "url(#sy-path-arrow)"
      });
      if (line.style) line.style.cursor = "pointer";
      line.addEventListener("click", function (ev) {
        if (ev && ev.stopPropagation) ev.stopPropagation();
        if (ctx.ui && typeof ctx.ui.selectRelation === "function") ctx.ui.selectRelation(r);
      });
      line.addEventListener("mouseenter", function (ev) {
        showTip(ev,
          '<strong style="color:' + pathGold + ';">Chemin A→B · ' + escapeHtml(rt.label) + "</strong><br/>" +
          prdInlineHtml(r.label) + '<br/><span style="color:var(--text-muted);">' + prdInlineHtml(truncate(r.justification, 140)) + "</span>"
        );
      });
      line.addEventListener("mouseleave", hideTip);
      syLines.push(line);
      gRoot.appendChild(line);
    });

    function applySynapticHover(hoverNid) {
      for (var i = 0; i < syLines.length; i++) {
        var ln = syLines[i];
        if (!hoverNid) {
          ln.setAttribute("opacity", ln.getAttribute("data-base-op"));
          ln.setAttribute("stroke-width", ln.getAttribute("data-base-w"));
        } else if (ln.getAttribute("data-is-path") === "1") {
          ln.setAttribute("opacity", "1");
          ln.setAttribute("stroke-width", "4.5");
        } else {
          var s = ln.getAttribute("data-src");
          var t = ln.getAttribute("data-tgt");
          if (s === hoverNid || t === hoverNid) {
            ln.setAttribute("opacity", "0.92");
            ln.setAttribute("stroke-width", "2.4");
          } else {
            ln.setAttribute("opacity", "0.05");
            ln.setAttribute("stroke-width", ln.getAttribute("data-base-w"));
          }
        }
      }
    }

    // 3. Nœuds thèmes
    themeNodes.forEach(function (n) {
      var pos = state.syPositions[n.node_id];
      if (!pos) return;
      var color = getNodeColor(n, idx);
      var deg = n.relation_degree || ((idx.outRelations[n.node_id] || []).length + (idx.inRelations[n.node_id] || []).length);
      var rad = Math.max(7, Math.min(20, 6 + Math.sqrt(deg) * 2.2));
      var isPath = pathNodeSet.has(n.node_id);
      var isSel = state.selectedKind === "theme" && seedSet.has(n.node_id);
      var isMemTheme = isMemoireWork(n);

      var g = createSvgEl("g", {
        class: "mm-node" + (isPath ? " sy-path-node" : "") + (isSel ? " selected" : "") + (isMemTheme ? " mm-node-memoire" : "") + (pathNodeSet.size > 0 && !isPath ? " dimmed" : ""),
        "data-node-id": n.node_id,
        "data-ouvrage": isMemTheme ? "memoire" : "compendium",
        role: "button",
        tabindex: "0",
        "aria-label": (isMemTheme ? "[Mémoire] " : "") + (n.domain_id ? n.domain_id + " · " : "") + n.title,
        transform: "translate(" + pos.x.toFixed(1) + "," + pos.y.toFixed(1) + ")"
      });

      if (isPath) {
        g.appendChild(createSvgEl("circle", {
          class: "sy-path-node-halo",
          r: String(rad + 8),
          fill: pathGoldGlow,
          stroke: "none",
          "pointer-events": "none"
        }));
      } else if (isMemTheme) {
        g.appendChild(createSvgEl("circle", {
          class: "sy-memoire-ring",
          r: String(rad + 3.2),
          fill: "none",
          stroke: selCherry,
          "stroke-width": "1.8",
          "pointer-events": "none"
        }));
      }

      g.appendChild(createSvgEl("circle", {
        r: String(isPath ? rad + 3 : rad),
        fill: color,
        stroke: isPath ? pathGold : (isSel ? selCherry : nodeRingStroke),
        "stroke-width": isPath ? "3.4" : (isSel ? "3" : "1.5")
      }));

      if (isPath || (isSel && (seedSet.size <= 6 || themeNodes.length <= 85)) || themeNodes.length <= 85) {
        var lblAttrs = {
          y: "4",
          class: "mm-node-title",
          "font-size": isPath ? "13" : "10.5"
        };
        if (state.syLayout === "circular" && (Math.abs(pos.x) > 1 || Math.abs(pos.y) > 1)) {
          var angDeg = Math.atan2(pos.y, pos.x) * 180 / Math.PI;
          var flipLeft = pos.x < 0;
          lblAttrs.transform = "rotate(" + (flipLeft ? angDeg + 180 : angDeg).toFixed(1) + ")";
          if (isPath && themeNodes.length > 85) {
            // Oriente vers l'intérieur du cercle pour ne jamais traverser l'anneau D01–D12
            lblAttrs.x = String(flipLeft ? (rad + 10) : -(rad + 10));
            lblAttrs["text-anchor"] = flipLeft ? "start" : "end";
            lblAttrs.style = {
              paintOrder: "stroke",
              stroke: "var(--bg-canvas)",
              strokeWidth: "4px",
              strokeLinejoin: "round"
            };
          } else {
            lblAttrs.x = String(flipLeft ? -(rad + 6) : (rad + 6));
            lblAttrs["text-anchor"] = flipLeft ? "end" : "start";
          }
        } else {
          lblAttrs.x = String(rad + 5);
        }
        g.appendChild(createSvgEl("text", lblAttrs, truncate(n.title, 26)));
      }

      g.addEventListener("click", function (ev) {
        if (ev && ev.stopPropagation) ev.stopPropagation();
        if (ctx.ui && typeof ctx.ui.selectThemeNode === "function") {
          ctx.ui.selectThemeNode(n.node_id, false);
        }
      });
      g.addEventListener("keydown", function (ev) {
        if (isImeComposing(ev)) return;
        if (ev.key === "Enter" || ev.key === " ") {
          if (ev.preventDefault) ev.preventDefault();
          if (ev.stopPropagation) ev.stopPropagation();
          if (ctx.ui && typeof ctx.ui.selectThemeNode === "function") {
            ctx.ui.selectThemeNode(n.node_id, false);
          }
        }
      });
      g.addEventListener("mouseenter", function (ev) {
        applySynapticHover(n.node_id);
        var sySecs = (Array.isArray(n.parts_present) && n.parts_present.length) ? n.parts_present : (n.tomes_present || []);
        var memTipBadge = isMemTheme ? '<span class="work-badge work-badge-memoire">Mémoire</span> ' : "";
        showTip(ev, memTipBadge + "<strong>" + prdInlineHtml(n.domain_id + " · " + n.title) + "</strong><br/><span>" + deg + " interrelations · " + escapeHtml(sySecs.join(", ")) + "</span>");
      });
      g.addEventListener("mouseleave", function () {
        applySynapticHover(null);
        hideTip();
      });

      gRoot.appendChild(g);
    });

    if (fitNow) {
      if (ctx.ui && typeof ctx.ui.fitViewport === "function") ctx.ui.fitViewport("sy");
    } else if (ctx.ui && typeof ctx.ui.applyViewportTransform === "function") {
      ctx.ui.applyViewportTransform("sy");
    }
  }

  function runChunkedForceLayout(themeNodes, visibleRels, domainOrderMap, onDone) {
    var runId = ++activeForceRunId;
    var nCount = themeNodes.length;
    var sorted = themeNodes.toSorted(function (a, b) {
      var oa = domainOrderMap[a.domain_id] || 99;
      var ob = domainOrderMap[b.domain_id] || 99;
      if (oa !== ob) return oa - ob;
      return (a.title || "").localeCompare(b.title || "");
    });

    var positions = computeSynapticLayout(sorted, visibleRels, domainOrderMap, "circular");
    var idSet = new Set(sorted.map(function (n) { return n.node_id; }));
    var edges = visibleRels.filter(function (r) { return idSet.has(r.source) && idSet.has(r.target); });
    var radius = Math.max(360, Math.min(980, nCount * 3.8));
    var totalIters = nCount > 220 ? 55 : 95;
    var kDist = Math.sqrt((radius * radius * 3.2) / Math.max(1, nCount));
    var chunkSize = 12;
    var it = 0;

    function stepChunk() {
      if (runId !== activeForceRunId) return;
      var endIt = Math.min(totalIters, it + chunkSize);
      for (; it < endIt; it++) {
        var disp = Object.create(null);
        for (var a = 0; a < nCount; a++) {
          disp[sorted[a].node_id] = { dx: 0, dy: 0 };
        }
        for (var i1 = 0; i1 < nCount; i1++) {
          var u = sorted[i1].node_id;
          var pu = positions[u];
          for (var i2 = i1 + 1; i2 < nCount; i2++) {
            var v = sorted[i2].node_id;
            var pv = positions[v];
            var vx = pu.x - pv.x;
            var vy = pu.y - pv.y;
            var d2 = vx * vx + vy * vy + 0.01;
            if (d2 > 420000) continue;
            var d = Math.sqrt(d2);
            var fRep = (kDist * kDist) / d;
            var fx = (vx / d) * fRep;
            var fy = (vy / d) * fRep;
            disp[u].dx += fx;
            disp[u].dy += fy;
            disp[v].dx -= fx;
            disp[v].dy -= fy;
          }
        }
        for (var e = 0; e < edges.length; e++) {
          var rel = edges[e];
          var ps = positions[rel.source];
          var pt = positions[rel.target];
          var ex = ps.x - pt.x;
          var ey = ps.y - pt.y;
          var ed = Math.sqrt(ex * ex + ey * ey) + 0.01;
          var fAtt = (ed * ed) / (kDist * 1.4);
          var ax = (ex / ed) * fAtt;
          var ay = (ey / ed) * fAtt;
          disp[rel.source].dx -= ax;
          disp[rel.source].dy -= ay;
          disp[rel.target].dx += ax;
          disp[rel.target].dy += ay;
        }
        var temp = (1 - it / totalIters) * 42 + 2;
        for (var j = 0; j < nCount; j++) {
          var id = sorted[j].node_id;
          disp[id].dx -= positions[id].x * 0.03;
          disp[id].dy -= positions[id].y * 0.03;
          var mag = Math.sqrt(disp[id].dx * disp[id].dx + disp[id].dy * disp[id].dy) + 0.01;
          var step = Math.min(mag, temp);
          positions[id].x += (disp[id].dx / mag) * step;
          positions[id].y += (disp[id].dy / mag) * step;
        }
      }

      if (it < totalIters) {
        yieldToMain().then(stepChunk);
      } else if (runId === activeForceRunId) {
        onDone(positions);
      }
    }

    yieldToMain().then(stepChunk);
  }

  function renderSynapticGraph(recomputePos) {
    var svg = byId("sy-svg");
    if (!svg) return;
    activeForceRunId++;

    var filtered = (typeof ctx.getFilteredData === "function")
      ? ctx.getFilteredData()
      : filterNodesAndRelations(idx, state.filters);
    if (typeof ctx.updateFilterStatus === "function") ctx.updateFilterStatus(filtered);

    var themeNodes = idx.nodes.filter(function (n) {
      return n.node_kind === "theme" && (!filtered.active || filtered.matchingNodeIds.has(n.node_id));
    });

    if (themeNodes.length === 0) {
      state.syLastCenterId = null;
      state.syLastSeedId = null;
      state.syPositions = {};
      var emptyStats = byId("sy-stats-pill") || byId("sy-stats");
      if (emptyStats) emptyStats.textContent = "0 thème · 0 arête";
      clearElement(svg);
      var gEmpty = createSvgEl("g", { class: "viewport-root" });
      gEmpty.appendChild(createSvgEl("rect", {
        x: "-260",
        y: "-55",
        width: "520",
        height: "110",
        rx: "10",
        fill: "var(--bg-surface)",
        stroke: "var(--border)"
      }));
      gEmpty.appendChild(createSvgEl("text", {
        class: "sy-empty-state",
        x: "0",
        y: "4",
        "text-anchor": "middle",
        fill: "var(--text-muted)",
        "font-size": "13"
      }, "Aucun thème ne correspond aux filtres actifs (0 thème · 0 arête)."));
      svg.appendChild(gEmpty);
      if (ctx.ui && typeof ctx.ui.fitViewport === "function") ctx.ui.fitViewport("sy");
      return;
    }

    // Résolution du ou des thèmes centraux (supporte THM_*, DOM_*, SUB_* et FAM_*)
    var rawSel = (state.selectedKind === "theme" && state.selectedId) ? idx.nodeById[state.selectedId] : null;
    var themeNodeIdSet = new Set(themeNodes.map(function (n) { return n.node_id; }));
    var seedIds = rawSel
      ? collectDescendantThemeIds(idx, rawSel.node_id).filter(function (tid) { return themeNodeIdSet.has(tid); })
      : [];
    var seedSet = new Set(seedIds);
    var activeCenter = null;

    if (seedIds.length === 1) {
      activeCenter = seedIds[0];
    } else if (seedIds.length > 1) {
      var bestDeg = -1;
      seedIds.forEach(function (tid) {
        var tn = idx.nodeById[tid];
        var d = tn ? (tn.relation_degree || ((idx.outRelations[tid] || []).length + (idx.inRelations[tid] || []).length)) : 0;
        if (d > bestDeg) {
          bestDeg = d;
          activeCenter = tid;
        }
      });
    } else {
      activeCenter = themeNodes[0] ? themeNodes[0].node_id : null;
      if (activeCenter) seedSet = new Set([activeCenter]);
    }
    state.syLastCenterId = activeCenter;
    state.syLastSeedId = rawSel ? rawSel.node_id : null;

    var visibleIds = themeNodeIdSet;
    var visibleRels = filtered.relations.filter(function (r) {
      return visibleIds.has(r.source) && visibleIds.has(r.target);
    });

    if (state.syEgo !== "all" && seedSet.size > 0) {
      var maxHops = Number(state.syEgo);
      var egoSet = new Set(seedSet);
      var frontier = Array.from(seedSet);
      for (var step = 0; step < maxHops; step++) {
        var nextF = [];
        visibleRels.forEach(function (r) {
          if (frontier.indexOf(r.source) !== -1 && !egoSet.has(r.target)) {
            egoSet.add(r.target);
            nextF.push(r.target);
          }
          if (frontier.indexOf(r.target) !== -1 && !egoSet.has(r.source)) {
            egoSet.add(r.source);
            nextF.push(r.source);
          }
        });
        frontier = nextF;
      }
      if (state.activePath && state.activePath.found) {
        state.activePath.nodes.forEach(function (pn) { egoSet.add(pn); });
      }
      themeNodes = themeNodes.filter(function (n) { return egoSet.has(n.node_id); });
      visibleIds = egoSet;
      visibleRels = visibleRels.filter(function (r) { return egoSet.has(r.source) && egoSet.has(r.target); });
    }

    var domainOrderMap = Object.create(null);
    idx.domains.forEach(function (d) { domainOrderMap[d.domain_id] = d.order || 99; });

    var missingPos = !state.syPositions || themeNodes.some(function (n) { return !state.syPositions[n.node_id]; });
    var needsCompute = Boolean(recomputePos || missingPos);
    var canAsyncForce = Boolean(
      needsCompute &&
      state.syLayout === "force" &&
      themeNodes.length > 90 &&
      themeNodes.length <= 500 &&
      typeof window !== "undefined" &&
      typeof window.requestAnimationFrame === "function"
    );

    if (canAsyncForce) {
      // Premier rendu immédiat sur base circulaire puis relaxation force-directed sans bloquer le thread principal
      state.syPositions = computeSynapticLayout(themeNodes, visibleRels, domainOrderMap, "circular");
      renderSynapticElements(svg, themeNodes, visibleRels, seedSet, domainOrderMap, Boolean(recomputePos));
      runChunkedForceLayout(themeNodes, visibleRels, domainOrderMap, function (finalPositions) {
        state.syPositions = finalPositions;
        renderSynapticElements(svg, themeNodes, visibleRels, seedSet, domainOrderMap, true);
      });
      return;
    }

    if (needsCompute) {
      state.syPositions = computeSynapticLayout(themeNodes, visibleRels, domainOrderMap, state.syLayout);
    }

    renderSynapticElements(svg, themeNodes, visibleRels, seedSet, domainOrderMap, Boolean(recomputePos));
  }

  function clearPathFinder() {
    state.pathStart = "";
    state.pathEnd = "";
    state.activePath = null;
    var pStart = byId("path-start");
    var pEnd = byId("path-end");
    var resDiv = byId("path-results");
    if (pStart) pStart.value = "";
    if (pEnd) pEnd.value = "";
    if (resDiv) {
      resDiv.classList.remove("open");
      clearElement(resDiv);
    }
    renderSynapticGraph(false);
  }

  function runShortestPathUI(showIncompleteHint) {
    var resDiv = byId("path-results");
    if (!resDiv) return;
    var closeBtnHtml = '<button type="button" id="path-close-btn" class="btn btn-sm btn-ghost">Fermer ✕</button>';

    function bindPathResultEvents() {
      var closeBtn = byId("path-close-btn");
      if (closeBtn) {
        closeBtn.addEventListener("click", function () {
          state.activePath = null;
          resDiv.classList.remove("open");
          renderSynapticGraph(false);
        });
      }
      if (typeof resDiv.querySelectorAll === "function") {
        resDiv.querySelectorAll("[data-path-node]").forEach(function (el) {
          el.addEventListener("click", function (ev) {
            if (ev && ev.stopPropagation) ev.stopPropagation();
            var nid = el.getAttribute("data-path-node");
            if (nid && ctx.ui && typeof ctx.ui.selectThemeNode === "function") {
              ctx.ui.selectThemeNode(nid, true);
            }
          });
        });
      }
      if (typeof ctx.bindKeyboardActivation === "function") ctx.bindKeyboardActivation(resDiv);
    }

    if (!state.pathStart || !state.pathEnd) {
      state.activePath = null;
      if (showIncompleteHint) {
        resDiv.innerHTML = '<div class="path-results-head"><span style="color:var(--text-muted);font-weight:500;">Sélectionnez un thème de départ (A) et un thème d\'arrivée (B) pour calculer le plus court chemin sémantique.</span>' + closeBtnHtml + '</div>';
        resDiv.classList.add("open");
        bindPathResultEvents();
      } else {
        resDiv.classList.remove("open");
      }
      renderSynapticGraph(false);
      return;
    }

    var filtered = (typeof ctx.getFilteredData === "function")
      ? ctx.getFilteredData()
      : filterNodesAndRelations(idx, state.filters);
    var pathRes = findShortestPath(idx, state.pathStart, state.pathEnd, filtered.relations, state.pathDirected);
    state.activePath = pathRes;
    resDiv.classList.add("open");

    if (!pathRes.found) {
      resDiv.innerHTML = '<div class="path-results-head"><span style="color:var(--danger);font-weight:600;">Aucun chemin trouvé entre ces deux thèmes sous les filtres actuels.</span>' + closeBtnHtml + '</div>';
      bindPathResultEvents();
      if (typeof ctx.announceSr === "function") ctx.announceSr("Aucun chemin sémantique trouvé sous les filtres actuels.");
    } else if (pathRes.hops.length === 0) {
      resDiv.innerHTML = '<div class="path-results-head"><span>Même thème sélectionné (0 saut).</span>' + closeBtnHtml + '</div>';
      bindPathResultEvents();
    } else {
      var items = [
        '<div class="path-results-head"><strong>Chemin sémantique le plus court : ' + pathRes.hops.length + ' saut(s)</strong>' + closeBtnHtml + '</div>'
      ];
      pathRes.hops.forEach(function (h, i) {
        var n1 = idx.nodeById[h.from];
        var n2 = idx.nodeById[h.to];
        var rt = idx.relTypeById[h.relation.type] || { label: h.relation.type };
        var relColor = getRelColor(h.relation.type);
        var arrow = h.dir === "out" ? "→" : "← (inversée)";
        var hopSecs = (Array.isArray(h.relation.parts) && h.relation.parts.length) ? h.relation.parts : (h.relation.tomes || []);
        var hopIsMem = Boolean((n1 && isMemoireWork(n1)) || (n2 && isMemoireWork(n2)) || isMemoireWork(h.relation));
        var hopMemBadge = hopIsMem ? '<span class="work-badge work-badge-memoire">Mémoire</span> ' : "";
        items.push(
          '<div class="path-hop" role="button" tabindex="0" data-path-node="' + escapeHtml(h.to) + '" style="border-left-color:' + escapeHtml(relColor) + ';" title="Cliquer pour centrer le graphe sur ' + escapeHtml(n2 ? n2.title : h.to) + '">' +
            '<span class="chip mono">' + (i + 1) + '</span>' +
            '<div style="flex:1;">' +
              '<div>' + hopMemBadge + '<strong>' + prdInlineHtml(n1 ? n1.title : h.from) + '</strong> ' + arrow + ' <span style="color:' + escapeHtml(relColor) + ';font-weight:700;">[' + escapeHtml(rt.label) + ']</span> → <strong>' + prdInlineHtml(n2 ? n2.title : h.to) + '</strong></div>' +
              '<div style="color:var(--text-muted);font-size:0.74rem;">' + prdInlineHtml(h.relation.label) + ' — ' + prdInlineHtml(h.relation.justification) + ' <span class="mono">(' + escapeHtml(hopSecs.join(", ")) + ')</span></div>' +
            '</div>' +
          '</div>'
        );
      });
      resDiv.innerHTML = items.join("");
      bindPathResultEvents();
      if (typeof ctx.announceSr === "function") {
        ctx.announceSr("Plus court chemin trouvé en " + pathRes.hops.length + " saut(s).");
      }
    }

    renderSynapticGraph(true);
  }

  ctx.views.renderSynapticGraph = renderSynapticGraph;
  ctx.views.renderSynapticView = renderSynapticGraph;
  ctx.views.populatePathSelects = populatePathSelects;
  ctx.views.runShortestPathUI = runShortestPathUI;
  ctx.views.runPathFinder = runShortestPathUI;
  ctx.views.clearPathFinder = clearPathFinder;
}
