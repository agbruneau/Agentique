    // =========================================================================
    // 04-state.js : Store d'état, persistance localStorage, filtres & helpers UI
    // =========================================================================
    function createAppContext(rawData, idx) {
      idx.schema = (rawData && rawData.schema) || idx.schema || {};

      var readingStorageKey = (typeof STORAGE_KEY === "string" && STORAGE_KEY)
        ? STORAGE_KEY
        : "agy_compendium_reading_v1";
      var themeStorageKey = (typeof THEME_STORAGE_KEY === "string" && THEME_STORAGE_KEY)
        ? THEME_STORAGE_KEY
        : "agy_compendium_theme_v1";

      var isInitialDrawer = typeof window !== "undefined" &&
        typeof window.innerWidth === "number" &&
        window.innerWidth <= 960;

      function loadReadingState() {
        var out = [];
        try {
          if (typeof window !== "undefined" && window.localStorage && typeof window.localStorage.getItem === "function") {
            var raw = window.localStorage.getItem(readingStorageKey);
            if (raw) {
              var parsed = JSON.parse(raw);
              if (parsed && Array.isArray(parsed.read)) out = parsed.read;
            }
          }
        } catch (_e) {}
        return new Set(out);
      }

      function saveReadingState(readSet) {
        try {
          if (typeof window !== "undefined" && window.localStorage && typeof window.localStorage.setItem === "function") {
            window.localStorage.setItem(readingStorageKey, JSON.stringify({ read: Array.from(readSet) }));
          }
        } catch (_e) {}
      }

      function loadThemeMode() {
        try {
          if (typeof window !== "undefined" && window.localStorage && typeof window.localStorage.getItem === "function") {
            var saved = window.localStorage.getItem(themeStorageKey);
            if (saved === "dark" || saved === "light" || saved === "auto") return saved;
          }
        } catch (_e) {}
        return "dark";
      }

      function saveThemeMode(mode) {
        try {
          if (typeof window !== "undefined" && window.localStorage && typeof window.localStorage.setItem === "function") {
            window.localStorage.setItem(themeStorageKey, String(mode || "dark"));
          }
        } catch (_e) {}
      }

      var state = {
        activeView: "mindmap",
        themeMode: loadThemeMode(),
        filtersOpen: false,
        inspectorManualOpen: null,
        filters: {
          ouvrage: "",
          section: "",
          tome: "",
          domain: "",
          autonomy: "",
          role: "",
          horizon: "",
          relationType: ""
        },
        selectedKind: null,
        selectedId: null,
        hoveredNodeId: null,
        readUnits: loadReadingState(),
        activeTourId: "",
        activeTourStep: 0,
        // Vue 1 : MindMap Thématique
        mmLayout: "horizontal",
        mmDepth: 2,
        mmExpanded: new Set(),
        mmShowEdges: true,
        mmLastPositions: {},
        mmLegendCollapsed: true,
        mmHasFitted: false,
        // Vue 2 : Structure Intégrale
        stShowList: !isInitialDrawer,
        stOuvrageFilter: "all",
        stFileFilter: "",
        stTreeFilter: "",
        stReadFilter: "all",
        stExpanded: new Set(["STRUCT_ROOT"]),
        stLastPositions: {},
        // Vue 3 : Graphe Synaptique
        syLayout: "circular",
        syEgo: "all",
        syPositions: null,
        syLastCenterId: null,
        syLastSeedId: null,
        pathStart: "",
        pathEnd: "",
        pathDirected: false,
        activePath: null,
        // Vue 4 : Concordance, Glossaire & Galerie
        c4Tab: "heatmap",
        c4GroupBy: "domain",
        c4Metric: "occurrences",
        c4SelectedCell: null,
        c4HeatmapOuvrage: "",
        c4TimelineQuery: "",
        c4TimelineOuvrage: "",
        c4TraceQuery: "",
        c4TraceOuvrage: "",
        c4GlossaryQuery: "",
        c4GlossaryOuvrage: "",
        c4SchemaQuery: "",
        c4SchemaOuvrage: "",
        c4SchemaDomain: "",
        c4SchemaAudience: "",
        c4FilteredSchemaIds: [],
        c4LastSchemaIds: [],
        activeSchemaId: null,
        schemaModalZoom: "fit",
        schemaModalSurface: "mat"
      };

      var viewports = {
        mm: { svgId: "mm-svg", stageId: "mm-stage", labelId: "mm-zoom-label", tx: 90, ty: 320, scale: 0.9 },
        st: { svgId: "st-svg", stageId: "st-stage", labelId: "st-zoom-label", tx: 90, ty: 320, scale: 0.9 },
        sy: { svgId: "sy-svg", stageId: "sy-stage", labelId: "sy-zoom-label", tx: 460, ty: 320, scale: 0.65 }
      };

      var dom = {
        byId: function (id) {
          return typeof document !== "undefined" ? document.getElementById(id) : null;
        },
        qsa: function (sel, root) {
          var scope = root || (typeof document !== "undefined" ? document : null);
          if (!scope || typeof scope.querySelectorAll !== "function") return [];
          return Array.prototype.slice.call(scope.querySelectorAll(sel) || []);
        }
      };

      var ctx = {
        rawData: rawData,
        idx: idx,
        state: state,
        viewports: viewports,
        dom: dom,
        views: {},
        ui: {},
        suppressHashSync: false,
        saveThemeMode: saveThemeMode
      };

      ctx.isDrawerViewport = function () {
        return typeof window !== "undefined" &&
          typeof window.innerWidth === "number" &&
          window.innerWidth <= 960;
      };

      ctx.isDesktopViewport = function () {
        return !ctx.isDrawerViewport();
      };

      ctx.isUnitRead = function (compUnitId) {
        return Boolean(compUnitId && state.readUnits.has(compUnitId));
      };

      ctx.getReadProgress = function (ouvrageScope) {
        var scope = ouvrageScope != null ? ouvrageScope : (state.stOuvrageFilter || "all");
        var chapters = (idx.chapters && idx.chapters.length)
          ? idx.chapters
          : ((rawData && Array.isArray(rawData.chapters)) ? rawData.chapters : []);
        var scopedChapters = chapters;
        if (scope === "compendium") {
          scopedChapters = chapters.filter(function (c) { return !isMemoireWork(c); });
        } else if (scope === "memoire") {
          scopedChapters = chapters.filter(function (c) { return isMemoireWork(c); });
        }
        var hasMemoire = Boolean(idx.sectionsMemoire && idx.sectionsMemoire.length > 0);
        var total = scopedChapters.length;
        if (total === 0) {
          if (scope === "memoire") total = hasMemoire ? 13 : 0;
          else if (scope === "compendium") total = 42;
          else total = hasMemoire ? 55 : 42;
        }
        var read = 0;
        if (scopedChapters.length > 0) {
          var allowedIds = new Set();
          scopedChapters.forEach(function (c) {
            var key = c.compendium_unit_id || c.unit_key || c.unit_id;
            if (key) allowedIds.add(key);
          });
          state.readUnits.forEach(function (uid) {
            if (allowedIds.has(uid)) read++;
          });
        } else {
          state.readUnits.forEach(function (uid) {
            var uidMem = isMemoireWork(uid);
            if (scope === "all" || (scope === "memoire" && uidMem) || (scope === "compendium" && !uidMem)) {
              read++;
            }
          });
        }
        var pct = total > 0 ? Math.min(100, Math.round((read / total) * 100)) : 0;
        return { read: read, total: total, pct: pct, scope: scope };
      };

      ctx.updateReadProgressUI = function () {
        var prog = ctx.getReadProgress();
        var progEl = dom.byId("st-read-progress");
        if (progEl) {
          progEl.textContent = prog.read + " / " + prog.total + " lues";
        }
        var barEl = dom.byId("st-read-bar");
        if (barEl && barEl.style) {
          barEl.style.width = prog.pct + "%";
          barEl.style.inlineSize = prog.pct + "%";
        }
      };

      ctx.toggleUnitRead = function (compUnitId) {
        if (!compUnitId) return false;
        if (state.readUnits.has(compUnitId)) state.readUnits.delete(compUnitId);
        else state.readUnits.add(compUnitId);
        saveReadingState(state.readUnits);
        ctx.updateReadProgressUI();
        if (ctx.ui && typeof ctx.ui.renderReadingPathBanner === "function") {
          ctx.ui.renderReadingPathBanner();
        }
        if (state.selectedKind === "theme" && state.selectedId && idx.nodeById[state.selectedId]) {
          var renderThemeFn = (ctx.ui && ctx.ui.renderInspectorTheme) || (ctx.views && ctx.views.renderInspectorTheme);
          if (typeof renderThemeFn === "function") renderThemeFn(idx.nodeById[state.selectedId]);
        } else if (state.selectedKind === "structure" && state.selectedId && idx.structUnitById[state.selectedId]) {
          var renderStructFn = (ctx.ui && ctx.ui.renderInspectorStruct) || (ctx.views && ctx.views.renderInspectorStruct);
          if (typeof renderStructFn === "function") renderStructFn(idx.structUnitById[state.selectedId]);
        }
        if (state.activeView === "structure" && ctx.views && typeof ctx.views.renderStructureView === "function") {
          ctx.views.renderStructureView(false);
        }
        var nowRead = state.readUnits.has(compUnitId);
        ctx.announceSr(nowRead ? "Unité marquée comme lue." : "Unité retirée des lectures.");
        return nowRead;
      };

      ctx.syncLocationHash = function (replaceOnly) {
        if (ctx.suppressHashSync || typeof window === "undefined") return;
        var nextHash = buildLocationHash(state);
        if (!nextHash) return;
        try {
          if (window.location && window.location.hash === nextHash) return;
          if (window.history && typeof window.history.pushState === "function" && typeof window.history.replaceState === "function") {
            if (replaceOnly) window.history.replaceState(null, "", nextHash);
            else window.history.pushState(null, "", nextHash);
          }
        } catch (_e) {}
      };

      ctx.countActiveFilters = function () {
        var c = 0;
        if (state.filters.ouvrage) c++;
        if (state.filters.tome || state.filters.section) c++;
        if (state.filters.domain) c++;
        if (state.filters.autonomy) c++;
        if (state.filters.role) c++;
        if (state.filters.horizon) c++;
        if (state.filters.relationType) c++;
        return c;
      };

      ctx.getFilteredData = function () {
        return filterNodesAndRelations(idx, state.filters);
      };

      ctx.updateFilterStatus = function (filtered) {
        var el = dom.byId("filter-summary");
        if (!el) return;
        var f = filtered || ctx.getFilteredData();
        if (!f.active) {
          el.textContent = "Tous les nœuds actifs (" + idx.relations.length + " relations)";
        } else {
          var matchedThemes = 0;
          f.matchingNodeIds.forEach(function (nid) {
            var n = idx.nodeById[nid];
            if (n && n.node_kind === "theme") matchedThemes++;
          });
          el.textContent = matchedThemes + " thèmes · " + f.relations.length + " relations filtrées";
        }
      };

      ctx.syncFiltersToggleUI = function () {
        var btn = dom.byId("filters-toggle-btn");
        var bar = dom.byId("filter-bar");
        var activeCount = ctx.countActiveFilters();
        var secVal = state.filters.tome || state.filters.section || "";
        if (bar) bar.classList.toggle("collapsed", !state.filtersOpen);
        if (btn) {
          btn.setAttribute("aria-expanded", state.filtersOpen ? "true" : "false");
          btn.classList.toggle("active", state.filtersOpen || activeCount > 0);
          btn.innerHTML = activeCount > 0
            ? 'Filtres <span class="filter-count">' + activeCount + "</span>"
            : "Filtres";
        }
        [
          { id: "f-ouvrage", val: state.filters.ouvrage },
          { id: "f-tome", val: secVal },
          { id: "f-domain", val: state.filters.domain },
          { id: "f-autonomy", val: state.filters.autonomy },
          { id: "f-role", val: state.filters.role },
          { id: "f-horizon", val: state.filters.horizon },
          { id: "f-rel", val: state.filters.relationType }
        ].forEach(function (item) {
          var sel = dom.byId(item.id);
          if (sel) sel.classList.toggle("has-value", Boolean(item.val));
        });
        var legGrid = dom.byId("mm-legend-grid");
        if (legGrid && typeof legGrid.querySelectorAll === "function") {
          dom.qsa("[data-rel-filter]", legGrid).forEach(function (it) {
            var isAct = Boolean(state.filters.relationType && it.getAttribute("data-rel-filter") === state.filters.relationType);
            it.classList.toggle("active", isAct);
            it.setAttribute("aria-pressed", isAct ? "true" : "false");
          });
        }
        var strip = dom.byId("active-filters-strip");
        if (strip) {
          if (activeCount >= 1 && !state.filtersOpen) {
            var chips = [];
            var defs = [
              { key: "ouvrage", selId: "f-ouvrage", label: "Ouvrage", val: state.filters.ouvrage },
              { key: "tome", selId: "f-tome", label: "Section", val: secVal },
              { key: "domain", selId: "f-domain", label: "Domaine", val: state.filters.domain },
              { key: "autonomy", selId: "f-autonomy", label: "Autonomie", val: state.filters.autonomy },
              { key: "role", selId: "f-role", label: "Rôle", val: state.filters.role },
              { key: "horizon", selId: "f-horizon", label: "Horizon", val: state.filters.horizon },
              { key: "relationType", selId: "f-rel", label: "Relation", val: state.filters.relationType }
            ];
            defs.forEach(function (d) {
              if (!d.val) return;
              var txt = d.val;
              if (d.key === "ouvrage") txt = d.val === "memoire" ? "Mémoire" : "Compendium";
              else if (d.key === "relationType" && idx.relTypeById[d.val]) txt = idx.relTypeById[d.val].label;
              chips.push(
                '<button type="button" class="active-filter-chip" data-clear-filter-id="' + escapeHtml(d.selId) + '">' +
                  "<span>" + escapeHtml(d.label + " : " + txt) + "</span>" +
                  '<span aria-hidden="true">✕</span>' +
                "</button>"
              );
            });
            chips.push('<button type="button" id="strip-clear-filters-btn" class="btn btn-sm btn-ghost">Tout effacer</button>');
            strip.innerHTML = chips.join("");
            strip.classList.remove("hidden");
            dom.qsa("[data-clear-filter-id]", strip).forEach(function (cb) {
              cb.addEventListener("click", function () {
                var selEl = dom.byId(cb.getAttribute("data-clear-filter-id"));
                if (selEl) selEl.value = "";
                ctx.applyFiltersAndRefresh();
              });
            });
            var clearAllBtn = dom.byId("strip-clear-filters-btn");
            if (clearAllBtn) {
              clearAllBtn.addEventListener("click", function () {
                ctx.resetAllFilters();
              });
            }
          } else {
            strip.classList.add("hidden");
            clearElement(strip);
          }
        }
      };

      ctx.syncLegendUI = function () {
        var leg = dom.byId("mm-legend");
        var tog = dom.byId("mm-legend-toggle");
        var grid = dom.byId("mm-legend-grid");
        if (leg) leg.classList.toggle("collapsed", state.mmLegendCollapsed);
        if (tog) tog.setAttribute("aria-expanded", state.mmLegendCollapsed ? "false" : "true");
        if (grid && grid.style) grid.style.display = state.mmLegendCollapsed ? "none" : "grid";
      };

      ctx.syncExpandLinkedBtn = function () {
        var btn = dom.byId("mm-expand-linked-btn");
        if (btn) btn.disabled = !(state.selectedKind === "theme" && state.selectedId);
      };

      function setElInert(el, isInert) {
        if (!el) return;
        try {
          if ("inert" in el) el.inert = Boolean(isInert);
        } catch (_e) {}
        if (isInert) {
          if (typeof el.setAttribute === "function") el.setAttribute("inert", "");
        } else {
          if (typeof el.removeAttribute === "function") el.removeAttribute("inert");
        }
      }

      function setDrawerDialogRole(el, isModalDrawer) {
        if (!el) return;
        if (isModalDrawer) {
          if (typeof el.setAttribute === "function") {
            el.setAttribute("role", "dialog");
            el.setAttribute("aria-modal", "true");
          }
        } else {
          if (typeof el.removeAttribute === "function") {
            el.removeAttribute("role");
            el.removeAttribute("aria-modal");
          }
        }
      }

      ctx.syncDrawerBackdrops = function () {
        var drawerMode = ctx.isDrawerViewport();
        var insp = dom.byId("inspector");
        var inspBd = dom.byId("inspector-backdrop");
        var inspOpen = Boolean(drawerMode && insp && !insp.classList.contains("collapsed"));
        if (inspBd) inspBd.classList.toggle("open", inspOpen);

        var stSide = dom.byId("st-sidebar");
        var stBd = dom.byId("st-backdrop");
        var stOpen = Boolean(drawerMode && state.activeView === "structure" && state.stShowList);
        if (stBd) stBd.classList.toggle("open", stOpen);

        setDrawerDialogRole(insp, inspOpen);
        setDrawerDialogRole(stSide, stOpen && !inspOpen);

        var mainEl = (typeof document !== "undefined" && typeof document.querySelector === "function")
          ? document.querySelector("main.stage-container")
          : null;
        var topbarEl = (typeof document !== "undefined" && typeof document.querySelector === "function")
          ? document.querySelector("header.topbar")
          : null;
        var stStageEl = dom.byId("st-stage");

        if (inspOpen) {
          setElInert(mainEl, true);
          setElInert(topbarEl, true);
          setElInert(stStageEl, false);
        } else if (stOpen) {
          setElInert(mainEl, false);
          setElInert(topbarEl, true);
          setElInert(stStageEl, true);
        } else {
          setElInert(mainEl, false);
          setElInert(topbarEl, false);
          setElInert(stStageEl, false);
        }
      };

      ctx.setInspectorOpen = function (isOpen) {
        var insp = dom.byId("inspector");
        var btn = dom.byId("inspector-toggle-btn");
        var topBtn = dom.byId("inspector-topbar-btn");
        if (insp) {
          insp.classList.toggle("collapsed", !isOpen);
          insp.classList.toggle("has-selection", Boolean(state.selectedId));
        }
        if (btn) btn.setAttribute("aria-expanded", isOpen ? "true" : "false");
        if (topBtn) {
          topBtn.setAttribute("aria-expanded", isOpen ? "true" : "false");
          topBtn.classList.toggle("active", Boolean(isOpen));
        }
        ctx.syncDrawerBackdrops();
      };

      ctx.applyMindMapDepth = function (depthLevel) {
        var lvl = Math.max(1, Math.min(5, Number(depthLevel) || 2));
        var maxExpandDepth = lvl - 1;
        state.mmDepth = lvl;
        state.mmExpanded = new Set();
        idx.nodes.forEach(function (n) {
          if (n.depth < maxExpandDepth) state.mmExpanded.add(n.node_id);
        });
        dom.qsa("[data-mm-depth]").forEach(function (b) {
          var isAct = Number(b.getAttribute("data-mm-depth")) === lvl;
          b.classList.toggle("active", isAct);
          b.setAttribute("aria-pressed", isAct ? "true" : "false");
        });
      };

      ctx.revealThemeNode = function (nodeId) {
        var cur = idx.nodeById[nodeId];
        while (cur && cur.parent_id) {
          state.mmExpanded.add(cur.parent_id);
          cur = idx.nodeById[cur.parent_id];
        }
      };

      ctx.initStructExpansion = function (upToChapters) {
        state.stExpanded = new Set(["STRUCT_ROOT"]);
        if (idx.sectionsMemoire && idx.sectionsMemoire.length > 0) {
          state.stExpanded.add("STRUCT_WORK_COMPENDIUM");
          state.stExpanded.add("STRUCT_WORK_MEMOIRE");
        }
        if (!upToChapters) return;
        idx.structFiles.forEach(function (f) {
          var sid = f.section_id || f.tome_id;
          state.stExpanded.add("STRUCT_FILE_" + sid);
          (f.tree || []).forEach(function (u) {
            if (u.kind === "part" || u.kind === "annex") {
              state.stExpanded.add(u.unit_id);
            }
          });
        });
      };

      ctx.syncStructOuvrageUI = function () {
        var cur = state.stOuvrageFilter || "all";
        dom.qsa("[data-st-ouvrage]").forEach(function (b) {
          var isA = b.getAttribute("data-st-ouvrage") === cur;
          b.classList.toggle("active", isA);
          b.setAttribute("aria-pressed", isA ? "true" : "false");
        });
        ctx.updateReadProgressUI();
      };

      ctx.ensureThemeNodeVisibleUnderFilters = function (nodeId) {
        if (!nodeId || !idx.nodeById[nodeId] || !isAnyFilterActive(state.filters)) return;
        var filt = filterNodesAndRelations(idx, state.filters);
        var checkIds = [nodeId].concat(collectDescendantThemeIds(idx, nodeId));
        var anyVisible = checkIds.some(function (cid) { return filt.matchingNodeIds.has(cid); });
        if (!anyVisible) {
          ["f-ouvrage", "f-tome", "f-domain", "f-autonomy", "f-role", "f-horizon", "f-rel"].forEach(function (fid) {
            var el = dom.byId(fid);
            if (el) el.value = "";
          });
          state.filters = { ouvrage: "", section: "", tome: "", domain: "", autonomy: "", role: "", horizon: "", relationType: "" };
          state.stOuvrageFilter = "all";
          state.stFileFilter = "";
          var stSel = dom.byId("st-file-select");
          if (stSel) stSel.value = "";
          state.syPositions = null;
          ctx.syncStructOuvrageUI();
          ctx.syncFiltersToggleUI();
        }
      };

      ctx.applyFiltersAndRefresh = function () {
        var fOuv = dom.byId("f-ouvrage");
        var fTome = dom.byId("f-tome");
        var fDom = dom.byId("f-domain");
        var fAut = dom.byId("f-autonomy");
        var fRole = dom.byId("f-role");
        var fHor = dom.byId("f-horizon");
        var fRel = dom.byId("f-rel");
        var prevOuv = state.filters.ouvrage || "";
        var ouvVal = fOuv ? fOuv.value : "";
        var tomeVal = fTome ? fTome.value : "";
        state.filters.ouvrage = ouvVal;
        state.filters.tome = tomeVal;
        state.filters.section = tomeVal;
        state.filters.domain = fDom ? fDom.value : "";
        state.filters.autonomy = fAut ? fAut.value : "";
        state.filters.role = fRole ? fRole.value : "";
        state.filters.horizon = fHor ? fHor.value : "";
        state.filters.relationType = fRel ? fRel.value : "";
        state.syPositions = null;

        if (ouvVal !== prevOuv) {
          state.stOuvrageFilter = ouvVal || "all";
          if (ouvVal === "compendium") state.stExpanded.add("STRUCT_WORK_COMPENDIUM");
          else if (ouvVal === "memoire") state.stExpanded.add("STRUCT_WORK_MEMOIRE");
          ctx.syncStructOuvrageUI();
        }

        var stSelSync = dom.byId("st-file-select");
        if (stSelSync && state.stFileFilter !== state.filters.tome) {
          state.stFileFilter = state.filters.tome || "";
          stSelSync.value = state.stFileFilter;
          if (state.stFileFilter) {
            state.stExpanded.add("STRUCT_FILE_" + state.stFileFilter);
            if (idx.sectionsMemoire && idx.sectionsMemoire.length > 0) {
              state.stExpanded.add(isMemoireWork(state.stFileFilter) ? "STRUCT_WORK_MEMOIRE" : "STRUCT_WORK_COMPENDIUM");
            }
          }
        }

        var filtered = filterNodesAndRelations(idx, state.filters);
        ctx.syncFiltersToggleUI();
        ctx.updateFilterStatus(filtered);
        if (ouvVal !== prevOuv || ouvVal) {
          ctx.syncLocationHash(true);
        }
        if (filtered.active && filtered.matchingNodeIds.size <= 90) {
          filtered.matchingNodeIds.forEach(function (nid) { ctx.revealThemeNode(nid); });
        }
        if (typeof ctx.refreshActiveView === "function") {
          ctx.refreshActiveView(state.activeView === "structure" || state.activeView === "synaptic");
        }
      };

      ctx.resetAllFilters = function () {
        ["f-ouvrage", "f-tome", "f-domain", "f-autonomy", "f-role", "f-horizon", "f-rel"].forEach(function (id) {
          var el = dom.byId(id);
          if (el) el.value = "";
        });
        state.stOuvrageFilter = "all";
        ctx.syncStructOuvrageUI();
        ctx.applyFiltersAndRefresh();
        ctx.announceSr("Filtres réinitialisés.");
      };

      ctx.announceSr = function (message) {
        var region = dom.byId("sr-live-region");
        if (!region || !message) return;
        region.textContent = "";
        region.textContent = String(message);
      };

      ctx.bindKeyboardActivation = function (root) {
        dom.qsa('[role="button"][tabindex="0"]', root || document).forEach(function (el) {
          if (el.getAttribute("data-kbd-bound") === "1") return;
          el.setAttribute("data-kbd-bound", "1");
          el.addEventListener("keydown", function (ev) {
            if (ev.target !== el) return;
            if (ev.key === "Enter" || ev.key === " ") {
              ev.preventDefault();
              el.click();
            }
          });
        });
      };

      ctx.getActiveSchemaList = function () {
        if (Array.isArray(state.c4FilteredSchemaIds) && state.c4FilteredSchemaIds.length > 0) {
          return state.c4FilteredSchemaIds;
        }
        if (Array.isArray(state.c4LastSchemaIds) && state.c4LastSchemaIds.length > 0) {
          return state.c4LastSchemaIds;
        }
        return (idx.schemas || []).map(function (sc) { return sc.schema_id; });
      };

      // Placeholders branchés par 12-app.js
      ctx.switchView = function () {};
      ctx.refreshActiveView = function () {};

      ctx.applyMindMapDepth(2);
      ctx.initStructExpansion(false);

      return ctx;
    }
