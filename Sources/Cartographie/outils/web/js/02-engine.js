    // =========================================================================
    // 2. Indexation & algorithmes purs (sans document/window, testables Node.js)
    // =========================================================================
    function buildIndexes(rawData) {
      const data = rawData || {};
      const schema = data.schema || {};
      const domains = Array.isArray(data.domains) ? data.domains : (schema.domains || []);
      const relationTypes = Array.isArray(data.relation_types) ? data.relation_types : (schema.relation_types || []);
      const nodes = Array.isArray(data.nodes) ? data.nodes : [];
      const relations = Array.isArray(data.relations) ? data.relations : [];
      const structure = data.structure || { files: [] };
      const chapters = Array.isArray(data.chapters) ? data.chapters : [];
      const pivots = data.pivots || {};

      const domainById = Object.create(null);
      domains.forEach(function (d) { domainById[d.domain_id] = d; });

      const relTypeById = Object.create(null);
      relationTypes.forEach(function (rt) { relTypeById[rt.type_id] = rt; });

      const nodeById = Object.create(null);
      const nodeBySlug = Object.create(null);
      const childrenByParent = Object.create(null);
      nodes.forEach(function (n) {
        nodeById[n.node_id] = n;
        if (n.canonical_slug) nodeBySlug[n.canonical_slug] = n;
      });
      nodes.forEach(function (n) {
        const validKids = [];
        (Array.isArray(n.children_ids) ? n.children_ids : []).forEach(function (cid) {
          if (nodeById[cid] && validKids.indexOf(cid) === -1) validKids.push(cid);
        });
        childrenByParent[n.node_id] = validKids;
      });
      // Assurer childrenByParent même si children_ids n'était pas renseigné
      nodes.forEach(function (n) {
        if (n.parent_id && nodeById[n.parent_id]) {
          const arr = childrenByParent[n.parent_id];
          if (arr.indexOf(n.node_id) === -1) arr.push(n.node_id);
        }
      });

      const rootNode = nodes.find(function (n) { return n.depth === 0 || n.node_kind === "root"; }) || nodes[0] || null;

      // Comptage récursif des descendants
      const descendantCount = Object.create(null);
      function countDesc(nid) {
        if (descendantCount[nid] != null) return descendantCount[nid];
        const kids = childrenByParent[nid] || [];
        let sum = kids.length;
        for (let i = 0; i < kids.length; i++) {
          sum += countDesc(kids[i]);
        }
        descendantCount[nid] = sum;
        return sum;
      }
      nodes.forEach(function (n) { countDesc(n.node_id); });

      // Adjacence des relations
      const outRelations = Object.create(null);
      const inRelations = Object.create(null);
      const relationById = Object.create(null);
      const validRelations = [];
      relations.forEach(function (r) {
        if (!nodeById[r.source] || !nodeById[r.target] || r.source === r.target) return;
        validRelations.push(r);
        if (r.relation_id) relationById[r.relation_id] = r;
        if (!outRelations[r.source]) outRelations[r.source] = [];
        if (!inRelations[r.target]) inRelations[r.target] = [];
        outRelations[r.source].push(r);
        inRelations[r.target].push(r);
      });

      // Index structurel H1..H6 + liaison chapitres -> nœuds thématiques
      const structUnitById = Object.create(null);
      const structParentById = Object.create(null);
      const structUnitByCompendiumUnitId = Object.create(null);
      const structFlat = [];
      const chapterByUnitId = Object.create(null);
      const chapterByCompendiumUnitId = Object.create(null);
      chapters.forEach(function (c) {
        if (c.unit_id) chapterByUnitId[c.unit_id] = c;
        if (c.compendium_unit_id) chapterByCompendiumUnitId[c.compendium_unit_id] = c;
        if (c.unit_key && !chapterByCompendiumUnitId[c.unit_key]) chapterByCompendiumUnitId[c.unit_key] = c;
      });

      const structFiles = Array.isArray(structure.files) ? structure.files : [];
      const sectionsCompendium = structFiles.filter(function (f) { return !isMemoireWork(f); });
      const sectionsMemoire = structFiles.filter(function (f) { return isMemoireWork(f); });
      const hasMemoireSections = sectionsMemoire.length > 0;
      if (hasMemoireSections) {
        structParentById["STRUCT_WORK_COMPENDIUM"] = "STRUCT_ROOT";
        structParentById["STRUCT_WORK_MEMOIRE"] = "STRUCT_ROOT";
      }

      function walkStruct(unit, parentId, fileMeta) {
        const unitOuv = unit.ouvrage || fileMeta.ouvrage || (isMemoireWork(unit) || isMemoireWork(fileMeta) ? "memoire" : "compendium");
        const entry = Object.assign({}, unit, {
          file: unit.file || fileMeta.file,
          filename: fileMeta.filename,
          tome_id: unit.tome_id || fileMeta.tome_id,
          section_id: unit.section_id || fileMeta.section_id || unit.tome_id || fileMeta.tome_id,
          ouvrage: unitOuv,
          parent_id: parentId
        });
        structUnitById[unit.unit_id] = entry;
        structParentById[unit.unit_id] = parentId;
        if (entry.compendium_unit_id && !structUnitByCompendiumUnitId[entry.compendium_unit_id]) {
          structUnitByCompendiumUnitId[entry.compendium_unit_id] = entry;
        }
        if (entry.unit_key && !structUnitByCompendiumUnitId[entry.unit_key]) {
          structUnitByCompendiumUnitId[entry.unit_key] = entry;
        }
        structFlat.push(entry);
        const kids = Array.isArray(unit.children) ? unit.children : [];
        for (let i = 0; i < kids.length; i++) {
          walkStruct(kids[i], unit.unit_id, fileMeta);
        }
      }

      structFiles.forEach(function (f) {
        const sid = f.section_id || f.tome_id;
        const fileNodeId = "STRUCT_FILE_" + sid;
        const workParent = hasMemoireSections
          ? (isMemoireWork(f) ? "STRUCT_WORK_MEMOIRE" : "STRUCT_WORK_COMPENDIUM")
          : "STRUCT_ROOT";
        structParentById[fileNodeId] = workParent;
        const roots = Array.isArray(f.tree) ? f.tree : [];
        roots.forEach(function (u) {
          walkStruct(u, fileNodeId, f);
        });
      });

      // Association bidirectionnelle unité structurelle -> nœuds thématiques
      const themesByStructUnit = Object.create(null);
      function addThemeLink(uid, nodeId) {
        if (!uid || !nodeId) return;
        if (!themesByStructUnit[uid]) themesByStructUnit[uid] = [];
        if (themesByStructUnit[uid].indexOf(nodeId) === -1) {
          themesByStructUnit[uid].push(nodeId);
        }
      }
      nodes.forEach(function (n) {
        if (Array.isArray(n.chapter_unit_ids)) {
          n.chapter_unit_ids.forEach(function (uid) { addThemeLink(uid, n.node_id); });
        }
        if (Array.isArray(n.occurrences)) {
          n.occurrences.forEach(function (occ) {
            if (occ.unit_id) addThemeLink(occ.unit_id, n.node_id);
          });
        }
      });

      // Correspondance complémentaire par plage de lignes (Object.groupBy via groupByCompat)
      const structByFile = groupByCompat(structFlat, function (u) { return u.tome_id; });
      nodes.forEach(function (n) {
        if (n.node_kind !== "theme" || !Array.isArray(n.occurrences)) return;
        n.occurrences.forEach(function (occ) {
          const units = structByFile[occ.tome_id] || [];
          let best = null;
          for (let i = 0; i < units.length; i++) {
            const u = units[i];
            if (u.line_start <= occ.line_start && u.line_end >= occ.line_start) {
              if (!best || u.level >= best.level) best = u;
            }
          }
          if (best) addThemeLink(best.unit_id, n.node_id);
        });
      });

      // Index de recherche pré-normalisé (Compendium + Mémoire)
      const searchDocs = [];
      nodes.forEach(function (n) {
        const nodeIsMem = isMemoireWork(n);
        const nodeOuv = nodeIsMem ? "memoire" : "compendium";
        const hay = [
          n.title,
          n.canonical_slug,
          n.summary,
          n.domain_id,
          n.subdomain,
          n.family,
          n.ouvrage_origin || "",
          (n.ouvrages_present || []).join(" "),
          (n.tags || []).join(" "),
          (n.identifiers || []).join(" ")
        ].join(" ");
        const nodeSecs = (Array.isArray(n.parts_present) && n.parts_present.length)
          ? n.parts_present
          : (n.tomes_present || []);
        searchDocs.push({
          kind: "theme",
          id: n.node_id,
          ouvrage: nodeOuv,
          title: n.title,
          subtitle: (n.domain_id || "") + " · " + (n.node_kind || "") + " · " + (nodeSecs.join(", ") || (nodeIsMem ? "Mémoire" : "Compendium")),
          domain_id: n.domain_id,
          norm: normalizeText(hay)
        });
      });
      structFlat.forEach(function (u) {
        const uIsMem = isMemoireWork(u);
        const hay = [
          u.title,
          u.tome_id,
          u.section_id || "",
          u.compendium_unit_id || "",
          u.part_title,
          u.ouvrage || "",
          (u.identifiers || []).join(" ")
        ].join(" ");
        searchDocs.push({
          kind: "structure",
          id: u.unit_id,
          ouvrage: uIsMem ? "memoire" : "compendium",
          title: u.title,
          subtitle: u.tome_id + " · H" + u.level + " · L" + u.line_start + "–L" + u.line_end + (u.pdf_page_start ? " · p. " + u.pdf_page_start : ""),
          tome_id: u.tome_id,
          norm: normalizeText(hay)
        });
      });

      // Index glossaire unifié (Compendium 79 + Mémoire 335 = 414, avec fallback propre si ancien JSON)
      const glossPivot = pivots.glossaire_pivot || {};
      const glossaryCompendium = Array.isArray(glossPivot.glossaire_compendium_56)
        ? glossPivot.glossaire_compendium_56
        : (Array.isArray(glossPivot.vedettes_t8) ? glossPivot.vedettes_t8 : []);
      const glossaryMemoire = Array.isArray(glossPivot.glossaire_memoire)
        ? glossPivot.glossaire_memoire
        : [];
      const glossaryTerms = (Array.isArray(glossPivot.glossaire_unifie) && glossPivot.glossaire_unifie.length > 0)
        ? glossPivot.glossaire_unifie
        : glossaryCompendium.concat(glossaryMemoire);
      const glossaryByFr = Object.create(null);
      glossaryCompendium.forEach(function (gt) {
        const gfr = gt.fr || "";
        if (gfr) glossaryByFr[normalizeText(gfr)] = gt;
      });
      glossaryTerms.forEach(function (gt) {
        const gIsMem = isMemoireWork(gt);
        const gfr = gt.fr || gt.sigle || gt.symbol || gt.term || "";
        const gen = gt.en || gt.expansion_en || "";
        const gdef = gt.definition || gt.expansion_fr || gt.meaning || "";
        const keyNorm = gfr ? normalizeText(gfr) : "";
        if (keyNorm && !glossaryByFr[keyNorm]) glossaryByFr[keyNorm] = gt;
        const hayG = [
          gfr,
          gen,
          gt.sigle || "",
          gt.expansion_fr || "",
          gt.expansion_en || "",
          gdef,
          gt.domain || "",
          gt.entry_kind || "",
          gt.chapitre_proprietaire || "",
          gt.source_l_plus_id || "",
          gIsMem ? "memoire" : "compendium"
        ].join(" ");
        const gLine = gt.md_line || gt.compendium_md_line || 1;
        const gSubOrigin = gIsMem ? "Glossaire Mémoire" : "Glossaire Compendium";
        const gSubExtra = gIsMem
          ? (gt.entry_kind || gt.domain || "Mémoire")
          : (gt.source_l_plus_id || "L+");
        searchDocs.push({
          kind: "glossary",
          id: gfr,
          ouvrage: gIsMem ? "memoire" : "compendium",
          chapter_id: gt.chapitre_proprietaire || "",
          line_start: gLine,
          pdf_page: gt.pdf_page || null,
          title: gfr + (gen ? " (" + gen + ")" : ""),
          subtitle: gSubOrigin +
            (gt.chapitre_proprietaire ? " · " + gt.chapitre_proprietaire : "") +
            (gt.pdf_page ? " · p. " + gt.pdf_page : "") +
            (gSubExtra ? " · " + gSubExtra : ""),
          norm: normalizeText(hayG)
        });
      });

      // Index des schémas & figures (140 Compendium + 30 Mémoire = 170)
      const schemasList = Array.isArray(data.schemas) ? data.schemas : [];
      const schemasCompendium = schemasList.filter(function (sc) { return !isMemoireWork(sc); });
      const schemasMemoire = schemasList.filter(function (sc) { return isMemoireWork(sc); });
      const schemaById = Object.create(null);
      const schemasByUnit = Object.create(null);
      const schemasBySlug = Object.create(null);
      schemasList.forEach(function (sc) {
        const scIsMem = isMemoireWork(sc);
        schemaById[sc.schema_id] = sc;
        const scUnit = sc.unit || sc.chapter_unit_id || "";
        if (scUnit) {
          if (!schemasByUnit[scUnit]) schemasByUnit[scUnit] = [];
          if (schemasByUnit[scUnit].indexOf(sc.schema_id) === -1) schemasByUnit[scUnit].push(sc.schema_id);
        }
        if (sc.chapter_unit_id && sc.chapter_unit_id !== scUnit) {
          if (!schemasByUnit[sc.chapter_unit_id]) schemasByUnit[sc.chapter_unit_id] = [];
          if (schemasByUnit[sc.chapter_unit_id].indexOf(sc.schema_id) === -1) schemasByUnit[sc.chapter_unit_id].push(sc.schema_id);
        }
        (sc.themes_vulgarized || []).forEach(function (sl) {
          if (!schemasBySlug[sl]) schemasBySlug[sl] = [];
          if (schemasBySlug[sl].indexOf(sc.schema_id) === -1) schemasBySlug[sl].push(sc.schema_id);
        });
        const hayS = [
          sc.schema_id,
          sc.original_id || "",
          sc.label || "",
          sc.title,
          sc.notation || sc.kind || sc.engine || "",
          scUnit,
          sc.section_id || "",
          sc.domain_id || "",
          sc.pedagogical_objective || "",
          scIsMem ? "memoire" : "compendium",
          (sc.themes_vulgarized || []).join(" "),
          (sc.target_audiences || []).join(" ")
        ].join(" ");
        searchDocs.push({
          kind: "schema",
          id: sc.schema_id,
          ouvrage: scIsMem ? "memoire" : "compendium",
          unit: scUnit,
          pdf_page: sc.pdf_page || null,
          title: sc.schema_id + " · " + sc.title,
          subtitle: (scIsMem ? "Figure Mémoire " : "Schéma ") + (sc.notation || sc.kind || sc.engine || "") +
            (scUnit ? " · " + scUnit : "") +
            (sc.pdf_page ? " · p. " + sc.pdf_page : ""),
          norm: normalizeText(hayS)
        });
      });

      // Index matrice de traçabilité (237 Compendium + 28 Mémoire = 265) et chronologie
      const traceMatrix = Array.isArray(pivots.traceability_matrix) ? pivots.traceability_matrix : [];
      const traceById = Object.create(null);
      traceMatrix.forEach(function (m) {
        if (!m || !m.id) return;
        const mIsMem = isMemoireWork(m);
        traceById[m.id] = m;
        const hayM = [
          m.id,
          m.family,
          m.title,
          m.module,
          m.anchor,
          m.compendium_unit_id,
          mIsMem ? "memoire" : "compendium"
        ].join(" ");
        searchDocs.push({
          kind: "traceability",
          id: m.id,
          ouvrage: mIsMem ? "memoire" : "compendium",
          pdf_page: m.pdf_page || null,
          title: m.id + (m.title ? " · " + truncate(m.title, 62) : ""),
          subtitle: "Matrice · " + (m.family || "") +
            (m.compendium_unit_id ? " · " + m.compendium_unit_id : "") +
            (m.pdf_page ? " · p. " + m.pdf_page : ""),
          norm: normalizeText(hayM)
        });
      });

      const timelineItems = Array.isArray(pivots.timeline) ? pivots.timeline : [];
      timelineItems.forEach(function (ev, tlIdx) {
        const tlIsMem = isMemoireWork(ev);
        const hayT = [
          ev.date,
          ev.cadre,
          ev.impact,
          (ev.tomes || []).join(" "),
          ev.source_group,
          tlIsMem ? "memoire" : "compendium"
        ].join(" ");
        searchDocs.push({
          kind: "timeline",
          id: ev.cadre || String(tlIdx),
          ouvrage: tlIsMem ? "memoire" : "compendium",
          query: ev.date || ev.cadre || "",
          pdf_page: ev.pdf_page || null,
          title: (ev.date || "") + " — " + truncate(ev.cadre || "", 58),
          subtitle: "Jalon · " + truncate(ev.impact || "", 62) +
            (ev.pdf_page ? " · p. " + ev.pdf_page : ""),
          norm: normalizeText(hayT)
        });
      });

      // Index des relations (616 Compendium + 24 passerelles Mémoire = 640)
      validRelations.forEach(function (r) {
        const relOuvs = Array.isArray(r.ouvrages) ? r.ouvrages : [];
        const rIsMem = Boolean(
          relOuvs.indexOf("memoire") !== -1 ||
          isMemoireWork(r) ||
          isMemoireWork(r.source) ||
          isMemoireWork(r.target)
        );
        const srcN = nodeById[r.source];
        const tgtN = nodeById[r.target];
        const rtObj = relTypeById[r.type] || { label: r.type };
        const hayR = [
          r.relation_id || "",
          r.type || "",
          rtObj.label || "",
          r.label || "",
          r.justification || "",
          srcN ? srcN.title : r.source,
          tgtN ? tgtN.title : r.target,
          (r.parts || r.tomes || []).join(" "),
          rIsMem ? "memoire" : "compendium"
        ].join(" ");
        searchDocs.push({
          kind: "relation",
          id: r.relation_id || (r.source + "->" + r.target),
          ouvrage: rIsMem ? "memoire" : "compendium",
          title: (r.relation_id ? r.relation_id + " · " : "") + truncate(r.label || rtObj.label || "", 58),
          subtitle: "Relation · " + (rtObj.label || r.type) + " · " +
            truncate((srcN ? srcN.title : r.source) + " → " + (tgtN ? tgtN.title : r.target), 64),
          norm: normalizeText(hayR)
        });
      });

      const memoireEvidence = pivots.memoire_evidence || null;

      const readingPaths = Array.isArray(data.reading_paths) ? data.reading_paths : [];
      const readingPathById = Object.create(null);
      readingPaths.forEach(function (rp) {
        if (rp && rp.path_id) readingPathById[rp.path_id] = rp;
      });

      // Valeurs de facettes uniques (hors nœud racine depth === 0, horizons normalisés)
      const facetAutonomy = new Set();
      const facetRoles = new Set();
      const facetHorizons = new Set();
      nodes.forEach(function (n) {
        if (n.depth === 0) return;
        (n.autonomy_levels || []).forEach(function (a) { facetAutonomy.add(a); });
        (n.roles || []).forEach(function (r) { facetRoles.add(r); });
        if (n.horizon) {
          const nh = normalizeHorizon(n.horizon);
          if (nh) facetHorizons.add(nh);
        }
        (n.horizons || []).forEach(function (h) {
          const nh = normalizeHorizon(h);
          if (nh) facetHorizons.add(nh);
        });
      });

      return {
        data: data,
        schema: schema,
        domains: domains,
        domainById: domainById,
        relationTypes: relationTypes,
        relTypeById: relTypeById,
        nodes: nodes,
        nodeById: nodeById,
        nodeBySlug: nodeBySlug,
        childrenByParent: childrenByParent,
        descendantCount: descendantCount,
        rootNode: rootNode,
        relations: validRelations,
        relationById: relationById,
        outRelations: outRelations,
        inRelations: inRelations,
        structFiles: structFiles,
        sectionsCompendium: sectionsCompendium,
        sectionsMemoire: sectionsMemoire,
        structUnitById: structUnitById,
        structParentById: structParentById,
        structUnitByCompendiumUnitId: structUnitByCompendiumUnitId,
        structFlat: structFlat,
        chapterByUnitId: chapterByUnitId,
        chapterByCompendiumUnitId: chapterByCompendiumUnitId,
        themesByStructUnit: themesByStructUnit,
        searchDocs: searchDocs,
        glossaryCompendium: glossaryCompendium,
        glossaryMemoire: glossaryMemoire,
        glossaryTerms: glossaryTerms,
        glossaryByFr: glossaryByFr,
        schemas: schemasList,
        schemasCompendium: schemasCompendium,
        schemasMemoire: schemasMemoire,
        schemaById: schemaById,
        schemasByUnit: schemasByUnit,
        schemasBySlug: schemasBySlug,
        memoireEvidence: memoireEvidence,
        traceMatrix: traceMatrix,
        traceById: traceById,
        readingPaths: readingPaths,
        readingPathById: readingPathById,
        pivots: pivots,
        facets: {
          autonomy: Array.from(facetAutonomy).sort(),
          roles: Array.from(facetRoles).sort(),
          horizons: Array.from(facetHorizons).sort()
        }
      };
    }

    function searchCorpus(indexes, query, limit) {
      const q = normalizeText(query).trim();
      if (!q) return [];
      const terms = q.split(/\s+/).filter(Boolean);
      const maxRes = limit || 30;
      const scored = [];
      const docs = indexes.searchDocs;
      for (let i = 0; i < docs.length; i++) {
        const doc = docs[i];
        let ok = true;
        for (let j = 0; j < terms.length; j++) {
          if (doc.norm.indexOf(terms[j]) === -1) {
            ok = false;
            break;
          }
        }
        if (!ok) continue;
        const titleNorm = normalizeText(doc.title);
        const idNorm = normalizeText(doc.id);
        let score = doc.kind === "theme" ? 20
          : (doc.kind === "glossary" ? 19
          : (doc.kind === "schema" ? 18
          : (doc.kind === "traceability" ? 15
          : (doc.kind === "timeline" ? 12
          : (doc.kind === "relation" ? 8 : 5)))));
        if (idNorm === q) score += 60;
        if (titleNorm.indexOf(q) !== -1) score += 40;
        if (titleNorm.indexOf(terms[0]) === 0) score += 15;
        scored.push({ doc: doc, score: score });
      }
      scored.sort(function (a, b) { return b.score - a.score; });
      return scored.slice(0, maxRes).map(function (x) { return x.doc; });
    }

    function isAnyFilterActive(filters) {
      const f = filters || {};
      return Boolean(
        f.ouvrage ||
        f.tome ||
        f.section ||
        f.domain ||
        f.autonomy ||
        f.role ||
        f.horizon ||
        f.relationType
      );
    }

    function _nodeMatchesOuvrage(n, ouvFilter) {
      if (!ouvFilter) return true;
      const target = String(ouvFilter).toLowerCase();
      if (Array.isArray(n.ouvrages_present) && n.ouvrages_present.length > 0) {
        if (n.ouvrages_present.indexOf(target) !== -1) return true;
      }
      if (n.ouvrage_origin && String(n.ouvrage_origin).toLowerCase() === target) {
        return true;
      }
      if (n.ouvrage && String(n.ouvrage).toLowerCase() === target) {
        return true;
      }
      if (Array.isArray(n.occurrences) && n.occurrences.length > 0) {
        for (let i = 0; i < n.occurrences.length; i++) {
          const occIsMem = isMemoireWork(n.occurrences[i]);
          if ((target === "memoire" && occIsMem) || (target === "compendium" && !occIsMem)) {
            return true;
          }
        }
      }
      if (target === "memoire") {
        return isMemoireWork(n);
      }
      if (target === "compendium") {
        const hasOuvMeta = Boolean(
          (Array.isArray(n.ouvrages_present) && n.ouvrages_present.length > 0) ||
          n.ouvrage_origin ||
          n.ouvrage ||
          (Array.isArray(n.occurrences) && n.occurrences.length > 0)
        );
        if (!hasOuvMeta && !isMemoireWork(n)) return true;
      }
      return false;
    }

    function filterNodesAndRelations(indexes, filters) {
      const f = filters || {};
      const ouvFilter = (f.ouvrage === "compendium" || f.ouvrage === "memoire") ? f.ouvrage : "";
      const secFilter = f.section || f.tome || "";
      const hasOtherNodeFilter = Boolean(secFilter || f.domain || f.autonomy || f.role || f.horizon);
      const hasNodeFilter = Boolean(ouvFilter || hasOtherNodeFilter);
      let matchingNodeIds = new Set();

      indexes.nodes.forEach(function (n) {
        if (n.depth === 0) return;
        if (ouvFilter && !_nodeMatchesOuvrage(n, ouvFilter)) return;
        if (f.domain && n.domain_id !== f.domain) return;
        if (secFilter) {
          const nodeParts = (Array.isArray(n.parts_present) && n.parts_present.length)
            ? n.parts_present
            : (n.tomes_present || []);
          if (nodeParts.indexOf(secFilter) === -1) return;
        }
        if (f.autonomy && (!n.autonomy_levels || n.autonomy_levels.indexOf(f.autonomy) === -1)) return;
        if (f.role && (!n.roles || n.roles.indexOf(f.role) === -1)) return;
        if (f.horizon) {
          const targetHor = normalizeHorizon(f.horizon);
          const hs = (n.horizons || []).concat(n.horizon ? [n.horizon] : []).map(normalizeHorizon);
          if (hs.indexOf(targetHor) === -1) return;
        }
        matchingNodeIds.add(n.node_id);
      });

      const filteredRelations = indexes.relations.filter(function (r) {
        if (f.relationType && r.type !== f.relationType) return false;
        if (secFilter) {
          const relParts = (Array.isArray(r.parts) && r.parts.length) ? r.parts : (r.tomes || []);
          if (relParts.length > 0 && relParts.indexOf(secFilter) === -1) return false;
        }
        if (hasNodeFilter) {
          const bothActive = matchingNodeIds.has(r.source) && matchingNodeIds.has(r.target);
          if (bothActive) return true;
          if (ouvFilter === "memoire" && !hasOtherNodeFilter) {
            const relOuvs = Array.isArray(r.ouvrages) ? r.ouvrages : [];
            if (relOuvs.indexOf("memoire") !== -1 || isMemoireWork(r)) return true;
          }
          return false;
        }
        return true;
      });

      // Si seul le filtre relationType est actif, restreindre les nœuds correspondants aux extrémités
      if (f.relationType && !hasNodeFilter) {
        matchingNodeIds = new Set();
        filteredRelations.forEach(function (r) {
          matchingNodeIds.add(r.source);
          matchingNodeIds.add(r.target);
        });
      }

      if (!isAnyFilterActive(f)) {
        indexes.nodes.forEach(function (n) { matchingNodeIds.add(n.node_id); });
      }

      // Propagation ascendante pour garder visibles les branches parentes des nœuds retenus
      const visibleBranchIds = new Set(matchingNodeIds);
      matchingNodeIds.forEach(function (nid) {
        let cur = indexes.nodeById[nid];
        let guard = 0;
        while (cur && cur.parent_id && guard < 12) {
          visibleBranchIds.add(cur.parent_id);
          cur = indexes.nodeById[cur.parent_id];
          guard++;
        }
      });

      return {
        active: isAnyFilterActive(f),
        matchingNodeIds: matchingNodeIds,
        visibleBranchIds: visibleBranchIds,
        relations: filteredRelations
      };
    }

    function projectToVisibleAncestor(nodeId, visibleSet, nodeById) {
      let cur = nodeId;
      let guard = 0;
      while (cur && guard < 16) {
        if (visibleSet.has(cur)) return cur;
        const node = nodeById[cur];
        cur = node ? node.parent_id : null;
        guard++;
      }
      return null;
    }

    function projectRelationsToVisible(relations, visibleSet, nodeById) {
      const bundleMap = Object.create(null);
      const bundles = [];
      for (let i = 0; i < relations.length; i++) {
        const r = relations[i];
        const vs = projectToVisibleAncestor(r.source, visibleSet, nodeById);
        const vt = projectToVisibleAncestor(r.target, visibleSet, nodeById);
        if (!vs || !vt || vs === vt) continue;
        const key = vs + "|" + vt + "|" + r.type;
        if (!bundleMap[key]) {
          bundleMap[key] = {
            bundle_id: key,
            visSource: vs,
            visTarget: vt,
            type: r.type,
            projected: vs !== r.source || vt !== r.target,
            relations: []
          };
          bundles.push(bundleMap[key]);
        } else if (vs !== r.source || vt !== r.target) {
          bundleMap[key].projected = true;
        }
        bundleMap[key].relations.push(r);
      }
      return bundles;
    }

    function findShortestPath(indexes, startId, endId, activeRelations, directed) {
      if (!startId || !endId || !indexes.nodeById[startId] || !indexes.nodeById[endId]) {
        return { found: false, hops: [], nodes: [], edges: [] };
      }
      if (startId === endId) {
        return { found: true, hops: [], nodes: [startId], edges: [] };
      }
      const rels = activeRelations || indexes.relations;
      const adj = Object.create(null);
      for (let i = 0; i < rels.length; i++) {
        const r = rels[i];
        if (!adj[r.source]) adj[r.source] = [];
        adj[r.source].push({ next: r.target, rel: r, dir: "out" });
        if (!directed) {
          if (!adj[r.target]) adj[r.target] = [];
          adj[r.target].push({ next: r.source, rel: r, dir: "in" });
        }
      }

      const visited = new Set([startId]);
      const queue = [startId];
      const parentStep = Object.create(null);
      let found = false;

      while (queue.length > 0 && !found) {
        const cur = queue.shift();
        const neighbors = adj[cur] || [];
        for (let k = 0; k < neighbors.length; k++) {
          const step = neighbors[k];
          if (visited.has(step.next)) continue;
          visited.add(step.next);
          parentStep[step.next] = { prev: cur, rel: step.rel, dir: step.dir };
          if (step.next === endId) {
            found = true;
            break;
          }
          queue.push(step.next);
        }
      }

      if (!found) {
        return { found: false, hops: [], nodes: [], edges: [] };
      }

      const pathNodes = [endId];
      const hops = [];
      const edges = [];
      let cursor = endId;
      while (cursor !== startId) {
        const info = parentStep[cursor];
        hops.unshift({
          from: info.prev,
          to: cursor,
          dir: info.dir,
          relation: info.rel
        });
        edges.unshift(info.rel);
        pathNodes.unshift(info.prev);
        cursor = info.prev;
      }

      return { found: true, hops: hops, nodes: pathNodes, edges: edges };
    }

    function computeConcordanceMatrix(indexes, groupBy, allowedNodeIds, ouvrageFilter) {
      const structFiles = Array.isArray(indexes.structFiles) ? indexes.structFiles : [];
      const schemaFiles = (indexes.schema && indexes.schema.corpus_scope && Array.isArray(indexes.schema.corpus_scope.files))
        ? indexes.schema.corpus_scope.files
        : [];
      const enumAll = (indexes.schema && indexes.schema.enums && Array.isArray(indexes.schema.enums.all_sections))
        ? indexes.schema.enums.all_sections
        : [];
      const enumParts = (indexes.schema && indexes.schema.enums && Array.isArray(indexes.schema.enums.compendium_parts))
        ? indexes.schema.enums.compendium_parts
        : [];
      const enumMem = (indexes.schema && indexes.schema.enums && Array.isArray(indexes.schema.enums.memoire_sections))
        ? indexes.schema.enums.memoire_sections
        : [];

      let sectionMetaList = [];
      if (structFiles.length > 0) {
        sectionMetaList = structFiles.map(function (f) {
          const sid = f.section_id || f.tome_id;
          return { id: sid, ouvrage: f.ouvrage || (isMemoireWork(f) ? "memoire" : "compendium") };
        });
      } else if (schemaFiles.length > 0) {
        sectionMetaList = schemaFiles.map(function (f) {
          const sid = f.section_id || f.tome_id;
          return { id: sid, ouvrage: f.ouvrage || (isMemoireWork(f) ? "memoire" : "compendium") };
        });
      } else if (enumAll.length > 0) {
        sectionMetaList = enumAll.map(function (sid) {
          return { id: sid, ouvrage: isMemoireWork(sid) ? "memoire" : "compendium" };
        });
      } else if (enumParts.length > 0) {
        sectionMetaList = enumParts.concat(enumMem).map(function (sid) {
          return { id: sid, ouvrage: isMemoireWork(sid) ? "memoire" : "compendium" };
        });
      } else {
        sectionMetaList = ["R", "LIM", "P01", "P02", "P03", "P04", "P05", "P06", "P07", "P08", "P09", "P10", "P11", "P12", "ANN"].map(function (sid) {
          return { id: sid, ouvrage: "compendium" };
        });
      }

      const ouvF = (ouvrageFilter === "compendium" || ouvrageFilter === "memoire") ? ouvrageFilter : "";
      if (ouvF) {
        sectionMetaList = sectionMetaList.filter(function (s) { return s.ouvrage === ouvF; });
      }
      const tomeIds = sectionMetaList.map(function (s) { return s.id; });
      const compendiumIds = sectionMetaList.filter(function (s) { return s.ouvrage === "compendium"; }).map(function (s) { return s.id; });
      const memoireIds = sectionMetaList.filter(function (s) { return s.ouvrage === "memoire"; }).map(function (s) { return s.id; });
      const rows = [];

      function accumulateThemeIntoRow(row, n) {
        if (allowedNodeIds && !allowedNodeIds.has(n.node_id)) return;
        const seenParts = new Set();
        (n.occurrences || []).forEach(function (occ) {
          const pid = occ.part_id || occ.section_id || occ.tome_id;
          if (!row.cells[pid]) return;
          row.cells[pid].occurrences += 1;
          seenParts.add(pid);
          if (occ.compendium_unit_id || occ.unit_id) {
            row.cells[pid].chapterIds.add(occ.compendium_unit_id || occ.unit_id);
          }
        });
        if (row.cells["R"] && !seenParts.has("R") && Array.isArray(n.parts_present) && n.parts_present.indexOf("R") !== -1) {
          row.cells["R"].occurrences += 1;
          seenParts.add("R");
          row.cells["R"].chapterIds.add("Compendium/README.md");
        }
        seenParts.forEach(function (tid) {
          row.cells[tid].nodeIds.push(n.node_id);
        });
      }

      if (groupBy === "subdomain") {
        const subNodes = indexes.nodes
          .filter(function (n) { return n.node_kind === "subdomain"; })
          .toSorted(function (a, b) {
            return (a.domain_id || "").localeCompare(b.domain_id || "") || a.title.localeCompare(b.title);
          });
        subNodes.forEach(function (sd) {
          const row = {
            row_id: sd.node_id,
            domain_id: sd.domain_id,
            label: sd.domain_id + " · " + sd.title,
            cells: {}
          };
          tomeIds.forEach(function (tid) {
            row.cells[tid] = { nodeIds: [], occurrences: 0, chapterIds: new Set() };
          });
          indexes.nodes.forEach(function (n) {
            if (n.node_kind !== "theme" || n.domain_id !== sd.domain_id || n.subdomain !== sd.title) return;
            accumulateThemeIntoRow(row, n);
          });
          tomeIds.forEach(function (tid) {
            row.cells[tid].chapterCount = row.cells[tid].chapterIds.size;
            row.cells[tid].nodeCount = row.cells[tid].nodeIds.length;
          });
          rows.push(row);
        });
      } else {
        indexes.domains.forEach(function (d) {
          const row = {
            row_id: d.domain_id,
            domain_id: d.domain_id,
            label: d.domain_id + " · " + d.title,
            color: d.color,
            cells: {}
          };
          tomeIds.forEach(function (tid) {
            row.cells[tid] = { nodeIds: [], occurrences: 0, chapterIds: new Set() };
          });
          indexes.nodes.forEach(function (n) {
            if (n.node_kind !== "theme" || n.domain_id !== d.domain_id) return;
            accumulateThemeIntoRow(row, n);
          });
          tomeIds.forEach(function (tid) {
            row.cells[tid].chapterCount = row.cells[tid].chapterIds.size;
            row.cells[tid].nodeCount = row.cells[tid].nodeIds.length;
          });
          rows.push(row);
        });
      }

      return {
        tomeIds: tomeIds,
        compendiumIds: compendiumIds,
        memoireIds: memoireIds,
        rows: rows
      };
    }

    // =========================================================================
    // 3. Algorithmes de mise en page (Horizontale, Radiale, Synaptique)
    // =========================================================================
    function computeHorizontalTreeLayout(rootId, getChildren, expandedSet, nodeWidth, levelGap, vGap) {
      const positions = Object.create(null);
      const visibleIds = [];
      const edges = [];

      function getVisibleKids(nid) {
        if (!expandedSet.has(nid)) return [];
        return getChildren(nid) || [];
      }

      let leafCounter = 0;
      function layout(nid, depth) {
        visibleIds.push(nid);
        const kids = getVisibleKids(nid);
        const x = depth * (nodeWidth + levelGap);
        if (kids.length === 0) {
          const y = leafCounter * vGap;
          leafCounter += 1;
          positions[nid] = { x: x, y: y, depth: depth };
          return y;
        }
        const childYs = [];
        for (let i = 0; i < kids.length; i++) {
          edges.push({ from: nid, to: kids[i] });
          childYs.push(layout(kids[i], depth + 1));
        }
        const avgY = (childYs[0] + childYs[childYs.length - 1]) / 2;
        positions[nid] = { x: x, y: avgY, depth: depth };
        return avgY;
      }

      if (rootId) layout(rootId, 0);
      return { positions: positions, visibleIds: visibleIds, edges: edges };
    }

    function computeRadialTreeLayout(rootId, getChildren, expandedSet, ringStep) {
      const positions = Object.create(null);
      const visibleIds = [];
      const edges = [];
      const weightCache = Object.create(null);
      const byDepth = Object.create(null);
      let maxDepthSeen = 0;

      function getWeight(nid) {
        if (weightCache[nid] != null) return weightCache[nid];
        if (!expandedSet.has(nid)) {
          weightCache[nid] = 1;
          return 1;
        }
        const kids = getChildren(nid) || [];
        if (kids.length === 0) {
          weightCache[nid] = 1;
          return 1;
        }
        let w = 0;
        for (let i = 0; i < kids.length; i++) w += getWeight(kids[i]);
        weightCache[nid] = Math.max(1, w);
        return weightCache[nid];
      }

      function collectAngles(nid, depth, aStart, aEnd) {
        visibleIds.push(nid);
        if (depth > maxDepthSeen) maxDepthSeen = depth;
        if (!byDepth[depth]) byDepth[depth] = [];
        const angle = (aStart + aEnd) / 2;
        byDepth[depth].push({ nid: nid, angle: angle, depth: depth });
        if (!expandedSet.has(nid)) return;
        const kids = getChildren(nid) || [];
        if (kids.length === 0) return;
        const totalW = getWeight(nid);
        let curA = aStart;
        for (let i = 0; i < kids.length; i++) {
          const kw = getWeight(kids[i]);
          const span = ((aEnd - aStart) * kw) / totalW;
          edges.push({ from: nid, to: kids[i] });
          collectAngles(kids[i], depth + 1, curA, curA + span);
          curA += span;
        }
      }

      if (rootId) {
        collectAngles(rootId, 0, -Math.PI, Math.PI);
        positions[rootId] = { x: 0, y: 0, depth: 0, angle: 0, r: 0 };
        // Intègre la largeur de la boîte radiale (186 px) + la saillie droite du badge (+NN, ~26 px) + marge visuelle
        const BOX_W = 228;
        const BOX_H = 52;
        const ASPECT_X = 1.26;
        const stepBase = Math.max(240, ringStep || 300);
        let prevR = 0;

        for (let d = 1; d <= maxDepthSeen; d++) {
          const ring = byDepth[d] || [];
          let rMin = Math.max(d * stepBase, prevR + 220);
          for (let i = 0; i < ring.length; i++) {
            const ci = Math.cos(ring[i].angle) * ASPECT_X;
            const si = Math.sin(ring[i].angle);
            for (let j = i + 1; j < ring.length; j++) {
              const ux = Math.abs(ci - Math.cos(ring[j].angle) * ASPECT_X);
              const uy = Math.abs(si - Math.sin(ring[j].angle));
              const needX = ux > 1e-6 ? BOX_W / ux : 1e9;
              const needY = uy > 1e-6 ? BOX_H / uy : 1e9;
              const needR = Math.min(needX, needY);
              if (needR > rMin && needR < 1e8) rMin = needR;
            }
          }
          // Garantir également zéro collision avec les anneaux intérieurs (0..d-1)
          for (let guard = 0; guard < 12; guard++) {
            let ringCollision = false;
            for (let m = 0; m < ring.length && !ringCollision; m++) {
              const xm = Math.cos(ring[m].angle) * rMin * ASPECT_X;
              const ym = Math.sin(ring[m].angle) * rMin;
              for (let pd = 0; pd < d; pd++) {
                const pRing = byDepth[pd] || [];
                for (let pm = 0; pm < pRing.length; pm++) {
                  const pp = positions[pRing[pm].nid];
                  if (pp && Math.abs(xm - pp.x) < BOX_W && Math.abs(ym - pp.y) < BOX_H) {
                    ringCollision = true;
                    break;
                  }
                }
                if (ringCollision) break;
              }
            }
            if (!ringCollision) break;
            rMin += 65;
          }
          for (let k = 0; k < ring.length; k++) {
            const item = ring[k];
            positions[item.nid] = {
              x: Math.cos(item.angle) * rMin * ASPECT_X,
              y: Math.sin(item.angle) * rMin,
              depth: d,
              angle: item.angle,
              r: rMin
            };
          }
          prevR = rMin;
        }
      }
      return { positions: positions, visibleIds: visibleIds, edges: edges };
    }

    function computeSynapticLayout(themeNodes, relations, domainOrderMap, mode) {
      const positions = Object.create(null);
      const nCount = themeNodes.length;
      if (nCount === 0) return positions;

      // Tri déterministe par domaine puis titre (ES2023 toSorted)
      const sorted = themeNodes.toSorted(function (a, b) {
        const oa = domainOrderMap[a.domain_id] || 99;
        const ob = domainOrderMap[b.domain_id] || 99;
        if (oa !== ob) return oa - ob;
        return (a.title || "").localeCompare(b.title || "");
      });

      const radius = Math.max(360, Math.min(980, nCount * 3.8));
      for (let i = 0; i < nCount; i++) {
        const ang = (2 * Math.PI * i) / nCount - Math.PI / 2;
        positions[sorted[i].node_id] = {
          x: Math.cos(ang) * radius,
          y: Math.sin(ang) * radius
        };
      }

      if (mode !== "force" || nCount > 500) {
        return positions;
      }

      // Simulation de forces déterministe (ressorts + répulsion)
      const idSet = new Set(sorted.map(function (n) { return n.node_id; }));
      const edges = relations.filter(function (r) { return idSet.has(r.source) && idSet.has(r.target); });
      const iters = nCount > 220 ? 55 : 95;
      const kDist = Math.sqrt((radius * radius * 3.2) / Math.max(1, nCount));

      for (let it = 0; it < iters; it++) {
        const disp = Object.create(null);
        for (let a = 0; a < nCount; a++) {
          disp[sorted[a].node_id] = { dx: 0, dy: 0 };
        }
        for (let i1 = 0; i1 < nCount; i1++) {
          const u = sorted[i1].node_id;
          const pu = positions[u];
          for (let i2 = i1 + 1; i2 < nCount; i2++) {
            const v = sorted[i2].node_id;
            const pv = positions[v];
            const vx = pu.x - pv.x;
            const vy = pu.y - pv.y;
            const d2 = vx * vx + vy * vy + 0.01;
            if (d2 > 420000) continue;
            const d = Math.sqrt(d2);
            const fRep = (kDist * kDist) / d;
            const fx = (vx / d) * fRep;
            const fy = (vy / d) * fRep;
            disp[u].dx += fx;
            disp[u].dy += fy;
            disp[v].dx -= fx;
            disp[v].dy -= fy;
          }
        }
        for (let e = 0; e < edges.length; e++) {
          const rel = edges[e];
          const ps = positions[rel.source];
          const pt = positions[rel.target];
          const ex = ps.x - pt.x;
          const ey = ps.y - pt.y;
          const ed = Math.sqrt(ex * ex + ey * ey) + 0.01;
          const fAtt = (ed * ed) / (kDist * 1.4);
          const ax = (ex / ed) * fAtt;
          const ay = (ey / ed) * fAtt;
          disp[rel.source].dx -= ax;
          disp[rel.source].dy -= ay;
          disp[rel.target].dx += ax;
          disp[rel.target].dy += ay;
        }
        const temp = (1 - it / iters) * 42 + 2;
        for (let j = 0; j < nCount; j++) {
          const id = sorted[j].node_id;
          disp[id].dx -= positions[id].x * 0.03;
          disp[id].dy -= positions[id].y * 0.03;
          const mag = Math.sqrt(disp[id].dx * disp[id].dx + disp[id].dy * disp[id].dy) + 0.01;
          const step = Math.min(mag, temp);
          positions[id].x += (disp[id].dx / mag) * step;
          positions[id].y += (disp[id].dy / mag) * step;
        }
      }
      return positions;
    }

    function collectDescendantThemeIds(indexes, nodeId) {
      if (!indexes || !nodeId || !indexes.nodeById) return [];
      const root = indexes.nodeById[nodeId];
      if (!root) return [];
      if (root.node_kind === "theme") return [nodeId];
      const out = [];
      const seen = new Set([nodeId]);
      const queue = [nodeId];
      while (queue.length) {
        const cur = queue.shift();
        const kids = (indexes.childrenByParent && indexes.childrenByParent[cur]) || [];
        for (let i = 0; i < kids.length; i++) {
          const cid = kids[i];
          if (seen.has(cid)) continue;
          seen.add(cid);
          const cn = indexes.nodeById[cid];
          if (!cn) continue;
          if (cn.node_kind === "theme") out.push(cid);
          else queue.push(cid);
        }
      }
      return out;
    }

    // =========================================================================
    // 4. Exposition globale pour tests & audit Node.js (22 fonctions)
    // =========================================================================
    const CartographieEngine = {
      normalizeText: normalizeText,
      normalizeHorizon: normalizeHorizon,
      corpusHref: corpusHref,
      compendiumPdfHref: compendiumPdfHref,
      memoirePdfHref: memoirePdfHref,
      isMemoireWork: isMemoireWork,
      workPdfHref: workPdfHref,
      tomeAssetHref: tomeAssetHref,
      prdInlineHtml: prdInlineHtml,
      parseLocationHash: parseLocationHash,
      buildLocationHash: buildLocationHash,
      collectDescendantThemeIds: collectDescendantThemeIds,
      buildIndexes: buildIndexes,
      searchCorpus: searchCorpus,
      filterNodesAndRelations: filterNodesAndRelations,
      projectToVisibleAncestor: projectToVisibleAncestor,
      projectRelationsToVisible: projectRelationsToVisible,
      findShortestPath: findShortestPath,
      computeConcordanceMatrix: computeConcordanceMatrix,
      computeHorizontalTreeLayout: computeHorizontalTreeLayout,
      computeRadialTreeLayout: computeRadialTreeLayout,
      computeSynapticLayout: computeSynapticLayout
    };
    if (typeof globalThis !== "undefined") {
      globalThis.CartographieEngine = CartographieEngine;
    }
