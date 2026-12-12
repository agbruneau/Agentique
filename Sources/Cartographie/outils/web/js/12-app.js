    // =========================================================================
    // 12-app.js : Câblage des modules, routeur, raccourcis, impression & boot
    // =========================================================================
    function initBrowserApp() {
      if (typeof document === "undefined") return;
      var dataEl = document.getElementById("corpus-mindmap-data");
      if (!dataEl || !document.getElementById("mm-svg")) return;

      var rawJsonText = (dataEl.textContent || "").trim();
      if (!rawJsonText || rawJsonText.charAt(0) !== "{") return;
      var rawData = JSON.parse(rawJsonText);
      var idx = buildIndexes(rawData);
      var ctx = createAppContext(rawData, idx);
      var dom = ctx.dom;
      var state = ctx.state;
      var viewports = ctx.viewports;

      // Initialisation dans l'ordre verrouillé : 04 -> 05 -> 11 -> 06 -> 07 -> 08 -> 09 -> 10
      if (typeof initViewport === "function") initViewport(ctx);
      if (typeof initModalsAndSearch === "function") initModalsAndSearch(ctx);
      if (typeof initInspector === "function") initInspector(ctx);
      if (typeof initMindMapView === "function") initMindMapView(ctx);
      if (typeof initStructureView === "function") initStructureView(ctx);
      if (typeof initSynapticView === "function") initSynapticView(ctx);
      if (typeof initConcordanceView === "function") initConcordanceView(ctx);

      function callSelectThemeNode(nodeId, centerCanvas) {
        var fn = (ctx.ui && ctx.ui.selectThemeNode) || (ctx.views && ctx.views.selectThemeNode);
        if (typeof fn === "function") fn(nodeId, centerCanvas);
      }

      function callSelectStructUnit(unitId, centerCanvas) {
        var fn = (ctx.ui && ctx.ui.selectStructUnit) ||
          (ctx.views && ctx.views.selectStructUnit) ||
          (ctx.views && ctx.views.selectStructureNode);
        if (typeof fn === "function") fn(unitId, centerCanvas);
      }

      function callRenderMindMap(autoFit) {
        if (ctx.views && typeof ctx.views.renderMindMap === "function") {
          ctx.views.renderMindMap(autoFit);
        }
      }

      function callRenderStructure(autoFit) {
        if (ctx.views && typeof ctx.views.renderStructureView === "function") {
          ctx.views.renderStructureView(autoFit);
        }
      }

      function callRenderStructList() {
        if (ctx.views && typeof ctx.views.buildStructVirtualTree === "function" &&
            typeof ctx.views.renderStructListPane === "function") {
          ctx.views.renderStructListPane(ctx.views.buildStructVirtualTree());
        } else if (ctx.views && typeof ctx.views.renderStructureList === "function") {
          ctx.views.renderStructureList();
        }
      }

      function callRenderSynaptic(recomputePos) {
        var fn = (ctx.views && ctx.views.renderSynapticGraph) || (ctx.views && ctx.views.renderSynapticView);
        if (typeof fn === "function") fn(recomputePos);
      }

      function callRunShortestPath(showHint) {
        var fn = (ctx.views && ctx.views.runShortestPathUI) || (ctx.views && ctx.views.runPathFinder);
        if (typeof fn === "function") fn(showHint);
      }

      function callRenderConcordance() {
        if (ctx.views && typeof ctx.views.renderConcordanceView === "function") {
          ctx.views.renderConcordanceView();
        }
      }

      function renderKpis() {
        var strip = dom.byId("kpi-strip");
        if (!strip) return;
        var themeCount = idx.nodes.filter(function (n) { return n.node_kind === "theme"; }).length;
        var cmeta = (idx.pivots && idx.pivots.collection_metrics) || {};
        var scopeFallback = (idx.schema && idx.schema.corpus_scope) || {};
        var structTotals = (rawData && rawData.totals) || {};
        var hasMemoire = Boolean(
          (idx.sectionsMemoire && idx.sectionsMemoire.length > 0) ||
          cmeta.combined_pdf_pages ||
          cmeta.memoire_pdf_pages
        );
        var totalPages = Number(
          cmeta.combined_pdf_pages ||
          ((Number(cmeta.compendium_pdf_pages || 0) + Number(cmeta.memoire_pdf_pages || 0)) || 0) ||
          cmeta.pdf_pages ||
          scopeFallback.combined_pdf_pages ||
          scopeFallback.compendium_pdf_pages ||
          0
        );
        var totalUnits = Number(
          cmeta.combined_units ||
          ((idx.chapters && idx.chapters.length) || 0) ||
          cmeta.editorial_units ||
          cmeta.compendium_units ||
          scopeFallback.compendium_units ||
          42
        );
        var totalSchemas = Number(
          cmeta.combined_schemas ||
          ((idx.schemas && idx.schemas.length) || 0) ||
          cmeta.compiled_schemas ||
          cmeta.compendium_schemas ||
          scopeFallback.compendium_schemas ||
          140
        );
        var totalTerms = Number(
          (idx.glossaryTerms && idx.glossaryTerms.length) ||
          cmeta.glossary_terms_count ||
          cmeta.glossary_terms ||
          79
        );
        var totalWords = Number(
          cmeta.combined_md_words ||
          ((Number(cmeta.compendium_md_words || cmeta.words || 0) + Number(cmeta.memoire_md_words || 0)) || 0) ||
          structTotals.words ||
          0
        );
        var figLabel = hasMemoire ? "fig." : "schémas";
        strip.innerHTML = [
          '<span class="kpi-pill" title="' + escapeHtml(totalWords.toLocaleString("fr-CA") + " mots") + '"><strong>' + totalPages.toLocaleString("fr-CA") + "</strong> p. · <strong>" + totalUnits + "</strong> u.</span>",
          '<span class="kpi-pill"><strong>' + themeCount + "</strong> thèmes (" + idx.nodes.length + ")</span>",
          '<span class="kpi-pill"><strong>' + idx.relations.length + "</strong> rel.</span>",
          '<span class="kpi-pill"><strong>' + totalSchemas + "</strong> " + figLabel + " · <strong>" + totalTerms + "</strong> gloss.</span>"
        ].join("");

        if (typeof document.querySelector === "function") {
          var depth5Btn = document.querySelector('[data-mm-depth="5"]');
          if (depth5Btn) {
            depth5Btn.setAttribute("title", "Niveau 5 : " + themeCount + " Thèmes — arbre complet (" + idx.nodes.length + " nœuds)");
          }
        }
      }

      function populateLegendFallback() {
        var legendGrid = dom.byId("mm-legend-grid");
        var fRel = dom.byId("f-rel");
        if (!legendGrid) return;
        var html = idx.relationTypes.map(function (rt) {
          var col = typeof getRelColor === "function" ? getRelColor(rt.type_id) : rt.color;
          return (
            '<button type="button" class="legend-item" data-rel-filter="' + escapeHtml(rt.type_id) + '" aria-pressed="false" title="Filtrer par : ' + escapeHtml(rt.label) + '">' +
              '<span class="legend-swatch" style="background:' + escapeHtml(col) + '"></span>' +
              "<span>" + escapeHtml(rt.label) + "</span>" +
            "</button>"
          );
        });
        legendGrid.innerHTML = html.join("");
        dom.qsa("[data-rel-filter]", legendGrid).forEach(function (item) {
          item.addEventListener("click", function () {
            var rType = item.getAttribute("data-rel-filter");
            if (fRel) {
              fRel.value = (fRel.value === rType) ? "" : rType;
              ctx.applyFiltersAndRefresh();
            }
          });
        });
      }

      function populateFilters() {
        var fTome = dom.byId("f-tome");
        var stFileSel = dom.byId("st-file-select");
        var compSecs = (idx.sectionsCompendium && idx.sectionsCompendium.length)
          ? idx.sectionsCompendium
          : idx.structFiles.filter(function (f) { return !isMemoireWork(f); });
        var memSecs = (idx.sectionsMemoire && idx.sectionsMemoire.length)
          ? idx.sectionsMemoire
          : idx.structFiles.filter(function (f) { return isMemoireWork(f); });

        function appendSectionGroups(selEl) {
          if (!selEl) return;
          if (memSecs.length > 0) {
            var gComp = document.createElement("optgroup");
            gComp.setAttribute("label", "Compendium (" + compSecs.length + ")");
            compSecs.forEach(function (f) {
              var sid = f.section_id || f.tome_id;
              var opt = document.createElement("option");
              opt.value = sid;
              opt.textContent = sid + " · " + truncate(f.title || (f.filename || "").replace(/\.md$/, ""), 34);
              gComp.appendChild(opt);
            });
            selEl.appendChild(gComp);

            var gMem = document.createElement("optgroup");
            gMem.setAttribute("label", "Mémoire (" + memSecs.length + ")");
            memSecs.forEach(function (f) {
              var sid = f.section_id || f.tome_id;
              var opt = document.createElement("option");
              opt.value = sid;
              opt.textContent = sid + " · " + truncate(f.title || (f.filename || "").replace(/\.md$/, ""), 34);
              gMem.appendChild(opt);
            });
            selEl.appendChild(gMem);
          } else {
            compSecs.forEach(function (f) {
              var sid = f.section_id || f.tome_id;
              var opt = document.createElement("option");
              opt.value = sid;
              opt.textContent = sid + " · " + truncate(f.title || (f.filename || "").replace(/\.md$/, ""), 34);
              selEl.appendChild(opt);
            });
          }
        }

        appendSectionGroups(fTome);
        appendSectionGroups(stFileSel);

        var stCollapseBtn = dom.byId("st-collapse-tomes-btn");
        if (stCollapseBtn && idx.structFiles.length > 0) {
          stCollapseBtn.textContent = "Replier aux " + idx.structFiles.length + " sections";
        }

        var fDom = dom.byId("f-domain");
        idx.domains.forEach(function (d) {
          var opt = document.createElement("option");
          opt.value = d.domain_id;
          opt.textContent = d.domain_id + " · " + truncate(d.title, 34);
          if (fDom) fDom.appendChild(opt);
        });

        var fAut = dom.byId("f-autonomy");
        idx.facets.autonomy.forEach(function (a) {
          var opt = document.createElement("option");
          opt.value = a;
          opt.textContent = a;
          if (fAut) fAut.appendChild(opt);
        });

        var fRole = dom.byId("f-role");
        idx.facets.roles.forEach(function (r) {
          var opt = document.createElement("option");
          opt.value = r;
          opt.textContent = r;
          if (fRole) fRole.appendChild(opt);
        });

        var fHor = dom.byId("f-horizon");
        idx.facets.horizons.forEach(function (h) {
          var opt = document.createElement("option");
          opt.value = h;
          opt.textContent = h;
          if (fHor) fHor.appendChild(opt);
        });

        var fRel = dom.byId("f-rel");
        idx.relationTypes.forEach(function (rt) {
          var opt = document.createElement("option");
          opt.value = rt.type_id;
          opt.textContent = rt.label;
          if (fRel) fRel.appendChild(opt);
        });

        if (ctx.views && typeof ctx.views.renderLegend === "function") {
          ctx.views.renderLegend();
        } else {
          populateLegendFallback();
        }

        if (ctx.views && typeof ctx.views.populatePathSelects === "function") {
          ctx.views.populatePathSelects();
        } else {
          var pStart = dom.byId("path-start");
          var pEnd = dom.byId("path-end");
          var themes = idx.nodes.filter(function (n) { return n.node_kind === "theme"; })
            .toSorted(function (a, b) { return a.title.localeCompare(b.title); });
          themes.forEach(function (n) {
            var o1 = document.createElement("option");
            o1.value = n.node_id;
            o1.textContent = (isMemoireWork(n) ? "[M] " : "") + (n.domain_id || "") + " · " + truncate(n.title, 42);
            if (pStart) pStart.appendChild(o1);
            if (pEnd) pEnd.appendChild(o1.cloneNode(true));
          });
        }

        var rpSel = dom.byId("reading-path-select");
        if (rpSel && Array.isArray(idx.readingPaths)) {
          idx.readingPaths.forEach(function (rp) {
            var opt = document.createElement("option");
            opt.value = rp.path_id;
            var rpPrefix = isMemoireWork(rp) ? "[Mémoire] " : "";
            opt.textContent = rpPrefix + truncate(rp.title, 34) + " (" + rp.steps_count + " ét. · ~" + rp.total_minutes + " min)";
            rpSel.appendChild(opt);
          });
        }

        ctx.updateReadProgressUI();
      }

      function refreshActiveView(autoFit) {
        if (state.activeView === "mindmap") callRenderMindMap(Boolean(autoFit));
        else if (state.activeView === "structure") callRenderStructure(Boolean(autoFit));
        else if (state.activeView === "synaptic") callRenderSynaptic(Boolean(autoFit));
        else if (state.activeView === "concordance") callRenderConcordance();
      }
      ctx.refreshActiveView = refreshActiveView;

      var THEME_MODES = ["dark", "light", "auto"];
      var THEME_LABELS = { dark: "Cerise", light: "Clair", auto: "Auto" };

      function applyThemeMode(mode, skipRender) {
        var nextMode = THEME_MODES.indexOf(mode) !== -1 ? mode : "dark";
        state.themeMode = nextMode;
        ctx.saveThemeMode(nextMode);
        if (document.documentElement) {
          document.documentElement.setAttribute("data-theme", nextMode);
        }
        if (typeof document.querySelector === "function") {
          var csMeta = document.querySelector('meta[name="color-scheme"]');
          if (csMeta) {
            csMeta.setAttribute("content", nextMode === "light" ? "light" : (nextMode === "dark" ? "dark" : "dark light"));
          }
        }
        var themeBtn = dom.byId("theme-toggle-btn");
        if (themeBtn) {
          themeBtn.textContent = "Thème : " + THEME_LABELS[nextMode];
        }
        if (!skipRender) {
          if (ctx.views && typeof ctx.views.renderLegend === "function") {
            ctx.views.renderLegend();
          } else {
            populateLegendFallback();
          }
          ctx.syncFiltersToggleUI();
          refreshActiveView(false);
        }
      }

      function prefersReducedMotion() {
        try {
          return typeof window !== "undefined" &&
            typeof window.matchMedia === "function" &&
            window.matchMedia("(prefers-reduced-motion: reduce)").matches;
        } catch (_e) {
          return false;
        }
      }

      var VIEW_TITLES = {
        mindmap: "MindMap Thématique",
        structure: "Structure Intégrale",
        synaptic: "Graphe Synaptique",
        concordance: "Concordance, Glossaire et Preuves"
      };

      function switchView(viewName, useTransition) {
        var prevView = state.activeView;
        function performSwitch() {
          state.activeView = viewName;
          if (ctx.isDrawerViewport()) {
            state.stShowList = false;
            ctx.setInspectorOpen(false);
          } else {
            if (viewName === "concordance") {
              if (!state.c4SelectedCell) ctx.setInspectorOpen(false);
            } else if (viewName === "mindmap" || viewName === "structure" || viewName === "synaptic") {
              if (state.inspectorManualOpen !== false) ctx.setInspectorOpen(true);
            }
            ctx.syncDrawerBackdrops();
          }
          var expSvgBtn = dom.byId("export-svg-btn");
          if (expSvgBtn) expSvgBtn.disabled = (viewName === "concordance");
          dom.qsa(".view-tab").forEach(function (t) {
            var isA = t.getAttribute("data-view") === viewName;
            t.classList.toggle("active", isA);
            t.setAttribute("aria-selected", isA ? "true" : "false");
            t.setAttribute("tabindex", isA ? "0" : "-1");
          });
          dom.qsa(".view-panel").forEach(function (p) {
            p.classList.toggle("active", p.id === "view-" + viewName);
          });
          if (viewName === "mindmap") callRenderMindMap(!state.mmHasFitted);
          else if (viewName === "structure") callRenderStructure(!state.stLastPositions || Object.keys(state.stLastPositions).length === 0);
          else if (viewName === "synaptic") callRenderSynaptic(!state.syPositions);
          else if (viewName === "concordance") callRenderConcordance();
          ctx.syncLocationHash(false);
          ctx.announceSr("Vue active : " + (VIEW_TITLES[viewName] || viewName) + ".");
        }

        if (useTransition && prevView !== viewName &&
            typeof document.startViewTransition === "function" &&
            !prefersReducedMotion()) {
          try {
            document.startViewTransition(performSwitch);
            return;
          } catch (_e) {}
        }
        performSwitch();
      }
      ctx.switchView = switchView;

      // Navigation onglets principaux (clic + clavier roving tabindex)
      dom.qsa(".view-tab").forEach(function (btn) {
        btn.addEventListener("click", function () {
          switchView(btn.getAttribute("data-view"), true);
        });
      });
      var viewTablist = typeof document.querySelector === "function" ? document.querySelector('.view-tabs[role="tablist"]') : null;
      if (viewTablist) {
        viewTablist.addEventListener("keydown", function (e) {
          var tabs = dom.qsa(".view-tab", viewTablist);
          if (!tabs.length) return;
          var idxTab = tabs.indexOf(document.activeElement);
          if (idxTab < 0) idxTab = tabs.findIndex(function (t) { return t.classList.contains("active"); });
          var nextIdx = -1;
          if (e.key === "ArrowRight") nextIdx = (idxTab + 1) % tabs.length;
          else if (e.key === "ArrowLeft") nextIdx = (idxTab - 1 + tabs.length) % tabs.length;
          else if (e.key === "Home") nextIdx = 0;
          else if (e.key === "End") nextIdx = tabs.length - 1;
          if (nextIdx >= 0) {
            e.preventDefault();
            tabs[nextIdx].focus();
            switchView(tabs[nextIdx].getAttribute("data-view"), true);
          }
        });
      }

      // Bascule thème Cerise / Clair / Auto
      var themeBtn = dom.byId("theme-toggle-btn");
      if (themeBtn) {
        themeBtn.addEventListener("click", function () {
          var nextIdx = (THEME_MODES.indexOf(state.themeMode) + 1) % THEME_MODES.length;
          applyThemeMode(THEME_MODES[nextIdx], false);
        });
      }

      // Synchro live des couleurs SVG si le thème OS change en mode Auto
      if (typeof window !== "undefined" && typeof window.matchMedia === "function") {
        try {
          var osColorSchemeMq = window.matchMedia("(prefers-color-scheme: light)");
          if (osColorSchemeMq && typeof osColorSchemeMq.addEventListener === "function") {
            osColorSchemeMq.addEventListener("change", function () {
              if (state.themeMode !== "auto") return;
              if (ctx.views && typeof ctx.views.renderLegend === "function") {
                ctx.views.renderLegend();
              } else {
                populateLegendFallback();
              }
              ctx.syncFiltersToggleUI();
              refreshActiveView(false);
            });
          }
        } catch (_e) {}
      }

      // Filtres multi-facettes
      ["f-ouvrage", "f-tome", "f-domain", "f-autonomy", "f-role", "f-horizon", "f-rel"].forEach(function (id) {
        var el = dom.byId(id);
        if (el) el.addEventListener("change", ctx.applyFiltersAndRefresh);
      });
      var resetFiltersBtn = dom.byId("reset-filters-btn");
      if (resetFiltersBtn) {
        resetFiltersBtn.addEventListener("click", ctx.resetAllFilters);
      }
      var filtersToggleBtn = dom.byId("filters-toggle-btn");
      if (filtersToggleBtn) {
        filtersToggleBtn.addEventListener("click", function () {
          state.filtersOpen = !state.filtersOpen;
          ctx.syncFiltersToggleUI();
        });
      }

      // Contrôles Vue 1 : MindMap
      dom.qsa("[data-mm-layout]").forEach(function (btn) {
        btn.addEventListener("click", function () {
          var nextLayout = btn.getAttribute("data-mm-layout");
          if (ctx.views && typeof ctx.views.setMindMapLayout === "function") {
            ctx.views.setMindMapLayout(nextLayout);
          } else {
            state.mmLayout = nextLayout;
            dom.qsa("[data-mm-layout]").forEach(function (b) { b.classList.toggle("active", b === btn); });
            callRenderMindMap(true);
          }
        });
      });

      dom.qsa("[data-mm-depth]").forEach(function (btn) {
        btn.addEventListener("click", function () {
          var d = Number(btn.getAttribute("data-mm-depth"));
          if (ctx.views && typeof ctx.views.setMindMapDepth === "function") {
            ctx.views.setMindMapDepth(d);
          } else {
            ctx.applyMindMapDepth(d);
            callRenderMindMap(true);
          }
        });
      });

      var mmExpandAllBtn = dom.byId("mm-expand-all-btn");
      if (mmExpandAllBtn) {
        mmExpandAllBtn.addEventListener("click", function () {
          ctx.applyMindMapDepth(5);
          callRenderMindMap(true);
        });
      }
      var mmCollapseAllBtn = dom.byId("mm-collapse-all-btn");
      if (mmCollapseAllBtn) {
        mmCollapseAllBtn.addEventListener("click", function () {
          ctx.applyMindMapDepth(2);
          callRenderMindMap(true);
        });
      }
      var mmToggleEdgesBtn = dom.byId("mm-toggle-edges-btn");
      if (mmToggleEdgesBtn) {
        mmToggleEdgesBtn.addEventListener("click", function (e) {
          state.mmShowEdges = !state.mmShowEdges;
          e.currentTarget.classList.toggle("active", state.mmShowEdges);
          e.currentTarget.setAttribute("aria-pressed", state.mmShowEdges ? "true" : "false");
          e.currentTarget.textContent = "Interrelations : " + (state.mmShowEdges ? "ON" : "OFF");
          callRenderMindMap(false);
        });
      }
      var mmExpandLinkedBtn = dom.byId("mm-expand-linked-btn");
      if (mmExpandLinkedBtn) {
        mmExpandLinkedBtn.addEventListener("click", function () {
          if (ctx.views && typeof ctx.views.expandLinkedTargets === "function") {
            ctx.views.expandLinkedTargets();
            return;
          }
          if (state.selectedKind !== "theme" || !state.selectedId) return;
          var seedThemes = collectDescendantThemeIds(idx, state.selectedId);
          var filt = filterNodesAndRelations(idx, state.filters);
          var allowedSet = filt.active ? filt.matchingNodeIds : null;
          seedThemes.forEach(function (tid) {
            if (allowedSet && !allowedSet.has(tid)) return;
            ctx.revealThemeNode(tid);
            var rels = (idx.outRelations[tid] || []).concat(idx.inRelations[tid] || []);
            rels.forEach(function (r) {
              if (filt.active && state.filters.relationType && r.type !== state.filters.relationType) return;
              if (!allowedSet || (allowedSet.has(r.source) && allowedSet.has(r.target))) {
                ctx.revealThemeNode(r.source);
                ctx.revealThemeNode(r.target);
              }
            });
          });
          callRenderMindMap(true);
        });
      }

      // Contrôles Vue 2 : Structure Intégrale
      var stToggleListBtn = dom.byId("st-toggle-list-btn");
      if (stToggleListBtn) {
        stToggleListBtn.addEventListener("click", function (e) {
          state.stShowList = !state.stShowList;
          e.currentTarget.classList.toggle("active", state.stShowList);
          e.currentTarget.setAttribute("aria-expanded", state.stShowList ? "true" : "false");
          callRenderStructure(false);
        });
      }
      var stExpandChBtn = dom.byId("st-expand-chapters-btn");
      if (stExpandChBtn) {
        stExpandChBtn.addEventListener("click", function () {
          ctx.initStructExpansion(true);
          callRenderStructure(true);
        });
      }
      var stCollapseTomesBtn = dom.byId("st-collapse-tomes-btn");
      if (stCollapseTomesBtn) {
        stCollapseTomesBtn.addEventListener("click", function () {
          ctx.initStructExpansion(false);
          callRenderStructure(true);
        });
      }
      var stFileSelect = dom.byId("st-file-select");
      if (stFileSelect) {
        stFileSelect.addEventListener("change", function (e) {
          state.stFileFilter = e.target.value;
          var fTomeEl = dom.byId("f-tome");
          if (fTomeEl && fTomeEl.value !== state.stFileFilter) {
            fTomeEl.value = state.stFileFilter;
            ctx.applyFiltersAndRefresh();
            return;
          }
          if (state.stFileFilter) {
            state.stExpanded.add("STRUCT_FILE_" + state.stFileFilter);
            if (idx.sectionsMemoire && idx.sectionsMemoire.length > 0) {
              state.stExpanded.add(isMemoireWork(state.stFileFilter) ? "STRUCT_WORK_MEMOIRE" : "STRUCT_WORK_COMPENDIUM");
            }
          }
          callRenderStructure(true);
        });
      }
      dom.qsa("[data-st-ouvrage]").forEach(function (btn) {
        btn.addEventListener("click", function () {
          var nextOuv = btn.getAttribute("data-st-ouvrage") || "all";
          state.stOuvrageFilter = nextOuv;
          if (nextOuv === "compendium") {
            state.stExpanded.add("STRUCT_WORK_COMPENDIUM");
            if (state.stFileFilter && isMemoireWork(state.stFileFilter)) {
              state.stFileFilter = "";
              var stSelC = dom.byId("st-file-select");
              if (stSelC) stSelC.value = "";
            }
          } else if (nextOuv === "memoire") {
            state.stExpanded.add("STRUCT_WORK_MEMOIRE");
            if (state.stFileFilter && !isMemoireWork(state.stFileFilter)) {
              state.stFileFilter = "";
              var stSelM = dom.byId("st-file-select");
              if (stSelM) stSelM.value = "";
            }
          } else {
            state.stExpanded.add("STRUCT_WORK_COMPENDIUM");
            state.stExpanded.add("STRUCT_WORK_MEMOIRE");
          }
          if (typeof ctx.syncStructOuvrageUI === "function") ctx.syncStructOuvrageUI();
          callRenderStructure(true);
        });
      });
      var stTreeFilterEl = dom.byId("st-tree-filter");
      if (stTreeFilterEl) {
        stTreeFilterEl.addEventListener("input", function (e) {
          state.stTreeFilter = e.target.value || "";
          callRenderStructList();
        });
      }
      var stCloseBtn = dom.byId("st-close-btn");
      if (stCloseBtn) {
        stCloseBtn.addEventListener("click", function () {
          state.stShowList = false;
          callRenderStructure(false);
        });
      }
      dom.qsa("[data-st-read-filter]").forEach(function (btn) {
        btn.addEventListener("click", function () {
          state.stReadFilter = btn.getAttribute("data-st-read-filter") || "all";
          dom.qsa("[data-st-read-filter]").forEach(function (b) { b.classList.toggle("active", b === btn); });
          callRenderStructList();
        });
      });

      // Contrôles Vue 3 : Graphe Synaptique & A -> B
      dom.qsa("[data-sy-layout]").forEach(function (btn) {
        btn.addEventListener("click", function () {
          state.syLayout = btn.getAttribute("data-sy-layout");
          dom.qsa("[data-sy-layout]").forEach(function (b) { b.classList.toggle("active", b === btn); });
          callRenderSynaptic(true);
        });
      });
      dom.qsa("[data-sy-ego]").forEach(function (btn) {
        btn.addEventListener("click", function () {
          state.syEgo = btn.getAttribute("data-sy-ego");
          dom.qsa("[data-sy-ego]").forEach(function (b) { b.classList.toggle("active", b === btn); });
          callRenderSynaptic(true);
        });
      });
      var syReheatBtn = dom.byId("sy-reheat-btn");
      if (syReheatBtn) {
        syReheatBtn.addEventListener("click", function () { callRenderSynaptic(true); });
      }
      var pathFindBtn = dom.byId("path-find-btn");
      if (pathFindBtn) {
        pathFindBtn.addEventListener("click", function () {
          var sEl = dom.byId("path-start");
          var eEl = dom.byId("path-end");
          var dEl = dom.byId("path-directed");
          state.pathStart = sEl ? sEl.value : "";
          state.pathEnd = eEl ? eEl.value : "";
          state.pathDirected = Boolean(dEl && dEl.checked);
          callRunShortestPath(true);
        });
      }
      var pathSwapBtn = dom.byId("path-swap-btn");
      if (pathSwapBtn) {
        pathSwapBtn.addEventListener("click", function () {
          var s = dom.byId("path-start");
          var e = dom.byId("path-end");
          if (!s || !e) return;
          var tmp = s.value;
          s.value = e.value;
          e.value = tmp;
          state.pathStart = s.value;
          state.pathEnd = e.value;
          if (state.pathStart && state.pathEnd) callRunShortestPath(false);
        });
      }
      var pathClearBtn = dom.byId("path-clear-btn");
      if (pathClearBtn) {
        pathClearBtn.addEventListener("click", function () {
          if (ctx.views && typeof ctx.views.clearPathFinder === "function") {
            ctx.views.clearPathFinder();
            return;
          }
          state.pathStart = "";
          state.pathEnd = "";
          state.activePath = null;
          var s = dom.byId("path-start");
          var e = dom.byId("path-end");
          var res = dom.byId("path-results");
          if (s) s.value = "";
          if (e) e.value = "";
          if (res) res.classList.remove("open");
          callRenderSynaptic(false);
        });
      }

      // Contrôles Vue 4 : 6 sous-onglets Concordance
      dom.qsa("[data-c4-tab]").forEach(function (btn) {
        btn.addEventListener("click", function () {
          var nextTab = btn.getAttribute("data-c4-tab");
          if (ctx.views && typeof ctx.views.switchC4Tab === "function") {
            ctx.views.switchC4Tab(nextTab);
            return;
          }
          state.c4Tab = nextTab;
          dom.qsa("[data-c4-tab]").forEach(function (b) {
            var isA = b === btn;
            b.classList.toggle("active", isA);
            b.setAttribute("aria-selected", isA ? "true" : "false");
            b.setAttribute("tabindex", isA ? "0" : "-1");
          });
          callRenderConcordance();
          ctx.syncLocationHash(false);
        });
      });
      var c4Tablist = typeof document.querySelector === "function" ? document.querySelector('.subtabs[role="tablist"]') : null;
      if (c4Tablist) {
        c4Tablist.addEventListener("keydown", function (e) {
          var tabs = dom.qsa("[data-c4-tab]", c4Tablist);
          if (!tabs.length) return;
          var idxTab = tabs.indexOf(document.activeElement);
          if (idxTab < 0) idxTab = tabs.findIndex(function (t) { return t.classList.contains("active"); });
          var nextIdx = -1;
          if (e.key === "ArrowRight") nextIdx = (idxTab + 1) % tabs.length;
          else if (e.key === "ArrowLeft") nextIdx = (idxTab - 1 + tabs.length) % tabs.length;
          else if (e.key === "Home") nextIdx = 0;
          else if (e.key === "End") nextIdx = tabs.length - 1;
          if (nextIdx >= 0) {
            e.preventDefault();
            tabs[nextIdx].focus();
            tabs[nextIdx].click();
          }
        });
      }

      // Impression : contrat regex test_cartographie.py (\n      } à 6 espaces + details.ann-details)
      function prepareDomForPrint() {
        document.querySelectorAll("details.schema-preview-details, details.ann-details, details.tome-concordance-details").forEach(function (d) {
          if (!d.open) {
            d.setAttribute("data-opened-for-print", "1");
            d.open = true;
          }
        });
        var pending = [];
        document.querySelectorAll("img.schema-preview-img").forEach(function (img) {
          img.loading = "eager";
          if (!img.complete) pending.push(img);
        });
        return pending;
      }

      function restoreDomAfterPrint() {
        document.querySelectorAll('details[data-opened-for-print="1"]').forEach(function (d) {
          d.removeAttribute("data-opened-for-print");
          d.open = false;
        });
      }

      if (typeof window !== "undefined" && typeof window.addEventListener === "function") {
        window.addEventListener("beforeprint", prepareDomForPrint);
        window.addEventListener("afterprint", restoreDomAfterPrint);
      }

      var printBtn = dom.byId("print-btn");
      if (printBtn) {
        printBtn.addEventListener("click", function () {
          prepareDomForPrint();
          if (typeof window !== "undefined" && typeof window.print === "function") {
            window.print();
          }
        });
      }

      // Zoom HUD, Inspecteur & Légende
      dom.qsa("[data-zoom]").forEach(function (btn) {
        btn.addEventListener("click", function () {
          var key = btn.getAttribute("data-zoom");
          var act = btn.getAttribute("data-action");
          if (act === "in") ctx.ui.zoomViewport(key, 1.2);
          else if (act === "out") ctx.ui.zoomViewport(key, 0.83);
          else if (act === "fit") ctx.ui.fitViewport(key);
          else if (act === "center") {
            if (key === "mm" && state.selectedId && state.mmLastPositions[state.selectedId]) {
              ctx.ui.centerOnPoint("mm", state.mmLastPositions[state.selectedId].x, state.mmLastPositions[state.selectedId].y);
            } else if (key === "st" && state.selectedId && state.stLastPositions[state.selectedId]) {
              ctx.ui.centerOnPoint("st", state.stLastPositions[state.selectedId].x, state.stLastPositions[state.selectedId].y);
            } else if (key === "sy" && state.syPositions && (state.syPositions[state.selectedId] || (state.syLastCenterId && state.syPositions[state.syLastCenterId]))) {
              var syCenterPt = state.syPositions[state.selectedId] || state.syPositions[state.syLastCenterId];
              ctx.ui.centerOnPoint("sy", syCenterPt.x, syCenterPt.y);
            } else {
              ctx.ui.fitViewport(key);
            }
          }
        });
      });

      function toggleInspectorManual() {
        var insp = dom.byId("inspector");
        var nextOpen = insp ? insp.classList.contains("collapsed") : true;
        if (!ctx.isDrawerViewport()) state.inspectorManualOpen = nextOpen;
        ctx.setInspectorOpen(nextOpen);
      }

      var inspToggleBtn = dom.byId("inspector-toggle-btn");
      if (inspToggleBtn) inspToggleBtn.addEventListener("click", toggleInspectorManual);

      var inspectorEl = dom.byId("inspector");
      if (inspectorEl) {
        inspectorEl.addEventListener("click", function (ev) {
          if (!inspectorEl.classList.contains("collapsed")) return;
          if (ev && ev.target && typeof ev.target.closest === "function" && ev.target.closest("button")) return;
          if (!ctx.isDrawerViewport()) state.inspectorManualOpen = true;
          ctx.setInspectorOpen(true);
        });
      }

      var inspTopbarBtn = dom.byId("inspector-topbar-btn");
      if (inspTopbarBtn) inspTopbarBtn.addEventListener("click", toggleInspectorManual);

      var inspBackdropEl = dom.byId("inspector-backdrop");
      if (inspBackdropEl) {
        inspBackdropEl.addEventListener("click", function () { ctx.setInspectorOpen(false); });
      }
      var stBackdropEl = dom.byId("st-backdrop");
      if (stBackdropEl) {
        stBackdropEl.addEventListener("click", function () {
          state.stShowList = false;
          callRenderStructure(false);
        });
      }

      var mmLegendToggle = dom.byId("mm-legend-toggle");
      if (mmLegendToggle) {
        mmLegendToggle.addEventListener("click", function () {
          state.mmLegendCollapsed = !state.mmLegendCollapsed;
          ctx.syncLegendUI();
        });
      }

      // Raccourcis clavier globaux
      var searchInput = dom.byId("global-search");
      var searchDropdown = dom.byId("search-dropdown");

      document.addEventListener("keydown", function (e) {
        if ((e.ctrlKey || e.metaKey) && e.key && e.key.toLowerCase() === "k") {
          e.preventDefault();
          if (searchInput) {
            searchInput.focus();
            if (typeof searchInput.select === "function") searchInput.select();
          }
          return;
        }
        var shortcutsDlg = dom.byId("shortcuts-modal");
        var modalBd = dom.byId("schema-modal-backdrop");
        var isSchemaOpen = Boolean(modalBd && !modalBd.classList.contains("hidden"));
        var isShortcutsOpen = Boolean(shortcutsDlg && !shortcutsDlg.classList.contains("hidden"));

        if (e.key === "Escape") {
          if (isShortcutsOpen) {
            ctx.ui.closeShortcutsModal();
            return;
          }
          if (isSchemaOpen) {
            ctx.ui.closeSchemaModal();
            return;
          }
          if (searchDropdown && searchDropdown.classList.contains("open")) {
            searchDropdown.classList.remove("open");
            if (searchInput) searchInput.setAttribute("aria-expanded", "false");
            return;
          }
          if (ctx.isDrawerViewport()) {
            var inspEl = dom.byId("inspector");
            if (inspEl && !inspEl.classList.contains("collapsed")) {
              ctx.setInspectorOpen(false);
              return;
            }
            if (state.activeView === "structure" && state.stShowList) {
              state.stShowList = false;
              callRenderStructure(false);
              return;
            }
          }
          return;
        }

        if (isSchemaOpen) {
          if (e.key === "ArrowLeft") {
            e.preventDefault();
            ctx.ui.stepSchemaModal(-1);
          } else if (e.key === "ArrowRight") {
            e.preventDefault();
            ctx.ui.stepSchemaModal(1);
          }
          return;
        }

        var activeEl = document.activeElement;
        if (activeEl && (activeEl.tagName === "INPUT" || activeEl.tagName === "SELECT" || activeEl.tagName === "TEXTAREA" || activeEl.isContentEditable)) {
          return;
        }
        if (e.ctrlKey || e.metaKey || e.altKey) return;

        if (e.key === "?") {
          e.preventDefault();
          if (isShortcutsOpen) ctx.ui.closeShortcutsModal();
          else ctx.ui.openShortcutsModal();
          return;
        }
        if (isShortcutsOpen) return;

        if (e.key === "1") { switchView("mindmap", true); return; }
        if (e.key === "2") { switchView("structure", true); return; }
        if (e.key === "3") { switchView("synaptic", true); return; }
        if (e.key === "4") { switchView("concordance", true); return; }
        if (e.key === "f" || e.key === "F") {
          e.preventDefault();
          state.filtersOpen = !state.filtersOpen;
          ctx.syncFiltersToggleUI();
          return;
        }
        if (e.key === "i" || e.key === "I") {
          e.preventDefault();
          toggleInspectorManual();
          return;
        }

        var keyMap = { mindmap: "mm", structure: "st", synaptic: "sy" };
        var vpKey = keyMap[state.activeView];
        if (!vpKey) return;
        var vp = viewports[vpKey];
        if (e.key === "+" || e.key === "=") { ctx.ui.zoomViewport(vpKey, 1.15); }
        else if (e.key === "-") { ctx.ui.zoomViewport(vpKey, 0.87); }
        else if (e.key === "0") { ctx.ui.fitViewport(vpKey); }
        else if (e.key === "ArrowLeft") { vp.tx += 60; ctx.ui.applyViewportTransform(vpKey); }
        else if (e.key === "ArrowRight") { vp.tx -= 60; ctx.ui.applyViewportTransform(vpKey); }
        else if (e.key === "ArrowUp") { vp.ty += 60; ctx.ui.applyViewportTransform(vpKey); }
        else if (e.key === "ArrowDown") { vp.ty -= 60; ctx.ui.applyViewportTransform(vpKey); }
      });

      function applyHashNavigation(hashStr) {
        var p = parseLocationHash(hashStr);
        if (!p || Object.keys(p).length === 0) return false;
        ctx.suppressHashSync = true;
        try {
          if (p.work === "compendium" || p.work === "memoire") {
            state.filters.ouvrage = p.work;
            state.stOuvrageFilter = p.work;
            var fOuvHash = dom.byId("f-ouvrage");
            if (fOuvHash) fOuvHash.value = p.work;
            if (p.work === "compendium") state.stExpanded.add("STRUCT_WORK_COMPENDIUM");
            else state.stExpanded.add("STRUCT_WORK_MEMOIRE");
            state.syPositions = null;
            if (typeof ctx.syncStructOuvrageUI === "function") ctx.syncStructOuvrageUI();
            ctx.syncFiltersToggleUI();
            ctx.updateFilterStatus();
          }
          if (p.tour && idx.readingPathById[p.tour]) {
            state.activeTourId = p.tour;
            state.activeTourStep = Math.max(0, Number(p.step || 0) || 0);
            ctx.ui.renderReadingPathBanner();
          }
          if (p.view === "synaptic") {
            if (p.ego && (p.ego === "all" || p.ego === "1" || p.ego === "2")) {
              state.syEgo = p.ego;
              dom.qsa("[data-sy-ego]").forEach(function (b) {
                b.classList.toggle("active", b.getAttribute("data-sy-ego") === state.syEgo);
              });
            }
            if (p.node) {
              ctx.ensureThemeNodeVisibleUnderFilters(p.node);
              state.selectedKind = "theme";
              state.selectedId = p.node;
              state.syPositions = null;
            }
            switchView("synaptic", false);
            if (p.node) callSelectThemeNode(p.node, true);
            return true;
          }
          if (p.view === "mindmap") {
            if (p.node) ctx.ensureThemeNodeVisibleUnderFilters(p.node);
            switchView("mindmap", false);
            if (p.node) {
              callSelectThemeNode(p.node, true);
            } else if (state.activeTourId) {
              var rp = idx.readingPathById[state.activeTourId];
              var stp = rp && rp.steps && rp.steps[state.activeTourStep];
              if (stp && stp.representative_node_id) callSelectThemeNode(stp.representative_node_id, true);
            }
            return true;
          }
          if (p.view === "structure") {
            switchView("structure", false);
            if (p.unit) callSelectStructUnit(p.unit, true);
            return true;
          }
          if (p.view === "concordance") {
            var validC4Tabs = ["heatmap", "reconciliations", "timeline", "traceability", "glossary_evidence", "schemas_gallery"];
            if (p.tab && validC4Tabs.indexOf(p.tab) !== -1) {
              state.c4Tab = p.tab;
              dom.qsa("[data-c4-tab]").forEach(function (b) {
                var isA = b.getAttribute("data-c4-tab") === state.c4Tab;
                b.classList.toggle("active", isA);
                b.setAttribute("aria-selected", isA ? "true" : "false");
                b.setAttribute("tabindex", isA ? "0" : "-1");
              });
            }
            if (p.q) {
              if (state.c4Tab === "glossary_evidence") state.c4GlossaryQuery = p.q;
              else if (state.c4Tab === "traceability") state.c4TraceQuery = p.q;
              else if (state.c4Tab === "timeline") state.c4TimelineQuery = p.q;
              else if (state.c4Tab === "schemas_gallery") state.c4SchemaQuery = p.q;
            }
            switchView("concordance", false);
            if (p.schema && idx.schemaById[p.schema]) ctx.ui.openSchemaModal(p.schema);
            return true;
          }
          if (p.tour && idx.readingPathById[p.tour]) {
            ctx.ui.activateReadingPath(p.tour, state.activeTourStep);
            return true;
          }
          if (p.work === "compendium" || p.work === "memoire") {
            callRenderMindMap(true);
            return true;
          }
          return false;
        } finally {
          ctx.suppressHashSync = false;
        }
      }

      if (typeof globalThis !== "undefined") {
        globalThis.CartographieApp = {
          switchView: function (viewName) { switchView(viewName, false); },
          selectThemeNode: callSelectThemeNode,
          selectStructUnit: callSelectStructUnit,
          applyHashNavigation: applyHashNavigation,
          activateReadingPath: ctx.ui.activateReadingPath,
          toggleUnitRead: ctx.toggleUnitRead,
          openSchemaModal: ctx.ui.openSchemaModal,
          getState: function () { return state; }
        };
      }

      // Démarrage initial
      applyThemeMode(state.themeMode, true);
      renderKpis();
      populateFilters();
      if (isAnyFilterActive(state.filters)) {
        state.filtersOpen = true;
      }
      ctx.syncFiltersToggleUI();
      ctx.syncLegendUI();
      ctx.syncExpandLinkedBtn();
      ctx.setInspectorOpen(ctx.isDesktopViewport());

      var stToggleInit = dom.byId("st-toggle-list-btn");
      if (stToggleInit) {
        stToggleInit.classList.toggle("active", state.stShowList);
        stToggleInit.setAttribute("aria-expanded", state.stShowList ? "true" : "false");
      }

      var initHash = (typeof window !== "undefined" && window.location && window.location.hash) ? window.location.hash : "";
      var hadHashNav = applyHashNavigation(initHash);
      if (!hadHashNav) {
        callRenderMindMap(true);
      }

      if (typeof window !== "undefined" && typeof window.addEventListener === "function") {
        window.addEventListener("hashchange", function () {
          var curHash = (window.location && window.location.hash) ? window.location.hash : "";
          if (curHash) {
            if (applyHashNavigation(curHash)) hadHashNav = true;
          } else if (hadHashNav) {
            switchView("mindmap", false);
          }
        });

        var wasDrawerViewport = ctx.isDrawerViewport();
        window.addEventListener("resize", function () {
          var nowDrawer = ctx.isDrawerViewport();
          if (nowDrawer !== wasDrawerViewport) {
            wasDrawerViewport = nowDrawer;
            if (nowDrawer) {
              state.stShowList = false;
              ctx.setInspectorOpen(false);
              if (!isAnyFilterActive(state.filters)) state.filtersOpen = false;
              state.mmLegendCollapsed = true;
            } else {
              state.stShowList = true;
              if (state.activeView === "concordance" && !state.c4SelectedCell) {
                ctx.setInspectorOpen(false);
              } else if (state.inspectorManualOpen !== false) {
                ctx.setInspectorOpen(true);
              }
              if (ctx.countActiveFilters() > 0) state.filtersOpen = true;
            }
            ctx.syncFiltersToggleUI();
            ctx.syncLegendUI();
            if (state.activeView === "structure") callRenderStructure(false);
          } else {
            ctx.syncDrawerBackdrops();
          }
        });
      }
    }

    if (typeof document !== "undefined") {
      if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", initBrowserApp);
      } else {
        initBrowserApp();
      }
    }
