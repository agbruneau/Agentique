    // =========================================================================
    // 05-viewport.js : Contrôleurs Pan / Zoom SVG (mm/st/sy) & Tooltip
    // =========================================================================
    function initViewport(ctx) {
      var dom = ctx.dom;
      var viewports = ctx.viewports;

      function applyViewportTransform(key) {
        var vp = viewports[key];
        if (!vp) return;
        var svg = dom.byId(vp.svgId);
        if (!svg) return;
        var g = typeof svg.querySelector === "function" ? svg.querySelector("g.viewport-root") : null;
        if (g) {
          g.setAttribute(
            "transform",
            "translate(" + vp.tx.toFixed(1) + "," + vp.ty.toFixed(1) + ") scale(" + vp.scale.toFixed(3) + ")"
          );
        }
        var lbl = dom.byId(vp.labelId);
        if (lbl) lbl.textContent = Math.round(vp.scale * 100) + "%";
      }

      function getStageSize(stage) {
        var w = 900;
        var h = 600;
        if (stage && typeof stage.getBoundingClientRect === "function") {
          var rect = stage.getBoundingClientRect();
          if (rect && rect.width > 0) w = rect.width;
          if (rect && rect.height > 0) h = rect.height;
        }
        return { width: w, height: h };
      }

      function fitViewport(key) {
        var vp = viewports[key];
        if (!vp) return;
        var svg = dom.byId(vp.svgId);
        var stage = dom.byId(vp.stageId);
        if (!svg || !stage) return;
        var g = typeof svg.querySelector === "function" ? svg.querySelector("g.viewport-root") : null;
        if (!g || typeof g.getBBox !== "function") return;
        var bbox = g.getBBox();
        if (!bbox || bbox.width === 0 || bbox.height === 0) return;

        var sz = getStageSize(stage);
        var padTop = 36;
        var padLeft = 40;
        var padRight = 40;
        // Marge basse généreuse anti-chevauchement HUD Zoom & pilule Légende bas-droite
        var padBottom = key === "mm" ? 78 : 64;
        var availW = Math.max(200, sz.width - padLeft - padRight);
        var availH = Math.max(180, sz.height - padTop - padBottom);

        var s = Math.min(availW / bbox.width, availH / bbox.height);
        s = Math.max(0.14, Math.min(1.35, s));
        vp.scale = s;
        vp.tx = padLeft + (availW - bbox.width * s) / 2 - bbox.x * s;
        vp.ty = padTop + (availH - bbox.height * s) / 2 - bbox.y * s;
        applyViewportTransform(key);
        if (key === "mm") ctx.state.mmHasFitted = true;
      }

      function zoomViewport(key, factor) {
        var vp = viewports[key];
        if (!vp) return;
        var stage = dom.byId(vp.stageId);
        var sz = getStageSize(stage);
        var cx = sz.width / 2;
        var cy = sz.height / 2;
        var nextScale = Math.max(0.12, Math.min(3.5, vp.scale * (Number(factor) || 1)));
        var ratio = nextScale / vp.scale;
        vp.tx = cx - (cx - vp.tx) * ratio;
        vp.ty = cy - (cy - vp.ty) * ratio;
        vp.scale = nextScale;
        applyViewportTransform(key);
      }

      function centerOnPoint(key, x, y) {
        var vp = viewports[key];
        if (!vp) return;
        var stage = dom.byId(vp.stageId);
        if (!stage) return;
        var sz = getStageSize(stage);
        vp.tx = sz.width / 2 - x * vp.scale;
        vp.ty = sz.height / 2 - y * vp.scale;
        applyViewportTransform(key);
      }

      function attachPanZoom(key) {
        var vp = viewports[key];
        if (!vp) return;
        var stage = dom.byId(vp.stageId);
        if (!stage || typeof stage.addEventListener !== "function") return;
        var dragging = false;
        var activePointerId = null;
        var startX = 0;
        var startY = 0;
        var baseTx = 0;
        var baseTy = 0;

        stage.addEventListener("pointerdown", function (e) {
          if (e.button != null && e.button !== 0) return;
          if (e.target && typeof e.target.closest === "function" &&
              e.target.closest(".mm-node, .zoom-hud, .legend-hud, button, a, input, select")) {
            return;
          }
          dragging = true;
          activePointerId = e.pointerId != null ? e.pointerId : null;
          startX = e.clientX || 0;
          startY = e.clientY || 0;
          baseTx = vp.tx;
          baseTy = vp.ty;
          stage.classList.add("grabbing");
          if (activePointerId != null && typeof stage.setPointerCapture === "function") {
            try { stage.setPointerCapture(activePointerId); } catch (_e) {}
          }
        });

        function onPointerMove(e) {
          if (!dragging) return;
          if (activePointerId != null && e.pointerId != null && e.pointerId !== activePointerId) return;
          vp.tx = baseTx + ((e.clientX || 0) - startX);
          vp.ty = baseTy + ((e.clientY || 0) - startY);
          applyViewportTransform(key);
        }

        function onPointerEnd(e) {
          if (!dragging) return;
          if (activePointerId != null && e && e.pointerId != null && e.pointerId !== activePointerId) return;
          dragging = false;
          stage.classList.remove("grabbing");
          if (activePointerId != null && typeof stage.releasePointerCapture === "function") {
            try { stage.releasePointerCapture(activePointerId); } catch (_e) {}
          }
          activePointerId = null;
        }

        if (typeof window !== "undefined" && typeof window.addEventListener === "function") {
          window.addEventListener("pointermove", onPointerMove);
          window.addEventListener("pointerup", onPointerEnd);
          window.addEventListener("pointercancel", onPointerEnd);
        }

        stage.addEventListener("wheel", function (e) {
          if (typeof e.preventDefault === "function") e.preventDefault();
          var rect = typeof stage.getBoundingClientRect === "function"
            ? stage.getBoundingClientRect()
            : { left: 0, top: 0 };
          var mx = (e.clientX || 0) - (rect.left || 0);
          var my = (e.clientY || 0) - (rect.top || 0);
          var factor = (e.deltaY || 0) < 0 ? 1.12 : 0.89;
          var nextScale = Math.max(0.12, Math.min(3.5, vp.scale * factor));
          var ratio = nextScale / vp.scale;
          vp.tx = mx - (mx - vp.tx) * ratio;
          vp.ty = my - (my - vp.ty) * ratio;
          vp.scale = nextScale;
          applyViewportTransform(key);
        }, { passive: false });
      }

      function getTooltipEl() {
        return dom.byId("canvas-tooltip") || dom.byId("tooltip");
      }

      function showTooltip(ev, html) {
        var tooltipEl = getTooltipEl();
        if (!tooltipEl) return;
        tooltipEl.innerHTML = html;
        tooltipEl.classList.add("visible");
        var vw = (typeof window !== "undefined" && window.innerWidth) || 1280;
        var vh = (typeof window !== "undefined" && window.innerHeight) || 800;
        var tipW = 340;
        var tipH = 130;
        if (typeof tooltipEl.getBoundingClientRect === "function") {
          var tr = tooltipEl.getBoundingClientRect();
          if (tr && tr.width > 0) tipW = Math.min(380, tr.width);
          if (tr && tr.height > 0) tipH = tr.height;
        }
        var cx = (ev && typeof ev.clientX === "number") ? ev.clientX : 24;
        var cy = (ev && typeof ev.clientY === "number") ? ev.clientY : 24;
        var x = cx + 14;
        var y = cy + 14;
        if (x + tipW > vw - 10) x = Math.max(8, cx - tipW - 14);
        if (y + tipH > vh - 10) y = Math.max(8, cy - tipH - 14);
        tooltipEl.style.left = Math.max(8, Math.round(x)) + "px";
        tooltipEl.style.top = Math.max(8, Math.round(y)) + "px";
      }

      function hideTooltip() {
        var tooltipEl = getTooltipEl();
        if (tooltipEl) tooltipEl.classList.remove("visible");
      }

      ctx.ui.applyViewportTransform = applyViewportTransform;
      ctx.ui.applyTransform = applyViewportTransform;
      ctx.ui.fitViewport = fitViewport;
      ctx.ui.zoomViewport = zoomViewport;
      ctx.ui.centerOnPoint = centerOnPoint;
      ctx.ui.attachPanZoom = attachPanZoom;
      ctx.ui.showTooltip = showTooltip;
      ctx.ui.hideTooltip = hideTooltip;

      attachPanZoom("mm");
      attachPanZoom("st");
      attachPanZoom("sy");
    }
