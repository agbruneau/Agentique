/* =========================================================================
 * 10-view-concordance.js — Vue 4 Concordance, Glossaire, Socle & Galerie 140
 * Propriétaire : views-data
 * ========================================================================= */

function initConcordanceView(ctx) {
  var idx = ctx.idx;
  var state = ctx.state;

  var VALID_C4_TABS = [
    "heatmap",
    "reconciliations",
    "timeline",
    "traceability",
    "glossary_evidence",
    "schemas_gallery"
  ];

  var C4_TAB_LABELS = {
    heatmap: "Carte thermique 12 Domaines par 15 Sections",
    reconciliations: "5 Discordances et DIV-02",
    timeline: "Chronologie 2018-2035",
    traceability: "Matrice de traçabilité",
    glossary_evidence: "Glossaire et Socle probatoire",
    schemas_gallery: "Galerie des 140 schémas"
  };

  function callSwitchView(viewName) {
    if (typeof ctx.switchView === "function") {
      ctx.switchView(viewName);
    } else if (ctx.ui && typeof ctx.ui.switchView === "function") {
      ctx.ui.switchView(viewName);
    }
  }

  function callSelectThemeNode(nodeId, centerCanvas) {
    if (ctx.ui && typeof ctx.ui.selectThemeNode === "function") {
      ctx.ui.selectThemeNode(nodeId, centerCanvas);
    } else if (ctx.views && typeof ctx.views.selectThemeNode === "function") {
      ctx.views.selectThemeNode(nodeId, centerCanvas);
    }
  }

  function callBindInspectorLinks(root) {
    if (ctx.ui && typeof ctx.ui.bindInspectorInteractiveLinks === "function") {
      ctx.ui.bindInspectorInteractiveLinks(root);
    }
  }

  function safeBindKeyboard(root) {
    if (typeof ctx.bindKeyboardActivation === "function") {
      ctx.bindKeyboardActivation(root);
    }
  }

  function safeAnnounce(msg) {
    if (typeof ctx.announceSr === "function") {
      ctx.announceSr(msg);
    }
  }

  function safeHref(url) {
    if (!url) return "";
    if (typeof isSafeRelativeHref === "function" && !isSafeRelativeHref(url)) return "";
    return url;
  }

  function isLiveDomInput(container, inputEl) {
    return Boolean(container && inputEl && typeof container.contains === "function" && container.contains(inputEl));
  }

  function switchC4Tab(tabName) {
    var nextTab = VALID_C4_TABS.indexOf(tabName) !== -1 ? tabName : "heatmap";
    state.c4Tab = nextTab;
    document.querySelectorAll("[data-c4-tab]").forEach(function (b) {
      var isA = b.getAttribute("data-c4-tab") === nextTab;
      b.classList.toggle("active", isA);
      b.setAttribute("aria-selected", isA ? "true" : "false");
      b.setAttribute("tabindex", isA ? "0" : "-1");
    });
    if (state.activeView === "concordance") {
      renderConcordanceView();
      if (typeof ctx.syncLocationHash === "function") ctx.syncLocationHash(false);
    }
    safeAnnounce("Sous-onglet Concordance : " + (C4_TAB_LABELS[nextTab] || nextTab));
  }

  // ----- Helpers de construction de lignes / cartes (partagés entre rendu complet et patch incrémental) -----

  function buildTimelineRowsHtml(tl, queryStr) {
    var tqNorm = normalizeText(queryStr || "").trim();
    var filteredTl = tqNorm
      ? tl.filter(function (ev) {
          return normalizeText([
            ev.date || ev.horizon,
            ev.cadre || ev.title,
            ev.impact || ev.description,
            (ev.tomes || []).join(" "),
            ev.source_group || ""
          ].join(" ")).indexOf(tqNorm) !== -1;
        })
      : tl;

    var rowsHtml = filteredTl.map(function (ev) {
      var fileRef = ev.file || "Compendium/Compendium.md";
      var unitChips = (ev.tomes || []).map(function (tCode) {
        var compUid = tCode === "LIM" ? "00-liminaire" : (tCode === "ANN" ? "annexe-c" : tCode);
        if (idx.structUnitByCompendiumUnitId[compUid]) {
          return '<button type="button" class="chip clickable mono" data-jump-comp-unit="' + escapeHtml(compUid) + '">' + escapeHtml(tCode) + '</button>';
        }
        return '<span class="chip mono">' + escapeHtml(tCode) + '</span>';
      }).join("");
      var srcLinks = [];
      if (ev.pdf_page) {
        var tlPdfUrl = safeHref(compendiumPdfHref(ev.pdf_page));
        if (tlPdfUrl) srcLinks.push('<a class="btn btn-sm primary" href="' + escapeHtml(tlPdfUrl) + '" target="_blank" rel="noopener">PDF p. ' + ev.pdf_page + ' ↗</a>');
      }
      if (ev.line_start) {
        var tlMdUrl = safeHref(corpusHref(fileRef, ev.line_start));
        if (tlMdUrl) srcLinks.push('<a class="chip-link mono" href="' + escapeHtml(tlMdUrl) + '" target="_blank" rel="noopener">Compendium #L' + ev.line_start + '</a>');
      }
      return (
        '<tr>' +
          '<td class="mono" role="rowheader" style="white-space:nowrap;font-weight:700;">' + prdInlineHtml(ev.date || ev.horizon || "") + '</td>' +
          '<td><strong>' + prdInlineHtml(ev.cadre || ev.title || "") + '</strong></td>' +
          '<td class="prose-col" style="color:var(--text-muted);">' + prdInlineHtml(ev.impact || ev.description || "") + '</td>' +
          '<td><div class="chip-row">' + unitChips + '</div></td>' +
          '<td><div class="chip-row" style="align-items:center;">' + srcLinks.join("") + '</div></td>' +
        '</tr>'
      );
    }).join("");

    return {
      filteredCount: filteredTl.length,
      totalCount: tl.length,
      rowsHtml: rowsHtml || '<tr><td colspan="5" class="empty-state">Aucun jalon ne correspond à ce filtre.</td></tr>'
    };
  }

  function buildTraceabilityRowsHtml(matItems, queryStr) {
    var qNorm = normalizeText(queryStr || "").trim();
    var filteredMat = qNorm
      ? matItems.filter(function (m) {
          var hay = normalizeText([
            m.id || m.code,
            m.family || m.famille,
            m.title || m.description,
            m.module || m.target,
            m.anchor || m.tomes,
            m.compendium_unit_id || ""
          ].join(" "));
          return hay.indexOf(qNorm) !== -1;
        })
      : matItems;

    var rowsHtml = filteredMat.map(function (m) {
      var anchorParts = ['<div>' + prdInlineHtml(m.anchor || m.tomes || "") + '</div>'];
      var actionLinks = [];
      if (m.pdf_page) {
        var trPdfUrl = safeHref(compendiumPdfHref(m.pdf_page));
        if (trPdfUrl) actionLinks.push('<a class="btn btn-sm primary" href="' + escapeHtml(trPdfUrl) + '" target="_blank" rel="noopener">PDF p. ' + m.pdf_page + ' ↗</a>');
      }
      if (m.compendium_line_start) {
        var trMdUrl = safeHref(corpusHref("Compendium/Compendium.md", m.compendium_line_start));
        if (trMdUrl) actionLinks.push('<a class="chip-link mono" href="' + escapeHtml(trMdUrl) + '" target="_blank" rel="noopener">L' + m.compendium_line_start + '</a>');
      }
      if (m.struct_unit_id) {
        actionLinks.push('<button type="button" class="btn btn-sm" data-jump-struct="' + escapeHtml(m.struct_unit_id) + '">Plan ↳</button>');
      } else if (m.compendium_unit_id) {
        actionLinks.push('<button type="button" class="btn btn-sm" data-jump-comp-unit="' + escapeHtml(m.compendium_unit_id) + '">' + escapeHtml(m.compendium_unit_id) + ' ↳</button>');
      }
      if (actionLinks.length) anchorParts.push('<div class="chip-row" style="margin-top:4px;align-items:center;">' + actionLinks.join("") + '</div>');
      return (
        '<tr>' +
          '<td class="mono" role="rowheader" style="font-weight:700;">' + escapeHtml(m.id || m.code || "") + '</td>' +
          '<td><span class="chip">' + prdInlineHtml(m.family || m.famille || "") + '</span></td>' +
          '<td class="prose-col">' + prdInlineHtml(m.title || m.description || "") + '</td>' +
          '<td class="mono">' + prdInlineHtml(m.module || m.target || "") + '</td>' +
          '<td class="mono">' + anchorParts.join("") + '</td>' +
        '</tr>'
      );
    }).join("");

    return {
      filteredCount: filteredMat.length,
      totalCount: matItems.length,
      rowsHtml: rowsHtml || '<tr><td colspan="5" class="empty-state">Aucune entrée ne correspond à ce filtre.</td></tr>'
    };
  }

  function buildGlossaryRowsHtml(gTerms, queryStr) {
    var gqNorm = normalizeText(queryStr || "").trim();
    var filteredTerms = gqNorm
      ? gTerms.filter(function (g) {
          return normalizeText([g.fr, g.en, g.definition, g.chapitre_proprietaire, g.source_l_plus_id].join(" ")).indexOf(gqNorm) !== -1;
        })
      : gTerms;

    var rowsHtml = filteredTerms.map(function (gt) {
      var cLine = gt.compendium_md_line || 1;
      var isSa = normalizeText(gt.fr || "").indexOf("agentivite des systemes") !== -1;
      var ownerCode = String(gt.chapitre_proprietaire || "");
      var ownerCell = (ownerCode && idx.structUnitByCompendiumUnitId[ownerCode])
        ? '<button type="button" class="chip clickable mono" data-jump-comp-unit="' + escapeHtml(ownerCode) + '">' + escapeHtml(ownerCode) + '</button>'
        : escapeHtml(ownerCode);
      var compLinks = [];
      if (gt.pdf_page) {
        var glPdfUrl = safeHref(compendiumPdfHref(gt.pdf_page));
        if (glPdfUrl) compLinks.push('<a class="btn btn-sm primary" href="' + escapeHtml(glPdfUrl) + '" target="_blank" rel="noopener">p. ' + gt.pdf_page + ' ↗</a>');
      }
      var glMdUrl = safeHref(corpusHref(gt.compendium_md_file || "Compendium/Compendium.md", cLine));
      if (glMdUrl) {
        compLinks.push('<a class="chip-link mono" href="' + escapeHtml(glMdUrl) + '" target="_blank" rel="noopener">L' + cLine + '</a>');
      }
      return (
        '<tr' + (isSa ? ' style="background:var(--accent-soft);"' : '') + '>' +
          '<td role="rowheader"><strong>' + prdInlineHtml(gt.fr || "") + '</strong></td>' +
          '<td class="mono">' + escapeHtml(gt.en || "") + '</td>' +
          '<td class="prose-col">' + prdInlineHtml(gt.definition || "") + '</td>' +
          '<td class="mono">' + ownerCell + '</td>' +
          '<td class="mono">' + escapeHtml(gt.source_l_plus_id || "") + '</td>' +
          '<td><div class="chip-row" style="align-items:center;">' + compLinks.join("") + '</div></td>' +
        '</tr>'
      );
    }).join("");

    return {
      filteredCount: filteredTerms.length,
      totalCount: gTerms.length,
      rowsHtml: rowsHtml || '<tr><td colspan="6" class="empty-state">Aucune vedette du glossaire ne correspond à ce filtre.</td></tr>'
    };
  }

  function buildSchemasGalleryHtml(allSchemas, queryStr, sDom, sAud) {
    var sqNorm = normalizeText(queryStr || "").trim();
    var filteredSchemas = allSchemas.filter(function (sc) {
      if (sDom && sc.domain_id !== sDom) return false;
      if (sAud && (sc.target_audiences || []).indexOf(sAud) === -1) return false;
      if (sqNorm) {
        var hay = normalizeText([
          sc.schema_id,
          sc.title,
          sc.unit,
          sc.notation,
          sc.pedagogical_objective,
          (sc.themes_vulgarized || []).join(" ")
        ].join(" "));
        if (hay.indexOf(sqNorm) === -1) return false;
      }
      return true;
    });

    var filteredIds = filteredSchemas.map(function (sc) { return sc.schema_id; });
    state.c4FilteredSchemaIds = filteredIds;
    state.c4LastSchemaIds = filteredIds;

    var cardsHtml = filteredSchemas.map(function (sc) {
      var domBadgeColor = (sc.domain_id && idx.domainById[sc.domain_id]) ? getDomainColor(sc.domain_id) : "";
      var domBadgeStyle = domBadgeColor ? (' style="border-color:' + escapeHtml(domBadgeColor) + ';color:' + escapeHtml(domBadgeColor) + ';"') : "";
      var scImgSrc = safeHref(tomeAssetHref(sc.rendered_path));
      var scPdfUrl = safeHref(compendiumPdfHref(sc.pdf_page));
      var scMdUrl = safeHref(corpusHref(sc.compendium_md_file, sc.compendium_md_line));
      var themePills = (sc.themes_vulgarized || []).slice(0, 4).map(function (sl) {
        var tn = idx.nodeBySlug[sl];
        if (!tn) return "";
        var tc = getDomainColor(tn.domain_id);
        return '<button type="button" class="chip clickable" data-c4-jump="' + escapeHtml(tn.node_id) + '" style="border-color:' + escapeHtml(tc) + ';">' + prdInlineHtml(truncate(tn.title, 28)) + '</button>';
      }).join("");
      return (
        '<article class="schema-gallery-card">' +
          '<div style="display:flex;justify-content:space-between;align-items:center;gap:6px;flex-wrap:wrap;">' +
            '<span class="chip mono"><strong>' + escapeHtml(sc.schema_id) + '</strong></span>' +
            '<span class="chip"' + domBadgeStyle + '>' + escapeHtml(sc.domain_id) + ' · ' + escapeHtml(sc.unit) + (sc.pdf_page ? ' · p. ' + sc.pdf_page : '') + '</span>' +
          '</div>' +
          '<h3 style="margin:0;font-size:0.86rem;">' + prdInlineHtml(sc.title) + '</h3>' +
          (scImgSrc
            ? '<button type="button" class="schema-thumb-wrap surface-mat" data-open-schema-modal="' + escapeHtml(sc.schema_id) + '" title="Cliquer pour agrandir ' + escapeHtml(sc.schema_id) + '" style="width:100%;font:inherit;color:inherit;">' +
                '<img class="schema-thumb-img" loading="lazy" decoding="async" src="' + escapeHtml(scImgSrc) + '" alt="' + escapeHtml(sc.schema_id + " — " + sc.title) + '" />' +
              '</button>'
            : '') +
          (sc.pedagogical_objective ? '<div style="font-size:0.76rem;color:var(--text-muted);line-height:1.45;">' + prdInlineHtml(truncate(sc.pedagogical_objective, 190)) + '</div>' : '') +
          (themePills ? '<div class="chip-row">' + themePills + '</div>' : '') +
          '<div class="chip-row" style="margin-top:auto;align-items:center;">' +
            '<button type="button" class="btn btn-sm" data-open-schema-modal="' + escapeHtml(sc.schema_id) + '">Agrandir</button>' +
            (scPdfUrl ? '<a class="btn btn-sm primary" href="' + escapeHtml(scPdfUrl) + '" target="_blank" rel="noopener">PDF p. ' + (sc.pdf_page || 1) + ' ↗</a>' : '') +
            '<button type="button" class="btn btn-sm" data-jump-comp-unit="' + escapeHtml(sc.unit) + '">Plan ↳</button>' +
            (scMdUrl ? '<a class="chip-link mono" href="' + escapeHtml(scMdUrl) + '" target="_blank" rel="noopener">L' + sc.compendium_md_line + '</a>' : '') +
          '</div>' +
        '</article>'
      );
    }).join("");

    return {
      filteredCount: filteredSchemas.length,
      totalCount: allSchemas.length,
      cardsHtml: cardsHtml || '<div class="empty-state">Aucun schéma ne correspond à ces critères.</div>'
    };
  }

  function bindSchemaGridLinks(root) {
    if (!root) return;
    safeBindKeyboard(root);
    callBindInspectorLinks(root);
    root.querySelectorAll("[data-c4-jump]").forEach(function (ch) {
      ch.addEventListener("click", function () {
        var nid = ch.getAttribute("data-c4-jump");
        if (typeof ctx.ensureThemeNodeVisibleUnderFilters === "function") {
          ctx.ensureThemeNodeVisibleUnderFilters(nid);
        }
        callSwitchView("mindmap");
        callSelectThemeNode(nid, true);
      });
    });
  }

  // ----- Rendu principal des 6 sous-onglets de la Vue 4 -----

  function renderConcordanceView() {
    var container = document.getElementById("c4-content");
    if (!container) return;
    var c4Filt = filterNodesAndRelations(idx, state.filters);
    if (typeof ctx.updateFilterStatus === "function") {
      ctx.updateFilterStatus(c4Filt);
    }

    // 1. HEATMAP 12 × 15
    if (state.c4Tab === "heatmap") {
      var mat = computeConcordanceMatrix(idx, state.c4GroupBy, c4Filt.active ? c4Filt.matchingNodeIds : null);
      var maxVal = 1;
      mat.rows.forEach(function (r) {
        mat.tomeIds.forEach(function (tid) {
          var cell = r.cells[tid];
          var v = state.c4Metric === "nodes" ? cell.nodeCount : (state.c4Metric === "chapters" ? cell.chapterCount : cell.occurrences);
          if (v > maxVal) maxVal = v;
        });
      });

      var metricLabel = state.c4Metric === "nodes" ? "thèmes" : (state.c4Metric === "chapters" ? "chapitres" : "occurrences");
      var html = [];
      html.push('<div class="card">');
      html.push('<div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px;margin-bottom:10px;">');
      html.push('<div class="seg-group" role="group" aria-label="Granularité des lignes"><button type="button" class="seg-btn' + (state.c4GroupBy === "domain" ? " active" : "") + '" data-c4-grp="domain" aria-pressed="' + (state.c4GroupBy === "domain" ? "true" : "false") + '">12 Domaines</button><button type="button" class="seg-btn' + (state.c4GroupBy === "subdomain" ? " active" : "") + '" data-c4-grp="subdomain" aria-pressed="' + (state.c4GroupBy === "subdomain" ? "true" : "false") + '">Sous-domaines</button></div>');
      html.push('<div class="seg-group" role="group" aria-label="Métrique de la carte thermique"><button type="button" class="seg-btn' + (state.c4Metric === "occurrences" ? " active" : "") + '" data-c4-met="occurrences" aria-pressed="' + (state.c4Metric === "occurrences" ? "true" : "false") + '">Occurrences</button><button type="button" class="seg-btn' + (state.c4Metric === "nodes" ? " active" : "") + '" data-c4-met="nodes" aria-pressed="' + (state.c4Metric === "nodes" ? "true" : "false") + '">Thèmes uniques</button><button type="button" class="seg-btn' + (state.c4Metric === "chapters" ? " active" : "") + '" data-c4-met="chapters" aria-pressed="' + (state.c4Metric === "chapters" ? "true" : "false") + '">Chapitres</button></div>');
      html.push('</div>');

      html.push('<div class="table-wrapper table-wrap" tabindex="0" role="region" aria-label="Carte thermique de concordance 12 Domaines par 15 Sections"><table class="heatmap-table"><caption class="visually-hidden">Carte thermique de concordance des 12 domaines par 15 sections du Compendium</caption><thead><tr><th scope="col" style="text-align:left;">Domaine / Sous-domaine</th>');
      mat.tomeIds.forEach(function (tid) { html.push('<th scope="col">' + escapeHtml(tid) + '</th>'); });
      html.push('</tr></thead><tbody>');

      mat.rows.forEach(function (r) {
        var dotColor = getDomainColor(r.domain_id);
        html.push('<tr><td class="domain-col" role="rowheader"><span class="domain-dot" style="background:' + escapeHtml(dotColor) + ';"></span>' + prdInlineHtml(r.label) + '</td>');
        mat.tomeIds.forEach(function (tid) {
          var cell = r.cells[tid];
          var v = state.c4Metric === "nodes" ? cell.nodeCount : (state.c4Metric === "chapters" ? cell.chapterCount : cell.occurrences);
          var ratio = v === 0 ? 0 : (v / maxVal);
          var cellColors = v === 0 ? { bg: "transparent", fg: "var(--text-subtle)" } : getHeatmapCellColors(ratio);
          var isSel = Boolean(state.c4SelectedCell && state.c4SelectedCell.rowId === r.row_id && state.c4SelectedCell.tomeId === tid);
          var cellAria = r.label + " × " + tid + " : " + v + " " + metricLabel;
          html.push(
            '<td class="heat-cell' + (isSel ? " selected" : "") + '" role="button" tabindex="0" aria-pressed="' + (isSel ? "true" : "false") + '" aria-label="' + escapeHtml(cellAria) + '" data-cell-row="' + escapeHtml(r.row_id) + '" data-cell-tome="' + escapeHtml(tid) + '" style="background:' + escapeHtml(cellColors.bg) + ';color:' + escapeHtml(cellColors.fg) + ';">' + v + '</td>'
          );
        });
        html.push('</tr>');
      });
      html.push('</tbody></table></div></div>');

      var targetRow = null;
      if (state.c4SelectedCell) {
        targetRow = mat.rows.find(function (x) { return x.row_id === state.c4SelectedCell.rowId; });
        var selCell = targetRow ? targetRow.cells[state.c4SelectedCell.tomeId] : null;
        if (selCell) {
          html.push('<div class="card"><div style="display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:8px;flex-wrap:wrap;"><h3 style="margin:0;">' + prdInlineHtml(targetRow.label) + ' × ' + escapeHtml(state.c4SelectedCell.tomeId) + ' (' + selCell.nodeCount + ' thèmes, ' + selCell.occurrences + ' occurrences)</h3><div class="chip-row"><button type="button" id="c4-filter-mm-btn" class="btn btn-sm primary">Filtrer dans la MindMap</button><button type="button" id="c4-cell-close-btn" class="btn btn-sm btn-ghost">Fermer ✕</button></div></div><div class="chip-row">');
          selCell.nodeIds.forEach(function (nid) {
            var tn = idx.nodeById[nid];
            if (tn) html.push('<button type="button" class="chip clickable" data-c4-jump="' + escapeHtml(nid) + '">' + prdInlineHtml(tn.title) + '</button>');
          });
          html.push('</div></div>');
        }
      }

      clearElement(container);
      container.innerHTML = html.join("");
      safeBindKeyboard(container);

      var filterMmBtn = document.getElementById("c4-filter-mm-btn");
      if (filterMmBtn && state.c4SelectedCell) {
        filterMmBtn.addEventListener("click", function () {
          var domSelVal = targetRow && targetRow.domain_id ? targetRow.domain_id : "";
          var secSelVal = state.c4SelectedCell.tomeId || "";
          var fDomEl = document.getElementById("f-domain");
          var fSecEl = document.getElementById("f-tome");
          var stSelEl = document.getElementById("st-file-select");
          state.filters.domain = domSelVal;
          state.filters.section = secSelVal;
          state.filters.tome = secSelVal;
          state.stFileFilter = secSelVal;
          if (fDomEl) fDomEl.value = domSelVal;
          if (fSecEl) fSecEl.value = secSelVal;
          if (stSelEl) stSelEl.value = secSelVal;
          state.filtersOpen = true;
          state.syPositions = null;
          if (typeof ctx.syncFiltersToggleUI === "function") ctx.syncFiltersToggleUI();
          if (typeof ctx.applyFiltersAndRefresh === "function") ctx.applyFiltersAndRefresh();
          callSwitchView("mindmap");
          safeAnnounce("Filtre MindMap appliqué : " + [domSelVal, secSelVal].filter(Boolean).join(" × "));
        });
      }

      var cellCloseBtn = document.getElementById("c4-cell-close-btn");
      if (cellCloseBtn) {
        cellCloseBtn.addEventListener("click", function () {
          state.c4SelectedCell = null;
          renderConcordanceView();
        });
      }

      container.querySelectorAll("[data-c4-grp]").forEach(function (b) {
        b.addEventListener("click", function () {
          state.c4GroupBy = b.getAttribute("data-c4-grp");
          renderConcordanceView();
        });
      });
      container.querySelectorAll("[data-c4-met]").forEach(function (b) {
        b.addEventListener("click", function () {
          state.c4Metric = b.getAttribute("data-c4-met");
          renderConcordanceView();
        });
      });
      container.querySelectorAll(".heat-cell").forEach(function (td) {
        td.addEventListener("click", function () {
          state.c4SelectedCell = {
            rowId: td.getAttribute("data-cell-row"),
            tomeId: td.getAttribute("data-cell-tome")
          };
          if (typeof ctx.setInspectorOpen === "function") ctx.setInspectorOpen(true);
          renderConcordanceView();
        });
      });
      container.querySelectorAll("[data-c4-jump]").forEach(function (ch) {
        ch.addEventListener("click", function () {
          callSelectThemeNode(ch.getAttribute("data-c4-jump"), false);
        });
      });
      return;
    }

    // 2. RECONCILIATIONS (§0.2) & DIV-02
    if (state.c4Tab === "reconciliations") {
      var recs = idx.pivots.reconciliations || idx.pivots.discordances || [];
      var div02 = idx.pivots.div_02 || null;
      var div02Color = getRelColor("encadrement_normatif");
      var recColor = getRelColor("operationnalisation");
      var cards = [];
      if (div02) {
        var divPdfUrl = div02.pdf_page ? safeHref(compendiumPdfHref(div02.pdf_page)) : "";
        var divAnnPdfUrl = div02.annexe_c_pdf_page ? safeHref(compendiumPdfHref(div02.annexe_c_pdf_page)) : "";
        var divMdUrl = div02.file ? safeHref(corpusHref(div02.file, div02.line_start || 108)) : "";
        var rectsHtml = Array.isArray(div02.rectifications) && div02.rectifications.length
          ? '<ul style="margin:6px 0 6px 18px;padding:0;font-size:0.76rem;">' + div02.rectifications.map(function (r) { return '<li>' + prdInlineHtml(r) + '</li>'; }).join("") + '</ul>'
          : "";
        cards.push(
          '<article class="card" style="border-left:4px solid ' + escapeHtml(div02Color) + ';">' +
            '<div class="chip-row"><span class="chip mono">DIV-02</span><span class="chip">' + escapeHtml(div02.statut || "Fermée") + '</span><span class="chip">Compendium §0.2 / Ch. 06 / Annexe C</span></div>' +
            '<h3 style="margin-top:6px;">' + prdInlineHtml(div02.title || "Fermeture de DIV-02") + '</h3>' +
            '<p style="margin:4px 0;color:var(--text-muted);">' + prdInlineHtml(div02.resolution || div02.description || "") + '</p>' +
            rectsHtml +
            '<div class="chip-row" style="align-items:center;">' +
              (divPdfUrl ? '<a class="btn btn-sm primary" href="' + escapeHtml(divPdfUrl) + '" target="_blank" rel="noopener">PDF §0.2 (p. ' + div02.pdf_page + ') ↗</a>' : '') +
              (divAnnPdfUrl ? '<a class="btn btn-sm" href="' + escapeHtml(divAnnPdfUrl) + '" target="_blank" rel="noopener">PDF Annexe C (p. ' + div02.annexe_c_pdf_page + ') ↗</a>' : '') +
              (divMdUrl ? '<a class="chip-link mono" href="' + escapeHtml(divMdUrl) + '" target="_blank" rel="noopener">' + escapeHtml(div02.file) + '#L' + (div02.line_start || 108) + '</a>' : '') +
              '<button type="button" class="btn btn-sm" data-jump-comp-unit="annexe-c">Plan Annexe C</button>' +
            '</div>' +
          '</article>'
        );
      }
      recs.forEach(function (item) {
        var recPdfUrl = item.pdf_page ? safeHref(compendiumPdfHref(item.pdf_page)) : "";
        var recAnnPdfUrl = item.annexe_c_pdf_page ? safeHref(compendiumPdfHref(item.annexe_c_pdf_page)) : "";
        var recMdUrl = item.file ? safeHref(corpusHref(item.file, item.line_start || 116)) : "";
        var varHtml = Array.isArray(item.variants) && item.variants.length
          ? '<ul style="margin:6px 0 6px 18px;padding:0;font-size:0.74rem;color:var(--text-muted);">' + item.variants.map(function (v) { return '<li><strong>' + escapeHtml(v.volume || "") + ' :</strong> ' + prdInlineHtml(v.definition || "") + '</li>'; }).join("") + '</ul>'
          : "";
        cards.push(
          '<article class="card" style="border-left:4px solid ' + escapeHtml(recColor) + ';">' +
            '<div class="chip-row"><span class="chip mono">' + escapeHtml(item.id || item.code || "") + '</span><span class="chip">' + escapeHtml(item.section || "Compendium §0.2") + '</span></div>' +
            '<h3 style="margin-top:6px;">' + prdInlineHtml(item.title || item.sujet || "") + '</h3>' +
            varHtml +
            '<p style="margin:4px 0;"><strong>Choix canonique :</strong> ' + prdInlineHtml(item.resolution || item.choix_canonique || item.summary || "") + '</p>' +
            (item.rationale ? '<p style="margin:4px 0;color:var(--text-muted);font-size:0.76rem;">' + prdInlineHtml(item.rationale) + '</p>' : '') +
            '<div class="chip-row" style="align-items:center;">' +
              (recPdfUrl ? '<a class="btn btn-sm primary" href="' + escapeHtml(recPdfUrl) + '" target="_blank" rel="noopener">PDF §0.2 (p. ' + item.pdf_page + ') ↗</a>' : '') +
              (recAnnPdfUrl ? '<a class="btn btn-sm" href="' + escapeHtml(recAnnPdfUrl) + '" target="_blank" rel="noopener">PDF Annexe C (p. ' + item.annexe_c_pdf_page + ') ↗</a>' : '') +
              (recMdUrl ? '<a class="chip-link mono" href="' + escapeHtml(recMdUrl) + '" target="_blank" rel="noopener">' + escapeHtml(item.file) + '#L' + (item.line_start || 116) + '</a>' : '') +
            '</div>' +
          '</article>'
        );
      });
      clearElement(container);
      container.innerHTML = '<div class="cards-grid">' + (cards.length ? cards.join("") : '<div class="empty-state">Aucune fiche de réconciliation chargée.</div>') + '</div>';
      safeBindKeyboard(container);
      callBindInspectorLinks(container);
      return;
    }

    // 3. CHRONOLOGIE 2018-2035 (77 JALONS)
    if (state.c4Tab === "timeline") {
      var tl = idx.pivots.timeline || idx.pivots.chronologie || [];
      var tq = state.c4TimelineQuery || "";
      var tlData = buildTimelineRowsHtml(tl, tq);

      clearElement(container);
      container.innerHTML =
        '<div class="card">' +
          '<div style="display:flex;align-items:center;gap:10px;margin-bottom:10px;flex-wrap:wrap;">' +
            '<input id="c4-tl-search" class="search-input" style="max-width:340px;" type="search" aria-label="Filtrer la chronologie" placeholder="Filtrer jalon, date, Loi 25, BSIF, DAPP, ML-DSA…" value="' + escapeHtml(tq) + '" />' +
            '<span id="c4-tl-count" class="kpi-pill"><strong>' + tlData.filteredCount + '</strong> / ' + tlData.totalCount + ' jalons</span>' +
          '</div>' +
          '<div class="table-wrapper table-wrap" tabindex="0" role="region" aria-label="Chronologie 2018-2035">' +
            '<table class="data-table"><caption class="visually-hidden">Chronologie 2018–2035 des jalons réglementaires, normatifs et techniques</caption><thead><tr><th scope="col">Échéance</th><th scope="col">Cadre / Jalon</th><th scope="col">Portée concrète</th><th scope="col">Unités Compendium</th><th scope="col">Source</th></tr></thead>' +
            '<tbody id="c4-tl-body">' + tlData.rowsHtml + '</tbody></table>' +
          '</div>' +
        '</div>';
      safeBindKeyboard(container);
      callBindInspectorLinks(container);

      var tlInput = document.getElementById("c4-tl-search");
      if (tlInput && !tlInput._c4Bound) {
        tlInput._c4Bound = true;
        tlInput.addEventListener("input", function (ev) {
          state.c4TimelineQuery = ev.target.value;
          var curContainer = document.getElementById("c4-content");
          if (isLiveDomInput(curContainer, tlInput)) {
            var nextTl = buildTimelineRowsHtml(idx.pivots.timeline || idx.pivots.chronologie || [], state.c4TimelineQuery);
            var tlBody = document.getElementById("c4-tl-body");
            var tlCount = document.getElementById("c4-tl-count");
            if (tlBody) {
              tlBody.innerHTML = nextTl.rowsHtml;
              safeBindKeyboard(tlBody);
              callBindInspectorLinks(tlBody);
            }
            if (tlCount) {
              tlCount.innerHTML = '<strong>' + nextTl.filteredCount + '</strong> / ' + nextTl.totalCount + ' jalons';
            }
          } else {
            renderConcordanceView();
          }
        });
      }
      return;
    }

    // 4. MATRICE DE TRAÇABILITÉ (237 ENTRÉES)
    if (state.c4Tab === "traceability") {
      var matItems = idx.pivots.traceability_matrix || idx.pivots.matrices || [];
      var qVal = state.c4TraceQuery || "";
      var trData = buildTraceabilityRowsHtml(matItems, qVal);

      clearElement(container);
      container.innerHTML =
        '<div class="card">' +
          '<div style="display:flex;align-items:center;gap:10px;margin-bottom:10px;flex-wrap:wrap;">' +
            '<input id="c4-trace-search" class="search-input" style="max-width:340px;" type="search" aria-label="Filtrer la matrice de traçabilité" placeholder="Filtrer EXIG, CAP, PRR-75, C01–C40, SBB…" value="' + escapeHtml(qVal) + '" />' +
            '<span id="c4-trace-count" class="kpi-pill"><strong>' + trData.filteredCount + '</strong> / ' + trData.totalCount + ' entrées affichées</span>' +
          '</div>' +
          '<div class="table-wrapper table-wrap" tabindex="0" role="region" aria-label="Matrice de traçabilité EXIG, CAP, PRR, C01-C40 et SBB">' +
            '<table class="data-table"><caption class="visually-hidden">Matrice de traçabilité EXIG, CAP, PRR, C01–C40 et SBB du Compendium</caption><thead><tr><th scope="col">Identifiant</th><th scope="col">Famille</th><th scope="col">Intitulé / Règle</th><th scope="col">Module Trousse</th><th scope="col">Ancrage</th></tr></thead>' +
            '<tbody id="c4-trace-body">' + trData.rowsHtml + '</tbody></table>' +
          '</div>' +
        '</div>';
      safeBindKeyboard(container);
      callBindInspectorLinks(container);

      var trInput = document.getElementById("c4-trace-search");
      if (trInput && !trInput._c4Bound) {
        trInput._c4Bound = true;
        trInput.addEventListener("input", function (ev) {
          state.c4TraceQuery = ev.target.value;
          var curContainer = document.getElementById("c4-content");
          if (isLiveDomInput(curContainer, trInput)) {
            var nextTr = buildTraceabilityRowsHtml(idx.pivots.traceability_matrix || idx.pivots.matrices || [], state.c4TraceQuery);
            var trBody = document.getElementById("c4-trace-body");
            var trCount = document.getElementById("c4-trace-count");
            if (trBody) {
              trBody.innerHTML = nextTr.rowsHtml;
              safeBindKeyboard(trBody);
              callBindInspectorLinks(trBody);
            }
            if (trCount) {
              trCount.innerHTML = '<strong>' + nextTr.filteredCount + '</strong> / ' + nextTr.totalCount + ' entrées affichées';
            }
          } else {
            renderConcordanceView();
          }
        });
      }
      return;
    }

    // 5. GLOSSAIRE (79) & SOCLE PROBATOIRE L+
    if (state.c4Tab === "glossary_evidence") {
      var gTerms = idx.glossaryTerms || [];
      var compG0 = (idx.pivots.bilans_aq && idx.pivots.bilans_aq.compendium_g0_g5) || {};
      var facts16 = idx.pivots.faits_empiriques_16 || compG0.faits_empiriques_16 || [];
      var specs57 = idx.pivots.specifications_lplus_57 || compG0.specifications_lplus_57 || [];
      var statF27 = idx.pivots.statut_f_exclus_27 || [];
      var sync14 = compG0.ca_g0_sync_catalog || [];
      var wyv37 = compG0.wyvern_g2_unites || [];
      var lplusCnt = compG0.sources_l_plus || 135;

      var gq = state.c4GlossaryQuery || "";
      var glData = buildGlossaryRowsHtml(gTerms, gq);

      var gHtml = [];
      gHtml.push('<div class="card">');
      gHtml.push('<div class="evidence-banner">');
      gHtml.push('<div class="evidence-stat"><strong>' + gTerms.length + '</strong>Vedettes glossaire</div>');
      gHtml.push('<div class="evidence-stat"><strong>' + lplusCnt + '</strong>Sources primaires L+ (0,0 % METADATA_ONLY)</div>');
      gHtml.push('<div class="evidence-stat"><strong>' + statF27.length + '</strong>Exclusions Statut F (AO-01)</div>');
      gHtml.push('<div class="evidence-stat"><strong>' + facts16.length + ' · ' + specs57.length + '</strong>Faits empiriques · Spécifications L+</div>');
      gHtml.push('<div class="evidence-stat"><strong>' + sync14.length + ' · ' + wyv37.length + '/37</strong>CA-G0-SYNC · Journaux Wyvern G2</div>');
      gHtml.push('</div>');
      gHtml.push('<div style="display:flex;align-items:center;gap:10px;margin-bottom:10px;flex-wrap:wrap;">');
      gHtml.push('<input id="c4-gloss-search" class="search-input" style="max-width:380px;" type="search" aria-label="Filtrer le glossaire normatif" placeholder="Filtrer le glossaire (Agentivité des systèmes, OBO, MCP, ch01…)" value="' + escapeHtml(gq) + '" />');
      gHtml.push('<span id="c4-gloss-count" class="kpi-pill"><strong>' + glData.filteredCount + '</strong> / ' + glData.totalCount + ' vedettes</span>');
      gHtml.push('</div>');
      gHtml.push('<div class="table-wrapper table-wrap" tabindex="0" role="region" aria-label="Glossaire normatif du Compendium"><table class="data-table"><caption class="visually-hidden">Glossaire normatif du Compendium (vedettes français-anglais et définitions)</caption><thead><tr><th scope="col">Terme (fr-CA)</th><th scope="col">Équivalent (en)</th><th scope="col">Définition normative</th><th scope="col">Propriétaire</th><th scope="col">Source L+</th><th scope="col">Compendium</th></tr></thead><tbody id="c4-gloss-body">');
      gHtml.push(glData.rowsHtml);
      gHtml.push('</tbody></table></div></div>');

      if (facts16.length) {
        gHtml.push('<div class="card" style="margin-top:12px;"><h3 style="margin:0 0 8px 0;">Faits empiriques vérifiés L+ (' + facts16.length + ')</h3><div class="table-wrapper table-wrap" tabindex="0" role="region" aria-label="Faits empiriques vérifiés L+"><table class="data-table"><caption class="visually-hidden">Faits empiriques vérifiés de source primaire L+</caption><thead><tr><th scope="col">ID</th><th scope="col">Métrique</th><th scope="col">Valeur vérifiée</th><th scope="col">Source L+</th></tr></thead><tbody>');
        facts16.forEach(function (fc) {
          gHtml.push('<tr><td class="mono" role="rowheader"><strong>' + escapeHtml(fc.id || "") + '</strong></td><td>' + prdInlineHtml(fc.metric || "") + '</td><td>' + prdInlineHtml(fc.value || "") + '</td><td class="mono">' + escapeHtml(fc.source_l_plus_id || fc.source || "") + '</td></tr>');
        });
        gHtml.push('</tbody></table></div></div>');
      }

      if (specs57.length) {
        gHtml.push('<div class="card" style="margin-top:12px;"><h3 style="margin:0 0 8px 0;">Catalogue des ' + specs57.length + ' spécifications ouvertes L+ (SHA-256)</h3><div class="table-wrapper table-wrap" tabindex="0" role="region" aria-label="Spécifications ouvertes L+"><table class="data-table"><caption class="visually-hidden">Catalogue des spécifications ouvertes L+ avec empreintes SHA-256</caption><thead><tr><th scope="col">ID</th><th scope="col">Titre</th><th scope="col">Version / Tag</th><th scope="col">Licence</th><th scope="col">Source L+</th></tr></thead><tbody>');
        specs57.forEach(function (sp) {
          gHtml.push('<tr><td class="mono" role="rowheader"><strong>' + escapeHtml(sp.spec_id || "") + '</strong></td><td>' + prdInlineHtml(sp.title || "") + '</td><td class="mono">' + escapeHtml(sp.version_or_tag || "") + '</td><td class="mono">' + escapeHtml(sp.license_spdx || "") + '</td><td class="mono">' + escapeHtml(sp.source_l_plus_id || "") + '</td></tr>');
        });
        gHtml.push('</tbody></table></div></div>');
      }

      if (wyv37.length || sync14.length || statF27.length) {
        gHtml.push('<div class="card" style="margin-top:12px;"><h3 style="margin:0 0 8px 0;">Chaîne probatoire Wyvern G2 (' + wyv37.length + '/37), CA-G0-SYNC (' + sync14.length + ') &amp; Statut F (' + statF27.length + ')</h3>');
        if (wyv37.length) {
          gHtml.push('<div class="chip-row" style="margin-bottom:8px;">');
          wyv37.forEach(function (w) {
            gHtml.push('<span class="chip mono">' + escapeHtml(w.unit_id) + ': ' + (w.supported_claims != null ? (w.supported_claims + '/' + w.total_claims) : (w.strict_passed ? 'OK' : 'WARN')) + '</span>');
          });
          gHtml.push('</div>');
        }
        if (statF27.length) {
          gHtml.push('<details class="ann-details"><summary>Voir les ' + statF27.length + ' exclusions Statut F (politique zéro contournement AO-01)</summary><div class="table-wrapper table-wrap" tabindex="0" role="region" aria-label="Exclusions Statut F" style="margin-top:8px;"><table class="data-table"><caption class="visually-hidden">Exclusions Statut F selon la politique zéro contournement AO-01</caption><thead><tr><th scope="col">Source exclue</th><th scope="col">HTTP / Raison</th><th scope="col">Statut</th></tr></thead><tbody>');
          statF27.forEach(function (sf) {
            gHtml.push('<tr><td role="rowheader">' + prdInlineHtml(sf.source_hint || sf.url || "") + '</td><td class="mono">' + escapeHtml((sf.http_status || "") + " " + (sf.block_reason || "")) + '</td><td class="mono">' + escapeHtml(sf.status || "F") + '</td></tr>');
          });
          gHtml.push('</tbody></table></div></details>');
        }
        gHtml.push('</div>');
      }

      clearElement(container);
      container.innerHTML = gHtml.join("");
      safeBindKeyboard(container);
      callBindInspectorLinks(container);

      var glInput = document.getElementById("c4-gloss-search");
      if (glInput && !glInput._c4Bound) {
        glInput._c4Bound = true;
        glInput.addEventListener("input", function (ev) {
          state.c4GlossaryQuery = ev.target.value;
          var curContainer = document.getElementById("c4-content");
          if (isLiveDomInput(curContainer, glInput)) {
            var nextGl = buildGlossaryRowsHtml(idx.glossaryTerms || [], state.c4GlossaryQuery);
            var glBody = document.getElementById("c4-gloss-body");
            var glCount = document.getElementById("c4-gloss-count");
            if (glBody) {
              glBody.innerHTML = nextGl.rowsHtml;
              safeBindKeyboard(glBody);
              callBindInspectorLinks(glBody);
            }
            if (glCount) {
              glCount.innerHTML = '<strong>' + nextGl.filteredCount + '</strong> / ' + nextGl.totalCount + ' vedettes';
            }
          } else {
            renderConcordanceView();
          }
        });
      }
      return;
    }

    // 6. GALERIE DES 140 SCHÉMAS
    if (state.c4Tab === "schemas_gallery") {
      var allSchemas = idx.schemas || [];
      var sq = state.c4SchemaQuery || "";
      var sDom = state.c4SchemaDomain || "";
      var sAud = state.c4SchemaAudience || "";

      var domOpts = ['<option value="">Tous les domaines</option>'];
      ['GLOBAL', 'ANNEXE'].concat((idx.domains || []).map(function (d) { return d.domain_id; })).forEach(function (did) {
        domOpts.push('<option value="' + escapeHtml(did) + '"' + (sDom === did ? ' selected' : '') + '>' + escapeHtml(did) + '</option>');
      });
      var audSet = new Set();
      allSchemas.forEach(function (sc) { (sc.target_audiences || []).forEach(function (a) { audSet.add(a); }); });
      var audOpts = ['<option value="">Tous les publics</option>'];
      Array.from(audSet).sort().forEach(function (a) {
        audOpts.push('<option value="' + escapeHtml(a) + '"' + (sAud === a ? ' selected' : '') + '>' + escapeHtml(a) + '</option>');
      });

      var scData = buildSchemasGalleryHtml(allSchemas, sq, sDom, sAud);

      clearElement(container);
      container.innerHTML =
        '<div class="card">' +
          '<div style="display:flex;align-items:center;gap:8px;margin-bottom:12px;flex-wrap:wrap;">' +
            '<input id="c4-schema-search" class="search-input" style="max-width:300px;" type="search" aria-label="Rechercher dans la galerie des schémas" placeholder="Rechercher SCH-*, concept, chapitre…" value="' + escapeHtml(sq) + '" />' +
            '<select id="c4-schema-dom" class="filter-select" aria-label="Filtrer les schémas par domaine">' + domOpts.join("") + '</select>' +
            '<select id="c4-schema-aud" class="filter-select" aria-label="Filtrer les schémas par public cible">' + audOpts.join("") + '</select>' +
            '<span id="c4-schema-count" class="kpi-pill"><strong>' + scData.filteredCount + '</strong> / ' + scData.totalCount + ' schémas</span>' +
          '</div>' +
          '<div id="c4-schema-grid" class="schemas-gallery-grid">' + scData.cardsHtml + '</div>' +
        '</div>';
      bindSchemaGridLinks(container);

      function applySchemaGalleryFilter(sourceEl) {
        var curContainer = document.getElementById("c4-content");
        if (isLiveDomInput(curContainer, sourceEl)) {
          var nextSc = buildSchemasGalleryHtml(idx.schemas || [], state.c4SchemaQuery, state.c4SchemaDomain, state.c4SchemaAudience);
          var gridEl = document.getElementById("c4-schema-grid");
          var cntEl = document.getElementById("c4-schema-count");
          if (gridEl) {
            gridEl.innerHTML = nextSc.cardsHtml;
            bindSchemaGridLinks(gridEl);
          }
          if (cntEl) {
            cntEl.innerHTML = '<strong>' + nextSc.filteredCount + '</strong> / ' + nextSc.totalCount + ' schémas';
          }
        } else {
          renderConcordanceView();
        }
      }

      var scIn = document.getElementById("c4-schema-search");
      if (scIn && !scIn._c4Bound) {
        scIn._c4Bound = true;
        scIn.addEventListener("input", function (ev) {
          state.c4SchemaQuery = ev.target.value;
          applySchemaGalleryFilter(scIn);
        });
      }
      var scDomSel = document.getElementById("c4-schema-dom");
      if (scDomSel && !scDomSel._c4Bound) {
        scDomSel._c4Bound = true;
        scDomSel.addEventListener("change", function (ev) {
          state.c4SchemaDomain = ev.target.value;
          applySchemaGalleryFilter(scDomSel);
        });
      }
      var scAudSel = document.getElementById("c4-schema-aud");
      if (scAudSel && !scAudSel._c4Bound) {
        scAudSel._c4Bound = true;
        scAudSel.addEventListener("change", function (ev) {
          state.c4SchemaAudience = ev.target.value;
          applySchemaGalleryFilter(scAudSel);
        });
      }
      return;
    }
  }

  ctx.views.renderConcordanceView = renderConcordanceView;
  ctx.views.switchC4Tab = switchC4Tab;
}
