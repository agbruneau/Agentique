    // =========================================================================
    // 11-modals-search.js : Modales <dialog>, Recherche ARIA, Parcours & Exports
    // =========================================================================
    function initModalsAndSearch(ctx) {
      var dom = ctx.dom;
      var idx = ctx.idx;
      var state = ctx.state;

      var lastTriggerEl = null;

      function getSelectThemeFn() {
        return (ctx.ui && ctx.ui.selectThemeNode) || (ctx.views && ctx.views.selectThemeNode) || null;
      }

      function getSelectStructFn() {
        return (ctx.ui && ctx.ui.selectStructUnit) ||
          (ctx.views && ctx.views.selectStructUnit) ||
          (ctx.views && ctx.views.selectStructureNode) ||
          null;
      }

      function getSelectCompendiumUnitFn() {
        return (ctx.ui && ctx.ui.selectCompendiumUnitInStructure) ||
          (ctx.views && ctx.views.selectCompendiumUnitInStructure) ||
          null;
      }

      function openDialogEl(dlg) {
        if (!dlg) return;
        if (typeof document !== "undefined" && document.activeElement &&
            document.activeElement !== dlg &&
            !(typeof dlg.contains === "function" && dlg.contains(document.activeElement))) {
          lastTriggerEl = document.activeElement;
        }
        dlg.classList.remove("hidden");
        if (typeof dlg.showModal === "function" && !dlg.open) {
          try { dlg.showModal(); } catch (_e) {}
        }
      }

      function safeHref(url) {
        if (!url) return "#";
        if (typeof isSafeRelativeHref === "function") {
          return isSafeRelativeHref(url) ? url : "#";
        }
        return url;
      }

      function finalizeDialogClose(dlg, onReset) {
        if (!dlg) return;
        dlg.classList.add("hidden");
        try {
          if ("returnValue" in dlg) dlg.returnValue = "";
        } catch (_e) {}
        if (typeof onReset === "function") onReset();
        var restoreTarget = lastTriggerEl;
        lastTriggerEl = null;
        if (restoreTarget && typeof restoreTarget.focus === "function") {
          try { restoreTarget.focus(); } catch (_e) {}
        }
      }

      function closeDialogEl(dlg, onReset) {
        if (!dlg) return;
        if (typeof dlg.close === "function" && dlg.open) {
          try { dlg.close(); } catch (_e) {}
        }
        finalizeDialogClose(dlg, onReset);
      }

      function isPointerOutsideDialog(dlg, ev) {
        if (!dlg || !ev || typeof dlg.getBoundingClientRect !== "function") return false;
        var rect = dlg.getBoundingClientRect();
        if (!rect || (rect.width === 0 && rect.height === 0)) return false;
        var x = ev.clientX;
        var y = ev.clientY;
        return x < rect.left || x > rect.right || y < rect.top || y > rect.bottom;
      }

      function bindDialogDismiss(dlg, onClose, onReset) {
        if (!dlg || typeof dlg.addEventListener !== "function") return;
        dlg.addEventListener("close", function () {
          finalizeDialogClose(dlg, onReset);
        });
        dlg.addEventListener("cancel", function (ev) {
          if (typeof ev.preventDefault === "function") ev.preventDefault();
          onClose();
        });
        var supportsClosedBy = typeof HTMLDialogElement !== "undefined" &&
          HTMLDialogElement &&
          HTMLDialogElement.prototype &&
          ("closedBy" in HTMLDialogElement.prototype);
        if (!supportsClosedBy) {
          var pointerDownOutside = false;
          dlg.addEventListener("pointerdown", function (ev) {
            pointerDownOutside = (ev.target === dlg) && isPointerOutsideDialog(dlg, ev);
          });
          dlg.addEventListener("pointerup", function (ev) {
            var shouldClose = pointerDownOutside && (ev.target === dlg) && isPointerOutsideDialog(dlg, ev);
            pointerDownOutside = false;
            if (shouldClose) onClose();
          });
        }
      }

      // -----------------------------------------------------------------------
      // Visionneuse modale des 140 schémas (<dialog id="schema-modal-backdrop">)
      // -----------------------------------------------------------------------
      function syncSchemaModalZoomUI() {
        var wrap = dom.byId("schema-modal-img-wrap");
        if (wrap) {
          wrap.classList.toggle("zoom-100", state.schemaModalZoom === "100");
          wrap.classList.toggle("zoom-150", state.schemaModalZoom === "150");
        }
        var grp = dom.byId("schema-modal-zoom-group");
        dom.qsa("[data-schema-zoom]", grp || document).forEach(function (btn) {
          var isAct = btn.getAttribute("data-schema-zoom") === state.schemaModalZoom;
          btn.classList.toggle("active", isAct);
          btn.setAttribute("aria-pressed", isAct ? "true" : "false");
        });
      }

      function syncSchemaModalSurfaceUI() {
        var wrap = dom.byId("schema-modal-img-wrap");
        var isWhite = state.schemaModalSurface === "white";
        if (wrap) {
          wrap.classList.toggle("surface-mat", !isWhite);
          wrap.classList.toggle("surface-white", isWhite);
        }
        var btn = dom.byId("schema-modal-surface-btn");
        if (btn) {
          btn.textContent = isWhite ? "Blanc pur" : "Papier mat";
          btn.setAttribute("aria-pressed", isWhite ? "true" : "false");
        }
      }

      function getNavigableSchemaList(currentId) {
        var list = ctx.getActiveSchemaList();
        if (!Array.isArray(list) || list.length === 0 || list.indexOf(currentId) === -1) {
          list = (idx.schemas || []).map(function (s) { return s.schema_id; });
        }
        return list;
      }

      function openSchemaModal(schemaId) {
        var sc = idx.schemaById[schemaId];
        var bd = dom.byId("schema-modal-backdrop");
        var ttl = dom.byId("schema-modal-title");
        var body = dom.byId("schema-modal-body");
        if (!sc || !bd || !ttl || !body) return;

        var isMem = isMemoireWork(sc);
        var unitKey = sc.unit || sc.chapter_unit_id || "";
        var notationLabel = sc.notation || sc.kind || sc.engine || "";

        state.activeSchemaId = schemaId;
        ttl.textContent = sc.schema_id + " — " + sc.title;

        var subEl = dom.byId("schema-modal-sub");
        if (subEl) {
          subEl.textContent = [isMem ? "Mémoire professionnel" : "Compendium", sc.domain_id, unitKey, notationLabel].filter(Boolean).join(" · ");
        }

        var list = getNavigableSchemaList(schemaId);
        var pos = list.indexOf(schemaId);
        var counterEl = dom.byId("schema-modal-counter");
        if (counterEl) {
          counterEl.textContent = (pos >= 0 ? (pos + 1) : 1) + " / " + Math.max(1, list.length);
        }
        var prevBtn = dom.byId("schema-modal-prev-btn");
        var nextBtn = dom.byId("schema-modal-next-btn");
        if (prevBtn) prevBtn.disabled = list.length <= 1;
        if (nextBtn) nextBtn.disabled = list.length <= 1;

        var chMeta = unitKey ? idx.chapterByCompendiumUnitId[unitKey] : null;
        var stUnitMeta = unitKey ? idx.structUnitByCompendiumUnitId[unitKey] : null;
        var targetStructUnitId = (chMeta && chMeta.unit_id) || (stUnitMeta && stUnitMeta.unit_id) || "";
        var pdfUrl = safeHref(workPdfHref(sc, sc.pdf_page));
        var mdFile = sc.md_file || sc.compendium_md_file || (isMem ? "Compendium/Memoire.md" : "Compendium/Compendium.md");
        var mdLine = sc.md_line || sc.compendium_md_line || 1;
        var mdUrl = safeHref(corpusHref(mdFile, mdLine));
        var mdLabel = (isMem ? "Memoire.md" : "Compendium.md") + " #L" + mdLine;
        var imgUrl = safeHref(tomeAssetHref(sc.rendered_path));
        var surfaceCls = state.schemaModalSurface === "white" ? "surface-white" : "surface-mat";
        var zoomCls = state.schemaModalZoom === "150" ? " zoom-150" : (state.schemaModalZoom === "100" ? " zoom-100" : "");

        body.innerHTML = [
          '<div class="chip-row">',
            (isMem ? '<span class="work-badge work-badge-memoire">Mémoire</span>' : '<span class="work-badge work-badge-compendium">Compendium</span>'),
            '<span class="chip mono">' + escapeHtml(sc.schema_id) + "</span>",
            '<span class="chip">' + escapeHtml([sc.domain_id, unitKey].filter(Boolean).join(" · ")) + "</span>",
            (notationLabel ? '<span class="chip">' + escapeHtml(notationLabel) + "</span>" : ""),
            (sc.pdf_page ? '<span class="chip mono">PDF p. ' + sc.pdf_page + "</span>" : ""),
            (sc.target_audiences || []).map(function (a) { return '<span class="chip">' + escapeHtml(a) + "</span>"; }).join(""),
          "</div>",
          '<div id="schema-modal-img-wrap" class="schema-modal-frame ' + surfaceCls + zoomCls + '">',
            '<img src="' + escapeHtml(imgUrl) + '" alt="' + escapeHtml(sc.schema_id + " — " + sc.title) + '" decoding="async" />',
          "</div>",
          '<div id="schema-modal-meta" class="schema-modal-meta">',
            (sc.pedagogical_objective ? '<p class="schema-meta-line"><strong>Objectif pédagogique :</strong> ' + prdInlineHtml(sc.pedagogical_objective) + "</p>" : ""),
            (sc.vulgarization_angle ? '<p class="schema-meta-line muted"><strong>Angle de vulgarisation :</strong> ' + prdInlineHtml(sc.vulgarization_angle) + "</p>" : ""),
            '<div class="chip-row">',
              '<a class="btn btn-sm primary" href="' + escapeHtml(pdfUrl) + '" target="_blank" rel="noopener">Lire dans le ' + (isMem ? "Mémoire PDF" : "PDF") + " (p. " + (sc.pdf_page || 1) + ") ↗</a>",
              '<a class="btn btn-sm chip-link" href="' + escapeHtml(mdUrl) + '" target="_blank" rel="noopener">' + escapeHtml(mdLabel) + "</a>",
              (targetStructUnitId ? '<button type="button" class="btn btn-sm" id="modal-goto-struct" data-unit-id="' + escapeHtml(targetStructUnitId) + '">Situer dans le plan (Vue 2)</button>' : ""),
            "</div>",
          "</div>"
        ].join("");

        syncSchemaModalZoomUI();
        syncSchemaModalSurfaceUI();
        openDialogEl(bd);
        ctx.announceSr("Schéma " + sc.schema_id + " ouvert.");

        var gotoBtn = dom.byId("modal-goto-struct");
        if (gotoBtn) {
          gotoBtn.addEventListener("click", function () {
            var uid = gotoBtn.getAttribute("data-unit-id");
            closeSchemaModal();
            ctx.switchView("structure");
            var selStruct = getSelectStructFn();
            if (selStruct) selStruct(uid, true);
          });
        }
      }

      function resetSchemaModalState() {
        state.activeSchemaId = null;
      }

      function closeSchemaModal() {
        var bd = dom.byId("schema-modal-backdrop");
        closeDialogEl(bd, resetSchemaModalState);
      }

      function stepSchemaModal(delta) {
        if (!state.activeSchemaId) return;
        var list = getNavigableSchemaList(state.activeSchemaId);
        if (list.length <= 1) return;
        var curIdx = list.indexOf(state.activeSchemaId);
        if (curIdx < 0) curIdx = 0;
        var nextIdx = (curIdx + delta + list.length) % list.length;
        openSchemaModal(list[nextIdx]);
      }

      function setSchemaModalZoom(mode) {
        if (mode !== "fit" && mode !== "100" && mode !== "150") return;
        state.schemaModalZoom = mode;
        syncSchemaModalZoomUI();
      }

      function toggleSchemaModalSurface() {
        state.schemaModalSurface = state.schemaModalSurface === "white" ? "mat" : "white";
        syncSchemaModalSurfaceUI();
      }

      // -----------------------------------------------------------------------
      // Modale des raccourcis clavier (<dialog id="shortcuts-modal">)
      // -----------------------------------------------------------------------
      function openShortcutsModal() {
        var dlg = dom.byId("shortcuts-modal");
        if (!dlg) return;
        openDialogEl(dlg);
        var closeBtn = dom.byId("shortcuts-modal-close-btn");
        if (closeBtn && typeof closeBtn.focus === "function") {
          try { closeBtn.focus(); } catch (_e) {}
        }
      }

      function closeShortcutsModal() {
        var dlg = dom.byId("shortcuts-modal");
        closeDialogEl(dlg, null);
      }

      // -----------------------------------------------------------------------
      // Recherche plein-texte Combobox ARIA (Ctrl+K)
      // -----------------------------------------------------------------------
      var searchInput = dom.byId("global-search");
      var searchDropdown = dom.byId("search-dropdown");

      var SEARCH_CATEGORY_LABELS = {
        theme: "Thème",
        glossary: "Glossaire",
        schema: "Schéma",
        traceability: "Matrice",
        timeline: "Jalon",
        relation: "Relation",
        structure: "Structure"
      };

      function closeSearchDropdown() {
        if (searchDropdown) searchDropdown.classList.remove("open");
        if (searchInput) {
          searchInput.setAttribute("aria-expanded", "false");
          if (typeof searchInput.removeAttribute === "function") {
            searchInput.removeAttribute("aria-activedescendant");
          }
        }
      }

      function setActiveSearchItem(items, nextIdx) {
        items.forEach(function (it, i) {
          var isAct = i === nextIdx;
          it.classList.toggle("active", isAct);
          it.setAttribute("aria-selected", isAct ? "true" : "false");
        });
        if (searchInput && items[nextIdx] && items[nextIdx].id) {
          searchInput.setAttribute("aria-activedescendant", items[nextIdx].id);
        }
        if (items[nextIdx] && typeof items[nextIdx].scrollIntoView === "function") {
          items[nextIdx].scrollIntoView({ block: "nearest" });
        }
      }

      function syncC4TabButtons(tabName) {
        dom.qsa("[data-c4-tab]").forEach(function (b) {
          var isA = b.getAttribute("data-c4-tab") === tabName;
          b.classList.toggle("active", isA);
          b.setAttribute("aria-selected", isA ? "true" : "false");
          b.setAttribute("tabindex", isA ? "0" : "-1");
        });
      }

      function renderSearchDropdown() {
        if (!searchInput || !searchDropdown) return;
        var q = (searchInput.value || "").trim();
        if (!q) {
          closeSearchDropdown();
          clearElement(searchDropdown);
          return;
        }
        var results = searchCorpus(idx, q, 25);
        var headerHtml =
          '<div class="search-dropdown-header">' +
            "<span><strong>" + results.length + "</strong> résultat" + (results.length > 1 ? "s" : "") + "</span>" +
            '<span class="search-shortcuts">↑↓ naviguer · Entrée ouvrir · Échap fermer</span>' +
          "</div>";
        if (results.length === 0) {
          searchDropdown.innerHTML = headerHtml + '<div class="empty-state" style="padding:10px;">Aucun résultat pour « ' + escapeHtml(q) + " »</div>";
          searchDropdown.classList.add("open");
          searchInput.setAttribute("aria-expanded", "true");
          if (typeof searchInput.removeAttribute === "function") {
            searchInput.removeAttribute("aria-activedescendant");
          }
          return;
        }
        searchDropdown.innerHTML = headerHtml + results.map(function (r, i) {
          var icon = r.kind === "theme" ? "◆"
            : (r.kind === "schema" ? "▣"
            : (r.kind === "traceability" ? "✓"
            : (r.kind === "timeline" ? "◷"
            : (r.kind === "relation" ? "⇄" : "§"))));
          var catLabel = SEARCH_CATEGORY_LABELS[r.kind] || "Structure";
          var workBadgeHtml = r.ouvrage === "memoire"
            ? '<span class="work-badge work-badge-memoire">Mémoire</span>'
            : "";
          var optId = "search-opt-" + i;
          return (
            '<div id="' + optId + '" class="search-item' + (i === 0 ? " active" : "") + '" role="option" aria-selected="' + (i === 0 ? "true" : "false") + '" tabindex="-1" data-res-kind="' + escapeHtml(r.kind) + '" data-res-id="' + escapeHtml(r.id) + '" data-res-q="' + escapeHtml(r.query || r.id) + '" data-res-ouvrage="' + escapeHtml(r.ouvrage || "compendium") + '">' +
              '<div class="search-item-head">' +
                '<span aria-hidden="true">' + escapeHtml(icon) + "</span>" +
                '<span class="search-cat-badge search-cat-' + escapeHtml(r.kind) + '">' + escapeHtml(catLabel) + "</span>" +
                workBadgeHtml +
                "<span>" + prdInlineHtml(r.title) + "</span>" +
              "</div>" +
              '<div class="search-item-meta">' + prdInlineHtml(r.subtitle) + "</div>" +
            "</div>"
          );
        }).join("");
        searchDropdown.classList.add("open");
        searchInput.setAttribute("aria-expanded", "true");
        searchInput.setAttribute("aria-activedescendant", "search-opt-0");

        dom.qsa(".search-item", searchDropdown).forEach(function (el) {
          el.addEventListener("click", function () {
            var kind = el.getAttribute("data-res-kind");
            var rid = el.getAttribute("data-res-id");
            var rq = el.getAttribute("data-res-q") || rid;
            closeSearchDropdown();
            if (kind === "theme") {
              ctx.ensureThemeNodeVisibleUnderFilters(rid);
              ctx.switchView("mindmap");
              var selTheme = getSelectThemeFn();
              if (selTheme) selTheme(rid, true);
            } else if (kind === "relation") {
              var relObj = idx.relationById && idx.relationById[rid];
              if (relObj) {
                ctx.switchView("mindmap");
                if (ctx.ui && typeof ctx.ui.selectRelation === "function") {
                  ctx.ui.selectRelation(relObj);
                }
              }
            } else if (kind === "schema") {
              state.c4Tab = "schemas_gallery";
              state.c4SchemaQuery = rid;
              state.c4SchemaOuvrage = "";
              syncC4TabButtons("schemas_gallery");
              ctx.switchView("concordance");
              openSchemaModal(rid);
            } else if (kind === "traceability") {
              state.c4Tab = "traceability";
              state.c4TraceQuery = rid;
              state.c4TraceOuvrage = "";
              syncC4TabButtons("traceability");
              ctx.switchView("concordance");
            } else if (kind === "timeline") {
              state.c4Tab = "timeline";
              state.c4TimelineQuery = rq;
              state.c4TimelineOuvrage = "";
              syncC4TabButtons("timeline");
              ctx.switchView("concordance");
            } else if (kind === "glossary") {
              state.c4Tab = "glossary_evidence";
              state.c4GlossaryQuery = rid;
              state.c4GlossaryOuvrage = "";
              syncC4TabButtons("glossary_evidence");
              ctx.switchView("concordance");
            } else {
              ctx.switchView("structure");
              var selStruct = getSelectStructFn();
              if (selStruct) selStruct(rid, true);
            }
          });
        });
      }

      if (searchInput && searchDropdown) {
        searchInput.addEventListener("input", renderSearchDropdown);
        searchInput.addEventListener("keydown", function (e) {
          var items = dom.qsa(".search-item", searchDropdown);
          if ((e.key === "ArrowDown" || e.key === "ArrowUp") && items.length > 0) {
            e.preventDefault();
            var curIdx = items.findIndex(function (it) { return it.classList.contains("active"); });
            if (curIdx < 0) curIdx = 0;
            var nextIdx = e.key === "ArrowDown"
              ? (curIdx + 1) % items.length
              : (curIdx - 1 + items.length) % items.length;
            setActiveSearchItem(items, nextIdx);
          } else if (e.key === "Enter") {
            if (isImeComposing(e)) return;
            var activeItem = (typeof searchDropdown.querySelector === "function" &&
              (searchDropdown.querySelector(".search-item.active") || searchDropdown.querySelector(".search-item"))) || null;
            if (activeItem) {
              e.preventDefault();
              activeItem.click();
            }
          } else if (e.key === "Escape") {
            closeSearchDropdown();
            if (typeof searchInput.blur === "function") searchInput.blur();
          }
        });
        document.addEventListener("click", function (e) {
          if (!e.target || typeof e.target.closest !== "function" || !e.target.closest(".search-wrap")) {
            closeSearchDropdown();
          }
        });
      }

      // -----------------------------------------------------------------------
      // Parcours guidés (6 parcours Compendium & Mémoire + pastilles d'étapes)
      // -----------------------------------------------------------------------
      function renderReadingPathBanner() {
        var banner = dom.byId("reading-path-banner");
        var rpSel = dom.byId("reading-path-select");
        if (rpSel) rpSel.value = state.activeTourId || "";
        if (!banner) return;
        if (!state.activeTourId || !idx.readingPathById[state.activeTourId]) {
          banner.classList.add("hidden");
          clearElement(banner);
          return;
        }
        var rp = idx.readingPathById[state.activeTourId];
        var steps = rp.steps || [];
        if (!steps.length) {
          banner.classList.add("hidden");
          clearElement(banner);
          return;
        }
        var stepIdx = Math.max(0, Math.min(steps.length - 1, Number(state.activeTourStep) || 0));
        state.activeTourStep = stepIdx;
        var stp = steps[stepIdx];
        var stpUnitId = stp.compendium_unit_id || stp.unit_key || "";
        var rpIsMem = isMemoireWork(rp) || isMemoireWork(stp);
        var pgLbl = stp.pdf_page_start
          ? ("p. " + stp.pdf_page_start + (stp.pdf_page_end && stp.pdf_page_end !== stp.pdf_page_start ? "–" + stp.pdf_page_end : ""))
          : "";
        var stpRead = ctx.isUnitRead(stpUnitId);
        var tourPdfHref = stp.pdf_page_start
          ? safeHref(workPdfHref(stp.ouvrage || rp.ouvrage || stp, stp.pdf_page_start))
          : "";

        var dotsHtml = '<div class="tour-steps-dots" role="group" aria-label="Étapes du parcours">' +
          steps.map(function (s, i) {
            var sUid = s.compendium_unit_id || s.unit_key || "";
            var cls = "tour-step-dot" + (i === stepIdx ? " active" : "") + (ctx.isUnitRead(sUid) ? " is-read" : "");
            return '<button type="button" class="' + cls + '" data-tour-step="' + i + '" title="Étape ' + (i + 1) + " : " + escapeHtml(s.title) + '"' +
              (i === stepIdx ? ' aria-current="step"' : "") + ">" + (i + 1) + "</button>";
          }).join("") +
        "</div>";

        banner.innerHTML =
          '<div class="reading-path-meta">' +
            (rpIsMem ? '<span class="work-badge work-badge-memoire">Mémoire</span>' : "") +
            '<span class="chip mono"><strong>' + escapeHtml(rp.audience) + "</strong></span>" +
            "<span><strong>Étape " + (stepIdx + 1) + " / " + steps.length + " :</strong> " + prdInlineHtml(stp.title) + "</span>" +
            '<span class="chip mono">' + escapeHtml([pgLbl, stp.reading_minutes ? ("~" + stp.reading_minutes + " min (total ~" + rp.total_minutes + " min)") : ""].filter(Boolean).join(" · ")) + "</span>" +
            (stp.objective ? '<span class="reading-path-objective">— ' + prdInlineHtml(truncate(stp.objective, 110)) + "</span>" : "") +
          "</div>" +
          dotsHtml +
          '<div class="reading-path-actions">' +
            (tourPdfHref ? '<a class="btn btn-sm primary" href="' + escapeHtml(tourPdfHref) + '" target="_blank" rel="noopener">' + (rpIsMem ? "Mémoire PDF p. " : "PDF p. ") + stp.pdf_page_start + " ↗</a>" : "") +
            '<button type="button" class="btn btn-sm" id="tour-goto-plan">Plan (Vue 2)</button>' +
            '<button type="button" class="btn btn-sm read-badge-btn' + (stpRead ? " is-read" : "") + '" id="tour-toggle-read">' + (stpRead ? "✓ Lu" : "★ Marquer lu") + "</button>" +
            '<button type="button" class="btn btn-sm" id="tour-prev-btn"' + (stepIdx === 0 ? " disabled" : "") + ">◀ Précédent</button>" +
            '<button type="button" class="btn btn-sm" id="tour-next-btn"' + (stepIdx >= steps.length - 1 ? " disabled" : "") + ">Suivant ▶</button>" +
            '<button type="button" class="btn btn-sm btn-ghost" id="tour-close-btn">Quitter ✕</button>' +
          "</div>";
        banner.classList.remove("hidden");

        dom.qsa("[data-tour-step]", banner).forEach(function (dotBtn) {
          dotBtn.addEventListener("click", function () {
            var targetStep = Number(dotBtn.getAttribute("data-tour-step"));
            activateReadingPath(state.activeTourId, targetStep);
          });
        });

        var prevB = dom.byId("tour-prev-btn");
        if (prevB) prevB.addEventListener("click", function () { activateReadingPath(state.activeTourId, stepIdx - 1); });
        var nextB = dom.byId("tour-next-btn");
        if (nextB) nextB.addEventListener("click", function () { activateReadingPath(state.activeTourId, stepIdx + 1); });
        var closeB = dom.byId("tour-close-btn");
        if (closeB) closeB.addEventListener("click", clearReadingPath);
        var readB = dom.byId("tour-toggle-read");
        if (readB) readB.addEventListener("click", function () { ctx.toggleUnitRead(stpUnitId); });
        var planB = dom.byId("tour-goto-plan");
        if (planB) {
          planB.addEventListener("click", function () {
            if (stp.struct_unit_id) {
              ctx.switchView("structure");
              var selStruct = getSelectStructFn();
              if (selStruct) selStruct(stp.struct_unit_id, true);
            } else {
              var selComp = getSelectCompendiumUnitFn();
              if (selComp) selComp(stpUnitId);
            }
          });
        }
      }

      function clearReadingPath() {
        state.activeTourId = "";
        state.activeTourStep = 0;
        renderReadingPathBanner();
        ctx.syncLocationHash(false);
      }

      function activateReadingPath(pathId, stepIdx) {
        if (!pathId || !idx.readingPathById[pathId]) {
          clearReadingPath();
          return false;
        }
        var rp = idx.readingPathById[pathId];
        var steps = rp.steps || [];
        var idxStep = Math.max(0, Math.min(steps.length - 1, Number(stepIdx) || 0));
        state.activeTourId = pathId;
        state.activeTourStep = idxStep;
        var stp = steps[idxStep];
        renderReadingPathBanner();
        if (stp && stp.representative_node_id && idx.nodeById[stp.representative_node_id]) {
          ctx.ensureThemeNodeVisibleUnderFilters(stp.representative_node_id);
          if (state.activeView !== "mindmap" && state.activeView !== "synaptic") {
            ctx.switchView("mindmap");
          }
          var selTheme = getSelectThemeFn();
          if (selTheme) selTheme(stp.representative_node_id, true);
        } else {
          ctx.syncLocationHash(false);
        }
        return true;
      }

      // -----------------------------------------------------------------------
      // Exports SVG (palette claire haute lisibilité) & JSON filtré
      // -----------------------------------------------------------------------
      function triggerDownload(filename, mime, content) {
        if (typeof Blob === "undefined" || typeof URL === "undefined" || typeof URL.createObjectURL !== "function") return;
        var blob = new Blob([content], { type: mime });
        var url = URL.createObjectURL(blob);
        var a = document.createElement("a");
        a.href = url;
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
      }

      function exportCurrentSvg() {
        if (state.activeView === "concordance") return;
        var svgId = state.activeView === "structure" ? "st-svg" : (state.activeView === "synaptic" ? "sy-svg" : "mm-svg");
        var svg = dom.byId(svgId);
        if (!svg) return;
        var clone = svg.cloneNode(true);
        clone.setAttribute("xmlns", SVG_NS);
        var gOrig = typeof svg.querySelector === "function" ? svg.querySelector("g.viewport-root") : null;
        var gClone = typeof clone.querySelector === "function" ? clone.querySelector("g.viewport-root") : null;
        if (gClone) gClone.removeAttribute("transform");
        var bx = -40;
        var by = -40;
        var bw = 1280;
        var bh = 880;
        if (gOrig && typeof gOrig.getBBox === "function") {
          var bbox = gOrig.getBBox();
          if (bbox && bbox.width > 0 && bbox.height > 0) {
            bx = Math.floor(bbox.x - 36);
            by = Math.floor(bbox.y - 36);
            bw = Math.ceil(bbox.width + 72);
            bh = Math.ceil(bbox.height + 72);
          }
        }
        clone.setAttribute("viewBox", bx + " " + by + " " + bw + " " + bh);
        clone.setAttribute("width", String(bw));
        clone.setAttribute("height", String(bh));
        clone.setAttribute("style", "background:#ffffff;");
        var bgRect = document.createElementNS(SVG_NS, "rect");
        bgRect.setAttribute("class", "svg-export-bg");
        bgRect.setAttribute("x", String(bx));
        bgRect.setAttribute("y", String(by));
        bgRect.setAttribute("width", String(bw));
        bgRect.setAttribute("height", String(bh));
        bgRect.setAttribute("fill", "#ffffff");
        clone.insertBefore(bgRect, clone.firstChild);
        var style = document.createElementNS(SVG_NS, "style");
        style.textContent = [
          ":root{--bg-surface:#ffffff;--bg-surface-2:#f4eaee;--border:#d8c3cc;--border-strong:#8f0f2b;--text-main:#180b12;--text-muted:#5c4350;--accent:#8f0f2b;--accent-bright:#b01638}",
          ".mm-branch{fill:none;stroke-width:1.8;opacity:.68}",
          ".mm-edge{fill:none;stroke-width:1.7;opacity:.6}",
          ".mm-edge.highlighted{opacity:.98;stroke-width:3.1}",
          ".mm-edge.dimmed{opacity:.08}",
          ".mm-node.dimmed{opacity:.2}",
          ".mm-node-box{fill:#ffffff;stroke-width:1.4;rx:8;ry:8}",
          ".mm-node.depth-0 .mm-node-box{fill:#fce7ed;stroke:#8f0f2b;stroke-width:2}",
          ".mm-node.selected .mm-node-box{stroke:#8f0f2b;stroke-width:2.6}",
          ".mm-node-title{fill:#180b12;font-family:sans-serif;font-size:11.5px;font-weight:600}",
          ".mm-node-sub{fill:#5c4350;font-family:sans-serif;font-size:10px}",
          ".mm-toggle-circle{fill:#f4eaee;stroke:#8f0f2b;stroke-width:1.2}",
          ".mm-toggle-text{fill:#180b12;font-family:sans-serif;font-size:9.5px;font-weight:700;text-anchor:middle;dominant-baseline:central}",
          ".sy-sector-label{fill:#5c4350;font-family:sans-serif;font-size:11px;font-weight:700}",
          ".sy-empty-state{fill:#5c4350;font-family:sans-serif;font-size:13px}"
        ].join("");
        clone.insertBefore(style, clone.firstChild);
        if (typeof XMLSerializer === "undefined") return;
        var xml = '<?xml version="1.0" encoding="UTF-8"?>\n' + new XMLSerializer().serializeToString(clone);
        triggerDownload("cartographie-" + state.activeView + ".svg", "image/svg+xml;charset=utf-8", xml);
      }

      function exportFilteredJson() {
        var filtered = filterNodesAndRelations(idx, state.filters);
        var outNodes = idx.nodes.filter(function (n) { return filtered.matchingNodeIds.has(n.node_id); });
        var payload = {
          exported_at: new Date().toISOString(),
          filters: state.filters,
          nodes_count: outNodes.length,
          relations_count: filtered.relations.length,
          nodes: outNodes,
          relations: filtered.relations
        };
        triggerDownload("cartographie-filtree.json", "application/json;charset=utf-8", JSON.stringify(payload, null, 2));
      }

      // -----------------------------------------------------------------------
      // Liaisons des événements modales / exports / parcours
      // -----------------------------------------------------------------------
      var modalBackdrop = dom.byId("schema-modal-backdrop");
      var modalCloseBtn = dom.byId("schema-modal-close-btn");
      var modalPrevBtn = dom.byId("schema-modal-prev-btn");
      var modalNextBtn = dom.byId("schema-modal-next-btn");
      var modalSurfaceBtn = dom.byId("schema-modal-surface-btn");
      if (modalCloseBtn) modalCloseBtn.addEventListener("click", closeSchemaModal);
      if (modalPrevBtn) modalPrevBtn.addEventListener("click", function () { stepSchemaModal(-1); });
      if (modalNextBtn) modalNextBtn.addEventListener("click", function () { stepSchemaModal(1); });
      if (modalSurfaceBtn) modalSurfaceBtn.addEventListener("click", toggleSchemaModalSurface);
      dom.qsa("[data-schema-zoom]").forEach(function (btn) {
        btn.addEventListener("click", function () {
          setSchemaModalZoom(btn.getAttribute("data-schema-zoom"));
        });
      });
      bindDialogDismiss(modalBackdrop, closeSchemaModal, resetSchemaModalState);

      var shortcutsBtn = dom.byId("shortcuts-btn");
      var shortcutsDlg = dom.byId("shortcuts-modal");
      var shortcutsCloseBtn = dom.byId("shortcuts-modal-close-btn");
      if (shortcutsBtn) {
        shortcutsBtn.addEventListener("click", function () {
          if (shortcutsDlg && !shortcutsDlg.classList.contains("hidden")) closeShortcutsModal();
          else openShortcutsModal();
        });
      }
      if (shortcutsCloseBtn) shortcutsCloseBtn.addEventListener("click", closeShortcutsModal);
      bindDialogDismiss(shortcutsDlg, closeShortcutsModal, null);

      var rpSelectEl = dom.byId("reading-path-select");
      if (rpSelectEl) {
        rpSelectEl.addEventListener("change", function (ev) {
          activateReadingPath(ev.target.value, 0);
        });
      }

      var expSvgBtn = dom.byId("export-svg-btn");
      if (expSvgBtn) expSvgBtn.addEventListener("click", exportCurrentSvg);
      var expJsonBtn = dom.byId("export-json-btn");
      if (expJsonBtn) expJsonBtn.addEventListener("click", exportFilteredJson);

      ctx.ui.openSchemaModal = openSchemaModal;
      ctx.ui.closeSchemaModal = closeSchemaModal;
      ctx.ui.stepSchemaModal = stepSchemaModal;
      ctx.ui.setSchemaModalZoom = setSchemaModalZoom;
      ctx.ui.toggleSchemaModalSurface = toggleSchemaModalSurface;
      ctx.ui.openShortcutsModal = openShortcutsModal;
      ctx.ui.closeShortcutsModal = closeShortcutsModal;
      ctx.ui.renderSearchDropdown = renderSearchDropdown;
      ctx.ui.renderReadingPathBanner = renderReadingPathBanner;
      ctx.ui.activateReadingPath = activateReadingPath;
      ctx.ui.clearReadingPath = clearReadingPath;
      ctx.ui.exportCurrentSvg = exportCurrentSvg;
      ctx.ui.exportFilteredJson = exportFilteredJson;
    }
