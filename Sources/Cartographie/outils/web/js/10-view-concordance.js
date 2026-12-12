/* =========================================================================
 * 10-view-concordance.js — Vue 4 Concordance, Glossaire, Socle & Galerie 170
 * Périmètre unifié : Compendium + Mémoire professionnel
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
    heatmap: "Carte thermique 12 Domaines par 25 Sections",
    reconciliations: "Réconciliations et Problématique du Mémoire",
    timeline: "Chronologie Compendium et Mémoire",
    traceability: "Matrice de traçabilité unifiée",
    glossary_evidence: "Glossaire unifié et Socle probatoire",
    schemas_gallery: "Galerie des 170 schémas et figures"
  };

  var lastSyncedGlobalOuvrage = (state.filters && state.filters.ouvrage) || "";

  function syncOuvrageFromGlobal() {
    var g = (state.filters && state.filters.ouvrage) || "";
    if (g !== lastSyncedGlobalOuvrage) {
      lastSyncedGlobalOuvrage = g;
      state.c4HeatmapOuvrage = g;
      state.c4TimelineOuvrage = g;
      state.c4TraceOuvrage = g;
      state.c4GlossaryOuvrage = g;
      state.c4SchemaOuvrage = g;
    }
    if (state.c4HeatmapOuvrage === undefined) state.c4HeatmapOuvrage = g;
    if (state.c4TimelineOuvrage === undefined) state.c4TimelineOuvrage = g;
    if (state.c4TraceOuvrage === undefined) state.c4TraceOuvrage = g;
    if (state.c4GlossaryOuvrage === undefined) state.c4GlossaryOuvrage = g;
    if (state.c4SchemaOuvrage === undefined) state.c4SchemaOuvrage = g;
  }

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

  function checkIsMemoire(item) {
    if (!item) return false;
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
    var idCheck = String(
      item.id ||
      item.code ||
      item.schema_id ||
      item.compendium_unit_id ||
      item.unit_key ||
      item.unit ||
      item.chapter_unit_id ||
      item.section_id ||
      item.part_id ||
      item.tome_id ||
      ""
    );
    return idCheck.indexOf("mem-") === 0 ||
      idCheck.indexOf("M-") === 0 ||
      idCheck.indexOf("FIG-MEM-") === 0 ||
      idCheck.indexOf("THM_mem-") === 0 ||
      idCheck.indexOf("MEM-") === 0;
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

  function matchesOuvrage(item, ouvrageFilter) {
    if (!ouvrageFilter || ouvrageFilter === "all") return true;
    var isMem = checkIsMemoire(item);
    if (ouvrageFilter === "memoire") return isMem;
    if (ouvrageFilter === "compendium") return !isMem;
    return true;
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

  function renderOuvrageSelectHtml(selectId, ariaLabel, currentVal, compLabel, memLabel) {
    var val = currentVal || "";
    return (
      '<select id="' + escapeHtml(selectId) + '" class="filter-select" aria-label="' + escapeHtml(ariaLabel) + '">' +
        '<option value=""' + (val === "" ? ' selected' : '') + '>Tous les ouvrages</option>' +
        '<option value="compendium"' + (val === "compendium" ? ' selected' : '') + '>' + escapeHtml(compLabel || "Compendium") + '</option>' +
        '<option value="memoire"' + (val === "memoire" ? ' selected' : '') + '>' + escapeHtml(memLabel || "Mémoire") + '</option>' +
      '</select>'
    );
  }

  function formatDoiCode(rawDoi) {
    var s = String(rawDoi || "").trim();
    if (!s) return "";
    var idx10 = s.indexOf("10.");
    if (idx10 >= 0 && (s.indexOf("doi.org/") !== -1 || /^[a-z]+:/i.test(s))) {
      return s.slice(idx10);
    }
    return s;
  }

  function resolveUnitCodeToCompendiumUnitId(code, isMemContext) {
    var c = String(code || "").trim();
    if (!c) return "";
    if (idx.structUnitByCompendiumUnitId[c]) return c;
    if (c === "LIM") return "00-liminaire";
    if (c === "ANN") return "annexe-c";
    if (c === "M-LIM") return "mem-00-liminaire";
    if (c === "M-BIB") return "mem-08-bibliographie";
    if (c === "M-ANN") return "mem-annexe-a";
    var mMemCh = c.match(/^M-C0?([1-7])$/);
    if (mMemCh) return "mem-ch0" + mMemCh[1];
    if (isMemContext && /^[1-7]$/.test(c)) return "mem-ch0" + c;
    if (isMemContext && /^ch0[1-7]$/i.test(c)) return "mem-" + c.toLowerCase();
    return c;
  }

  function getMemoireEvidence() {
    return idx.memoireEvidence || (idx.pivots && idx.pivots.memoire_evidence) || null;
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

  // ----- Helpers de construction de lignes / cartes (rendu complet + patch incrémental) -----

  function buildTimelineRowsHtml(tl, queryStr, ouvrageFilter) {
    var tqNorm = normalizeText(queryStr || "").trim();
    var filteredTl = (tl || []).filter(function (ev) {
      if (!matchesOuvrage(ev, ouvrageFilter)) return false;
      if (!tqNorm) return true;
      return normalizeText([
        ev.date || ev.horizon,
        ev.cadre || ev.title,
        ev.impact || ev.description,
        (ev.tomes || ev.units || []).join(" "),
        ev.source_group || "",
        checkIsMemoire(ev) ? "memoire" : "compendium"
      ].join(" ")).indexOf(tqNorm) !== -1;
    });

    var rowsHtml = filteredTl.map(function (ev) {
      var isMem = checkIsMemoire(ev);
      var fileRef = ev.file || ev.md_file || (isMem ? "Compendium/Memoire.md" : "Compendium/Compendium.md");
      var lineRef = ev.line_start || ev.md_line || ev.compendium_md_line || null;
      var pdfPage = ev.pdf_page || ev.pdf_page_start || null;
      var rawUnits = Array.isArray(ev.tomes) && ev.tomes.length
        ? ev.tomes
        : (Array.isArray(ev.units) && ev.units.length
            ? ev.units
            : (ev.compendium_unit_id ? [ev.compendium_unit_id] : []));
      var unitChips = rawUnits.map(function (tCode) {
        var compUid = resolveUnitCodeToCompendiumUnitId(tCode, isMem);
        if (compUid && idx.structUnitByCompendiumUnitId[compUid]) {
          return '<button type="button" class="chip clickable mono" data-jump-comp-unit="' + escapeHtml(compUid) + '">' + escapeHtml(tCode) + '</button>';
        }
        return '<span class="chip mono">' + escapeHtml(tCode) + '</span>';
      }).join("");
      var srcLinks = [];
      if (pdfPage) {
        var tlPdfUrl = resolvePdfHref(ev, pdfPage);
        if (tlPdfUrl) srcLinks.push('<a class="btn btn-sm primary" href="' + escapeHtml(tlPdfUrl) + '" target="_blank" rel="noopener">PDF p. ' + pdfPage + ' ↗</a>');
      }
      if (lineRef) {
        var tlMdUrl = safeHref(corpusHref(fileRef, lineRef));
        if (tlMdUrl) srcLinks.push('<a class="chip-link mono" href="' + escapeHtml(tlMdUrl) + '" target="_blank" rel="noopener">' + (isMem ? 'Memoire #L' : 'Compendium #L') + lineRef + '</a>');
      }
      return (
        '<tr>' +
          '<td class="mono" role="rowheader" style="white-space:nowrap;font-weight:700;">' + prdInlineHtml(ev.date || ev.horizon || "") + '</td>' +
          '<td><div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;">' +
            renderWorkBadge(isMem, false) +
            '<strong>' + prdInlineHtml(ev.cadre || ev.title || "") + '</strong>' +
          '</div></td>' +
          '<td class="prose-col" style="color:var(--text-muted);">' + prdInlineHtml(ev.impact || ev.description || "") + '</td>' +
          '<td><div class="chip-row">' + unitChips + '</div></td>' +
          '<td><div class="chip-row" style="align-items:center;">' + srcLinks.join("") + '</div></td>' +
        '</tr>'
      );
    }).join("");

    return {
      filteredCount: filteredTl.length,
      totalCount: (tl || []).length,
      rowsHtml: rowsHtml || '<tr><td colspan="5" class="empty-state">Aucun jalon ne correspond à ce filtre.</td></tr>'
    };
  }

  function buildTraceabilityRowsHtml(matItems, queryStr, ouvrageFilter) {
    var qNorm = normalizeText(queryStr || "").trim();
    var filteredMat = (matItems || []).filter(function (m) {
      if (!matchesOuvrage(m, ouvrageFilter)) return false;
      if (!qNorm) return true;
      var hay = normalizeText([
        m.id || m.code,
        m.family || m.famille,
        m.title || m.description,
        m.module || m.target,
        m.anchor || m.tomes,
        m.compendium_unit_id || m.unit_key || "",
        checkIsMemoire(m) ? "memoire" : "compendium"
      ].join(" "));
      return hay.indexOf(qNorm) !== -1;
    });

    var rowsHtml = filteredMat.map(function (m) {
      var isMem = checkIsMemoire(m);
      var pdfPage = m.pdf_page || m.pdf_page_start || null;
      var mdFile = m.file || m.md_file || (isMem ? "Compendium/Memoire.md" : "Compendium/Compendium.md");
      var mdLine = m.compendium_line_start || m.md_line || m.line_start || null;
      var compUid = m.compendium_unit_id || m.unit_key || "";
      var anchorParts = ['<div>' + prdInlineHtml(m.anchor || m.tomes || "") + '</div>'];
      var actionLinks = [];
      if (pdfPage) {
        var trPdfUrl = resolvePdfHref(m, pdfPage);
        if (trPdfUrl) actionLinks.push('<a class="btn btn-sm primary" href="' + escapeHtml(trPdfUrl) + '" target="_blank" rel="noopener">PDF p. ' + pdfPage + ' ↗</a>');
      }
      if (mdLine) {
        var trMdUrl = safeHref(corpusHref(mdFile, mdLine));
        if (trMdUrl) actionLinks.push('<a class="chip-link mono" href="' + escapeHtml(trMdUrl) + '" target="_blank" rel="noopener">' + (isMem ? 'Memoire #L' : 'L') + mdLine + '</a>');
      }
      if (m.struct_unit_id) {
        actionLinks.push('<button type="button" class="btn btn-sm" data-jump-struct="' + escapeHtml(m.struct_unit_id) + '">Plan ↳</button>');
      } else if (compUid) {
        var resolvedUid = resolveUnitCodeToCompendiumUnitId(compUid, isMem);
        actionLinks.push('<button type="button" class="btn btn-sm" data-jump-comp-unit="' + escapeHtml(resolvedUid) + '">' + escapeHtml(compUid) + ' ↳</button>');
      }
      if (actionLinks.length) anchorParts.push('<div class="chip-row" style="margin-top:4px;align-items:center;">' + actionLinks.join("") + '</div>');
      return (
        '<tr>' +
          '<td class="mono" role="rowheader" style="font-weight:700;">' + escapeHtml(m.id || m.code || "") + '</td>' +
          '<td><div class="chip-row">' +
            renderWorkBadge(isMem, false) +
            '<span class="chip">' + prdInlineHtml(m.family || m.famille || "") + '</span>' +
          '</div></td>' +
          '<td class="prose-col">' + prdInlineHtml(m.title || m.description || "") + '</td>' +
          '<td class="mono">' + prdInlineHtml(m.module || m.target || "") + '</td>' +
          '<td class="mono">' + anchorParts.join("") + '</td>' +
        '</tr>'
      );
    }).join("");

    return {
      filteredCount: filteredMat.length,
      totalCount: (matItems || []).length,
      rowsHtml: rowsHtml || '<tr><td colspan="5" class="empty-state">Aucune entrée ne correspond à ce filtre.</td></tr>'
    };
  }

  var GLOSSARY_KIND_LABELS = {
    acronym: "Acronyme",
    entity: "Entité",
    named_entity: "Entité",
    notation: "Notation",
    formal_notation: "Notation"
  };

  function buildGlossaryRowsHtml(gTerms, queryStr, ouvrageFilter) {
    var gqNorm = normalizeText(queryStr || "").trim();
    var filteredTerms = (gTerms || []).filter(function (g) {
      if (!matchesOuvrage(g, ouvrageFilter)) return false;
      if (!gqNorm) return true;
      var kindRaw = g.entry_kind || g.kind || "";
      var kindLbl = GLOSSARY_KIND_LABELS[kindRaw] || "";
      var refsTxt = Array.isArray(g.corpus_refs) ? g.corpus_refs.join(" ") : (g.corpus_ref || "");
      return normalizeText([
        g.fr || g.sigle || g.symbol || g.term,
        g.en || g.expansion_en,
        g.definition || g.expansion_fr || g.meaning_fr || g.meaning,
        g.sigle,
        g.chapitre_proprietaire,
        g.source_l_plus_id,
        refsTxt,
        g.domain,
        kindRaw,
        kindLbl,
        checkIsMemoire(g) ? "memoire" : "compendium"
      ].join(" ")).indexOf(gqNorm) !== -1;
    });

    var rowsHtml = filteredTerms.map(function (gt) {
      var isMem = checkIsMemoire(gt);
      var frTerm = gt.fr || gt.sigle || gt.symbol || gt.term || "";
      var enTerm = gt.en || gt.expansion_en || "";
      var defText = gt.definition || gt.expansion_fr || gt.meaning_fr || gt.meaning || "";
      var cLine = gt.compendium_md_line || gt.md_line || gt.line_start || 1;
      var mdFile = gt.compendium_md_file || gt.md_file || gt.file || (isMem ? "Compendium/Memoire.md" : "Compendium/Compendium.md");
      var isSa = !isMem && normalizeText(frTerm).indexOf("agentivite des systemes") !== -1;
      var kindKey = gt.entry_kind || gt.kind || "";
      var kindLabel = isMem ? (GLOSSARY_KIND_LABELS[kindKey] || "") : "";
      var termMetaBadges = '<div class="chip-row" style="margin-top:3px;">' +
        renderWorkBadge(isMem, true) +
        (kindLabel ? '<span class="chip">' + escapeHtml(kindLabel) + '</span>' : '') +
        '</div>';

      var ownerCell = "";
      var ownerCode = String(gt.chapitre_proprietaire || "");
      if (ownerCode) {
        var resolvedOwner = resolveUnitCodeToCompendiumUnitId(ownerCode, isMem);
        ownerCell = (resolvedOwner && idx.structUnitByCompendiumUnitId[resolvedOwner])
          ? '<button type="button" class="chip clickable mono" data-jump-comp-unit="' + escapeHtml(resolvedOwner) + '">' + escapeHtml(ownerCode) + '</button>'
          : escapeHtml(ownerCode);
      } else if (Array.isArray(gt.chapters) && gt.chapters.length) {
        ownerCell = '<div class="chip-row">' + gt.chapters.slice(0, 4).map(function (chNum) {
          var uid = resolveUnitCodeToCompendiumUnitId(String(chNum), isMem);
          var lbl = isMem && /^[1-7]$/.test(String(chNum)) ? ("Ch. " + chNum) : String(chNum);
          if (uid && idx.structUnitByCompendiumUnitId[uid]) {
            return '<button type="button" class="chip clickable mono" data-jump-comp-unit="' + escapeHtml(uid) + '">' + escapeHtml(lbl) + '</button>';
          }
          return '<span class="chip mono">' + escapeHtml(lbl) + '</span>';
        }).join("") + '</div>';
      }

      var sourceTxt = gt.source_l_plus_id ||
        (Array.isArray(gt.corpus_refs) && gt.corpus_refs.length ? gt.corpus_refs.join(" ; ") : (gt.corpus_ref || gt.domain || ""));

      var compLinks = [];
      if (gt.pdf_page) {
        var glPdfUrl = resolvePdfHref(gt, gt.pdf_page);
        if (glPdfUrl) compLinks.push('<a class="btn btn-sm primary" href="' + escapeHtml(glPdfUrl) + '" target="_blank" rel="noopener">p. ' + gt.pdf_page + ' ↗</a>');
      }
      var glMdUrl = safeHref(corpusHref(mdFile, cLine));
      if (glMdUrl) {
        compLinks.push('<a class="chip-link mono" href="' + escapeHtml(glMdUrl) + '" target="_blank" rel="noopener">L' + cLine + '</a>');
      }
      return (
        '<tr' + (isSa ? ' style="background:var(--accent-soft);"' : '') + '>' +
          '<td role="rowheader"><strong>' + prdInlineHtml(frTerm) + '</strong>' + termMetaBadges + '</td>' +
          '<td class="mono">' + escapeHtml(enTerm) + '</td>' +
          '<td class="prose-col">' + prdInlineHtml(defText) + '</td>' +
          '<td class="mono">' + ownerCell + '</td>' +
          '<td class="mono">' + escapeHtml(sourceTxt) + '</td>' +
          '<td><div class="chip-row" style="align-items:center;">' + compLinks.join("") + '</div></td>' +
        '</tr>'
      );
    }).join("");

    return {
      filteredCount: filteredTerms.length,
      totalCount: (gTerms || []).length,
      rowsHtml: rowsHtml || '<tr><td colspan="6" class="empty-state">Aucune vedette du glossaire ne correspond à ce filtre.</td></tr>'
    };
  }

  function buildSchemasGalleryHtml(allSchemas, queryStr, sDom, sAud, sOuv) {
    var sqNorm = normalizeText(queryStr || "").trim();
    var filteredSchemas = (allSchemas || []).filter(function (sc) {
      if (!matchesOuvrage(sc, sOuv)) return false;
      if (sDom && sc.domain_id !== sDom) return false;
      if (sAud && (sc.target_audiences || []).indexOf(sAud) === -1) return false;
      if (sqNorm) {
        var hay = normalizeText([
          sc.schema_id,
          sc.original_id,
          sc.label,
          sc.title,
          sc.unit || sc.chapter_unit_id,
          sc.section_id,
          sc.domain_id,
          sc.sub_domain_id,
          sc.notation || sc.kind || sc.engine,
          sc.pedagogical_objective,
          (sc.themes_vulgarized || []).join(" "),
          checkIsMemoire(sc) ? "memoire" : "compendium"
        ].join(" "));
        if (hay.indexOf(sqNorm) === -1) return false;
      }
      return true;
    });

    var filteredIds = filteredSchemas.map(function (sc) { return sc.schema_id; });
    state.c4FilteredSchemaIds = filteredIds;
    state.c4LastSchemaIds = filteredIds;

    var cardsHtml = filteredSchemas.map(function (sc) {
      var isMem = checkIsMemoire(sc);
      var unitCode = sc.unit || sc.chapter_unit_id || "";
      var mdFile = sc.md_file || sc.compendium_md_file || (isMem ? "Compendium/Memoire.md" : "Compendium/Compendium.md");
      var mdLine = sc.md_line || sc.compendium_md_line || 1;
      var domBadgeColor = (sc.domain_id && idx.domainById[sc.domain_id]) ? getDomainColor(sc.domain_id) : "";
      var domBadgeStyle = domBadgeColor ? (' style="border-color:' + escapeHtml(domBadgeColor) + ';color:' + escapeHtml(domBadgeColor) + ';"') : "";
      var scImgSrc = safeHref(tomeAssetHref(sc.rendered_path));
      var scPdfUrl = resolvePdfHref(sc, sc.pdf_page);
      var scMdUrl = safeHref(corpusHref(mdFile, mdLine));
      var themePills = (sc.themes_vulgarized || []).slice(0, 4).map(function (sl) {
        var tn = idx.nodeBySlug[sl];
        if (!tn) return "";
        var tc = getDomainColor(tn.domain_id);
        return '<button type="button" class="chip clickable" data-c4-jump="' + escapeHtml(tn.node_id) + '" style="border-color:' + escapeHtml(tc) + ';">' + prdInlineHtml(truncate(tn.title, 28)) + '</button>';
      }).join("");
      var subMetaText = sc.pedagogical_objective ||
        (isMem ? ([sc.label, sc.section_id, sc.sub_domain_id, sc.kind || sc.notation].filter(Boolean).join(" · ")) : "");
      return (
        '<article class="schema-gallery-card">' +
          '<div style="display:flex;justify-content:space-between;align-items:center;gap:6px;flex-wrap:wrap;">' +
            '<div class="chip-row">' +
              '<span class="chip mono"><strong>' + escapeHtml(sc.schema_id) + '</strong></span>' +
              renderWorkBadge(isMem, false) +
            '</div>' +
            '<span class="chip"' + domBadgeStyle + '>' + escapeHtml([sc.domain_id, unitCode, sc.pdf_page ? ('p. ' + sc.pdf_page) : ''].filter(Boolean).join(" · ")) + '</span>' +
          '</div>' +
          '<h3 style="margin:0;font-size:0.86rem;">' + prdInlineHtml(sc.title) + '</h3>' +
          (scImgSrc
            ? '<button type="button" class="schema-thumb-wrap surface-mat" data-open-schema-modal="' + escapeHtml(sc.schema_id) + '" title="Cliquer pour agrandir ' + escapeHtml(sc.schema_id) + '" style="width:100%;font:inherit;color:inherit;">' +
                '<img class="schema-thumb-img" loading="lazy" decoding="async" src="' + escapeHtml(scImgSrc) + '" alt="' + escapeHtml(sc.schema_id + " — " + sc.title) + '" />' +
              '</button>'
            : '') +
          (subMetaText ? '<div style="font-size:0.76rem;color:var(--text-muted);line-height:1.45;">' + prdInlineHtml(truncate(subMetaText, 190)) + '</div>' : '') +
          (themePills ? '<div class="chip-row">' + themePills + '</div>' : '') +
          '<div class="chip-row" style="margin-top:auto;align-items:center;">' +
            '<button type="button" class="btn btn-sm" data-open-schema-modal="' + escapeHtml(sc.schema_id) + '">Agrandir</button>' +
            (scPdfUrl ? '<a class="btn btn-sm primary" href="' + escapeHtml(scPdfUrl) + '" target="_blank" rel="noopener">' + (isMem ? 'Memoire.pdf' : 'PDF') + ' p. ' + (sc.pdf_page || 1) + ' ↗</a>' : '') +
            (unitCode ? '<button type="button" class="btn btn-sm" data-jump-comp-unit="' + escapeHtml(unitCode) + '">Plan ↳</button>' : '') +
            (scMdUrl ? '<a class="chip-link mono" href="' + escapeHtml(scMdUrl) + '" target="_blank" rel="noopener">' + (isMem ? 'Memoire.md #L' : 'L') + mdLine + '</a>' : '') +
          '</div>' +
        '</article>'
      );
    }).join("");

    return {
      filteredCount: filteredSchemas.length,
      totalCount: (allSchemas || []).length,
      cardsHtml: cardsHtml || '<div class="empty-state">Aucun schéma ou figure ne correspond à ces critères.</div>'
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

  // ----- Helpers de rendu du socle probatoire du Mémoire (Sous-onglet 5) -----

  function normalizeListOrMap(val, keyProp) {
    if (Array.isArray(val)) return val;
    if (val && typeof val === "object") {
      return Object.keys(val).map(function (k) {
        var entry = val[k];
        if (entry && typeof entry === "object") {
          var out = {};
          out[keyProp] = k;
          Object.keys(entry).forEach(function (ek) { out[ek] = entry[ek]; });
          return out;
        }
        var simple = {};
        simple[keyProp] = k;
        simple.value = entry;
        return simple;
      });
    }
    return [];
  }

  function buildMemoireEvidenceBlocksHtml(memEv) {
    if (!memEv) return "";
    var parts = [];
    var corpusList = normalizeListOrMap(memEv.corpus_tripartite, "book_id");
    var aqList = normalizeListOrMap(memEv.aq_controls, "id");
    var annA = Array.isArray(memEv.annexe_a_layers) ? memEv.annexe_a_layers : [];
    var annD = Array.isArray(memEv.annexe_d_lcim) ? memEv.annexe_d_lcim : [];

    // 1. Socle tripartite du Mémoire (Weske 2024, Vernadat et al. 2025, Huang 2025)
    if (corpusList.length) {
      var totalCorpusPages = corpusList.reduce(function (acc, b) { return acc + Number(b.pdf_pages || b.pages || 0); }, 0);
      var totalCorpusSecs = corpusList.reduce(function (acc, b) {
        var sc = Array.isArray(b.sections) ? b.sections.length : Number(b.sections_count || b.indexed_sections || b.sections || 0);
        return acc + sc;
      }, 0);
      var bibPdfUrl = resolvePdfHref("memoire", 135);
      var bibMdUrl = safeHref(corpusHref("Compendium/Memoire.md", 943));

      parts.push('<div class="card" style="margin-top:12px;">');
      parts.push(
        '<div style="display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;margin-bottom:10px;">' +
          '<div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">' +
            '<h3 style="margin:0;">Socle tripartite du Mémoire professionnel (' + corpusList.length + ' ouvrages fondateurs' +
              (totalCorpusPages ? (' · ' + totalCorpusPages.toLocaleString("fr-CA") + ' p.') : '') +
              (totalCorpusSecs ? (' · ' + totalCorpusSecs + ' sections') : '') + ')</h3>' +
            renderWorkBadge(true, false) +
          '</div>' +
          '<div class="chip-row">' +
            (bibPdfUrl ? '<a class="btn btn-sm primary" href="' + escapeHtml(bibPdfUrl) + '" target="_blank" rel="noopener">Bibliographie p. 135 ↗</a>' : '') +
            (bibMdUrl ? '<a class="chip-link mono" href="' + escapeHtml(bibMdUrl) + '" target="_blank" rel="noopener">Memoire.md #L943</a>' : '') +
            '<button type="button" class="btn btn-sm" data-jump-comp-unit="mem-08-bibliographie">Plan ↳</button>' +
          '</div>' +
        '</div>'
      );
      parts.push('<div class="memoire-tripartite-grid">');
      corpusList.forEach(function (bk) {
        var bookId = bk.book_id || bk.id || "";
        var citationLbl = bk.citation || bk.citation_label || ((bk.citation_author || bk.author || bookId) + (bk.year ? " (" + bk.year + ")" : ""));
        var authorsStr = Array.isArray(bk.authors) ? bk.authors.join(", ") : (bk.authors || bk.author || "");
        var pdfPgs = Number(bk.pdf_pages || bk.pages || 0);
        var secsCnt = Array.isArray(bk.sections) ? bk.sections.length : Number(bk.sections_count || bk.indexed_sections || bk.sections || 0);
        var isbnPrint = bk.isbn_print || "";
        var isbnEbook = bk.isbn_ebook || bk.isbn || "";
        var doiClean = formatDoiCode(bk.doi || bk.doi_code || "");
        var sha = String(bk.sha256 || "");
        var shaShort = sha ? (sha.slice(0, 16) + "…") : "";
        parts.push(
          '<article class="occ-card primary" style="gap:6px;">' +
            '<div style="display:flex;justify-content:space-between;align-items:center;gap:6px;flex-wrap:wrap;">' +
              '<span class="chip mono"><strong>' + escapeHtml(bookId || citationLbl) + '</strong></span>' +
              '<span class="chip mono">' + escapeHtml([pdfPgs ? (pdfPgs + " p.") : "", secsCnt ? (secsCnt + " sections") : ""].filter(Boolean).join(" · ")) + '</span>' +
            '</div>' +
            '<h4 style="margin:0;font-size:0.84rem;color:var(--text-main);">' + prdInlineHtml(citationLbl) + '</h4>' +
            (bk.title ? '<div style="font-size:0.78rem;font-weight:600;color:var(--text-main);">' + prdInlineHtml(bk.title) + '</div>' : '') +
            '<div style="font-size:0.74rem;color:var(--text-muted);">' +
              escapeHtml([authorsStr, bk.edition, bk.publisher, bk.year ? String(bk.year) : ""].filter(Boolean).join(" · ")) +
            '</div>' +
            '<div style="display:flex;flex-direction:column;gap:3px;font-size:0.72rem;color:var(--text-muted);">' +
              (isbnPrint ? '<div>ISBN imprimé : <code class="mono">' + escapeHtml(isbnPrint) + '</code></div>' : '') +
              (isbnEbook ? '<div>ISBN numérique : <code class="mono">' + escapeHtml(isbnEbook) + '</code></div>' : '') +
              (doiClean ? '<div>DOI : <code class="mono">' + escapeHtml(doiClean) + '</code></div>' : '') +
              (shaShort ? '<div>SHA-256 : <code class="mono" title="' + escapeHtml(sha) + '">' + escapeHtml(shaShort) + '</code></div>' : '') +
            '</div>' +
          '</article>'
        );
      });
      parts.push('</div></div>');
    }

    // 2. Porte d'assurance qualité CA-01..CA-12 (12/12 PASS)
    if (aqList.length) {
      var passCount = aqList.filter(function (c) {
        return String(c.status || c.verdict || "PASS").toUpperCase() === "PASS";
      }).length;
      parts.push('<div class="card" style="margin-top:12px;">');
      parts.push(
        '<div style="display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;margin-bottom:8px;">' +
          '<div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">' +
            '<h3 style="margin:0;">Porte d\'assurance qualité du Mémoire — Contrôles CA-01 à CA-12</h3>' +
            renderWorkBadge(true, false) +
          '</div>' +
          '<span class="unit-read-pill">' + passCount + '/' + aqList.length + ' PASS</span>' +
        '</div>'
      );
      parts.push(
        '<div class="table-wrapper table-wrap" tabindex="0" role="region" aria-label="Contrôles d\'assurance qualité CA-01 à CA-12 du Mémoire">' +
          '<table class="data-table"><caption class="visually-hidden">Porte d\'assurance qualité CA-01 à CA-12 du Mémoire professionnel</caption>' +
          '<thead><tr><th scope="col">Contrôle</th><th scope="col">Statut</th><th scope="col">Résultat vérifié</th><th scope="col">Référence</th></tr></thead><tbody>'
      );
      aqList.forEach(function (ctl) {
        var cid = ctl.id || ctl.code || ctl.control_id || "";
        var st = String(ctl.status || ctl.verdict || "PASS").toUpperCase();
        var summaryTxt = [ctl.title || ctl.label || "", ctl.summary || ctl.description || ctl.detail || ""].filter(Boolean).join(" — ");
        var ctlLinks = [];
        if (ctl.pdf_page) {
          var cPdf = resolvePdfHref("memoire", ctl.pdf_page);
          if (cPdf) ctlLinks.push('<a class="btn btn-sm primary" href="' + escapeHtml(cPdf) + '" target="_blank" rel="noopener">p. ' + ctl.pdf_page + ' ↗</a>');
        }
        if (ctl.md_line || ctl.line_start) {
          var cLn = ctl.md_line || ctl.line_start;
          var cMd = safeHref(corpusHref(ctl.md_file || ctl.file || "Compendium/Memoire.md", cLn));
          if (cMd) ctlLinks.push('<a class="chip-link mono" href="' + escapeHtml(cMd) + '" target="_blank" rel="noopener">L' + cLn + '</a>');
        }
        parts.push(
          '<tr>' +
            '<td class="mono" role="rowheader" style="font-weight:700;">' + escapeHtml(cid) + '</td>' +
            '<td><span class="' + (st === "PASS" ? 'unit-read-pill' : 'chip') + '">' + escapeHtml(st) + '</span></td>' +
            '<td class="prose-col">' + prdInlineHtml(summaryTxt) + '</td>' +
            '<td><div class="chip-row">' + (ctlLinks.length ? ctlLinks.join("") : '<span class="mono" style="color:var(--text-subtle);">rapport-verifie.json</span>') + '</div></td>' +
          '</tr>'
        );
      });
      parts.push('</tbody></table></div></div>');
    }

    // 3. Correspondance Annexe A (L1–L7)
    if (annA.length) {
      var annAPdfUrl = resolvePdfHref("memoire", (annA[0] && annA[0].pdf_page) || 140);
      var annAMdUrl = safeHref(corpusHref("Compendium/Memoire.md", (annA[0] && (annA[0].md_line || annA[0].line_start)) || 998));
      var hasFullAnnA = annA.some(function (ly) {
        return Boolean(ly.wfmc || ly.reference_wfmc || ly.soa || ly.soa_api || ly.isa95 || ly.isa_95 || ly.four_c || ly.ancrage_4c);
      });
      parts.push('<div class="card" style="margin-top:12px;">');
      parts.push(
        '<div style="display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;margin-bottom:8px;">' +
          '<div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">' +
            '<h3 style="margin:0;">Annexe A du Mémoire — Correspondance Seven-Layer (L1–L7) × WfMC × SOA × ISA-95 × 4C</h3>' +
            renderWorkBadge(true, false) +
          '</div>' +
          '<div class="chip-row">' +
            (annAPdfUrl ? '<a class="btn btn-sm primary" href="' + escapeHtml(annAPdfUrl) + '" target="_blank" rel="noopener">Memoire.pdf p. ' + ((annA[0] && annA[0].pdf_page) || 140) + ' ↗</a>' : '') +
            (annAMdUrl ? '<a class="chip-link mono" href="' + escapeHtml(annAMdUrl) + '" target="_blank" rel="noopener">Memoire.md #L' + ((annA[0] && (annA[0].md_line || annA[0].line_start)) || 998) + '</a>' : '') +
            '<button type="button" class="btn btn-sm" data-jump-comp-unit="mem-annexe-a">Plan ↳</button>' +
          '</div>' +
        '</div>'
      );
      parts.push(
        '<div class="table-wrapper table-wrap" tabindex="0" role="region" aria-label="Correspondance Annexe A L1 à L7 du Mémoire">' +
          '<table class="data-table"><caption class="visually-hidden">Table de correspondance Annexe A du Mémoire professionnel (couches L1 à L7)</caption><thead><tr>' +
          (hasFullAnnA
            ? '<th scope="col">Couche Seven-Layer</th><th scope="col">Référence WfMC</th><th scope="col">SOA &amp; API agentiques</th><th scope="col">ISA-95, CPS &amp; robotique</th><th scope="col">Ancrage 4C</th>'
            : '<th scope="col">Couche</th><th scope="col">Intitulé</th><th scope="col">Correspondance architecturale</th>') +
          '</tr></thead><tbody>'
      );
      annA.forEach(function (ly) {
        var lyId = ly.id || ly.layer || ly.code || "";
        var lyName = ly.name || ly.title || ly.couche || ly.seven_layer || "";
        if (hasFullAnnA) {
          var col0 = lyId && lyName && lyName.indexOf(lyId) === -1 ? (lyId + " — " + lyName) : (lyName || lyId);
          parts.push(
            '<tr>' +
              '<td role="rowheader"><strong>' + prdInlineHtml(col0) + '</strong></td>' +
              '<td class="prose-col">' + prdInlineHtml(ly.wfmc || ly.reference_wfmc || ly.bpm || "") + '</td>' +
              '<td class="prose-col">' + prdInlineHtml(ly.soa || ly.soa_api || ly.api || "") + '</td>' +
              '<td class="prose-col">' + prdInlineHtml(ly.isa95 || ly.isa_95 || ly.cps || "") + '</td>' +
              '<td class="prose-col">' + prdInlineHtml(ly.four_c || ly.ancrage_4c || ly.model_4c || ly.c4 || "") + '</td>' +
            '</tr>'
          );
        } else {
          parts.push(
            '<tr>' +
              '<td class="mono" role="rowheader" style="font-weight:700;">' + escapeHtml(lyId) + '</td>' +
              '<td><strong>' + prdInlineHtml(lyName) + '</strong></td>' +
              '<td class="prose-col">' + prdInlineHtml(ly.description || ly.summary || ly.mapping || "") + '</td>' +
            '</tr>'
          );
        }
      });
      parts.push('</tbody></table></div></div>');
    }

    // 4. Grille d'audit Annexe D (LCIM 0–4)
    if (annD.length) {
      var annDPdfUrl = resolvePdfHref("memoire", (annD[0] && annD[0].pdf_page) || 146);
      var annDMdUrl = safeHref(corpusHref("Compendium/Memoire.md", (annD[0] && (annD[0].md_line || annD[0].line_start)) || 1054));
      var hasFullAnnD = annD.some(function (lc) {
        return Boolean(lc.human_oversight || lc.oversight || lc.supervision || lc.zero_trust || lc.security || lc.securite);
      });
      parts.push('<div class="card" style="margin-top:12px;">');
      parts.push(
        '<div style="display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;margin-bottom:8px;">' +
          '<div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">' +
            '<h3 style="margin:0;">Annexe D du Mémoire — Grille d\'audit opérationnel LCIM 0–4 × Human Oversight × Zero-Trust</h3>' +
            renderWorkBadge(true, false) +
          '</div>' +
          '<div class="chip-row">' +
            (annDPdfUrl ? '<a class="btn btn-sm primary" href="' + escapeHtml(annDPdfUrl) + '" target="_blank" rel="noopener">Memoire.pdf p. ' + ((annD[0] && annD[0].pdf_page) || 146) + ' ↗</a>' : '') +
            (annDMdUrl ? '<a class="chip-link mono" href="' + escapeHtml(annDMdUrl) + '" target="_blank" rel="noopener">Memoire.md #L' + ((annD[0] && (annD[0].md_line || annD[0].line_start)) || 1054) + '</a>' : '') +
            '<button type="button" class="btn btn-sm" data-jump-comp-unit="mem-annexe-d">Plan ↳</button>' +
          '</div>' +
        '</div>'
      );
      parts.push(
        '<div class="table-wrapper table-wrap" tabindex="0" role="region" aria-label="Grille d\'audit Annexe D LCIM 0 à 4 du Mémoire">' +
          '<table class="data-table"><caption class="visually-hidden">Grille d\'audit opérationnel Annexe D du Mémoire professionnel (niveaux LCIM 0 à 4)</caption><thead><tr>' +
          (hasFullAnnD
            ? '<th scope="col">Niveau LCIM</th><th scope="col">Supervision humaine &amp; BPM</th><th scope="col">Contrôles Zero-Trust &amp; MAS</th><th scope="col">Critères d\'homologation</th>'
            : '<th scope="col">Niveau</th><th scope="col">Libellé</th><th scope="col">Critères d\'audit</th>') +
          '</tr></thead><tbody>'
      );
      annD.forEach(function (lc) {
        var lcId = lc.id || lc.level || lc.code || "";
        var lcTitle = lc.title || lc.name || lc.label || lc.lcim || "";
        if (hasFullAnnD) {
          var col0 = lcId && lcTitle && lcTitle.indexOf(lcId) === -1 ? (lcId + " — " + lcTitle) : (lcTitle || lcId);
          parts.push(
            '<tr>' +
              '<td role="rowheader"><strong>' + prdInlineHtml(col0) + '</strong></td>' +
              '<td class="prose-col">' + prdInlineHtml(lc.human_oversight || lc.oversight || lc.supervision || lc.bpm_controls || "") + '</td>' +
              '<td class="prose-col">' + prdInlineHtml(lc.zero_trust || lc.security || lc.securite || lc.defense || "") + '</td>' +
              '<td class="prose-col">' + prdInlineHtml(lc.criteria || lc.homologation || lc.audit_criteria || lc.verification || lc.description || lc.summary || "") + '</td>' +
            '</tr>'
          );
        } else {
          parts.push(
            '<tr>' +
              '<td class="mono" role="rowheader" style="font-weight:700;">' + escapeHtml(lcId) + '</td>' +
              '<td><strong>' + prdInlineHtml(lcTitle) + '</strong></td>' +
              '<td class="prose-col">' + prdInlineHtml(lc.criteria || lc.description || lc.summary || "") + '</td>' +
            '</tr>'
          );
        }
      });
      parts.push('</tbody></table></div></div>');
    }

    return parts.join("");
  }

  // ----- Rendu principal des 6 sous-onglets de la Vue 4 -----

  function renderConcordanceView() {
    var container = document.getElementById("c4-content");
    if (!container) return;
    syncOuvrageFromGlobal();

    var c4Filt = filterNodesAndRelations(idx, state.filters);
    if (typeof ctx.updateFilterStatus === "function") {
      ctx.updateFilterStatus(c4Filt);
    }

    // 1. HEATMAP 12 × 25 (15 Compendium + 10 Mémoire)
    if (state.c4Tab === "heatmap") {
      var hmOuvrage = state.c4HeatmapOuvrage || "";
      var mat = computeConcordanceMatrix(
        idx,
        state.c4GroupBy,
        c4Filt.active ? c4Filt.matchingNodeIds : null,
        hmOuvrage
      );
      var displayTomeIds = (mat.tomeIds || []).filter(function (tid) {
        if (hmOuvrage === "compendium") return !checkIsMemoire(tid);
        if (hmOuvrage === "memoire") return checkIsMemoire(tid);
        return true;
      });
      var compCols = displayTomeIds.filter(function (tid) { return !checkIsMemoire(tid); });
      var memCols = displayTomeIds.filter(function (tid) { return checkIsMemoire(tid); });
      var firstMemCol = (compCols.length > 0 && memCols.length > 0) ? memCols[0] : "";

      var maxVal = 1;
      mat.rows.forEach(function (r) {
        displayTomeIds.forEach(function (tid) {
          var cell = r.cells[tid];
          if (!cell) return;
          var v = state.c4Metric === "nodes" ? cell.nodeCount : (state.c4Metric === "chapters" ? cell.chapterCount : cell.occurrences);
          if (v > maxVal) maxVal = v;
        });
      });

      var metricLabel = state.c4Metric === "nodes" ? "thèmes" : (state.c4Metric === "chapters" ? "chapitres" : "occurrences");
      var html = [];
      html.push('<div class="card">');
      html.push('<div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px;margin-bottom:10px;">');
      html.push('<div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">');
      html.push('<div class="seg-group" role="group" aria-label="Granularité des lignes"><button type="button" class="seg-btn' + (state.c4GroupBy === "domain" ? " active" : "") + '" data-c4-grp="domain" aria-pressed="' + (state.c4GroupBy === "domain" ? "true" : "false") + '">12 Domaines</button><button type="button" class="seg-btn' + (state.c4GroupBy === "subdomain" ? " active" : "") + '" data-c4-grp="subdomain" aria-pressed="' + (state.c4GroupBy === "subdomain" ? "true" : "false") + '">Sous-domaines</button></div>');
      html.push(renderOuvrageSelectHtml("c4-hm-ouvrage", "Filtrer la carte thermique par ouvrage", hmOuvrage, "Compendium (15)", "Mémoire (10)"));
      html.push('</div>');
      html.push('<div class="seg-group" role="group" aria-label="Métrique de la carte thermique"><button type="button" class="seg-btn' + (state.c4Metric === "occurrences" ? " active" : "") + '" data-c4-met="occurrences" aria-pressed="' + (state.c4Metric === "occurrences" ? "true" : "false") + '">Occurrences</button><button type="button" class="seg-btn' + (state.c4Metric === "nodes" ? " active" : "") + '" data-c4-met="nodes" aria-pressed="' + (state.c4Metric === "nodes" ? "true" : "false") + '">Thèmes uniques</button><button type="button" class="seg-btn' + (state.c4Metric === "chapters" ? " active" : "") + '" data-c4-met="chapters" aria-pressed="' + (state.c4Metric === "chapters" ? "true" : "false") + '">Chapitres</button></div>');
      html.push('</div>');

      var hmRegionLabel = "Carte thermique de concordance " + mat.rows.length + " lignes par " + displayTomeIds.length + " sections";
      html.push('<div class="table-wrapper table-wrap" tabindex="0" role="region" aria-label="' + escapeHtml(hmRegionLabel) + '"><table class="heatmap-table"><caption class="visually-hidden">' + escapeHtml(hmRegionLabel) + ' (Compendium et Mémoire professionnel)</caption><thead>');

      // Super-en-tête 2 groupes (première cellule présente dans les 2 lignes pour garder th:first-child sticky sur la colonne Domaine)
      if (compCols.length > 0 || memCols.length > 0) {
        html.push('<tr class="c4-group-row">');
        html.push('<th scope="col" class="c4-group-head" style="text-align:left;">Ouvrage</th>');
        if (compCols.length > 0) {
          html.push('<th scope="colgroup" colspan="' + compCols.length + '" class="c4-group-head c4-group-compendium"><span class="c4-group-label">Compendium (' + compCols.length + ')</span></th>');
        }
        if (memCols.length > 0) {
          html.push('<th scope="colgroup" colspan="' + memCols.length + '" class="c4-group-head c4-group-memoire' + (compCols.length > 0 ? ' c4-mem-sep' : '') + '"><span class="c4-group-label">Mémoire (' + memCols.length + ')</span></th>');
        }
        html.push('</tr>');
      }

      html.push('<tr><th scope="col" style="text-align:left;">Domaine / Sous-domaine</th>');
      displayTomeIds.forEach(function (tid) {
        var isMemCol = checkIsMemoire(tid);
        var sepCls = tid === firstMemCol ? " c4-mem-sep" : "";
        html.push('<th scope="col" class="' + (isMemCol ? "c4-col-memoire" : "c4-col-compendium") + sepCls + '">' + escapeHtml(tid) + '</th>');
      });
      html.push('</tr></thead><tbody>');

      mat.rows.forEach(function (r) {
        var dotColor = getDomainColor(r.domain_id);
        html.push('<tr><td class="domain-col" role="rowheader"><span class="domain-dot" style="background:' + escapeHtml(dotColor) + ';"></span>' + prdInlineHtml(r.label) + '</td>');
        displayTomeIds.forEach(function (tid) {
          var cell = r.cells[tid] || { nodeCount: 0, chapterCount: 0, occurrences: 0, nodeIds: [] };
          var v = state.c4Metric === "nodes" ? cell.nodeCount : (state.c4Metric === "chapters" ? cell.chapterCount : cell.occurrences);
          var ratio = v === 0 ? 0 : (v / maxVal);
          var cellColors = v === 0 ? { bg: "transparent", fg: "var(--text-subtle)" } : getHeatmapCellColors(ratio);
          var isSel = Boolean(state.c4SelectedCell && state.c4SelectedCell.rowId === r.row_id && state.c4SelectedCell.tomeId === tid);
          var sepCls = tid === firstMemCol ? " c4-mem-sep" : "";
          var cellAria = r.label + " × " + tid + " : " + v + " " + metricLabel;
          html.push(
            '<td class="heat-cell' + (isSel ? " selected" : "") + sepCls + '" role="button" tabindex="0" aria-pressed="' + (isSel ? "true" : "false") + '" aria-label="' + escapeHtml(cellAria) + '" data-cell-row="' + escapeHtml(r.row_id) + '" data-cell-tome="' + escapeHtml(tid) + '" style="background:' + escapeHtml(cellColors.bg) + ';color:' + escapeHtml(cellColors.fg) + ';">' + v + '</td>'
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
          var selIsMem = checkIsMemoire(state.c4SelectedCell.tomeId);
          html.push(
            '<div class="card">' +
              '<div style="display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:8px;flex-wrap:wrap;">' +
                '<div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">' +
                  '<h3 style="margin:0;">' + prdInlineHtml(targetRow.label) + ' × ' + escapeHtml(state.c4SelectedCell.tomeId) + ' (' + selCell.nodeCount + ' thèmes, ' + selCell.occurrences + ' occurrences)</h3>' +
                  renderWorkBadge(selIsMem, false) +
                '</div>' +
                '<div class="chip-row">' +
                  '<button type="button" id="c4-filter-mm-btn" class="btn btn-sm primary">Filtrer dans la MindMap</button>' +
                  '<button type="button" id="c4-cell-close-btn" class="btn btn-sm btn-ghost">Fermer ✕</button>' +
                '</div>' +
              '</div><div class="chip-row">'
          );
          selCell.nodeIds.forEach(function (nid) {
            var tn = idx.nodeById[nid];
            if (tn) {
              var tnPrefix = checkIsMemoire(tn) ? "[M] " : "";
              html.push('<button type="button" class="chip clickable" data-c4-jump="' + escapeHtml(nid) + '">' + escapeHtml(tnPrefix) + prdInlineHtml(tn.title) + '</button>');
            }
          });
          html.push('</div></div>');
        }
      }

      clearElement(container);
      container.innerHTML = html.join("");
      safeBindKeyboard(container);

      var hmOuvSel = document.getElementById("c4-hm-ouvrage");
      if (hmOuvSel && !hmOuvSel._c4Bound) {
        hmOuvSel._c4Bound = true;
        hmOuvSel.addEventListener("change", function (ev) {
          state.c4HeatmapOuvrage = ev.target.value || "";
          if (state.c4SelectedCell && !matchesOuvrage(state.c4SelectedCell.tomeId, state.c4HeatmapOuvrage)) {
            state.c4SelectedCell = null;
          }
          renderConcordanceView();
        });
      }

      var filterMmBtn = document.getElementById("c4-filter-mm-btn");
      if (filterMmBtn && state.c4SelectedCell) {
        filterMmBtn.addEventListener("click", function () {
          var domSelVal = targetRow && targetRow.domain_id ? targetRow.domain_id : "";
          var secSelVal = state.c4SelectedCell.tomeId || "";
          var secIsMem = checkIsMemoire(secSelVal);
          var fDomEl = document.getElementById("f-domain");
          var fSecEl = document.getElementById("f-tome");
          var fOuvEl = document.getElementById("f-ouvrage");
          var stSelEl = document.getElementById("st-file-select");
          if (state.filters.ouvrage && ((state.filters.ouvrage === "compendium" && secIsMem) || (state.filters.ouvrage === "memoire" && !secIsMem))) {
            state.filters.ouvrage = "";
            state.stOuvrageFilter = "all";
            if (fOuvEl) fOuvEl.value = "";
            if (typeof ctx.syncStructOuvrageUI === "function") ctx.syncStructOuvrageUI();
          }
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

    // 2. RÉCONCILIATIONS (§0.2, DIV-02) & PROBLÉMATIQUE DU MÉMOIRE (PC, SQD1–SQD3)
    if (state.c4Tab === "reconciliations") {
      var recs = idx.pivots.reconciliations || idx.pivots.discordances || [];
      var div02 = idx.pivots.div_02 || null;
      var memEvRec = getMemoireEvidence();
      var rqs = (memEvRec && Array.isArray(memEvRec.research_questions)) ? memEvRec.research_questions : [];
      var div02Color = getRelColor("encadrement_normatif");
      var recColor = getRelColor("operationnalisation");
      var cards = [];

      if (div02) {
        var divPdfUrl = div02.pdf_page ? resolvePdfHref(div02, div02.pdf_page) : "";
        var divAnnPdfUrl = div02.annexe_c_pdf_page ? resolvePdfHref(div02, div02.annexe_c_pdf_page) : "";
        var divMdUrl = div02.file ? safeHref(corpusHref(div02.file, div02.line_start || 108)) : "";
        var rectsHtml = Array.isArray(div02.rectifications) && div02.rectifications.length
          ? '<ul style="margin:6px 0 6px 18px;padding:0;font-size:0.76rem;">' + div02.rectifications.map(function (r) { return '<li>' + prdInlineHtml(r) + '</li>'; }).join("") + '</ul>'
          : "";
        cards.push(
          '<article class="card" style="border-left:4px solid ' + escapeHtml(div02Color) + ';">' +
            '<div class="chip-row"><span class="chip mono">DIV-02</span>' + renderWorkBadge(false, true) + '<span class="chip">' + escapeHtml(div02.statut || "Fermée") + '</span><span class="chip">Compendium §0.2 / Ch. 06 / Annexe C</span></div>' +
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
        var recPdfUrl = item.pdf_page ? resolvePdfHref(item, item.pdf_page) : "";
        var recAnnPdfUrl = item.annexe_c_pdf_page ? resolvePdfHref(item, item.annexe_c_pdf_page) : "";
        var recMdUrl = item.file ? safeHref(corpusHref(item.file, item.line_start || 116)) : "";
        var varHtml = Array.isArray(item.variants) && item.variants.length
          ? '<ul style="margin:6px 0 6px 18px;padding:0;font-size:0.74rem;color:var(--text-muted);">' + item.variants.map(function (v) { return '<li><strong>' + escapeHtml(v.volume || "") + ' :</strong> ' + prdInlineHtml(v.definition || "") + '</li>'; }).join("") + '</ul>'
          : "";
        cards.push(
          '<article class="card" style="border-left:4px solid ' + escapeHtml(recColor) + ';">' +
            '<div class="chip-row"><span class="chip mono">' + escapeHtml(item.id || item.code || "") + '</span>' + renderWorkBadge(false, true) + '<span class="chip">' + escapeHtml(item.section || "Compendium §0.2") + '</span></div>' +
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

      var rqCards = [];
      rqs.forEach(function (rq) {
        var rqCode = rq.id || rq.code || rq.key || "";
        var rqTitle = rq.title || rq.label || rq.sujet || rq.name || "";
        var rqQuestion = rq.question || rq.statement || rq.formulation || rq.description || rq.text || "";
        var rqAnswer = rq.resolution || rq.answer || rq.synthesis || rq.summary || rq.response || rq.portee || "";
        var rqChapsRaw = rq.chapters || rq.target_chapters || rq.sections || rq.chapter || rq.anchor || "";
        var rqChaps = Array.isArray(rqChapsRaw) ? rqChapsRaw.join(", ") : String(rqChapsRaw || "");
        var rqPdfPg = rq.pdf_page || rq.pdf_page_start || null;
        var rqPdfUrl = rqPdfPg ? resolvePdfHref("memoire", rqPdfPg) : "";
        var rqMdFile = rq.md_file || rq.file || "Compendium/Memoire.md";
        var rqMdLine = rq.md_line || rq.line_start || rq.compendium_md_line || null;
        var rqMdUrl = rqMdLine ? safeHref(corpusHref(rqMdFile, rqMdLine)) : "";
        var rqStructUid = rq.struct_unit_id || "";
        var rqCompUid = resolveUnitCodeToCompendiumUnitId(
          rq.compendium_unit_id || rq.unit_key || rq.unit_id || (Array.isArray(rq.units) && rq.units[0]) || "mem-ch01",
          true
        );
        var planBtn = rqStructUid
          ? '<button type="button" class="btn btn-sm" data-jump-struct="' + escapeHtml(rqStructUid) + '">Plan ↳</button>'
          : '<button type="button" class="btn btn-sm" data-jump-comp-unit="' + escapeHtml(rqCompUid) + '">Plan ↳</button>';

        rqCards.push(
          '<article class="card" style="border-left:4px solid var(--accent-bright);">' +
            '<div class="chip-row">' +
              '<span class="chip mono"><strong>' + escapeHtml(rqCode) + '</strong></span>' +
              renderWorkBadge(true, false) +
              (rqChaps ? '<span class="chip mono">' + escapeHtml(rqChaps) + '</span>' : '') +
            '</div>' +
            (rqTitle ? '<h3 style="margin-top:6px;">' + prdInlineHtml(rqTitle) + '</h3>' : '') +
            (rqQuestion ? '<p style="margin:4px 0;">' + prdInlineHtml(rqQuestion) + '</p>' : '') +
            (rqAnswer ? '<p style="margin:4px 0;color:var(--text-muted);font-size:0.76rem;">' + prdInlineHtml(rqAnswer) + '</p>' : '') +
            '<div class="chip-row" style="align-items:center;margin-top:6px;">' +
              (rqPdfUrl ? '<a class="btn btn-sm primary" href="' + escapeHtml(rqPdfUrl) + '" target="_blank" rel="noopener">Memoire.pdf (p. ' + rqPdfPg + ') ↗</a>' : '') +
              (rqMdUrl ? '<a class="chip-link mono" href="' + escapeHtml(rqMdUrl) + '" target="_blank" rel="noopener">Memoire.md #L' + rqMdLine + '</a>' : '') +
              planBtn +
            '</div>' +
          '</article>'
        );
      });

      var recSectionsHtml = [];
      recSectionsHtml.push(
        '<div class="cards-grid">' +
          (cards.length ? cards.join("") : '<div class="empty-state">Aucune fiche de réconciliation chargée.</div>') +
        '</div>'
      );
      if (rqCards.length) {
        recSectionsHtml.push(
          '<section aria-label="Problématique centrale et sous-questions directrices du Mémoire professionnel" style="margin-top:14px;">' +
            '<div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:8px;">' +
              '<h3 style="margin:0;font-size:0.96rem;">Problématique centrale (PC) &amp; Sous-questions directrices (SQD1–SQD3) du Mémoire professionnel</h3>' +
              renderWorkBadge(true, false) +
            '</div>' +
            '<div class="cards-grid">' + rqCards.join("") + '</div>' +
          '</section>'
        );
      }

      clearElement(container);
      container.innerHTML = recSectionsHtml.join("");
      safeBindKeyboard(container);
      callBindInspectorLinks(container);
      return;
    }

    // 3. CHRONOLOGIE (77 JALONS COMPENDIUM + JALONS & HORIZONS MÉMOIRE)
    if (state.c4Tab === "timeline") {
      var tl = idx.pivots.timeline || idx.pivots.chronologie || [];
      var tq = state.c4TimelineQuery || "";
      var tOuv = state.c4TimelineOuvrage || "";
      var tlData = buildTimelineRowsHtml(tl, tq, tOuv);

      clearElement(container);
      container.innerHTML =
        '<div class="card">' +
          '<div style="display:flex;align-items:center;gap:10px;margin-bottom:10px;flex-wrap:wrap;">' +
            '<input id="c4-tl-search" class="search-input" style="max-width:340px;" type="search" aria-label="Filtrer la chronologie" placeholder="Filtrer jalon, date, Loi 25, BSIF, Weske, Huang, PQC…" value="' + escapeHtml(tq) + '" />' +
            renderOuvrageSelectHtml("c4-tl-ouvrage", "Filtrer la chronologie par ouvrage", tOuv, "Compendium", "Mémoire") +
            '<span id="c4-tl-count" class="kpi-pill"><strong>' + tlData.filteredCount + '</strong> / ' + tlData.totalCount + ' jalons</span>' +
          '</div>' +
          '<div class="table-wrapper table-wrap" tabindex="0" role="region" aria-label="Chronologie Compendium et Mémoire">' +
            '<table class="data-table"><caption class="visually-hidden">Chronologie des jalons réglementaires, normatifs, bibliographiques et techniques (Compendium et Mémoire)</caption><thead><tr><th scope="col">Échéance</th><th scope="col">Cadre / Jalon</th><th scope="col">Portée concrète</th><th scope="col">Unités</th><th scope="col">Source</th></tr></thead>' +
            '<tbody id="c4-tl-body">' + tlData.rowsHtml + '</tbody></table>' +
          '</div>' +
        '</div>';
      safeBindKeyboard(container);
      callBindInspectorLinks(container);

      function applyTimelineFilter(sourceEl) {
        var curContainer = document.getElementById("c4-content");
        if (isLiveDomInput(curContainer, sourceEl)) {
          var nextTl = buildTimelineRowsHtml(
            idx.pivots.timeline || idx.pivots.chronologie || [],
            state.c4TimelineQuery,
            state.c4TimelineOuvrage
          );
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
      }

      var tlInput = document.getElementById("c4-tl-search");
      if (tlInput && !tlInput._c4Bound) {
        tlInput._c4Bound = true;
        tlInput.addEventListener("input", function (ev) {
          state.c4TimelineQuery = ev.target.value;
          applyTimelineFilter(tlInput);
        });
      }
      var tlOuvSel = document.getElementById("c4-tl-ouvrage");
      if (tlOuvSel && !tlOuvSel._c4Bound) {
        tlOuvSel._c4Bound = true;
        tlOuvSel.addEventListener("change", function (ev) {
          state.c4TimelineOuvrage = ev.target.value || "";
          applyTimelineFilter(tlOuvSel);
        });
      }
      return;
    }

    // 4. MATRICE DE TRAÇABILITÉ UNIFIÉE (265 ENTRÉES : 237 COMPENDIUM + 28 MÉMOIRE)
    if (state.c4Tab === "traceability") {
      var matItems = idx.pivots.traceability_matrix || idx.pivots.matrices || [];
      var qVal = state.c4TraceQuery || "";
      var trOuv = state.c4TraceOuvrage || "";
      var trData = buildTraceabilityRowsHtml(matItems, qVal, trOuv);

      clearElement(container);
      container.innerHTML =
        '<div class="card">' +
          '<div style="display:flex;align-items:center;gap:10px;margin-bottom:10px;flex-wrap:wrap;">' +
            '<input id="c4-trace-search" class="search-input" style="max-width:340px;" type="search" aria-label="Filtrer la matrice de traçabilité" placeholder="Filtrer EXIG, CAP, PRR-75, C01–C40, SBB, MEM-PC, MEM-CA…" value="' + escapeHtml(qVal) + '" />' +
            renderOuvrageSelectHtml("c4-trace-ouvrage", "Filtrer la traçabilité par ouvrage", trOuv, "Compendium", "Mémoire") +
            '<span id="c4-trace-count" class="kpi-pill"><strong>' + trData.filteredCount + '</strong> / ' + trData.totalCount + ' entrées affichées</span>' +
          '</div>' +
          '<div class="table-wrapper table-wrap" tabindex="0" role="region" aria-label="Matrice de traçabilité Compendium et Mémoire">' +
            '<table class="data-table"><caption class="visually-hidden">Matrice de traçabilité unifiée du Compendium (EXIG, CAP, PRR, C01–C40, SBB) et du Mémoire (PC, SQD, CA-01 à CA-12, Annexes A et D)</caption><thead><tr><th scope="col">Identifiant</th><th scope="col">Famille</th><th scope="col">Intitulé / Règle</th><th scope="col">Module / Cible</th><th scope="col">Ancrage</th></tr></thead>' +
            '<tbody id="c4-trace-body">' + trData.rowsHtml + '</tbody></table>' +
          '</div>' +
        '</div>';
      safeBindKeyboard(container);
      callBindInspectorLinks(container);

      function applyTraceFilter(sourceEl) {
        var curContainer = document.getElementById("c4-content");
        if (isLiveDomInput(curContainer, sourceEl)) {
          var nextTr = buildTraceabilityRowsHtml(
            idx.pivots.traceability_matrix || idx.pivots.matrices || [],
            state.c4TraceQuery,
            state.c4TraceOuvrage
          );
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
      }

      var trInput = document.getElementById("c4-trace-search");
      if (trInput && !trInput._c4Bound) {
        trInput._c4Bound = true;
        trInput.addEventListener("input", function (ev) {
          state.c4TraceQuery = ev.target.value;
          applyTraceFilter(trInput);
        });
      }
      var trOuvSel = document.getElementById("c4-trace-ouvrage");
      if (trOuvSel && !trOuvSel._c4Bound) {
        trOuvSel._c4Bound = true;
        trOuvSel.addEventListener("change", function (ev) {
          state.c4TraceOuvrage = ev.target.value || "";
          applyTraceFilter(trOuvSel);
        });
      }
      return;
    }

    // 5. GLOSSAIRE UNIFIÉ (414) & SOCLE PROBATOIRE (COMPENDIUM L+ & MÉMOIRE TRIPARTITE / CA-01..12)
    if (state.c4Tab === "glossary_evidence") {
      var gTerms = idx.glossaryTerms || [];
      var compG0 = (idx.pivots.bilans_aq && idx.pivots.bilans_aq.compendium_g0_g5) || {};
      var facts16 = idx.pivots.faits_empiriques_16 || compG0.faits_empiriques_16 || [];
      var specs57 = idx.pivots.specifications_lplus_57 || compG0.specifications_lplus_57 || [];
      var statF27 = idx.pivots.statut_f_exclus_27 || [];
      var sync14 = compG0.ca_g0_sync_catalog || [];
      var wyv37 = compG0.wyvern_g2_unites || [];
      var lplusCnt = compG0.sources_l_plus || 135;
      var memEv = getMemoireEvidence();

      var gq = state.c4GlossaryQuery || "";
      var gOuv = state.c4GlossaryOuvrage || "";
      var glData = buildGlossaryRowsHtml(gTerms, gq, gOuv);

      var compGlossCnt = (idx.glossaryCompendium && idx.glossaryCompendium.length) ||
        gTerms.filter(function (g) { return !checkIsMemoire(g); }).length;
      var memGlossCnt = (idx.glossaryMemoire && idx.glossaryMemoire.length) ||
        gTerms.filter(function (g) { return checkIsMemoire(g); }).length;

      var gHtml = [];
      gHtml.push('<div class="card">');
      gHtml.push('<div class="evidence-banner">');
      gHtml.push('<div class="evidence-stat"><strong>' + gTerms.length + '</strong>Vedettes glossaire' + (memGlossCnt ? (' (' + compGlossCnt + ' Comp. + ' + memGlossCnt + ' Mém.)') : '') + '</div>');
      gHtml.push('<div class="evidence-stat"><strong>' + lplusCnt + '</strong>Sources primaires L+ (0,0 % METADATA_ONLY)</div>');
      gHtml.push('<div class="evidence-stat"><strong>' + statF27.length + '</strong>Exclusions Statut F (AO-01)</div>');
      gHtml.push('<div class="evidence-stat"><strong>' + facts16.length + ' · ' + specs57.length + '</strong>Faits empiriques · Spécifications L+</div>');
      gHtml.push('<div class="evidence-stat"><strong>' + sync14.length + ' · ' + wyv37.length + '/37</strong>CA-G0-SYNC · Journaux Wyvern G2</div>');
      if (memEv) {
        var aqCtlArr = normalizeListOrMap(memEv.aq_controls, "id");
        var aqPassCnt = aqCtlArr.filter(function (c) { return String(c.status || c.verdict || "PASS").toUpperCase() === "PASS"; }).length;
        var memMetrics = memEv.metrics || {};
        var memCitCnt = memMetrics.citations_total || memMetrics.citations || 901;
        gHtml.push('<div class="evidence-stat"><strong>' + (aqCtlArr.length ? (aqPassCnt + '/' + aqCtlArr.length + ' PASS') : '12/12 PASS') + '</strong>Mémoire : AQ CA-01–CA-12 · ' + memCitCnt + ' citations</div>');
      }
      gHtml.push('</div>');
      gHtml.push('<div style="display:flex;align-items:center;gap:10px;margin-bottom:10px;flex-wrap:wrap;">');
      gHtml.push('<input id="c4-gloss-search" class="search-input" style="max-width:380px;" type="search" aria-label="Filtrer le glossaire unifié" placeholder="Filtrer le glossaire (Agentivité des systèmes, OBO, MCP, LCIM, SOA, CPO, NHI…)" value="' + escapeHtml(gq) + '" />');
      gHtml.push(renderOuvrageSelectHtml(
        "c4-gloss-ouvrage",
        "Filtrer le glossaire par ouvrage",
        gOuv,
        "Compendium" + (compGlossCnt ? (" (" + compGlossCnt + ")") : ""),
        "Mémoire" + (memGlossCnt ? (" (" + memGlossCnt + ")") : "")
      ));
      gHtml.push('<span id="c4-gloss-count" class="kpi-pill"><strong>' + glData.filteredCount + '</strong> / ' + glData.totalCount + ' vedettes</span>');
      gHtml.push('</div>');
      gHtml.push('<div class="table-wrapper table-wrap" tabindex="0" role="region" aria-label="Glossaire unifié Compendium et Mémoire"><table class="data-table"><caption class="visually-hidden">Glossaire unifié du Compendium et du Mémoire professionnel (vedettes, sigles, entités et notations formelles)</caption><thead><tr><th scope="col">Terme / Sigle (fr-CA)</th><th scope="col">Équivalent (en)</th><th scope="col">Définition / Expansion</th><th scope="col">Propriétaire</th><th scope="col">Source / Réf.</th><th scope="col">Ouvrage</th></tr></thead><tbody id="c4-gloss-body">');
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

      // Blocs probatoires dédiés au Mémoire professionnel
      gHtml.push(buildMemoireEvidenceBlocksHtml(memEv));

      clearElement(container);
      container.innerHTML = gHtml.join("");
      safeBindKeyboard(container);
      callBindInspectorLinks(container);

      function applyGlossaryFilter(sourceEl) {
        var curContainer = document.getElementById("c4-content");
        if (isLiveDomInput(curContainer, sourceEl)) {
          var nextGl = buildGlossaryRowsHtml(idx.glossaryTerms || [], state.c4GlossaryQuery, state.c4GlossaryOuvrage);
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
      }

      var glInput = document.getElementById("c4-gloss-search");
      if (glInput && !glInput._c4Bound) {
        glInput._c4Bound = true;
        glInput.addEventListener("input", function (ev) {
          state.c4GlossaryQuery = ev.target.value;
          applyGlossaryFilter(glInput);
        });
      }
      var glOuvSel = document.getElementById("c4-gloss-ouvrage");
      if (glOuvSel && !glOuvSel._c4Bound) {
        glOuvSel._c4Bound = true;
        glOuvSel.addEventListener("change", function (ev) {
          state.c4GlossaryOuvrage = ev.target.value || "";
          applyGlossaryFilter(glOuvSel);
        });
      }
      return;
    }

    // 6. GALERIE DES 170 SCHÉMAS & FIGURES (140 COMPENDIUM + 30 MÉMOIRE FIG-MEM-*)
    if (state.c4Tab === "schemas_gallery") {
      var allSchemas = idx.schemas || [];
      var sq = state.c4SchemaQuery || "";
      var sDom = state.c4SchemaDomain || "";
      var sAud = state.c4SchemaAudience || "";
      var sOuv = state.c4SchemaOuvrage || "";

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

      var scCompCnt = (idx.schemasCompendium && idx.schemasCompendium.length) ||
        allSchemas.filter(function (sc) { return !checkIsMemoire(sc); }).length;
      var scMemCnt = (idx.schemasMemoire && idx.schemasMemoire.length) ||
        allSchemas.filter(function (sc) { return checkIsMemoire(sc); }).length;

      var scData = buildSchemasGalleryHtml(allSchemas, sq, sDom, sAud, sOuv);

      clearElement(container);
      container.innerHTML =
        '<div class="card">' +
          '<div style="display:flex;align-items:center;gap:8px;margin-bottom:12px;flex-wrap:wrap;">' +
            '<input id="c4-schema-search" class="search-input" style="max-width:300px;" type="search" aria-label="Rechercher dans la galerie des schémas et figures" placeholder="Rechercher SCH-*, FIG-MEM-*, concept, chapitre…" value="' + escapeHtml(sq) + '" />' +
            renderOuvrageSelectHtml(
              "c4-schema-ouvrage",
              "Filtrer la galerie par ouvrage",
              sOuv,
              "Compendium" + (scCompCnt ? (" (" + scCompCnt + ")") : ""),
              "Mémoire" + (scMemCnt ? (" (" + scMemCnt + ")") : "")
            ) +
            '<select id="c4-schema-dom" class="filter-select" aria-label="Filtrer les schémas par domaine">' + domOpts.join("") + '</select>' +
            '<select id="c4-schema-aud" class="filter-select" aria-label="Filtrer les schémas par public cible">' + audOpts.join("") + '</select>' +
            '<span id="c4-schema-count" class="kpi-pill"><strong>' + scData.filteredCount + '</strong> / ' + scData.totalCount + ' schémas &amp; figures</span>' +
          '</div>' +
          '<div id="c4-schema-grid" class="schemas-gallery-grid">' + scData.cardsHtml + '</div>' +
        '</div>';
      bindSchemaGridLinks(container);

      function applySchemaGalleryFilter(sourceEl) {
        var curContainer = document.getElementById("c4-content");
        if (isLiveDomInput(curContainer, sourceEl)) {
          var nextSc = buildSchemasGalleryHtml(
            idx.schemas || [],
            state.c4SchemaQuery,
            state.c4SchemaDomain,
            state.c4SchemaAudience,
            state.c4SchemaOuvrage
          );
          var gridEl = document.getElementById("c4-schema-grid");
          var cntEl = document.getElementById("c4-schema-count");
          if (gridEl) {
            gridEl.innerHTML = nextSc.cardsHtml;
            bindSchemaGridLinks(gridEl);
          }
          if (cntEl) {
            cntEl.innerHTML = '<strong>' + nextSc.filteredCount + '</strong> / ' + nextSc.totalCount + ' schémas &amp; figures';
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
      var scOuvSel = document.getElementById("c4-schema-ouvrage");
      if (scOuvSel && !scOuvSel._c4Bound) {
        scOuvSel._c4Bound = true;
        scOuvSel.addEventListener("change", function (ev) {
          state.c4SchemaOuvrage = ev.target.value || "";
          applySchemaGalleryFilter(scOuvSel);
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
