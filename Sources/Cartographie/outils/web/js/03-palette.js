    // =========================================================================
    // 3. Palettes dynamiques Black Dark Rouge cerise foncé / Mode clair / Print
    // =========================================================================
    const DOMAIN_PALETTE_DARK = Object.freeze({
      D01: "#60A5FA",
      D02: "#38BDF8",
      D03: "#2DD4BF",
      D04: "#34D399",
      D05: "#84CC16",
      D06: "#FBBF24",
      D07: "#FF6B6B",
      D08: "#FB923C",
      D09: "#A78BFA",
      D10: "#E879F9",
      D11: "#818CF8",
      D12: "#94A3B8"
    });

    const DOMAIN_PALETTE_LIGHT = Object.freeze({
      D01: "#2563EB",
      D02: "#0284C7",
      D03: "#0D9488",
      D04: "#059669",
      D05: "#16A34A",
      D06: "#D97706",
      D07: "#DC2626",
      D08: "#EA580C",
      D09: "#7C3AED",
      D10: "#DB2777",
      D11: "#4F46E5",
      D12: "#64748B"
    });

    const REL_PALETTE_DARK = Object.freeze({
      attenuation_risque: "#34D399",
      dependance_technique: "#60A5FA",
      operationnalisation: "#2DD4BF",
      encadrement_normatif: "#A78BFA",
      concordance_inter_tomes: "#94A3B8",
      tension_arbitrage: "#FB7185",
      amplification_synergie: "#FB923C",
      projection_temporelle: "#FBBF24"
    });

    const REL_PALETTE_LIGHT = Object.freeze({
      attenuation_risque: "#16A34A",
      dependance_technique: "#2563EB",
      operationnalisation: "#0D9488",
      encadrement_normatif: "#7C3AED",
      concordance_inter_tomes: "#64748B",
      tension_arbitrage: "#DC2626",
      amplification_synergie: "#EA580C",
      projection_temporelle: "#D97706"
    });

    const STRUCT_PALETTE_DARK = Object.freeze({
      root: "#D6284F",
      work_compendium: "#38BDF8",
      work_memoire: "#D6284F",
      section: "#2DD4BF",
      part: "#34D399",
      chapter: "#818CF8",
      annex: "#FBBF24",
      liminaire: "#FF7597",
      other: "#94A3B8"
    });

    const STRUCT_PALETTE_LIGHT = Object.freeze({
      root: "#8F0F2B",
      work_compendium: "#0284C7",
      work_memoire: "#8F0F2B",
      section: "#0D9488",
      part: "#059669",
      chapter: "#4F46E5",
      annex: "#D97706",
      liminaire: "#B01638",
      other: "#64748B"
    });

    function getActiveTheme() {
      if (typeof document !== "undefined" && document.documentElement && typeof document.documentElement.getAttribute === "function") {
        const attr = document.documentElement.getAttribute("data-theme");
        if (attr === "light") return "light";
        if (attr === "dark") return "dark";
        if (attr === "auto") {
          if (typeof window !== "undefined" && typeof window.matchMedia === "function") {
            try {
              if (window.matchMedia("(prefers-color-scheme: light)").matches) return "light";
            } catch (_err) {}
          }
          return "dark";
        }
      }
      return "dark";
    }

    function _resolveTheme(themeOverride) {
      if (themeOverride === "light" || themeOverride === "dark") return themeOverride;
      return getActiveTheme();
    }

    function _rgbToHex(r, g, b) {
      const toHex = function (v) {
        const clamped = Math.max(0, Math.min(255, Math.round(v)));
        return (clamped < 16 ? "0" : "") + clamped.toString(16).toUpperCase();
      };
      return "#" + toHex(r) + toHex(g) + toHex(b);
    }

    function _mixRgb(c1, c2, t) {
      return [
        c1[0] + (c2[0] - c1[0]) * t,
        c1[1] + (c2[1] - c1[1]) * t,
        c1[2] + (c2[2] - c1[2]) * t
      ];
    }

    function _relativeLuminance(rgb) {
      const lin = function (c) {
        const s = c / 255;
        return s <= 0.03928 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4);
      };
      return 0.2126 * lin(rgb[0]) + 0.7152 * lin(rgb[1]) + 0.0722 * lin(rgb[2]);
    }

    function getDomainColor(domainId, themeOverride) {
      const theme = _resolveTheme(themeOverride);
      const pal = theme === "light" ? DOMAIN_PALETTE_LIGHT : DOMAIN_PALETTE_DARK;
      if (domainId && pal[domainId]) return pal[domainId];
      return theme === "light" ? "#64748B" : "#94A3B8";
    }

    function getNodeColor(node, idx, themeOverride) {
      const theme = _resolveTheme(themeOverride);
      if (node && (node.node_kind === "root" || node.depth === 0)) {
        return theme === "light" ? "#8F0F2B" : "#D6284F";
      }
      const domId = node ? node.domain_id : null;
      if (domId) return getDomainColor(domId, theme);
      if (idx && idx.domainById && domId && idx.domainById[domId] && idx.domainById[domId].color) {
        return idx.domainById[domId].color;
      }
      return getDomainColor(null, theme);
    }

    function getRelColor(relType, themeOverride) {
      const theme = _resolveTheme(themeOverride);
      const pal = theme === "light" ? REL_PALETTE_LIGHT : REL_PALETTE_DARK;
      if (relType && pal[relType]) return pal[relType];
      return theme === "light" ? "#64748B" : "#94A3B8";
    }

    function getHeatmapCellColors(ratio, themeOverride) {
      const theme = _resolveTheme(themeOverride);
      const t = Math.max(0, Math.min(1, Number(ratio) || 0));

      if (t <= 0) {
        return theme === "light"
          ? { bg: "#F4EAEE", fg: "#5C4350" }
          : { bg: "#140E16", fg: "#9A8995" };
      }

      if (theme === "light") {
        // Rampe cerise clair #FCE7ED -> rubis profond #8F0F2B (contraste WCAG AA >= 4.5:1 garanti)
        const rawRgb = _mixRgb([252, 231, 237], [143, 15, 43], t);
        const rgb = [Math.round(rawRgb[0]), Math.round(rawRgb[1]), Math.round(rawRgb[2])];
        const lum = _relativeLuminance(rgb);
        const crWhite = 1.05 / (lum + 0.05);
        const crBlack = (lum + 0.05) / 0.05;
        return {
          bg: _rgbToHex(rgb[0], rgb[1], rgb[2]),
          fg: crWhite >= crBlack ? "#FFFFFF" : "#000000"
        };
      }

      // Rampe Black Dark : cerise profond #2A0A14 -> #8F0F2B -> rubis lumineux #D6284F
      const rgbDark = t <= 0.55
        ? _mixRgb([42, 10, 20], [143, 15, 43], t / 0.55)
        : _mixRgb([143, 15, 43], [214, 40, 79], (t - 0.55) / 0.45);
      const lumDark = _relativeLuminance(rgbDark);
      return {
        bg: _rgbToHex(rgbDark[0], rgbDark[1], rgbDark[2]),
        fg: lumDark > 0.10 ? "#FFFFFF" : "#F5EFF3"
      };
    }

    function getStructNodeColor(kind, themeOverride) {
      const theme = _resolveTheme(themeOverride);
      const pal = theme === "light" ? STRUCT_PALETTE_LIGHT : STRUCT_PALETTE_DARK;
      if (kind && pal[kind]) return pal[kind];
      return pal.other;
    }
