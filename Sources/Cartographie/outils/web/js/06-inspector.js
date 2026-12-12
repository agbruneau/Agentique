/* =========================================================================
 * 06-inspector.js — Inspecteur latéral (Thème, Structure, Relation, Guide)
 * Périmètre unifié : Compendium + Mémoire professionnel
 * ========================================================================= */

function initInspector(ctx) {
  var idx = ctx.idx;
  var state = ctx.state;

  function callSwitchView(viewName) {
    if (typeof ctx.switchView === "function") {
      ctx.switchView(viewName);
    } else if (ctx.ui && typeof ctx.ui.switchView === "function") {
      ctx.ui.switchView(viewName);
    }
  }

  function callCenterOnPoint(key, x, y) {
    if (ctx.ui && typeof ctx.ui.centerOnPoint === "function") {
      ctx.ui.centerOnPoint(key, x, y);
    }
  }

  function callOpenSchemaModal(schemaId) {
    if (ctx.ui && typeof ctx.ui.openSchemaModal === "function") {
      ctx.ui.openSchemaModal(schemaId);
    }
  }

  function callSwitchC4Tab(tabName) {
    if (ctx.views && typeof ctx.views.switchC4Tab === "function") {
      ctx.views.switchC4Tab(tabName);
      if (state.activeView !== "concordance") {
        callSwitchView("concordance");
      }
      return;
    }
    state.c4Tab = tabName;
    document.querySelectorAll("[data-c4-tab]").forEach(function (b) {
      var isA = b.getAttribute("data-c4-tab") === tabName;
      b.classList.toggle("active", isA);
      b.setAttribute("aria-selected", isA ? "true" : "false");
      b.setAttribute("tabindex", isA ? "0" : "-1");
    });
    callSwitchView("concordance");
  }

  function safeAnnounce(msg) {
    if (typeof ctx.announceSr === "function") {
      ctx.announceSr(msg);
    }
  }

  function safeBindKeyboard(root) {
    if (typeof ctx.bindKeyboardActivation === "function") {
      ctx.bindKeyboardActivation(root);
    }
  }

  function safeHref(url) {
    if (!url) return "";
    if (typeof isSafeRelativeHref === "function" && !isSafeRelativeHref(url)) return "";
    return url;
  }

  function checkIsMemoire(item) {
    if (!item) return false;
    if (item === "STRUCT_WORK_MEMOIRE") return true;
    if (item === "STRUCT_WORK_COMPENDIUM") return false;
    if (typeof item === "object") {
      var objId = item.unit_id || item.id || "";
      if (objId === "STRUCT_WORK_MEMOIRE" || item.kind === "work_memoire") return true;
      if (objId === "STRUCT_WORK_COMPENDIUM" || item.kind === "work_compendium") return false;
    }
    if (typeof isMemoireWork === "function") {
      return Boolean(isMemoireWork(item));
    }
    if (typeof item === "string") {
      var s = item.trim();
      return s === "memoire" ||
        s.indexOf("Memoire") !== -1 ||
        s.indexOf("mem-") === 0 ||
        s.indexOf("M-") === 0 ||
        s.indexOf("m-lim-") === 0 ||
        s.indexOf("m-c0") === 0 ||
        s.indexOf("m-bib-") === 0 ||
        s.indexOf("m-ann-") === 0 ||
        s.indexOf("FIG-MEM-") === 0 ||
        s.indexOf("THM_mem-") === 0 ||
        s.indexOf("MEM-") === 0;
    }
    if (item.ouvrage === "memoire" || item.ouvrage_origin === "memoire") return true;
    var f = String(item.file || item.md_file || item.compendium_md_file || item.pdf_file || "");
    if (f.indexOf("Memoire") !== -1) return true;
    var keyStr = String(
      item.compendium_unit_id ||
      item.unit_key ||
      item.unit ||
      item.chapter_unit_id ||
      item.schema_id ||
      item.section_id ||
      item.part_id ||
      item.tome_id ||
      item.unit_id ||
      item.node_id ||
      ""
    );
    return keyStr.indexOf("mem-") === 0 ||
      keyStr.indexOf("M-") === 0 ||
      keyStr.indexOf("m-lim-") === 0 ||
      keyStr.indexOf("m-c0") === 0 ||
      keyStr.indexOf("m-bib-") === 0 ||
      keyStr.indexOf("m-ann-") === 0 ||
      keyStr.indexOf("FIG-MEM-") === 0 ||
      keyStr.indexOf("THM_mem-") === 0 ||
      keyStr.indexOf("MEM-") === 0;
  }

  function resolvePdfHref(itemOrWork, pageNo) {
    if (typeof workPdfHref === "function") {
      return safeHref(workPdfHref(itemOrWork, pageNo));
    }
    var p = pageNo != null && Number(pageNo) > 0 ? Number(pageNo) : null;
    if (checkIsMemoire(itemOrWork)) {
      if (typeof memoirePdfHref === "function") return safeHref(memoirePdfHref(p));
      return safeHref("../../Compendium/Memoire.pdf" + (p ? "#page=" + p : ""));
    }
    return safeHref(compendiumPdfHref(p));
  }

  function renderWorkBadge(isMem, showCompendium) {
    if (isMem) {
      return '<span class="chip work-badge work-badge-memoire">Mémoire</span>';
    }
    if (showCompendium) {
      return '<span class="chip work-badge work-badge-compendium">Compendium</span>';
    }
    return "";
  }

  function isRelMemoire(rel, src, tgt) {
    if (!rel) return false;
    if (rel.ouvrage === "memoire") return true;
    if (Array.isArray(rel.ouvrages) && rel.ouvrages.indexOf("memoire") !== -1) return true;
    if (String(rel.relation_id || "").indexOf("REL_MEM_") === 0) return true;
    if (String(rel.source || "").indexOf("THM_mem-") === 0 || String(rel.target || "").indexOf("THM_mem-") === 0) return true;
    if (src && checkIsMemoire(src)) return true;
    if (tgt && checkIsMemoire(tgt)) return true;
    return false;
  }

  function getWorkGroupMeta(unitOrId) {
    var uid = typeof unitOrId === "string"
      ? unitOrId
      : (unitOrId && (unitOrId.unit_id || unitOrId.id || ""));
    if (uid !== "STRUCT_WORK_COMPENDIUM" && uid !== "STRUCT_WORK_MEMOIRE") {
      if (unitOrId && typeof unitOrId === "object" && (unitOrId.kind === "work_compendium" || unitOrId.kind === "work_memoire")) {
        uid = unitOrId.kind === "work_memoire" ? "STRUCT_WORK_MEMOIRE" : "STRUCT_WORK_COMPENDIUM";
      } else {
        return null;
      }
    }
    var isMem = uid === "STRUCT_WORK_MEMOIRE";
    var cmeta = (idx.pivots && idx.pivots.collection_metrics) || {};
    var memEv = idx.memoireEvidence || (idx.pivots && idx.pivots.memoire_evidence) || null;
    var files = (idx.structFiles || []).filter(function (f) {
      return isMem ? checkIsMemoire(f) : !checkIsMemoire(f);
    });
    var unitKeys = [];
    files.forEach(function (f) {
      var list = Array.isArray(f.compendium_units) ? f.compendium_units : [];
      list.forEach(function (cu) {
        if (cu && unitKeys.indexOf(cu) === -1) unitKeys.push(cu);
      });
    });
    var readCount = unitKeys.filter(function (cu) {
      return typeof ctx.isUnitRead === "function" && ctx.isUnitRead(cu);
    }).length;
    var headingsCount = files.reduce(function (acc, f) { return acc + Number(f.heading_count || 0); }, 0);
    var wordsCount = files.reduce(function (acc, f) { return acc + Number(f.word_count || 0); }, 0);
    var pdfPages = isMem
      ? Number(cmeta.memoire_pdf_pages || (memEv && memEv.metrics && memEv.metrics.pdf_total_pages) || 147)
      : Number(cmeta.compendium_pdf_pages || cmeta.pdf_pages || 879);
    var schemasCount = isMem
      ? Number(cmeta.memoire_figures || (idx.schemasMemoire && idx.schemasMemoire.length) || 30)
      : Number(cmeta.compendium_schemas || (idx.schemasCompendium && idx.schemasCompendium.length) || 140);
    var mdFile = isMem ? "Compendium/Memoire.md" : "Compendium/Compendium.md";
    var mdLabel = isMem ? "Memoire.md" : "Compendium.md";
    var title = isMem
      ? ((memEv && memEv.metadata && memEv.metadata.short_title) || "Mémoire professionnel — Orchestration formelle et interopérabilité des MAS")
      : (cmeta.compendium_title || "Compendium — Interopérabilité et Automatisation Agentique");
    var summary = isMem
      ? "Mémoire professionnel de référence (10 sections, 13 unités éditoriales, 30 figures, corpus tripartite Weske / Vernadat / Huang, 12/12 contrôles AQ PASS)."
      : "Compendium unifié de référence (15 sections, 42 unités éditoriales, 140 schémas de vulgarisation, socle probatoire L+).";
    return {
      unit_id: uid,
      id: uid,
      isMemoire: isMem,
      ouvrage: isMem ? "memoire" : "compendium",
      kind: isMem ? "work_memoire" : "work_compendium",
      title: title,
      summary: summary,
      files: files,
      sectionsCount: files.length || (isMem ? 10 : 15),
      unitsCount: unitKeys.length || (isMem ? 13 : 42),
      readCount: readCount,
      headingsCount: headingsCount,
      wordsCount: wordsCount,
      pdfPages: pdfPages,
      schemasCount: schemasCount,
      mdFile: mdFile,
      mdLabel: mdLabel
    };
  }

  function copyAnchoredLink(btnEl) {
    var hash = typeof buildLocationHash === "function" ? buildLocationHash(state) : "";
    var baseHref = "";
    try {
      if (typeof window !== "undefined" && window.location && window.location.href) {
        baseHref = String(window.location.href).split("#")[0];
      }
    } catch (_err) {
      baseHref = "";
    }
    var fullLink = baseHref ? (baseHref + hash) : hash;

    function showFeedback(ok) {
      if (btnEl) {
        var origLabel = btnEl.getAttribute("data-orig-label") || btnEl.textContent;
        btnEl.setAttribute("data-orig-label", origLabel);
        btnEl.textContent = ok ? "✓ Lien copié" : "Lien : " + hash;
        btnEl.classList.add("is-copied");
        if (typeof setTimeout === "function") {
          setTimeout(function () {
            btnEl.textContent = origLabel;
            btnEl.classList.remove("is-copied");
          }, 1600);
        }
      }
      safeAnnounce(ok ? ("Lien ancré copié : " + hash) : ("Ancre courante : " + hash));
    }

    if (typeof navigator !== "undefined" && navigator.clipboard && typeof navigator.clipboard.writeText === "function") {
      navigator.clipboard.writeText(fullLink).then(
        function () { showFeedback(true); },
        function () { showFeedback(false); }
      );
      return;
    }

    var copied = false;
    try {
      if (typeof document !== "undefined" && document.body && typeof document.execCommand === "function") {
        var ta = document.createElement("textarea");
        ta.value = fullLink;
        ta.setAttribute("readonly", "readonly");
        ta.style.position = "fixed";
        ta.style.opacity = "0";
        document.body.appendChild(ta);
        ta.select();
        copied = Boolean(document.execCommand("copy"));
        document.body.removeChild(ta);
      }
    } catch (_copyErr) {
      copied = false;
    }
    showFeedback(copied);
  }

  function bindCopyLinkButton(container) {
    if (!container) return;
    var copyBtn = document.getElementById("insp-copy-link");
    if (copyBtn) {
      copyBtn.addEventListener("click", function () {
        copyAnchoredLink(copyBtn);
      });
    }
  }

  function selectThemeNode(nodeId, centerCanvas) {
    var n = idx.nodeById[nodeId];
    if (!n) return;
    state.selectedKind = "theme";
    state.selectedId = nodeId;
    if (typeof ctx.syncExpandLinkedBtn === "function") ctx.syncExpandLinkedBtn();
    if (typeof ctx.revealThemeNode === "function") ctx.revealThemeNode(nodeId);
    renderInspectorTheme(n);
    if (state.activeView === "mindmap") {
      if (ctx.views && typeof ctx.views.renderMindMap === "function") {
        ctx.views.renderMindMap(false);
      }
      if (centerCanvas && state.mmLastPositions && state.mmLastPositions[nodeId]) {
        callCenterOnPoint("mm", state.mmLastPositions[nodeId].x, state.mmLastPositions[nodeId].y);
      }
    } else if (state.activeView === "synaptic") {
      var needEgoRecompute = state.syEgo !== "all" && state.syLastSeedId !== nodeId;
      if (needEgoRecompute) state.syPositions = null;
      state.syLastSeedId = nodeId;
      if (ctx.views && typeof ctx.views.renderSynapticGraph === "function") {
        ctx.views.renderSynapticGraph(needEgoRecompute);
      }
      var centerPos = state.syPositions && (state.syPositions[nodeId] || (state.syLastCenterId && state.syPositions[state.syLastCenterId]));
      if (centerCanvas && centerPos) {
        callCenterOnPoint("sy", centerPos.x, centerPos.y);
      }
    }
    if (typeof ctx.syncLocationHash === "function") ctx.syncLocationHash(false);
    safeAnnounce("Thème sélectionné : " + n.title);
  }

  function selectStructUnit(unitId, centerCanvas) {
    var wg = getWorkGroupMeta(unitId);
    if (wg) {
      state.selectedKind = "structure";
      state.selectedId = wg.unit_id;
      if (typeof ctx.syncExpandLinkedBtn === "function") ctx.syncExpandLinkedBtn();
      state.stExpanded.add("STRUCT_ROOT");
      state.stExpanded.add(wg.unit_id);
      renderInspectorStruct(wg);
      if (state.activeView === "structure") {
        if (ctx.views && typeof ctx.views.renderStructureView === "function") {
          ctx.views.renderStructureView(false);
        }
        if (centerCanvas && state.stLastPositions && state.stLastPositions[wg.unit_id]) {
          callCenterOnPoint("st", state.stLastPositions[wg.unit_id].x, state.stLastPositions[wg.unit_id].y);
        }
      }
      if (typeof ctx.syncLocationHash === "function") ctx.syncLocationHash(false);
      safeAnnounce("Ouvrage sélectionné : " + wg.title);
      return;
    }

    var u = idx.structUnitById[unitId];
    if (!u) return;
    var uSec = u.section_id || u.tome_id || "";
    var uWork = checkIsMemoire(u) ? "memoire" : "compendium";
    if (state.stOuvrageFilter && state.stOuvrageFilter !== "all" && state.stOuvrageFilter !== uWork) {
      state.stOuvrageFilter = "all";
      if (typeof ctx.syncStructOuvrageUI === "function") {
        ctx.syncStructOuvrageUI();
      } else {
        document.querySelectorAll("[data-st-ouvrage]").forEach(function (b) {
          var isAll = b.getAttribute("data-st-ouvrage") === "all";
          b.classList.toggle("active", isAll);
          b.setAttribute("aria-pressed", isAll ? "true" : "false");
        });
      }
    }
    if (state.stFileFilter && state.stFileFilter !== uSec) {
      state.stFileFilter = "";
      var stSel = document.getElementById("st-file-select");
      if (stSel) stSel.value = "";
      if (state.filters.tome || state.filters.section) {
        state.filters.tome = "";
        state.filters.section = "";
        var fTomeEl = document.getElementById("f-tome");
        if (fTomeEl) fTomeEl.value = "";
        state.syPositions = null;
        if (typeof ctx.syncFiltersToggleUI === "function") ctx.syncFiltersToggleUI();
      }
    }
    state.selectedKind = "structure";
    state.selectedId = unitId;
    if (typeof ctx.syncExpandLinkedBtn === "function") ctx.syncExpandLinkedBtn();
    state.stExpanded.add("STRUCT_ROOT");
    if (idx.sectionsMemoire && idx.sectionsMemoire.length > 0) {
      state.stExpanded.add(uWork === "memoire" ? "STRUCT_WORK_MEMOIRE" : "STRUCT_WORK_COMPENDIUM");
    }
    if (uSec) state.stExpanded.add("STRUCT_FILE_" + uSec);
    var p = u.parent_id;
    while (p) {
      state.stExpanded.add(p);
      p = idx.structParentById[p];
    }
    renderInspectorStruct(u);
    if (state.activeView === "structure") {
      if (ctx.views && typeof ctx.views.renderStructureView === "function") {
        ctx.views.renderStructureView(false);
      }
      if (centerCanvas && state.stLastPositions && state.stLastPositions[unitId]) {
        callCenterOnPoint("st", state.stLastPositions[unitId].x, state.stLastPositions[unitId].y);
      }
    }
    if (typeof ctx.syncLocationHash === "function") ctx.syncLocationHash(false);
    safeAnnounce("Unité structurelle sélectionnée : " + u.title);
  }

  function selectCompendiumUnitInStructure(compUnitId) {
    if (!compUnitId) return;
    var stUnit = idx.structUnitByCompendiumUnitId[compUnitId];
    if (stUnit) {
      callSwitchView("structure");
      selectStructUnit(stUnit.unit_id, true);
    }
  }

  function selectRelation(rel) {
    if (!rel) return;
    state.selectedKind = "relation";
    state.selectedId = rel.relation_id;
    if (typeof ctx.syncExpandLinkedBtn === "function") ctx.syncExpandLinkedBtn();
    renderInspectorRelation(rel);
    safeAnnounce("Relation sélectionnée : " + (rel.label || rel.type));
  }

  function renderSchemaCardsHtml(schemaIds) {
    if (!schemaIds || !schemaIds.length) return "";
    var items = [];
    var hasMemoireFig = false;
    schemaIds.forEach(function (sid) {
      var sc = idx.schemaById[sid];
      if (!sc) return;
      var isMem = checkIsMemoire(sc);
      if (isMem) hasMemoireFig = true;
      var pdfUrl = resolvePdfHref(sc, sc.pdf_page);
      var mdFile = sc.md_file || sc.compendium_md_file || (isMem ? "Compendium/Memoire.md" : "Compendium/Compendium.md");
      var mdLine = sc.md_line || sc.compendium_md_line || 1;
      var mdUrl = mdFile ? safeHref(corpusHref(mdFile, mdLine)) : "";
      var imgSrc = safeHref(tomeAssetHref(sc.rendered_path));
      var notationLabel = sc.notation || sc.kind || sc.engine || "";
      var summaryTitle = sc.schema_id + (sc.original_id ? (" (" + sc.original_id + ")") : "") + " · " + truncate(sc.title, 44);
      items.push(
        '<details class="schema-preview-details">' +
          '<summary>' + escapeHtml(sc.schema_id) + (isMem ? ' [Mémoire]' : '') + ' · ' + prdInlineHtml(truncate(sc.title, 44)) + (sc.pdf_page ? ' (p. ' + sc.pdf_page + ')' : '') + '</summary>' +
          (imgSrc ? '<div class="schema-preview-frame surface-mat"><img class="schema-preview-img" loading="lazy" decoding="async" src="' + escapeHtml(imgSrc) + '" alt="' + escapeHtml(summaryTitle) + '" /></div>' : '') +
          (sc.pedagogical_objective ? '<p style="margin:6px 0;font-size:0.75rem;color:var(--text-muted);">' + prdInlineHtml(truncate(sc.pedagogical_objective, 220)) + '</p>' : '') +
          '<div class="chip-row" style="margin-top:6px;">' +
            renderWorkBadge(isMem, false) +
            '<button type="button" class="btn btn-sm" data-open-schema-modal="' + escapeHtml(sc.schema_id) + '">Agrandir</button>' +
            (pdfUrl ? '<a class="btn btn-sm primary" href="' + escapeHtml(pdfUrl) + '" target="_blank" rel="noopener">' + (isMem ? 'Memoire.pdf' : 'PDF') + ' p. ' + (sc.pdf_page || 1) + ' ↗</a>' : '') +
            (mdUrl && mdLine ? '<a class="chip-link mono" href="' + escapeHtml(mdUrl) + '" target="_blank" rel="noopener">' + (isMem ? 'Memoire.md #L' : 'L') + mdLine + '</a>' : '') +
            (notationLabel ? '<span class="chip">' + escapeHtml(notationLabel) + '</span>' : '') +
          '</div>' +
        '</details>'
      );
    });
    if (!items.length) return "";
    var heading = hasMemoireFig
      ? ("Schémas & figures associés (" + items.length + ")")
      : ("Schémas de vulgarisation associés (" + items.length + ")");
    return '<div class="inspector-section"><div class="section-label">' + heading + '</div>' + items.join("") + '</div>';
  }

  function renderReadingOrderBox(n, outRels, inRels) {
    var upstream = [];
    var downstream = [];
    var seenUp = new Set();
    var seenDown = new Set();
    (outRels || []).forEach(function (r) {
      if (r.type === "dependance_technique" && !seenUp.has(r.target)) {
        seenUp.add(r.target);
        upstream.push({ nodeId: r.target, relType: r.type });
      } else if ((r.type === "operationnalisation" || r.type === "attenuation_risque") && !seenDown.has(r.target)) {
        seenDown.add(r.target);
        downstream.push({ nodeId: r.target, relType: r.type });
      }
    });
    (inRels || []).forEach(function (r) {
      if ((r.type === "encadrement_normatif" || r.type === "dependance_technique") && !seenUp.has(r.source)) {
        seenUp.add(r.source);
        upstream.push({ nodeId: r.source, relType: r.type });
      } else if (r.type === "operationnalisation" && !seenDown.has(r.source)) {
        seenDown.add(r.source);
        downstream.push({ nodeId: r.source, relType: r.type });
      }
    });
    if (!upstream.length && !downstream.length) return "";
    function renderChips(list) {
      return list.slice(0, 3).map(function (it) {
        var tn = idx.nodeById[it.nodeId];
        if (!tn) return "";
        var ch = tn.owner_chapter ? idx.chapterByCompendiumUnitId[tn.owner_chapter] : null;
        var loc = tn.owner_chapter ? (" (" + tn.owner_chapter + (ch && ch.pdf_page_start ? " · p. " + ch.pdf_page_start : "") + ")") : "";
        var prefix = checkIsMemoire(tn) ? "[M] " : "";
        return '<button type="button" class="chip clickable" data-jump-node="' + escapeHtml(it.nodeId) + '">' + escapeHtml(prefix) + prdInlineHtml(truncate(tn.title, 32)) + escapeHtml(loc) + '</button>';
      }).join("");
    }
    var html = ['<div class="inspector-section"><div class="section-label">Ordre de lecture suggéré</div><div class="order-reading-box">'];
    if (upstream.length) {
      html.push('<div><strong style="font-size:0.7rem;color:var(--text-muted);">En amont (prérequis / cadre) :</strong><div class="chip-row" style="margin-top:4px;">' + renderChips(upstream) + '</div></div>');
    }
    if (downstream.length) {
      html.push('<div><strong style="font-size:0.7rem;color:var(--text-muted);">En aval (mise en œuvre) :</strong><div class="chip-row" style="margin-top:4px;">' + renderChips(downstream) + '</div></div>');
    }
    html.push('</div></div>');
    return html.join("");
  }

  function isReconciliationIdent(idStr) {
    return idStr === "DIV-02" ||
      idStr.indexOf("DISC-") === 0 ||
      idStr === "PC" ||
      idStr === "SQD1" ||
      idStr === "SQD2" ||
      idStr === "SQD3";
  }

  function bindInspectorInteractiveLinks(container) {
    if (!container) return;
    container.querySelectorAll("[data-jump-node]").forEach(function (el) {
      el.addEventListener("click", function () {
        var jid = el.getAttribute("data-jump-node");
        if (typeof ctx.ensureThemeNodeVisibleUnderFilters === "function") {
          ctx.ensureThemeNodeVisibleUnderFilters(jid);
        }
        selectThemeNode(jid, true);
      });
    });
    container.querySelectorAll("[data-jump-struct]").forEach(function (el) {
      el.addEventListener("click", function () {
        var suid = el.getAttribute("data-jump-struct");
        if (suid) {
          callSwitchView("structure");
          selectStructUnit(suid, true);
        }
      });
    });
    container.querySelectorAll("[data-jump-comp-unit]").forEach(function (el) {
      el.addEventListener("click", function () {
        selectCompendiumUnitInStructure(el.getAttribute("data-jump-comp-unit"));
      });
    });
    container.querySelectorAll("[data-open-schema-modal]").forEach(function (el) {
      el.addEventListener("click", function () {
        callOpenSchemaModal(el.getAttribute("data-open-schema-modal"));
      });
    });
    container.querySelectorAll("[data-jump-glossary]").forEach(function (el) {
      el.addEventListener("click", function () {
        state.c4GlossaryQuery = el.getAttribute("data-jump-glossary") || "";
        callSwitchC4Tab("glossary_evidence");
      });
    });
    container.querySelectorAll("[data-jump-ident]").forEach(function (el) {
      el.addEventListener("click", function () {
        var ident = el.getAttribute("data-jump-ident") || "";
        if (idx.schemaById[ident]) {
          callOpenSchemaModal(ident);
        } else if (isReconciliationIdent(ident)) {
          callSwitchC4Tab("reconciliations");
        } else if (idx.traceById[ident]) {
          state.c4TraceQuery = ident;
          callSwitchC4Tab("traceability");
        }
      });
    });
  }

  function resolveRepresentativeThemeId(nid) {
    var cand = collectDescendantThemeIds(idx, nid);
    if (!cand.length) return nid;
    var best = cand[0];
    var bestD = -1;
    cand.forEach(function (tid) {
      var tn = idx.nodeById[tid];
      var d = tn ? Number(tn.relation_degree || 0) : 0;
      if (d > bestD) { bestD = d; best = tid; }
    });
    return best;
  }

  function renderOccCardsList(list, labelHeader, isPrimGroup, isMemoireSection) {
    if (!list || !list.length) return "";
    var out = [];
    if (labelHeader) {
      out.push('<div style="font-size:0.7rem;font-weight:700;color:var(--text-subtle);margin:4px 0;">' + escapeHtml(labelHeader) + '</div>');
    }
    out.push('<div style="display:flex;flex-direction:column;gap:6px;margin-bottom:6px;">');
    list.forEach(function (occ) {
      var isMem = isMemoireSection || checkIsMemoire(occ);
      var pid = occ.part_id || occ.section_id || occ.tome_id || "";
      var ucidRaw = occ.compendium_unit_id || occ.unit_key || "";
      var ucid = ucidRaw ? (" · " + ucidRaw) : "";
      var mdFile = occ.file || (isMem ? "Compendium/Memoire.md" : "Compendium/Compendium.md");
      var href = safeHref(corpusHref(mdFile, occ.line_start));
      var modHref = occ.source_file ? safeHref(corpusHref(occ.source_file, 1)) : "";
      var pdfUrl = occ.pdf_page_start ? resolvePdfHref(isMem ? "memoire" : occ, occ.pdf_page_start) : "";
      var rangeStr = "L" + occ.line_start + (occ.line_end ? "–L" + occ.line_end : "");
      var pgStr = occ.pdf_page_start
        ? ("p. " + occ.pdf_page_start + (occ.pdf_page_end && occ.pdf_page_end !== occ.pdf_page_start ? "–" + occ.pdf_page_end : ""))
        : "";
      var minStr = occ.reading_minutes ? ("~" + occ.reading_minutes + " min") : "";
      var excerptHtml = "";
      if (occ.excerpt) {
        if (isPrimGroup || (isMem && list.length <= 2)) {
          excerptHtml = '<div class="excerpt-box">' + prdInlineHtml(occ.excerpt) + '</div>';
        } else {
          excerptHtml = '<details class="ann-details" style="font-size:0.74rem;"><summary style="cursor:pointer;color:var(--accent-text);">Aperçu du passage</summary><div class="excerpt-box" style="margin-top:4px;">' + prdInlineHtml(occ.excerpt) + '</div></details>';
        }
      }
      var planBtn = "";
      if (occ.unit_id) {
        planBtn = '<button type="button" class="btn btn-sm" data-jump-struct="' + escapeHtml(occ.unit_id) + '">Plan ↳</button>';
      } else if (ucidRaw && idx.structUnitByCompendiumUnitId[ucidRaw]) {
        planBtn = '<button type="button" class="btn btn-sm" data-jump-comp-unit="' + escapeHtml(ucidRaw) + '">Plan ↳</button>';
      }
      var pdfBtnLabel = isMem ? ("Memoire.pdf p. " + occ.pdf_page_start + " ↗") : ("PDF p. " + occ.pdf_page_start + " ↗");
      var mdLinkLabel = isMem ? ("Memoire.md #L" + occ.line_start) : ("MD #L" + occ.line_start);
      out.push(
        '<div class="occ-card' + (isPrimGroup ? ' primary' : '') + '">' +
          '<div style="display:flex;justify-content:space-between;gap:6px;align-items:center;flex-wrap:wrap;">' +
            '<div style="display:flex;align-items:center;gap:5px;flex-wrap:wrap;">' +
              (isMem ? renderWorkBadge(true, false) : '') +
              '<strong>' + escapeHtml(pid + ucid) + ' · ' + prdInlineHtml(occ.chapter || occ.section || "") + '</strong>' +
            '</div>' +
            '<span class="chip mono">' + escapeHtml([pgStr, minStr, rangeStr].filter(Boolean).join(" · ")) + '</span>' +
          '</div>' +
          (occ.section && occ.section !== occ.chapter ? '<div style="color:var(--text-muted);font-size:0.74rem;">' + prdInlineHtml(occ.section) + '</div>' : '') +
          excerptHtml +
          '<div class="chip-row" style="margin-top:2px;align-items:center;">' +
            (pdfUrl ? '<a class="btn btn-sm primary" href="' + escapeHtml(pdfUrl) + '" target="_blank" rel="noopener">' + escapeHtml(pdfBtnLabel) + '</a>' : '') +
            planBtn +
            (href ? '<a class="chip-link mono" href="' + escapeHtml(href) + '" target="_blank" rel="noopener">' + escapeHtml(mdLinkLabel) + '</a>' : '') +
            (modHref ? '<a class="chip-link mono" href="' + escapeHtml(modHref) + '" target="_blank" rel="noopener">Manuscrit ↗</a>' : '') +
            ((occ.role_in_unit || occ.role_in_tome) ? '<span class="chip">' + escapeHtml(occ.role_in_unit || occ.role_in_tome) + '</span>' : '') +
          '</div>' +
        '</div>'
      );
    });
    out.push('</div>');
    return out.join("");
  }

  function renderInspectorTheme(n) {
    var body = document.getElementById("inspector-body");
    if (!body || !n) return;
    var dColor = getNodeColor(n, idx);
    var dom = idx.domainById[n.domain_id];
    var outRels = idx.outRelations[n.node_id] || [];
    var inRels = idx.inRelations[n.node_id] || [];
    var isMemOrigin = checkIsMemoire(n);
    var hasMemoirePresence = isMemOrigin ||
      (Array.isArray(n.ouvrages_present) && n.ouvrages_present.indexOf("memoire") !== -1) ||
      (Array.isArray(n.occurrences) && n.occurrences.some(function (o) { return checkIsMemoire(o); }));

    var html = [];
    html.push('<div class="inspector-sticky-head">');
    html.push('<div class="chip-row" style="margin-bottom:6px;align-items:center;">');
    if (n.domain_id) {
      html.push('<span class="chip" style="border-color:' + escapeHtml(dColor) + ';color:' + escapeHtml(dColor) + ';">' + escapeHtml(n.domain_id + (dom ? " · " + truncate(dom.title, 26) : "")) + '</span>');
    }
    if (hasMemoirePresence) {
      html.push(renderWorkBadge(true, false));
    }
    html.push('<span class="chip">' + escapeHtml(n.node_kind) + '</span>');
    if (n.canonical_slug) html.push('<span class="chip mono">' + escapeHtml(n.canonical_slug) + '</span>');
    html.push('<button type="button" class="btn btn-sm btn-ghost" id="insp-copy-link" title="Copier le lien ancré vers ce nœud" style="margin-inline-start:auto;">Copier le lien</button>');
    html.push('</div>');
    html.push('<h3 class="inspector-node-title" style="margin:0 0 6px 0;">' + prdInlineHtml(n.title) + '</h3>');
    if (n.summary) {
      html.push('<p style="margin:0;color:var(--text-muted);font-size:0.79rem;line-height:1.5;">' + prdInlineHtml(n.summary) + '</p>');
    }
    html.push('</div>');

    html.push('<div class="chip-row">');
    html.push('<button type="button" class="btn btn-sm primary insp-goto-mm" id="insp-goto-mm">Voir MindMap</button>');
    if (n.primary_struct_unit_id || (n.occurrences && n.occurrences[0] && n.occurrences[0].unit_id) || (n.owner_chapter && idx.structUnitByCompendiumUnitId[n.owner_chapter])) {
      html.push('<button type="button" class="btn btn-sm insp-goto-st" id="insp-goto-st">Voir Plan (Vue 2)</button>');
    }
    html.push('<button type="button" class="btn btn-sm" id="insp-goto-sy">Voir Graphe (1 saut)</button>');
    html.push('<button type="button" class="btn btn-sm" id="insp-set-a">Départ A</button>');
    html.push('<button type="button" class="btn btn-sm" id="insp-set-b">Arrivée B</button>');
    if (n.owner_chapter) {
      var isRead = typeof ctx.isUnitRead === "function" ? ctx.isUnitRead(n.owner_chapter) : false;
      html.push('<button type="button" class="btn btn-sm read-badge-btn' + (isRead ? ' is-read' : '') + '" id="insp-toggle-read" data-read-unit="' + escapeHtml(n.owner_chapter) + '" aria-pressed="' + (isRead ? 'true' : 'false') + '">' + (isRead ? '✓ Lu' : '★ À lire') + '</button>');
    }
    html.push('</div>');

    // Carte d'accès direct au Compendium pour les niveaux macro (Niv. 1 à 4)
    if (n.node_kind !== "theme") {
      var primStruct = n.primary_struct_unit_id ? idx.structUnitById[n.primary_struct_unit_id] : null;
      var chMetaMacro = n.owner_chapter ? idx.chapterByCompendiumUnitId[n.owner_chapter] : null;
      var macroIsMem = checkIsMemoire(primStruct || chMetaMacro || "compendium");
      var pStart = n.pdf_page_start || (primStruct && primStruct.pdf_page_start) || (chMetaMacro && chMetaMacro.pdf_page_start) || null;
      var pEnd = n.pdf_page_end || (primStruct && primStruct.pdf_page_end) || (chMetaMacro && chMetaMacro.pdf_page_end) || pStart;
      var rMin = n.reading_minutes || (primStruct && primStruct.reading_minutes) || (chMetaMacro && chMetaMacro.reading_minutes) || null;
      var gqText = n.guiding_question || (primStruct && primStruct.guiding_question) || (chMetaMacro && chMetaMacro.guiding_question) || "";
      var excText = n.excerpt || (primStruct && primStruct.excerpt) || (chMetaMacro && chMetaMacro.excerpt) || "";
      var mdLineMacro = (primStruct && primStruct.line_start) || (chMetaMacro && chMetaMacro.line_start) || 1;
      var mdFileMacro = (primStruct && primStruct.file) || (chMetaMacro && chMetaMacro.file) || (macroIsMem ? "Compendium/Memoire.md" : "Compendium/Compendium.md");
      var mdNameMacro = macroIsMem ? "Memoire.md" : "Compendium.md";
      var pageRangeLabel = pStart ? ("p. " + pStart + (pEnd && pEnd !== pStart ? "–" + pEnd : "")) : "";

      html.push('<div class="inspector-section"><div class="section-label">' + (macroIsMem ? 'Accès direct au Mémoire professionnel' : 'Accès direct au Compendium') + '</div>');
      html.push('<div class="reading-card">');
      html.push('<div style="display:flex;justify-content:space-between;align-items:center;gap:6px;flex-wrap:wrap;">');
      html.push('<strong>' + prdInlineHtml(primStruct ? primStruct.title : (chMetaMacro ? chMetaMacro.chapter_title : n.title)) + '</strong>');
      if (pageRangeLabel || rMin) {
        html.push('<span class="chip mono">' + escapeHtml([pageRangeLabel, rMin ? ("~" + rMin + " min") : ""].filter(Boolean).join(" · ")) + '</span>');
      }
      html.push('</div>');
      if (gqText) html.push('<div class="guiding-q-box"><strong>Question directrice :</strong> ' + prdInlineHtml(gqText) + '</div>');
      if (excText) html.push('<div class="excerpt-box">' + prdInlineHtml(excText) + '</div>');
      html.push('<div class="chip-row">');
      var macroPdfUrl = pStart ? resolvePdfHref(primStruct || chMetaMacro || "compendium", pStart) : "";
      var macroMdUrl = safeHref(corpusHref(mdFileMacro, mdLineMacro));
      if (macroPdfUrl) {
        html.push('<a class="btn btn-sm primary" href="' + escapeHtml(macroPdfUrl) + '" target="_blank" rel="noopener">Lire dans le PDF (p. ' + pStart + ') ↗</a>');
      }
      if (primStruct) {
        html.push('<button type="button" class="btn btn-sm" data-jump-struct="' + escapeHtml(primStruct.unit_id) + '">Plan du chapitre (Vue 2)</button>');
      }
      if (macroMdUrl) {
        html.push('<a class="chip-link mono" href="' + escapeHtml(macroMdUrl) + '" target="_blank" rel="noopener">' + escapeHtml(mdNameMacro) + ' #L' + mdLineMacro + '</a>');
      }
      html.push('</div>');
      if (primStruct && Array.isArray(primStruct.children) && primStruct.children.length) {
        html.push('<div style="margin-top:4px;"><div style="font-size:0.7rem;font-weight:700;color:var(--text-subtle);margin-bottom:4px;">Sections à explorer :</div><div class="chip-row">');
        primStruct.children.slice(0, 10).forEach(function (subCh) {
          var subPg = subCh.pdf_page_start ? (" · p. " + subCh.pdf_page_start) : "";
          html.push('<button type="button" class="chip clickable" data-jump-struct="' + escapeHtml(subCh.unit_id) + '">' + prdInlineHtml(truncate(subCh.title, 34)) + escapeHtml(subPg) + '</button>');
        });
        html.push('</div></div>');
      }
      html.push('</div></div>');
    }

    // Métadonnées Compendium / Mémoire & attributs transversaux
    html.push('<div class="inspector-section"><div class="section-label">Attributs Compendium &amp; transversaux</div><div class="chip-row">');
    if (n.owner_chapter) {
      var ownerIsMem = checkIsMemoire(n.owner_chapter);
      html.push('<button type="button" class="chip clickable mono' + (ownerIsMem ? ' work-badge work-badge-memoire' : '') + '" data-jump-comp-unit="' + escapeHtml(n.owner_chapter) + '" title="Ouvrir ' + escapeHtml(n.owner_chapter) + ' dans le plan">Propriétaire : ' + escapeHtml(n.owner_chapter) + '</button>');
    }
    ((n.parts_present && n.parts_present.length) ? n.parts_present : (n.tomes_present || [])).forEach(function (t) {
      var isMemSec = checkIsMemoire(t);
      html.push('<span class="chip' + (isMemSec ? ' work-badge work-badge-memoire' : '') + '">' + escapeHtml(t) + '</span>');
    });
    (n.autonomy_levels || []).forEach(function (a) { html.push('<span class="chip mono">' + escapeHtml(a) + '</span>'); });
    (n.roles || []).forEach(function (r) { html.push('<span class="chip">' + escapeHtml(r) + '</span>'); });
    (n.horizons || (n.horizon ? [n.horizon] : [])).forEach(function (h) { html.push('<span class="chip">' + escapeHtml(h) + '</span>'); });
    (n.roles_in_tome || []).forEach(function (rt) { html.push('<span class="chip">' + escapeHtml(rt) + '</span>'); });
    html.push('</div></div>');

    if (n.glossary_terms && n.glossary_terms.length) {
      html.push('<div class="inspector-section"><div class="section-label">Vedettes du glossaire associées (' + n.glossary_terms.length + ')</div><div class="chip-row">');
      n.glossary_terms.forEach(function (gt) {
        var baseTerm = String(gt || "").replace(/\s*\([^)]*\)\s*$/, "").trim();
        var gEntry = idx.glossaryByFr[normalizeText(baseTerm)];
        var defTip = gEntry ? (gEntry.definition || gEntry.expansion_fr || "Voir dans le glossaire") : "Voir dans le glossaire";
        html.push('<button type="button" class="chip clickable" data-jump-glossary="' + escapeHtml(baseTerm) + '" title="' + escapeHtml(defTip) + '">' + prdInlineHtml(gt) + '</button>');
      });
      html.push('</div></div>');
    }

    if (n.identifiers && n.identifiers.length) {
      html.push('<div class="inspector-section"><div class="section-label">Identifiants détectés (' + n.identifiers.length + ')</div><div class="chip-row">');
      n.identifiers.slice(0, 28).forEach(function (idStr) {
        var isLinkable = Boolean(idx.schemaById[idStr] || idx.traceById[idStr] || isReconciliationIdent(idStr));
        var isMemId = checkIsMemoire(idStr);
        if (isLinkable) {
          html.push('<button type="button" class="chip clickable mono' + (isMemId ? ' work-badge work-badge-memoire' : '') + '" data-jump-ident="' + escapeHtml(idStr) + '" title="Ouvrir la fiche ' + escapeHtml(idStr) + '">' + escapeHtml(idStr) + '</button>');
        } else {
          html.push('<span class="chip mono' + (isMemId ? ' work-badge work-badge-memoire' : '') + '">' + escapeHtml(idStr) + '</span>');
        }
      });
      if (n.identifiers.length > 28) html.push('<span class="chip">+' + (n.identifiers.length - 28) + '</span>');
      html.push('</div></div>');
    }

    // Occurrences et liens séparés Compendium / Mémoire professionnel
    var allOccs = Array.isArray(n.occurrences) ? n.occurrences : [];
    var compOccs = allOccs.filter(function (o) { return !checkIsMemoire(o); });
    var memOccs = allOccs.filter(function (o) { return checkIsMemoire(o); });
    var aggOccCount = Number(n.occurrence_count || allOccs.length || 0);

    // Bloc Compendium (préserve intégralement les intitulés attendus par les tests)
    if (compOccs.length > 0 || !isMemOrigin) {
      html.push('<div class="inspector-section"><div class="section-label">Occurrences vérifiées dans le Compendium (' + (compOccs.length || (allOccs.length === 0 ? aggOccCount : 0)) + ')</div>');
      if (compOccs.length === 0) {
        html.push('<div style="color:var(--text-muted);font-size:0.76rem;">Nœud hiérarchique agrégateur (' + (idx.descendantCount[n.node_id] || 0) + ' descendants · ' + aggOccCount + ' ancrages cumulés dans ' + ((n.units_present || []).length) + ' unités).</div>');
      } else {
        var primCompOccs = compOccs.filter(function (o) { return Boolean(o.is_primary); });
        var secCompOccs = compOccs.filter(function (o) { return !o.is_primary; });
        html.push(renderOccCardsList(primCompOccs, primCompOccs.length ? "Section maîtresse à lire" : "", true, false));
        html.push(renderOccCardsList(secCompOccs, primCompOccs.length && secCompOccs.length ? "Mentions et applications transversales" : "", false, false));
      }
      html.push('</div>');
    }

    // Bloc Mémoire professionnel (affiché dès que le thème possède des occurrences Mémoire)
    if (memOccs.length > 0) {
      var primMemOccs = memOccs.filter(function (o) { return Boolean(o.is_primary); });
      var secMemOccs = memOccs.filter(function (o) { return !o.is_primary; });
      html.push(
        '<div class="inspector-section">' +
          '<div class="section-label" style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;">' +
            '<span>Occurrences vérifiées dans le Mémoire professionnel (' + memOccs.length + ')</span>' +
            renderWorkBadge(true, false) +
          '</div>'
      );
      if (primMemOccs.length) {
        html.push(renderOccCardsList(primMemOccs, "Section maîtresse à lire", true, true));
        html.push(renderOccCardsList(secMemOccs, secMemOccs.length ? "Mentions et applications transversales" : "", false, true));
      } else {
        html.push(renderOccCardsList(memOccs, "", false, true));
      }
      html.push('</div>');
    }

    // Schémas de vulgarisation (SCH-*) & figures du Mémoire (FIG-MEM-*) associés
    var nodeSchemas = [];
    function addNodeSchemaId(sid) {
      if (sid && idx.schemaById[sid] && nodeSchemas.indexOf(sid) === -1) {
        nodeSchemas.push(sid);
      }
    }
    (Array.isArray(n.compendium_schemas) ? n.compendium_schemas : []).forEach(addNodeSchemaId);
    (Array.isArray(n.memoire_figures) ? n.memoire_figures : []).forEach(addNodeSchemaId);
    (Array.isArray(n.figures) ? n.figures : []).forEach(addNodeSchemaId);
    (Array.isArray(n.schemas) ? n.schemas : []).forEach(addNodeSchemaId);
    if (n.canonical_slug && idx.schemasBySlug && Array.isArray(idx.schemasBySlug[n.canonical_slug])) {
      idx.schemasBySlug[n.canonical_slug].forEach(addNodeSchemaId);
    }
    (Array.isArray(n.identifiers) ? n.identifiers : []).forEach(function (idStr) {
      if (idx.schemaById[idStr]) addNodeSchemaId(idStr);
    });
    if (isMemOrigin && n.owner_chapter && idx.schemasByUnit && Array.isArray(idx.schemasByUnit[n.owner_chapter])) {
      idx.schemasByUnit[n.owner_chapter].forEach(addNodeSchemaId);
    }
    if (nodeSchemas.length) {
      var displayedSchemas = nodeSchemas;
      if (nodeSchemas.length > 8) {
        var memSids = nodeSchemas.filter(function (sid) { return checkIsMemoire(idx.schemaById[sid]); });
        var compSids = nodeSchemas.filter(function (sid) { return !checkIsMemoire(idx.schemaById[sid]); });
        if (memSids.length && compSids.length) {
          var memTake = memSids.slice(0, 3);
          var compTake = compSids.slice(0, 8 - memTake.length);
          displayedSchemas = compTake.concat(memTake);
        } else {
          displayedSchemas = nodeSchemas.slice(0, 8);
        }
      }
      html.push(renderSchemaCardsHtml(displayedSchemas));
      if (nodeSchemas.length > displayedSchemas.length) {
        html.push('<div style="font-size:0.74rem;color:var(--text-muted);">+' + (nodeSchemas.length - displayedSchemas.length) + ' autre(s) schéma(s) ou figure(s) visibles dans l\'onglet Vue 4 « Galerie des ' + ((idx.schemas && idx.schemas.length) || 170) + ' schémas &amp; figures ».</div>');
      }
    }

    // Ordre de lecture suggéré (amont / aval)
    html.push(renderReadingOrderBox(n, outRels, inRels));

    // Interrelations sortantes / entrantes
    html.push('<div class="inspector-section"><div class="section-label">Interrelations sortantes (' + outRels.length + ')</div>');
    if (outRels.length === 0) {
      html.push('<div style="color:var(--text-muted);font-size:0.76rem;">Aucune arête sortante.</div>');
    } else {
      html.push('<div style="display:flex;flex-direction:column;gap:6px;">');
      outRels.forEach(function (r) {
        var rt = idx.relTypeById[r.type] || { label: r.type };
        var relColor = getRelColor(r.type);
        var tgt = idx.nodeById[r.target];
        var relSecsOut = (Array.isArray(r.parts) && r.parts.length) ? r.parts : (r.tomes || []);
        var relMemOut = isRelMemoire(r, n, tgt);
        html.push(
          '<button type="button" class="rel-card" data-jump-node="' + escapeHtml(r.target) + '" style="border-left-color:' + escapeHtml(relColor) + ';text-align:left;width:100%;font:inherit;color:inherit;">' +
            '<div style="display:flex;justify-content:space-between;gap:6px;width:100%;align-items:center;flex-wrap:wrap;">' +
              '<span style="color:' + escapeHtml(relColor) + ';font-weight:700;font-size:0.7rem;">→ ' + escapeHtml(rt.label) + '</span>' +
              '<span style="display:inline-flex;align-items:center;gap:4px;">' +
                (relMemOut ? renderWorkBadge(true, false) : '') +
                '<span class="mono" style="font-size:0.68rem;">' + escapeHtml(relSecsOut.join(", ")) + '</span>' +
              '</span>' +
            '</div>' +
            '<div><strong>' + prdInlineHtml(tgt ? tgt.title : r.target) + '</strong></div>' +
            '<div style="color:var(--text-muted);font-size:0.74rem;">' + prdInlineHtml(r.label) + ' — ' + prdInlineHtml(r.justification) + '</div>' +
          '</button>'
        );
      });
      html.push('</div>');
    }
    html.push('</div>');

    html.push('<div class="inspector-section"><div class="section-label">Interrelations entrantes (' + inRels.length + ')</div>');
    if (inRels.length === 0) {
      html.push('<div style="color:var(--text-muted);font-size:0.76rem;">Aucune arête entrante.</div>');
    } else {
      html.push('<div style="display:flex;flex-direction:column;gap:6px;">');
      inRels.forEach(function (r) {
        var rt = idx.relTypeById[r.type] || { label: r.type };
        var relColor = getRelColor(r.type);
        var src = idx.nodeById[r.source];
        var relSecsIn = (Array.isArray(r.parts) && r.parts.length) ? r.parts : (r.tomes || []);
        var relMemIn = isRelMemoire(r, src, n);
        html.push(
          '<button type="button" class="rel-card" data-jump-node="' + escapeHtml(r.source) + '" style="border-left-color:' + escapeHtml(relColor) + ';text-align:left;width:100%;font:inherit;color:inherit;">' +
            '<div style="display:flex;justify-content:space-between;gap:6px;width:100%;align-items:center;flex-wrap:wrap;">' +
              '<span style="color:' + escapeHtml(relColor) + ';font-weight:700;font-size:0.7rem;">← ' + escapeHtml(rt.label) + '</span>' +
              '<span style="display:inline-flex;align-items:center;gap:4px;">' +
                (relMemIn ? renderWorkBadge(true, false) : '') +
                '<span class="mono" style="font-size:0.68rem;">' + escapeHtml(relSecsIn.join(", ")) + '</span>' +
              '</span>' +
            '</div>' +
            '<div><strong>' + prdInlineHtml(src ? src.title : r.source) + '</strong></div>' +
            '<div style="color:var(--text-muted);font-size:0.74rem;">' + prdInlineHtml(r.label) + ' — ' + prdInlineHtml(r.justification) + '</div>' +
          '</button>'
        );
      });
      html.push('</div>');
    }
    html.push('</div>');

    clearElement(body);
    body.innerHTML = html.join("");
    body.scrollTop = 0;
    if (typeof ctx.setInspectorOpen === "function") ctx.setInspectorOpen(true);
    safeBindKeyboard(body);
    bindInspectorInteractiveLinks(body);
    bindCopyLinkButton(body);

    var bRead = document.getElementById("insp-toggle-read");
    if (bRead) {
      bRead.addEventListener("click", function () {
        if (typeof ctx.toggleUnitRead === "function") {
          ctx.toggleUnitRead(bRead.getAttribute("data-read-unit"));
        }
      });
    }
    var bSt = document.getElementById("insp-goto-st");
    if (bSt) {
      bSt.addEventListener("click", function () {
        var targetSu = n.primary_struct_unit_id ||
          (n.occurrences && n.occurrences[0] && n.occurrences[0].unit_id) ||
          (n.owner_chapter && idx.structUnitByCompendiumUnitId[n.owner_chapter] && idx.structUnitByCompendiumUnitId[n.owner_chapter].unit_id);
        if (targetSu) {
          callSwitchView("structure");
          selectStructUnit(targetSu, true);
        }
      });
    }
    var bMm = document.getElementById("insp-goto-mm");
    if (bMm) {
      bMm.addEventListener("click", function () {
        if (typeof ctx.ensureThemeNodeVisibleUnderFilters === "function") {
          ctx.ensureThemeNodeVisibleUnderFilters(n.node_id);
        }
        callSwitchView("mindmap");
        selectThemeNode(n.node_id, true);
      });
    }
    var bSy = document.getElementById("insp-goto-sy");
    if (bSy) {
      bSy.addEventListener("click", function () {
        if (typeof ctx.ensureThemeNodeVisibleUnderFilters === "function") {
          ctx.ensureThemeNodeVisibleUnderFilters(n.node_id);
        }
        state.syEgo = "1";
        state.syPositions = null;
        document.querySelectorAll("[data-sy-ego]").forEach(function (b) {
          b.classList.toggle("active", b.getAttribute("data-sy-ego") === "1");
        });
        callSwitchView("synaptic");
        selectThemeNode(n.node_id, true);
      });
    }
    var bA = document.getElementById("insp-set-a");
    if (bA) {
      bA.addEventListener("click", function () {
        var thId = resolveRepresentativeThemeId(n.node_id);
        if (typeof ctx.ensureThemeNodeVisibleUnderFilters === "function") {
          ctx.ensureThemeNodeVisibleUnderFilters(thId);
        }
        state.pathStart = thId;
        var startEl = document.getElementById("path-start");
        if (startEl) startEl.value = thId;
        callSwitchView("synaptic");
        if (state.pathStart && state.pathEnd && ctx.views && typeof ctx.views.runShortestPathUI === "function") {
          ctx.views.runShortestPathUI();
        }
      });
    }
    var bB = document.getElementById("insp-set-b");
    if (bB) {
      bB.addEventListener("click", function () {
        var thId = resolveRepresentativeThemeId(n.node_id);
        if (typeof ctx.ensureThemeNodeVisibleUnderFilters === "function") {
          ctx.ensureThemeNodeVisibleUnderFilters(thId);
        }
        state.pathEnd = thId;
        var endEl = document.getElementById("path-end");
        if (endEl) endEl.value = thId;
        callSwitchView("synaptic");
        if (state.pathStart && state.pathEnd && ctx.views && typeof ctx.views.runShortestPathUI === "function") {
          ctx.views.runShortestPathUI();
        }
      });
    }
  }

  function renderInspectorStructWorkGroup(wg) {
    var body = document.getElementById("inspector-body");
    if (!body || !wg) return;
    var accessTitle = wg.isMemoire ? "Accès direct au Mémoire professionnel" : "Accès direct au Compendium";
    var pdfUrl = resolvePdfHref(wg.ouvrage, 1);
    var mdUrl = safeHref(corpusHref(wg.mdFile, 1));
    var html = [];
    html.push('<div class="inspector-sticky-head">');
    html.push('<div class="chip-row" style="margin-bottom:6px;align-items:center;">');
    html.push(renderWorkBadge(wg.isMemoire, true));
    html.push('<span class="chip mono">' + wg.sectionsCount + ' sections · ' + wg.unitsCount + ' unités</span>');
    html.push('<span class="chip mono">' + wg.pdfPages + ' p. PDF</span>');
    html.push('<span class="chip mono">' + wg.schemasCount + (wg.isMemoire ? ' figures' : ' schémas') + '</span>');
    html.push('<button type="button" class="btn btn-sm btn-ghost" id="insp-copy-link" title="Copier le lien ancré vers cet ouvrage" style="margin-inline-start:auto;">Copier le lien</button>');
    html.push('</div>');
    html.push('<h3 class="inspector-node-title" style="margin:0 0 6px 0;">' + prdInlineHtml(wg.title) + '</h3>');
    html.push('<p style="margin:0;color:var(--text-muted);font-size:0.79rem;line-height:1.5;">' + prdInlineHtml(wg.summary) + '</p>');
    html.push('</div>');

    html.push('<div class="inspector-section"><div class="section-label">' + accessTitle + '</div>');
    html.push('<div class="reading-card">');
    html.push('<div class="chip-row" style="align-items:center;">');
    html.push('<span class="chip mono">' + wg.readCount + ' / ' + wg.unitsCount + ' lues</span>');
    if (wg.headingsCount) html.push('<span class="chip mono">' + wg.headingsCount + ' titres</span>');
    if (wg.wordsCount) html.push('<span class="chip">' + wg.wordsCount.toLocaleString("fr-CA") + ' mots</span>');
    html.push('</div>');
    html.push('<div class="chip-row" style="align-items:center;">');
    if (pdfUrl) {
      html.push('<a class="btn btn-sm primary" href="' + escapeHtml(pdfUrl) + '" target="_blank" rel="noopener">Ouvrir ' + (wg.isMemoire ? 'Memoire.pdf' : 'Compendium.pdf') + ' (' + wg.pdfPages + ' p.) ↗</a>');
    }
    if (mdUrl) {
      html.push('<a class="chip-link mono" href="' + escapeHtml(mdUrl) + '" target="_blank" rel="noopener">' + escapeHtml(wg.mdLabel) + ' #L1</a>');
    }
    html.push('</div>');
    html.push('</div></div>');

    if (wg.files && wg.files.length) {
      html.push('<div class="inspector-section"><div class="section-label">Sections de l\'ouvrage (' + wg.files.length + ')</div><div class="chip-row">');
      wg.files.forEach(function (f) {
        var sid = f.section_id || f.tome_id || "";
        var firstUnit = Array.isArray(f.tree) && f.tree[0] ? f.tree[0].unit_id : "";
        var lbl = sid + (f.title ? (" · " + truncate(f.title, 28)) : "");
        if (firstUnit) {
          html.push('<button type="button" class="chip clickable' + (wg.isMemoire ? ' work-badge work-badge-memoire' : '') + '" data-jump-struct="' + escapeHtml(firstUnit) + '">' + prdInlineHtml(lbl) + '</button>');
        } else {
          html.push('<span class="chip mono">' + escapeHtml(lbl) + '</span>');
        }
      });
      html.push('</div></div>');
    }

    clearElement(body);
    body.innerHTML = html.join("");
    body.scrollTop = 0;
    if (typeof ctx.setInspectorOpen === "function") ctx.setInspectorOpen(true);
    safeBindKeyboard(body);
    bindInspectorInteractiveLinks(body);
    bindCopyLinkButton(body);
  }

  function renderInspectorStruct(u) {
    var body = document.getElementById("inspector-body");
    if (!body || !u) return;

    var wg = getWorkGroupMeta(u);
    if (wg) {
      renderInspectorStructWorkGroup(wg);
      return;
    }

    var isMem = checkIsMemoire(u);
    var stFile = u.file || (isMem ? "Compendium/Memoire.md" : "Compendium/Compendium.md");
    var href = safeHref(corpusHref(stFile, u.line_start));
    var stPdfUrl = u.pdf_page_start ? resolvePdfHref(u, u.pdf_page_start) : "";
    var stSrcHref = u.source_file ? safeHref(corpusHref(u.source_file, 1)) : "";
    var unitReadKey = u.compendium_unit_id || u.unit_key || "";
    var chapMeta = idx.chapterByUnitId[u.unit_id] || (unitReadKey ? idx.chapterByCompendiumUnitId[unitReadKey] : null) || null;
    var structColor = typeof getStructNodeColor === "function" ? getStructNodeColor(u.kind) : "var(--accent-bright)";
    var linkedIds = (idx.themesByStructUnit[u.unit_id] || []).slice();
    if (chapMeta && Array.isArray(chapMeta.themes_addressed)) {
      chapMeta.themes_addressed.forEach(function (slug) {
        var tn = idx.nodeBySlug[slug];
        if (tn && linkedIds.indexOf(tn.node_id) === -1) linkedIds.push(tn.node_id);
      });
    }

    var html = [];
    html.push('<div class="inspector-sticky-head">');
    html.push('<div class="chip-row" style="margin-bottom:6px;align-items:center;">');
    html.push(renderWorkBadge(isMem, false));
    html.push('<span class="chip" style="border-color:' + escapeHtml(structColor) + ';color:' + escapeHtml(structColor) + ';">' + escapeHtml(u.section_id || u.tome_id) + '</span>');
    if (unitReadKey) html.push('<span class="chip mono">' + escapeHtml(unitReadKey) + '</span>');
    html.push('<span class="chip mono">H' + u.level + ' · ' + escapeHtml(u.kind) + '</span>');
    if (u.pdf_page_start) {
      var pgLbl = "p. " + u.pdf_page_start + (u.pdf_page_end && u.pdf_page_end !== u.pdf_page_start ? "–" + u.pdf_page_end : "");
      html.push('<span class="chip mono">' + escapeHtml(pgLbl) + '</span>');
    }
    html.push('<span class="chip mono">L' + u.line_start + '–L' + u.line_end + '</span>');
    html.push('<span class="chip">' + Number(u.word_count || 0).toLocaleString("fr-CA") + ' mots' + (u.reading_minutes ? " · ~" + u.reading_minutes + " min" : "") + '</span>');
    html.push('<button type="button" class="btn btn-sm btn-ghost" id="insp-copy-link" title="Copier le lien ancré vers cette section" style="margin-inline-start:auto;">Copier le lien</button>');
    html.push('</div>');
    html.push('<h3 class="inspector-node-title" style="margin:0 0 4px 0;">' + prdInlineHtml(u.title) + '</h3>');
    if (u.part_title) html.push('<div style="font-size:0.76rem;color:var(--text-muted);">Section parente : ' + prdInlineHtml(u.part_title) + '</div>');
    html.push('</div>');

    var accessHeading = isMem ? "Accès direct au Mémoire professionnel" : "Accès direct au Compendium";
    var pdfBtnTxt = isMem
      ? ("Lire dans Memoire.pdf (p. " + u.pdf_page_start + ") ↗")
      : ("Lire dans le PDF (p. " + u.pdf_page_start + ") ↗");
    var mdLinkTxt = isMem
      ? ("Memoire.md #L" + u.line_start)
      : ("Ouvrir " + truncate(u.filename || stFile, 24) + " #L" + u.line_start);

    html.push('<div class="inspector-section"><div class="section-label">' + accessHeading + '</div>');
    if (chapMeta && chapMeta.summary) {
      html.push('<p style="margin:4px 0 6px 0;font-size:0.79rem;color:var(--text-muted);line-height:1.5;">' + prdInlineHtml(chapMeta.summary) + '</p>');
    }
    if (u.guiding_question) {
      html.push('<div class="guiding-q-box" style="margin-bottom:6px;"><strong>Question directrice :</strong> ' + prdInlineHtml(u.guiding_question) + '</div>');
    }
    if (u.excerpt) {
      html.push('<div class="excerpt-box" style="margin-bottom:6px;">' + prdInlineHtml(u.excerpt) + '</div>');
    }

    html.push('<div class="chip-row" style="align-items:center;">');
    if (stPdfUrl) {
      html.push('<a class="btn btn-sm primary" href="' + escapeHtml(stPdfUrl) + '" target="_blank" rel="noopener">' + escapeHtml(pdfBtnTxt) + '</a>');
    }
    if (href) {
      html.push('<a class="chip-link mono" href="' + escapeHtml(href) + '" target="_blank" rel="noopener">' + escapeHtml(mdLinkTxt) + '</a>');
    }
    if (stSrcHref) {
      html.push('<a class="chip-link mono" href="' + escapeHtml(stSrcHref) + '" target="_blank" rel="noopener">Manuscrit ↗</a>');
    }
    if (unitReadKey) {
      var stIsRead = typeof ctx.isUnitRead === "function" ? ctx.isUnitRead(unitReadKey) : false;
      html.push('<button type="button" class="btn btn-sm read-badge-btn' + (stIsRead ? ' is-read' : '') + '" id="insp-st-toggle-read" data-read-unit="' + escapeHtml(unitReadKey) + '" aria-pressed="' + (stIsRead ? 'true' : 'false') + '">' + (stIsRead ? '✓ Lu' : '★ À lire') + '</button>');
    }
    html.push('</div></div>');

    var structSchemas = [];
    if (u.identifiers && u.identifiers.length) {
      u.identifiers.forEach(function (idStr) {
        if (idx.schemaById[idStr] && structSchemas.indexOf(idStr) === -1) structSchemas.push(idStr);
      });
    }
    if (unitReadKey && idx.schemasByUnit && Array.isArray(idx.schemasByUnit[unitReadKey])) {
      if (!structSchemas.length || u.kind === "chapter" || u.kind === "annex") {
        idx.schemasByUnit[unitReadKey].forEach(function (sid) {
          if (structSchemas.indexOf(sid) === -1) structSchemas.push(sid);
        });
      }
    }
    if (structSchemas.length) {
      html.push(renderSchemaCardsHtml(structSchemas.slice(0, 6)));
    }

    html.push('<div class="inspector-section"><div class="section-label">Thèmes associés (' + linkedIds.length + ')</div>');
    if (linkedIds.length === 0) {
      html.push('<div style="color:var(--text-muted);font-size:0.76rem;">Aucun thème rattaché directement à ce sous-titre (consultez le chapitre parent).</div>');
    } else {
      html.push('<div class="chip-row">');
      linkedIds.forEach(function (tid) {
        var tn = idx.nodeById[tid];
        if (!tn) return;
        var dc = getNodeColor(tn, idx);
        var tnMemPrefix = checkIsMemoire(tn) ? "[M] " : "";
        html.push('<button type="button" class="chip clickable" data-jump-theme="' + escapeHtml(tid) + '" style="border-color:' + escapeHtml(dc) + ';">' + escapeHtml(tnMemPrefix) + prdInlineHtml((tn.domain_id || "") + " · " + tn.title) + '</button>');
      });
      html.push('</div>');
    }
    html.push('</div>');

    if (u.identifiers && u.identifiers.length) {
      html.push('<div class="inspector-section"><div class="section-label">Identifiants dans cette section (' + u.identifiers.length + ')</div><div class="chip-row">');
      u.identifiers.slice(0, 32).forEach(function (idStr) {
        var isLinkable = Boolean(idx.schemaById[idStr] || idx.traceById[idStr] || isReconciliationIdent(idStr));
        var isMemId = checkIsMemoire(idStr);
        if (isLinkable) {
          html.push('<button type="button" class="chip clickable mono' + (isMemId ? ' work-badge work-badge-memoire' : '') + '" data-jump-ident="' + escapeHtml(idStr) + '">' + escapeHtml(idStr) + '</button>');
        } else {
          html.push('<span class="chip mono' + (isMemId ? ' work-badge work-badge-memoire' : '') + '">' + escapeHtml(idStr) + '</span>');
        }
      });
      html.push('</div></div>');
    }

    clearElement(body);
    body.innerHTML = html.join("");
    body.scrollTop = 0;
    if (typeof ctx.setInspectorOpen === "function") ctx.setInspectorOpen(true);
    safeBindKeyboard(body);
    bindInspectorInteractiveLinks(body);
    bindCopyLinkButton(body);

    var stReadBtn = document.getElementById("insp-st-toggle-read");
    if (stReadBtn) {
      stReadBtn.addEventListener("click", function () {
        if (typeof ctx.toggleUnitRead === "function") {
          ctx.toggleUnitRead(stReadBtn.getAttribute("data-read-unit"));
        }
      });
    }
    body.querySelectorAll("[data-jump-theme]").forEach(function (el) {
      el.addEventListener("click", function () {
        var tid = el.getAttribute("data-jump-theme");
        if (typeof ctx.ensureThemeNodeVisibleUnderFilters === "function") {
          ctx.ensureThemeNodeVisibleUnderFilters(tid);
        }
        callSwitchView("mindmap");
        selectThemeNode(tid, true);
      });
    });
  }

  function renderInspectorRelation(rel) {
    var body = document.getElementById("inspector-body");
    if (!body || !rel) return;
    var rt = idx.relTypeById[rel.type] || { label: rel.type, description: "" };
    var relColor = getRelColor(rel.type);
    var src = idx.nodeById[rel.source];
    var tgt = idx.nodeById[rel.target];
    var relSecs = (Array.isArray(rel.parts) && rel.parts.length) ? rel.parts : (rel.tomes || []);
    var relMem = isRelMemoire(rel, src, tgt);
    var srcMem = Boolean(src && checkIsMemoire(src)) || String(rel.source || "").indexOf("THM_mem-") === 0;
    var tgtMem = Boolean(tgt && checkIsMemoire(tgt)) || String(rel.target || "").indexOf("THM_mem-") === 0;

    clearElement(body);
    body.innerHTML = [
      '<div class="inspector-sticky-head">',
        '<div class="chip-row" style="margin-bottom:6px;align-items:center;">',
          '<span class="chip" style="border-color:' + escapeHtml(relColor) + ';color:' + escapeHtml(relColor) + ';">' + escapeHtml(rt.label) + '</span>',
          (relMem ? renderWorkBadge(true, false) : ''),
          (relSecs.length ? '<span class="chip mono">' + escapeHtml(relSecs.join(", ")) + '</span>' : ''),
          '<button type="button" class="btn btn-sm btn-ghost" id="insp-copy-link" title="Copier le lien ancré" style="margin-inline-start:auto;">Copier le lien</button>',
        '</div>',
        '<h3 class="inspector-node-title" style="margin:0 0 6px 0;">' + prdInlineHtml(rel.label) + '</h3>',
        '<p style="margin:0;color:var(--text-muted);font-size:0.79rem;line-height:1.5;">' + prdInlineHtml(rel.justification) + '</p>',
      '</div>',
      '<div class="inspector-section">',
        '<div class="section-label">Extrémités de la relation</div>',
        '<div style="display:flex;flex-direction:column;gap:8px;">',
          '<div class="occ-card"><strong>Source :</strong> ' + (srcMem ? renderWorkBadge(true, false) + ' ' : '') + '<button type="button" class="chip-link" data-jump-node="' + escapeHtml(rel.source) + '">' + prdInlineHtml(src ? src.title : rel.source) + '</button></div>',
          '<div class="occ-card"><strong>Cible :</strong> ' + (tgtMem ? renderWorkBadge(true, false) + ' ' : '') + '<button type="button" class="chip-link" data-jump-node="' + escapeHtml(rel.target) + '">' + prdInlineHtml(tgt ? tgt.title : rel.target) + '</button></div>',
        '</div>',
      '</div>'
    ].join("");
    body.scrollTop = 0;
    if (typeof ctx.setInspectorOpen === "function") ctx.setInspectorOpen(true);
    safeBindKeyboard(body);
    bindCopyLinkButton(body);
    body.querySelectorAll("[data-jump-node]").forEach(function (el) {
      el.addEventListener("click", function () {
        var jid = el.getAttribute("data-jump-node");
        if (typeof ctx.ensureThemeNodeVisibleUnderFilters === "function") {
          ctx.ensureThemeNodeVisibleUnderFilters(jid);
        }
        callSwitchView("mindmap");
        selectThemeNode(jid, true);
      });
    });
  }

  function renderQuickGuide() {
    var body = document.getElementById("inspector-body");
    if (!body) return;
    var hasMemPath = Boolean(idx.readingPathById && idx.readingPathById["memoire-orchestration"]);
    clearElement(body);
    body.innerHTML = [
      '<div class="empty-state" style="text-align:left;">',
        '<div class="section-label" style="margin-bottom:8px;">Guide rapide</div>',
        '<p style="margin:0 0 8px 0;color:var(--text-main);"><strong>Explorez la cartographie unifiée Compendium &amp; Mémoire</strong></p>',
        '<ul style="margin:0 0 10px 18px;padding:0;display:flex;flex-direction:column;gap:5px;color:var(--text-muted);font-size:0.78rem;line-height:1.45;">',
          '<li>Cliquez sur un nœud ou une relation pour inspecter ses ancrages PDF, Markdown, manuscrits et schémas ou figures.</li>',
          '<li>Double-cliquez sur un nœud pour déplier ou replier ses branches.</li>',
          '<li>Appuyez sur <span class="mono">Ctrl+K</span> pour rechercher dans les 6 catégories (Compendium + Mémoire), <span class="mono">1</span>–<span class="mono">4</span> pour changer de vue, <span class="mono">f</span> pour les filtres et <span class="mono">?</span> pour tous les raccourcis.</li>',
          '<li>Utilisez la molette pour zoomer et <span class="mono">0</span> pour recadrer la scène.</li>',
        '</ul>',
        '<div class="chip-row">',
          '<button type="button" class="btn btn-sm primary" id="insp-guide-tour-btn">Démarrer le parcours Essentiel</button>',
          (hasMemPath ? '<button type="button" class="btn btn-sm" id="insp-guide-mem-tour-btn">Parcours Mémoire</button>' : ''),
          '<button type="button" class="btn btn-sm" id="insp-guide-shortcuts-btn">Raccourcis clavier (?)</button>',
        '</div>',
      '</div>'
    ].join("");

    var tourBtn = document.getElementById("insp-guide-tour-btn");
    if (tourBtn) {
      tourBtn.addEventListener("click", function () {
        if (ctx.ui && typeof ctx.ui.activateReadingPath === "function") {
          ctx.ui.activateReadingPath("essentiel", 0);
        }
      });
    }
    var memTourBtn = document.getElementById("insp-guide-mem-tour-btn");
    if (memTourBtn) {
      memTourBtn.addEventListener("click", function () {
        if (ctx.ui && typeof ctx.ui.activateReadingPath === "function") {
          ctx.ui.activateReadingPath("memoire-orchestration", 0);
        }
      });
    }
    var scBtn = document.getElementById("insp-guide-shortcuts-btn");
    if (scBtn) {
      scBtn.addEventListener("click", function () {
        if (ctx.ui && typeof ctx.ui.openShortcutsModal === "function") {
          ctx.ui.openShortcutsModal();
        }
      });
    }
  }

  function renderInspector() {
    if (state.selectedKind === "theme" && state.selectedId && idx.nodeById[state.selectedId]) {
      renderInspectorTheme(idx.nodeById[state.selectedId]);
      return;
    }
    if (state.selectedKind === "structure" && state.selectedId) {
      var stTarget = idx.structUnitById[state.selectedId] || getWorkGroupMeta(state.selectedId);
      if (stTarget) {
        renderInspectorStruct(stTarget);
        return;
      }
    }
    if (state.selectedKind === "relation" && state.selectedId) {
      var foundRel = (idx.relations || []).find(function (r) { return r.relation_id === state.selectedId; });
      if (foundRel) {
        renderInspectorRelation(foundRel);
        return;
      }
    }
    renderQuickGuide();
  }

  // Contrat #9 : attache sur ctx.ui
  ctx.ui.selectThemeNode = selectThemeNode;
  ctx.ui.selectStructUnit = selectStructUnit;
  ctx.ui.selectStructureNode = selectStructUnit;
  ctx.ui.selectCompendiumUnitInStructure = selectCompendiumUnitInStructure;
  ctx.ui.selectRelation = selectRelation;
  ctx.ui.renderInspector = renderInspector;
  ctx.ui.renderInspectorTheme = renderInspectorTheme;
  ctx.ui.renderInspectorStruct = renderInspectorStruct;
  ctx.ui.renderInspectorRelation = renderInspectorRelation;
  ctx.ui.renderQuickGuide = renderQuickGuide;
  ctx.ui.renderSchemaCardsHtml = renderSchemaCardsHtml;
  ctx.ui.bindInspectorInteractiveLinks = bindInspectorInteractiveLinks;

  // Alias sur ctx.views (compatibilité directe #14)
  ctx.views.renderInspector = renderInspector;
  ctx.views.selectThemeNode = selectThemeNode;
  ctx.views.selectStructUnit = selectStructUnit;
  ctx.views.selectStructureNode = selectStructUnit;
  ctx.views.selectRelation = selectRelation;
  ctx.views.renderQuickGuide = renderQuickGuide;
}
