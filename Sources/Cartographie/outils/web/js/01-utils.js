    // =========================================================================
    // 1. Utilitaires purs, constantes, encodage liens & helpers DOM/MWG
    // =========================================================================
    const SVG_NS = "http" + "://www.w3.org/2000/svg";
    const STORAGE_KEY = "agy_compendium_reading_v1";
    const THEME_STORAGE_KEY = "agy_compendium_theme_v1";

    function normalizeText(str) {
      return String(str || "")
        .normalize("NFD")
        .replace(/[\u0300-\u036f]/g, "")
        .toLowerCase();
    }

    function normalizeHorizon(h) {
      return String(h || "").replace(/[\u2013\u2014]/g, "-").trim();
    }

    function escapeHtml(str) {
      return String(str == null ? "" : str)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");
    }

    function truncate(str, maxLen) {
      const s = String(str || "");
      return s.length > maxLen ? s.slice(0, maxLen - 1) + "…" : s;
    }

    function pad2(n) {
      const num = Number(n) || 0;
      return num < 10 ? "0" + String(num) : String(num);
    }

    function _formatInlineLatexMath(expr) {
      return String(expr || "")
        .replace(/\\xrightarrow\{([^}]+)\}/g, "—$1→")
        .replace(/\\text\{([^}]+)\}/g, "$1")
        .replace(/\\mathcal\{([A-Za-z]+)\}/g, "$1")
        .replace(/\\mathbb\{N\}/g, "ℕ")
        .replace(/\\mathbb\{R\}/g, "ℝ")
        .replace(/\\mathbb\{Z\}/g, "ℤ")
        .replace(/\\mathbb\{([A-Za-z]+)\}/g, "$1")
        .replace(/\\\{/g, "{")
        .replace(/\\\}/g, "}")
        .replace(/\\_/g, "_")
        .replace(/\\(?:;|,|:|!|quad|qquad)/g, " ")
        .replace(/\\subseteq\b/g, "⊆")
        .replace(/\\subset\b/g, "⊂")
        .replace(/\\times\b/g, "×")
        .replace(/\\sqcup\b/g, "⊔")
        .replace(/\\cup\b/g, "∪")
        .replace(/\\cap\b/g, "∩")
        .replace(/\\emptyset\b/g, "∅")
        .replace(/\\iff\b/g, "⇔")
        .replace(/\\(?:implies|Rightarrow)\b/g, "⇒")
        .replace(/\\(?:to|rightarrow)\b/g, "→")
        .replace(/\\forall\b/g, "∀")
        .replace(/\\exists\b/g, "∃")
        .replace(/\\notin\b/g, "∉")
        .replace(/\\in\b/g, "∈")
        .replace(/\\(?:ge|geq)\b/g, "≥")
        .replace(/\\(?:le|leq)\b/g, "≤")
        .replace(/\\(?:ne|neq)\b/g, "≠")
        .replace(/\\bullet\b/g, "•")
        .replace(/\\(?:dots|ldots)\b/g, "…")
        .replace(/\\Sigma\b/g, "Σ")
        .replace(/\\sigma\b/g, "σ")
        .replace(/\\omega\b/g, "ω")
        .replace(/\\alpha\b/g, "α")
        .replace(/\\beta\b/g, "β")
        .replace(/\\lambda\b/g, "λ")
        .replace(/\\delta\b/g, "δ")
        .replace(/\s{2,}/g, " ")
        .trim();
    }

    function prdInlineHtml(text) {
      const raw = String(text == null ? "" : text);
      const codeTokens = [];
      let withPlaceholders = raw.replace(/`([^`\r\n]+)`/g, function (_m, inner) {
        const cidx = codeTokens.length;
        codeTokens.push('<code class="mono">' + escapeHtml(inner) + "</code>");
        return "\uE000CODE" + cidx + "\uE001";
      });
      withPlaceholders = withPlaceholders.replace(
        /(^|[^0-9A-Za-z$\\])\$([^\s$](?:[^$\r\n]{0,120}[^\s$\\])?)\$(?![0-9A-Za-z$])/g,
        function (full, pre, inner) {
          if (/^\d[\d\s,.]*[kKmMgGbB]?$/.test(inner)) return full;
          if (/^\d/.test(inner) && !/[\\^_=<>+*/×÷−-]/.test(inner)) return full;
          const cidx = codeTokens.length;
          codeTokens.push('<code class="mono">' + escapeHtml(_formatInlineLatexMath(inner)) + "</code>");
          return pre + "\uE000CODE" + cidx + "\uE001";
        }
      );
      withPlaceholders = withPlaceholders
        .replace(/\\\$/g, "$")
        .replace(/<->/g, "↔")
        .replace(/(^|[^<=-])->(?![>=])/g, "$1→")
        .replace(/\bL(\d{1,5})\s*-\s*L?(\d{1,5})\b/g, "L$1\u2013L$2");
      let esc = escapeHtml(withPlaceholders);
      esc = esc.replace(
        /(^|[^A-Za-z0-9_.*\/\\])\*\*([^\s*](?:[^*\n]*?[^\s*])?)\*\*(?![A-Za-z0-9_*\/])/g,
        "$1<strong>$2</strong>"
      );
      esc = esc.replace(
        /(^|[^A-Za-z0-9_.*\/\\])\*([^\s*](?:[^*\n]*?[^\s*])?)\*(?![A-Za-z0-9_*\/])/g,
        "$1<em>$2</em>"
      );
      return esc.replace(/\uE000CODE(\d+)\uE001/g, function (_m, i) {
        return codeTokens[Number(i)] || "";
      });
    }

    function corpusHref(filePath, lineStart) {
      const clean = String(filePath || "")
        .replace(/\\/g, "/")
        .replace(/^(?:\.\.\/)+/, "")
        .replace(/^\/+/, "");
      const parts = clean.split("/");
      const encoded = parts
        .filter(function (p) { return p.length > 0; })
        .map(function (p) {
          return encodeURIComponent(p).replace(/'/g, "%27");
        })
        .join("/");
      const prefix =
        encoded.indexOf("Compendium/") === 0 ||
        encoded.indexOf("Sources/") === 0 ||
        encoded.indexOf("Tomes/") === 0
          ? "../../"
          : "../../Compendium/";
      return prefix + encoded + (lineStart ? "#L" + lineStart : "");
    }

    function compendiumPdfHref(pageNo) {
      const base = "../../Compendium/Compendium.pdf";
      return pageNo != null && Number(pageNo) > 0 ? base + "#page=" + Number(pageNo) : base;
    }

    function memoirePdfHref(pageNo) {
      const base = "../../Compendium/Memoire.pdf";
      return pageNo != null && Number(pageNo) > 0 ? base + "#page=" + Number(pageNo) : base;
    }

    function _isMemoireToken(val) {
      if (val == null) return false;
      const s = String(val).trim();
      if (!s) return false;
      const low = s.toLowerCase();
      if (low === "memoire") return true;
      if (low.indexOf("memoire") !== -1) return true;
      if (
        low.indexOf("mem-") === 0 ||
        low.indexOf("m-") === 0 ||
        low.indexOf("fig-mem-") === 0 ||
        low.indexOf("thm_mem-") === 0 ||
        low.indexOf("rel_mem_") === 0 ||
        low.indexOf("mem_") === 0 ||
        low.indexOf("struct_file_m-") === 0
      ) {
        return true;
      }
      return false;
    }

    function isMemoireWork(objOrStr) {
      if (objOrStr == null) return false;
      if (typeof objOrStr === "string") {
        return _isMemoireToken(objOrStr);
      }
      if (typeof objOrStr !== "object") return false;
      if (objOrStr.ouvrage != null && String(objOrStr.ouvrage).trim() !== "") {
        return String(objOrStr.ouvrage).trim().toLowerCase() === "memoire";
      }
      if (objOrStr.ouvrage_origin != null && String(objOrStr.ouvrage_origin).trim() !== "") {
        return String(objOrStr.ouvrage_origin).trim().toLowerCase() === "memoire";
      }
      const fields = [
        objOrStr.file,
        objOrStr.pdf_file,
        objOrStr.md_file,
        objOrStr.compendium_md_file,
        objOrStr.source_file,
        objOrStr.rendered_path,
        objOrStr.unit_id,
        objOrStr.compendium_unit_id,
        objOrStr.unit_key,
        objOrStr.chapter_unit_id,
        objOrStr.unit,
        objOrStr.tome_id,
        objOrStr.section_id,
        objOrStr.part_id,
        objOrStr.schema_id,
        objOrStr.node_id,
        objOrStr.path_id,
        objOrStr.id
      ];
      for (let i = 0; i < fields.length; i++) {
        if (_isMemoireToken(fields[i])) return true;
      }
      return false;
    }

    function workPdfHref(ouvrageOrObj, pageNo) {
      const pg = pageNo != null
        ? pageNo
        : (ouvrageOrObj && typeof ouvrageOrObj === "object"
            ? (ouvrageOrObj.pdf_page || ouvrageOrObj.pdf_page_start || null)
            : null);
      return isMemoireWork(ouvrageOrObj) ? memoirePdfHref(pg) : compendiumPdfHref(pg);
    }

    function tomeAssetHref(relPath) {
      const clean = String(relPath || "")
        .replace(/\\/g, "/")
        .replace(/^(?:\.\.\/)+/, "")
        .replace(/^\/+/, "");
      const encoded = clean
        .split("/")
        .filter(function (p) { return p.length > 0; })
        .map(function (p) {
          return encodeURIComponent(p).replace(/'/g, "%27");
        })
        .join("/");
      return "../../" + encoded;
    }

    function compendiumAssetHref(relPath) {
      return tomeAssetHref(relPath);
    }

    function isSafeRelativeHref(url) {
      const s = String(url == null ? "" : url).trim();
      if (!s) return false;
      if (/[\u0000-\u001f\u007f\\]/.test(s)) return false;
      if (s.indexOf("//") === 0) return false;
      if (/^[a-zA-Z][a-zA-Z0-9+.-]*:/.test(s)) return false;
      return true;
    }

    function parseLocationHash(hashStr) {
      const raw = String(hashStr || "").replace(/^#/, "").trim();
      const res = {};
      if (!raw) return res;
      raw.split("&").forEach(function (pair) {
        if (!pair) return;
        const eq = pair.indexOf("=");
        const k = eq >= 0 ? pair.slice(0, eq) : pair;
        const v = eq >= 0 ? pair.slice(eq + 1) : "";
        try {
          res[decodeURIComponent(k)] = decodeURIComponent(v.replace(/\+/g, " "));
        } catch (_err) {
          res[k] = v;
        }
      });
      return res;
    }

    function buildLocationHash(st) {
      if (!st) return "";
      const parts = [];
      const v = st.activeView || "mindmap";
      parts.push("view=" + encodeURIComponent(v));
      if (v === "mindmap" || v === "synaptic") {
        if (st.selectedKind === "theme" && st.selectedId) {
          parts.push("node=" + encodeURIComponent(st.selectedId));
        }
        if (v === "synaptic" && st.syEgo && st.syEgo !== "all") {
          parts.push("ego=" + encodeURIComponent(st.syEgo));
        }
      } else if (v === "structure") {
        if (st.selectedKind === "structure" && st.selectedId) {
          parts.push("unit=" + encodeURIComponent(st.selectedId));
        }
      } else if (v === "concordance") {
        if (st.c4Tab) parts.push("tab=" + encodeURIComponent(st.c4Tab));
        if (st.c4Tab === "glossary_evidence" && st.c4GlossaryQuery) parts.push("q=" + encodeURIComponent(st.c4GlossaryQuery));
        if (st.c4Tab === "traceability" && st.c4TraceQuery) parts.push("q=" + encodeURIComponent(st.c4TraceQuery));
        if (st.c4Tab === "timeline" && st.c4TimelineQuery) parts.push("q=" + encodeURIComponent(st.c4TimelineQuery));
        if (st.c4Tab === "schemas_gallery" && st.c4SchemaQuery) parts.push("q=" + encodeURIComponent(st.c4SchemaQuery));
      }
      if (st.activeTourId) {
        parts.push("tour=" + encodeURIComponent(st.activeTourId));
        parts.push("step=" + encodeURIComponent(String(st.activeTourStep || 0)));
      }
      const workVal = (st.filters && st.filters.ouvrage) || st.work || "";
      if (workVal === "compendium" || workVal === "memoire") {
        parts.push("work=" + encodeURIComponent(workVal));
      }
      return "#" + parts.join("&");
    }

    function clearElement(el) {
      if (!el) return;
      if (typeof el.replaceChildren === "function") {
        el.replaceChildren();
        return;
      }
      if (Array.isArray(el.children)) {
        el.children.length = 0;
      }
      const emptyStr = "";
      if ("innerHTML" in el) {
        el.innerHTML = emptyStr;
      }
    }

    function createEl(tag, attrs, textOrChildren) {
      const el = document.createElement(tag);
      if (attrs && typeof attrs === "object") {
        Object.keys(attrs).forEach(function (k) {
          const v = attrs[k];
          if (v === null || v === undefined) return;
          if (k === "class" || k === "className") {
            const clsStr = String(v).trim();
            if (clsStr) {
              el.setAttribute("class", clsStr);
              if (el.classList && typeof el.classList.add === "function") {
                clsStr.split(/\s+/).forEach(function (c) { if (c) el.classList.add(c); });
              }
            }
          } else if (k === "dataset" && typeof v === "object") {
            Object.keys(v).forEach(function (dk) {
              if (v[dk] === null || v[dk] === undefined) return;
              const attrName = "data-" + dk.replace(/([A-Z])/g, "-$1").toLowerCase();
              el.setAttribute(attrName, String(v[dk]));
            });
          } else if (k === "style" && typeof v === "object") {
            if (el.style) {
              Object.keys(v).forEach(function (sk) {
                if (v[sk] !== null && v[sk] !== undefined) el.style[sk] = v[sk];
              });
            }
          } else if (k === "textContent") {
            el.textContent = String(v);
          } else if (k === "id") {
            el.id = String(v);
            el.setAttribute("id", String(v));
          } else if (k === "value") {
            el.value = String(v);
            el.setAttribute("value", String(v));
          } else if (k === "disabled" || k === "checked" || k === "selected" || k === "open" || k === "hidden") {
            el[k] = Boolean(v);
            if (v) el.setAttribute(k, "");
          } else if (typeof v === "boolean") {
            if (k.indexOf("aria-") === 0) {
              el.setAttribute(k, v ? "true" : "false");
            } else if (v) {
              el.setAttribute(k, "");
            }
          } else {
            el.setAttribute(k, String(v));
          }
        });
      }
      if (textOrChildren !== null && textOrChildren !== undefined) {
        if (typeof textOrChildren === "string" || typeof textOrChildren === "number") {
          el.textContent = String(textOrChildren);
        } else if (Array.isArray(textOrChildren)) {
          textOrChildren.forEach(function (child) {
            if (child === null || child === undefined || child === false) return;
            if (typeof child === "string" || typeof child === "number") {
              if (typeof document.createTextNode === "function") {
                el.appendChild(document.createTextNode(String(child)));
              } else {
                el.textContent = (el.textContent || "") + String(child);
              }
            } else {
              el.appendChild(child);
            }
          });
        } else {
          el.appendChild(textOrChildren);
        }
      }
      return el;
    }

    function createSvgEl(tag, attrs, text) {
      const el = document.createElementNS(SVG_NS, tag);
      if (attrs && typeof attrs === "object") {
        Object.keys(attrs).forEach(function (k) {
          const v = attrs[k];
          if (v === null || v === undefined || v === false) return;
          if (k === "class" || k === "className") {
            const clsStr = String(v).trim();
            if (clsStr) {
              el.setAttribute("class", clsStr);
              if (el.classList && typeof el.classList.add === "function") {
                clsStr.split(/\s+/).forEach(function (c) { if (c) el.classList.add(c); });
              }
            }
          } else if (k === "dataset" && typeof v === "object") {
            Object.keys(v).forEach(function (dk) {
              if (v[dk] === null || v[dk] === undefined) return;
              const attrName = "data-" + dk.replace(/([A-Z])/g, "-$1").toLowerCase();
              el.setAttribute(attrName, String(v[dk]));
            });
          } else if (k === "style" && typeof v === "object") {
            if (el.style) {
              Object.keys(v).forEach(function (sk) {
                if (v[sk] !== null && v[sk] !== undefined) el.style[sk] = v[sk];
              });
            }
          } else {
            el.setAttribute(k, v === true ? "" : String(v));
          }
        });
      }
      if (text !== null && text !== undefined) {
        el.textContent = String(text);
      }
      return el;
    }

    function groupByCompat(items, keyFn) {
      const list = Array.isArray(items) ? items : [];
      if (typeof Object.groupBy === "function") {
        return Object.groupBy(list, keyFn);
      }
      const out = Object.create(null);
      for (let i = 0; i < list.length; i++) {
        const key = String(keyFn(list[i], i));
        if (!out[key]) out[key] = [];
        out[key].push(list[i]);
      }
      return out;
    }

    function isImeComposing(ev) {
      return Boolean(ev && (ev.isComposing || ev.keyCode === 229));
    }

    function yieldToMain() {
      if (typeof scheduler !== "undefined" && scheduler && typeof scheduler.yield === "function") {
        return scheduler.yield();
      }
      if (typeof Promise !== "undefined") {
        return new Promise(function (resolve) {
          if (typeof setTimeout === "function") setTimeout(resolve, 0);
          else resolve();
        });
      }
      return null;
    }
