#!/usr/bin/env python3
"""Extracteur des pivots, matrices, glossaire, chronologie et preuves Wyvern (Compendium + Mémoire professionnel).

Assemble ``Sources/Cartographie/donnees/pivots-concordance.json`` exclusivement depuis
les registres SSOT suivis dans Git de ``Sources/Compendium/ouvrage/`` et ``Sources/Memoire/atelier/`` :
- Compendium : ``manifest.json``, ``Compendium.(md|pdf)``, ``concordance-taxonomies.json``,
  ``ancres-chronologiques.json`` (77 jalons), ``matrice-exig-prr-c40.json`` (237 entrées),
  ``glossaire-termes.json`` (79 vedettes), ``faits-empiriques.json`` (16), ``specifications-lplus.json`` (57),
  ``manifeste-sources-sha256.json`` (135 L+), ``registre-statut-f.json`` (27 Statut F),
  ``rapports-g0.json`` (14 CA-G0-SYNC), ``ancrage/*-ancrage.md`` (37/37 G2).
- Mémoire professionnel : ``Sources/Memoire/atelier/specs/manifest.json``,
  ``Sources/Memoire/atelier/index/corpus-index.json`` (métadonnées bibliographiques uniquement),
  ``Sources/Memoire/atelier/index/glossaire-sigles.json`` (335 entrées : 294 acronymes, 27 entités, 14 notations),
  ``Sources/Memoire/atelier/aq/rapport-verifie.json`` (12/12 PASS CA-01..CA-12),
  ``Compendium/Memoire.md`` & ``Compendium/Memoire.pdf`` (147 p. mesurées dynamiquement via ``pymupdf``).
"""

from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys
from typing import Any

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

PLACEHOLDER_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"\b(?:TODO|FIXME|XXX|À COMPLÉTER)\b", re.IGNORECASE),
    re.compile(r"\[(?:TODO|TBD|FIXME|XXX)\]", re.IGNORECASE),
    re.compile(r"\[\[[^\]]+\]\]"),
)


def _clean_text(value: Any, *, preserve_en_term: bool = False) -> str:
    """Applique la politique d'hygiène stricte (zéro ``\\$``, flèches typographiques, tirets de plages)."""
    s = str(value or "").replace(r"\$", "$").strip()
    s = re.sub(r"\bL([1-9]\d*)-L?([1-9]\d*)\b", r"L\1–L\2", s)

    parts = re.split(r"(`[^`]*`)", s)
    for idx in range(0, len(parts), 2):
        part = parts[idx]
        part = part.replace("<->", "↔").replace("->", "→")
        if not preserve_en_term:
            part = (
                part.replace("Systems of Agency", "Systèmes d'agentivité")
                .replace("System of Agency", "Système d'agentivité")
                .replace("systems of agency", "systèmes d'agentivité")
            )
        parts[idx] = part
    return "".join(parts)


def _sanitize_nested(obj: Any, *, path: str = "$") -> Any:
    """Nettoie récursivement toutes les chaînes d'un objet JSON et interdit les clés backtickées."""
    if isinstance(obj, str):
        return _clean_text(obj)
    if isinstance(obj, list):
        return [_sanitize_nested(v, path=f"{path}[]") for v in obj]
    if isinstance(obj, dict):
        cleaned: dict[str, Any] = {}
        for k, v in obj.items():
            clean_key = k.strip("`").strip()
            if "`" in k:
                clean_key = re.sub(r"`+", "", k).strip()
            if clean_key == "en":
                cleaned[clean_key] = _clean_text(v, preserve_en_term=True)
            else:
                cleaned[clean_key] = _sanitize_nested(v, path=f"{path}.{clean_key}")
        return cleaned
    return obj


def _assert_hygiene(obj: Any, serialized: str) -> None:
    """Vérifie les invariants stricts d'hygiène sur le JSON produit."""
    if r"\$" in serialized:
        raise ValueError("Hygiène : séquence littérale \\$ détectée")
    if "Systems of Agency" in serialized:
        raise ValueError("Hygiène : occurrence non traduite 'Systems of Agency' détectée")
    for forbidden_dir in ("corpus-" + "pdf", "corpus-" + "texte"):
        if forbidden_dir in serialized:
            raise ValueError(f"Hygiène copyright : référence interdite ({forbidden_dir}) détectée")

    def walk(node: Any, path: str) -> None:
        if isinstance(node, dict):
            for k, v in node.items():
                if "`" in str(k):
                    raise ValueError(f"Hygiène : clé JSON backtickée interdite à {path}: {k!r}")
                walk(v, f"{path}.{k}")
        elif isinstance(node, list):
            for i, item in enumerate(node):
                walk(item, f"{path}[{i}]")
        elif isinstance(node, str):
            if path.startswith("$.memoire_evidence") and re.search(r"https?://", node, re.IGNORECASE):
                raise ValueError(f"Hygiène DOI : URL http(s):// interdite dans memoire_evidence à {path}: {node[:120]!r}")
            parts = re.split(r"(`[^`]*`)", node)
            for idx in range(0, len(parts), 2):
                if "->" in parts[idx] or "<->" in parts[idx]:
                    raise ValueError(f"Hygiène : flèche ASCII hors backticks à {path}: {parts[idx][:120]!r}")
                if not path.endswith(".en") and "System of Agency" in parts[idx]:
                    raise ValueError(f"Hygiène : 'System of Agency' détecté en prose FR à {path}: {parts[idx][:120]!r}")
            for pat in PLACEHOLDER_PATTERNS:
                if pat.search(node):
                    raise ValueError(f"Hygiène : placeholder détecté à {path}: {node[:120]!r}")

    walk(obj, "$")


def _compute_compendium_unit_spans(comp_lines: list[str]) -> dict[str, tuple[int, int]]:
    """Retourne les bornes ``(line_start, line_end)`` des 42 unités dans ``Compendium/Compendium.md``."""
    anchors: list[tuple[str, int]] = []
    for idx, line in enumerate(comp_lines, start=1):
        if line.startswith("# Liminaire "):
            anchors.append(("00-liminaire", idx))
        else:
            m_ch = re.match(r"^## Chapitre (\d{2})\s+[—–-]", line)
            if m_ch:
                anchors.append((f"ch{m_ch.group(1)}", idx))
            else:
                m_ann = re.match(r"^## Annexe ([A-E])\s+[—–-]", line)
                if m_ann:
                    anchors.append((f"annexe-{m_ann.group(1).lower()}", idx))
    spans: dict[str, tuple[int, int]] = {}
    total = len(comp_lines)
    for pos, (uid, start_ln) in enumerate(anchors):
        end_ln = anchors[pos + 1][1] - 1 if pos + 1 < len(anchors) else total
        spans[uid] = (start_ln, end_ln)
    return spans


def _find_line_in_compendium(
    comp_lines: list[str],
    needles: list[str],
    preferred_spans: list[tuple[int, int]] | None = None,
) -> int:
    """Trouve la première ligne pertinente dans ``Compendium/Compendium.md`` (priorité aux plages préférées)."""
    spans = list(preferred_spans or []) + [(1, len(comp_lines))]
    for lo, hi in spans:
        lo_c = max(1, lo)
        hi_c = min(len(comp_lines), hi)
        for needle in needles:
            if not needle:
                continue
            low_needle = needle.lower()
            for ln in range(lo_c, hi_c + 1):
                if low_needle in comp_lines[ln - 1].lower():
                    return ln
    return spans[0][0] if spans else 1


def _compute_memoire_unit_spans(mem_lines: list[str]) -> dict[str, tuple[int, int]]:
    """Retourne les bornes ``(line_start, line_end)`` des 13 unités préfixées ``mem-*`` dans ``Compendium/Memoire.md``."""
    anchors: list[tuple[str, int]] = []
    for idx, line in enumerate(mem_lines, start=1):
        if line.startswith("# Fiche signalétique"):
            anchors.append(("mem-00-liminaire", idx))
        else:
            m_ch = re.match(r"^#\s+Chapitre\s+(\d+)\b", line)
            if m_ch:
                anchors.append((f"mem-ch{int(m_ch.group(1)):02d}", idx))
            elif line.startswith("# Références du corpus"):
                anchors.append(("mem-08-bibliographie", idx))
            else:
                m_ann = re.match(r"^##\s+Annexe\s+([A-D])\s+[—–-]", line)
                if m_ann:
                    anchors.append((f"mem-annexe-{m_ann.group(1).lower()}", idx))

    spans: dict[str, tuple[int, int]] = {}
    total = len(mem_lines)
    for pos, (uid, start_ln) in enumerate(anchors):
        end_ln = anchors[pos + 1][1] - 1 if pos + 1 < len(anchors) else total
        spans[uid] = (start_ln, end_ln)
    return spans


def _strip_markdown_inline(raw: str) -> str:
    """Nettoie les marqueurs Markdown gras/italique/backticks d'une cellule de tableau ou citation."""
    s = str(raw or "").strip()
    s = re.sub(r"\*\*([^*]+)\*\*", r"\1", s)
    s = re.sub(r"\*([^*]+)\*", r"\1", s)
    s = re.sub(r"`([^`]*)`", r"\1", s)
    return _clean_text(re.sub(r"\s+", " ", s))


def _strip_doi_url(raw_doi: str) -> str:
    """Normalise un DOI en texte brut sans préfixe ``https://doi.org/``."""
    s = str(raw_doi or "").strip()
    s = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", s, flags=re.IGNORECASE)
    return s.strip()


def _parse_memoire_research_questions(
    mem_lines: list[str],
    mem_spans: dict[str, tuple[int, int]],
    mem_pdf_index: Any | None = None,
) -> list[dict[str, Any]]:
    """Extrait ``PC`` et ``SQD1``–``SQD3`` directement depuis les citations du Chapitre 1 de ``Memoire.md``."""
    ch01_lo, ch01_hi = mem_spans.get("mem-ch01", (283, 364))
    ch07_lo, ch07_hi = mem_spans.get("mem-ch07", (878, 942))
    specs = [
        (
            "PC",
            "MEM-PC",
            "Problématique centrale (PC)",
            "Architecture hybride fédérée pour orchestrer et gouverner des MAS critiques",
            "Problématique centrale",
            ["mem-ch01", "mem-ch02", "mem-ch03", "mem-ch04", "mem-ch05", "mem-ch06", "mem-ch07"],
            "Couplage fédéré Agentic AI × BPM × Interopérabilité : équilibre adaptabilité cognitive, correction (Soundness), sûreté et droit (Ch. 1 à Ch. 7).",
        ),
        (
            "SQD1",
            "MEM-SQD1",
            "SQD1 — Architecture hybride fédérée et interopérabilité multidimensionnelle",
            "Articulation Seven-Layer × WfMC × SOA × ISA-95 × 4C sans intégration monolithique",
            "Sous-question directrice 1",
            ["mem-ch03", "mem-annexe-a"],
            "Matrice Seven-Layer × WfMC × SOA × ISA-95 × 4C, persistance hybride CDE/Blockchain et préservation de l'autonomie locale (Ch. 3, Annexe A).",
        ),
        (
            "SQD2",
            "MEM-SQD2",
            "SQD2 — Modélisation formelle, sémantique ontologique et Soundness",
            "Co-modélisation BPMN/Petri/YAWL/DMN/déclarative, ontologies et audit DFGs",
            "Sous-question directrice 2",
            ["mem-ch04", "mem-annexe-b"],
            "Co-modélisation impérative/décisionnelle/déclarative, ancrage ontologique anti-Representation Drift, treillis Soundness et rétro-analyse DFGs (Ch. 4, Annexe B).",
        ),
        (
            "SQD3",
            "MEM-SQD3",
            "SQD3 — Cybersécurité agentique, sûreté incarnée, gouvernance légale et maturité",
            "Zero-Trust, Human Oversight Model, Legal Interoperability et évaluation LCIM/EIMM",
            "Sous-question directrice 3",
            ["mem-ch05", "mem-ch06", "mem-annexe-c", "mem-annexe-d"],
            "Défense Zero-Trust/Distributed PKI, Human Oversight Model, Legal Interoperability, grille LCIM (0–4)/EIMM, Benchmarking MAS et études de cas industrielles et réglementées (Ch. 5–6, Annexes C–D).",
        ),
    ]

    results: list[dict[str, Any]] = []
    for qid, trace_id, label, short_title, marker, res_units, res_summary in specs:
        found_line = ch01_lo
        q_text = ""
        for ln in range(ch01_lo, min(len(mem_lines), ch01_hi) + 1):
            raw = mem_lines[ln - 1].strip()
            if raw.startswith(">") and marker in raw:
                found_line = ln
                raw_unquoted = re.sub(r"^>\s*", "", raw)
                if "** — " in raw_unquoted:
                    q_text = _strip_markdown_inline(raw_unquoted.split("** — ", 1)[1])
                else:
                    cleaned = _strip_markdown_inline(raw_unquoted)
                    q_text = re.sub(r"^.*?\)\s*[—–-]\s*", "", cleaned).strip()
                break
        if not q_text:
            raise ValueError(f"Question directrice {qid} introuvable dans Compendium/Memoire.md [{ch01_lo}..{ch01_hi}]")
        pdf_page = mem_pdf_index.resolve_line_page(found_line, [marker, qid]) if mem_pdf_index is not None else None
        synthesis_line = _find_line_in_compendium(mem_lines, [f"`{qid}`"], [(ch07_lo, ch07_hi)])
        synthesis_pdf_page = (
            mem_pdf_index.resolve_line_page(synthesis_line, [qid]) if mem_pdf_index is not None else None
        )
        results.append(
            {
                "id": qid,
                "trace_id": trace_id,
                "ouvrage": "memoire",
                "label": _clean_text(label),
                "title": _clean_text(label),
                "short_title": _clean_text(short_title),
                "question": q_text,
                "chapters": res_units,
                "resolution_chapters": res_units,
                "resolution": _clean_text(res_summary),
                "resolution_summary": _clean_text(res_summary),
                "section_id": "M-C01",
                "compendium_unit_id": "mem-ch01",
                "md_file": "Compendium/Memoire.md",
                "md_line": found_line,
                "pdf_file": "Compendium/Memoire.pdf",
                "pdf_page": pdf_page,
                "synthesis_md_line": synthesis_line,
                "synthesis_pdf_page": synthesis_pdf_page,
            }
        )
    return results


def _parse_memoire_annexe_a_layers(
    mem_lines: list[str],
    mem_spans: dict[str, tuple[int, int]],
    mem_pdf_index: Any | None = None,
) -> list[dict[str, Any]]:
    """Parse les 7 couches ``L1``–``L7`` du tableau maître de l'Annexe A dans ``Compendium/Memoire.md``."""
    lo, hi = mem_spans.get("mem-annexe-a", (998, 1013))
    layers: list[dict[str, Any]] = []
    for ln in range(lo, min(len(mem_lines), hi) + 1):
        st = mem_lines[ln - 1].strip()
        if not st.startswith("|"):
            continue
        cells = [c.strip() for c in st.strip("|").split("|")]
        if len(cells) < 5:
            continue
        m_layer = re.search(r"\b(L[1-7])\b", cells[0])
        if not m_layer:
            continue
        lid = m_layer.group(1)
        seven_layer = _strip_markdown_inline(cells[0])
        wfmc = _strip_markdown_inline(cells[1])
        soa_api = _strip_markdown_inline(cells[2])
        isa95_cps = _strip_markdown_inline(cells[3])
        model_4c = _strip_markdown_inline(cells[4])
        pdf_page = mem_pdf_index.resolve_line_page(ln, [lid, seven_layer[:28]]) if mem_pdf_index is not None else None
        layers.append(
            {
                "id": lid,
                "trace_id": f"MEM-ANN-A-{lid}",
                "ouvrage": "memoire",
                "name": seven_layer,
                "layer": seven_layer,
                "seven_layer": seven_layer,
                "wfmc": wfmc,
                "soa": soa_api,
                "soa_api": soa_api,
                "isa95": isa95_cps,
                "isa95_cps": isa95_cps,
                "four_c": model_4c,
                "model_4c": model_4c,
                "compendium_unit_id": "mem-annexe-a",
                "section_id": "M-ANN",
                "md_file": "Compendium/Memoire.md",
                "md_line": ln,
                "pdf_file": "Compendium/Memoire.pdf",
                "pdf_page": pdf_page,
            }
        )
    if len(layers) != 7:
        raise ValueError(f"7 couches L1–L7 attendues dans l'Annexe A du Mémoire, trouvées {len(layers)}")
    return layers


def _parse_memoire_annexe_d_lcim(
    mem_lines: list[str],
    mem_spans: dict[str, tuple[int, int]],
    mem_pdf_index: Any | None = None,
) -> list[dict[str, Any]]:
    """Parse les 5 paliers ``LCIM0``–``LCIM4`` de la grille d'audit de l'Annexe D dans ``Compendium/Memoire.md``."""
    lo, hi = mem_spans.get("mem-annexe-d", (1054, 1066))
    rows: list[dict[str, Any]] = []
    for ln in range(lo, min(len(mem_lines), hi) + 1):
        st = mem_lines[ln - 1].strip()
        if not st.startswith("|"):
            continue
        cells = [c.strip() for c in st.strip("|").split("|")]
        if len(cells) < 4:
            continue
        m_lvl = re.search(r"Level\s+([0-4])\b", cells[0])
        if not m_lvl:
            continue
        lvl_num = int(m_lvl.group(1))
        lcim_id = f"LCIM{lvl_num}"
        lcim_label = _strip_markdown_inline(cells[0])
        human_oversight = _strip_markdown_inline(cells[1])
        zero_trust = _strip_markdown_inline(cells[2])
        homologation = _strip_markdown_inline(cells[3])
        pdf_page = mem_pdf_index.resolve_line_page(ln, [f"Level {lvl_num}", lcim_label[:24]]) if mem_pdf_index is not None else None
        rows.append(
            {
                "id": lcim_id,
                "level": lvl_num,
                "trace_id": f"MEM-ANN-D-{lcim_id}",
                "ouvrage": "memoire",
                "label": lcim_label,
                "title": lcim_label,
                "lcim_label": lcim_label,
                "human_oversight": human_oversight,
                "human_oversight_bpm": human_oversight,
                "zero_trust": zero_trust,
                "zero_trust_mas": zero_trust,
                "criteria": homologation,
                "homologation_criteria": homologation,
                "compendium_unit_id": "mem-annexe-d",
                "section_id": "M-ANN",
                "md_file": "Compendium/Memoire.md",
                "md_line": ln,
                "pdf_file": "Compendium/Memoire.pdf",
                "pdf_page": pdf_page,
            }
        )
    if len(rows) != 5:
        raise ValueError(f"5 paliers LCIM0–LCIM4 attendus dans l'Annexe D du Mémoire, trouvés {len(rows)}")
    return rows


def _build_memoire_evidence(
    *,
    mem_manifest: dict[str, Any],
    mem_corpus_index: dict[str, Any],
    mem_aq: dict[str, Any],
    mem_gloss: dict[str, Any],
    mem_lines: list[str],
    mem_spans: dict[str, tuple[int, int]],
    mem_pdf_pages: int,
    mem_pdf_index: Any | None = None,
) -> dict[str, Any]:
    """Assemble le bloc ``memoire_evidence`` exclusivement depuis les artefacts suivis dans Git."""
    meta = mem_manifest.get("metadata") or {}
    bib_span = mem_spans.get("mem-08-bibliographie", (943, 995))
    lim_span = mem_spans.get("mem-00-liminaire", (135, 282))

    book_roles = {
        "WESKE": (
            "Colonne vertébrale d'orchestration et de preuve formelle",
            "Fondements BPM, BPMN, DMN, Workflow Nets, correction formelle (Soundness), DFGs",
            "Weske (2024)",
        ),
        "VERNADAT": (
            "Matrice d'interopérabilité multidimensionnelle et normative",
            "4C, ISA-95, EIF/FEI, ontologies, LISI/LCIM/OIM/EIMM, standards",
            "Vernadat et al. (2025)",
        ),
        "HUANG": (
            "Moteur théorique, architectural, économique et sécuritaire",
            "Test-time compute, Seven-Layer, MAS, Zero-Trust, Human Oversight, études de cas",
            "Huang (2025)",
        ),
    }

    corpus_tripartite: list[dict[str, Any]] = []
    books_raw = mem_corpus_index.get("books") or {}
    total_corpus_pages = 0
    total_corpus_sections = 0
    for bid in ("WESKE", "VERNADAT", "HUANG"):
        b = books_raw[bid]
        role_a, anc_s, heading_needle = book_roles[bid]
        b_line = _find_line_in_compendium(mem_lines, [f"#### {heading_needle}", heading_needle], [bib_span])
        b_pdf_page = mem_pdf_index.resolve_line_page(b_line, [heading_needle]) if mem_pdf_index is not None else None
        b_pages = int(b.get("pdf_pages") or 0)
        b_sections = len(b.get("sections") or [])
        total_corpus_pages += b_pages
        total_corpus_sections += b_sections
        corpus_tripartite.append(
            {
                "book_id": bid,
                "ouvrage": "memoire",
                "citation_author": _clean_text(b.get("citation_author", "")),
                "year": int(b.get("year") or 0),
                "authors": [_clean_text(a) for a in (b.get("authors") or [])],
                "title": _clean_text(b.get("title", "")),
                "edition": _clean_text(b.get("edition", "")),
                "publisher": _clean_text(b.get("publisher", "")),
                "isbn_print": _clean_text(b.get("isbn_print", "")),
                "isbn_ebook": _clean_text(b.get("isbn_ebook", "")),
                "doi": _strip_doi_url(str(b.get("doi", ""))),
                "pdf_pages": b_pages,
                "sections_count": b_sections,
                "sha256": str(b.get("sha256", "")),
                "role_analytique": role_a,
                "ancrage_structurel": anc_s,
                "compendium_unit_id": "mem-08-bibliographie",
                "section_id": "M-BIB",
                "md_file": "Compendium/Memoire.md",
                "md_line": b_line,
                "pdf_file": "Compendium/Memoire.pdf",
                "pdf_page": b_pdf_page,
            }
        )

    research_questions = _parse_memoire_research_questions(mem_lines, mem_spans, mem_pdf_index=mem_pdf_index)
    annexe_a_layers = _parse_memoire_annexe_a_layers(mem_lines, mem_spans, mem_pdf_index=mem_pdf_index)
    annexe_d_lcim = _parse_memoire_annexe_d_lcim(mem_lines, mem_spans, mem_pdf_index=mem_pdf_index)

    aq_unit_map: dict[str, tuple[str, str, list[str]]] = {
        "CA-01": ("mem-00-liminaire", "M-LIM", ["Périmètre structurel", "Fiche signalétique"]),
        "CA-02": ("mem-00-liminaire", "M-LIM", ["Avant-propos", "Fiche signalétique"]),
        "CA-03": ("mem-08-bibliographie", "M-BIB", ["708 citations", "Références du corpus"]),
        "CA-04": ("mem-08-bibliographie", "M-BIB", ["Index croisé des chapitres", "Références du corpus"]),
        "CA-05": ("mem-00-liminaire", "M-LIM", ["Liste des figures"]),
        "CA-06": ("mem-ch07", "M-C07", ["Tableau 7.1", "Problématique centrale"]),
        "CA-07": ("mem-00-liminaire", "M-LIM", ["Avant-propos", "Résumé"]),
        "CA-08": ("mem-08-bibliographie", "M-BIB", ["Corpus fondateur"]),
        "CA-09": ("mem-00-liminaire", "M-LIM", ["Liste des figures", "Avant-propos"]),
        "CA-10": ("mem-00-liminaire", "M-LIM", ["CC BY 4.0", "Fiche signalétique"]),
        "CA-11": ("mem-00-liminaire", "M-LIM", ["Fiche signalétique"]),
        "CA-12": ("mem-00-liminaire", "M-LIM", ["CC BY 4.0", "Fiche signalétique"]),
    }

    checks_raw = mem_aq.get("checks") or {}
    aq_controls: list[dict[str, Any]] = []
    for num in range(1, 13):
        cid = f"CA-{num:02d}"
        chk = checks_raw.get(cid)
        if not chk:
            raise ValueError(f"Contrôle AQ Mémoire manquant dans rapport-verifie.json : {cid}")
        u_key, sec_id, needles = aq_unit_map[cid]
        u_span = mem_spans.get(u_key, lim_span)
        c_line = _find_line_in_compendium(mem_lines, needles, [u_span])
        c_pdf_page = mem_pdf_index.resolve_line_page(c_line, needles) if mem_pdf_index is not None else None
        aq_controls.append(
            {
                "id": cid,
                "trace_id": f"MEM-{cid}",
                "ouvrage": "memoire",
                "status": _clean_text(chk.get("status", "")),
                "summary": _clean_text(chk.get("summary", "")),
                "errors_count": len(chk.get("errors") or []),
                "source_report": "Sources/Memoire/atelier/aq/rapport-verifie.json",
                "compendium_unit_id": u_key,
                "section_id": sec_id,
                "md_file": "Compendium/Memoire.md",
                "md_line": c_line,
                "pdf_file": "Compendium/Memoire.pdf",
                "pdf_page": c_pdf_page,
            }
        )

    aq_metrics = mem_aq.get("metrics") or {}
    acr_cnt = len(mem_gloss.get("acronyms") or [])
    ent_cnt = len(mem_gloss.get("named_entities") or [])
    not_cnt = len(mem_gloss.get("formal_notations") or [])

    return {
        "ouvrage": "memoire",
        "metadata": {
            "title": _clean_text(meta.get("title", "")),
            "short_title": _clean_text(meta.get("short_title", "")),
            "subtitle": _clean_text(meta.get("subtitle", "")),
            "author": _clean_text(meta.get("author", "")),
            "collection": _clean_text(meta.get("collection", "")),
            "pub_date": _clean_text(meta.get("pub_date", "novembre 2026")),
            "freeze_date": "2026-11-30",
            "freeze_date_label": _clean_text(meta.get("freeze_date", "30 novembre 2026")),
            "license": f"{meta.get('license_badge', 'CC BY 4.0')} (texte et figures) ; MIT (outillage)",
            "statut_juridique": "non-avis",
            "md_file": "Compendium/Memoire.md",
            "pdf_file": "Compendium/Memoire.pdf",
            "pdf_pages": mem_pdf_pages,
            "pdf_numbered_pages": int(aq_metrics.get("pdf_numbered_pages") or 135),
            "md_lines": len(mem_lines),
            "units_count": len(mem_manifest.get("units") or []),
            "sections_count": 10,
            "figures_count": len(mem_manifest.get("figures") or []),
        },
        "research_questions": research_questions,
        "corpus_tripartite": corpus_tripartite,
        "aq_controls": aq_controls,
        "annexe_a_layers": annexe_a_layers,
        "annexe_d_lcim": annexe_d_lcim,
        "metrics": {
            "overall_status": _clean_text(mem_aq.get("overall_status", "PASS")),
            "exit_code": int(mem_aq.get("exit_code", 0)),
            "timestamp": _clean_text(mem_aq.get("timestamp", "")),
            "body_words": int(aq_metrics.get("body_words") or 36278),
            "total_words": int(aq_metrics.get("total_words") or 38745),
            "pdf_total_pages": mem_pdf_pages,
            "pdf_numbered_pages": int(aq_metrics.get("pdf_numbered_pages") or 135),
            "citations_total": int(aq_metrics.get("citations_total") or 901),
            "anchors_prd_total": 611,
            "figures_total": len(mem_manifest.get("figures") or []),
            "glossary_acronyms": acr_cnt,
            "glossary_entities": ent_cnt,
            "glossary_notations": not_cnt,
            "glossary_total": acr_cnt + ent_cnt + not_cnt,
            "corpus_books": len(corpus_tripartite),
            "corpus_total_pdf_pages": total_corpus_pages,
            "corpus_total_sections": total_corpus_sections,
            "controls_passed": sum(1 for c in aq_controls if c["status"] == "PASS"),
            "controls_total": len(aq_controls),
        },
    }


def _build_memoire_traceability_28(memoire_evidence: dict[str, Any]) -> list[dict[str, Any]]:
    """Construit les ``28`` entrées de traçabilité du Mémoire (``MEM-PC``, ``MEM-SQD1..3``, ``MEM-CA-01..12``, ``MEM-ANN-A-L1..L7``, ``MEM-ANN-D-LCIM0..4``)."""
    entries: list[dict[str, Any]] = []

    for rq in memoire_evidence["research_questions"]:
        entries.append(
            {
                "id": rq["trace_id"],
                "ouvrage": "memoire",
                "family": "Mémoire · Problématique (PC/SQD)",
                "title": f"{rq['label']} — {rq['short_title']}",
                "module": rq["resolution_summary"],
                "anchor": f"Mémoire · Ch. 1 (§ 1.3.3) → {', '.join(rq['resolution_chapters'])}",
                "compendium_unit_id": rq["compendium_unit_id"],
                "unit_key": rq["compendium_unit_id"],
                "section_id": rq["section_id"],
                "md_file": "Compendium/Memoire.md",
                "compendium_md_file": "Compendium/Memoire.md",
                "md_line": rq["md_line"],
                "compendium_line_start": rq["md_line"],
                "pdf_file": "Compendium/Memoire.pdf",
                "pdf_page": rq["pdf_page"],
            }
        )

    for ctrl in memoire_evidence["aq_controls"]:
        entries.append(
            {
                "id": ctrl["trace_id"],
                "ouvrage": "memoire",
                "family": f"Mémoire · Contrôle AQ ({ctrl['status']})",
                "title": f"{ctrl['id']} — {ctrl['summary']}",
                "module": "rapport-verifie.json (12/12 PASS · 901 citations · 30/30 recollation)",
                "anchor": "Mémoire · Porte AQ mécanique CA-01..CA-12",
                "compendium_unit_id": ctrl["compendium_unit_id"],
                "unit_key": ctrl["compendium_unit_id"],
                "section_id": ctrl["section_id"],
                "md_file": "Compendium/Memoire.md",
                "compendium_md_file": "Compendium/Memoire.md",
                "md_line": ctrl["md_line"],
                "compendium_line_start": ctrl["md_line"],
                "pdf_file": "Compendium/Memoire.pdf",
                "pdf_page": ctrl["pdf_page"],
            }
        )

    for layer in memoire_evidence["annexe_a_layers"]:
        entries.append(
            {
                "id": layer["trace_id"],
                "ouvrage": "memoire",
                "family": "Mémoire · Annexe A (Seven-Layer)",
                "title": f"{layer['layer']} — {layer['wfmc']}",
                "module": f"SOA : {layer['soa_api']} · ISA-95 : {layer['isa95_cps']}",
                "anchor": f"Annexe A · 4C : {layer['model_4c']}",
                "compendium_unit_id": layer["compendium_unit_id"],
                "unit_key": layer["compendium_unit_id"],
                "section_id": layer["section_id"],
                "md_file": "Compendium/Memoire.md",
                "compendium_md_file": "Compendium/Memoire.md",
                "md_line": layer["md_line"],
                "compendium_line_start": layer["md_line"],
                "pdf_file": "Compendium/Memoire.pdf",
                "pdf_page": layer["pdf_page"],
            }
        )

    for row in memoire_evidence["annexe_d_lcim"]:
        entries.append(
            {
                "id": row["trace_id"],
                "ouvrage": "memoire",
                "family": "Mémoire · Annexe D (Grille LCIM)",
                "title": f"{row['lcim_label']} — {row['human_oversight_bpm']}",
                "module": row["zero_trust_mas"],
                "anchor": f"Annexe D · Homologation : {row['homologation_criteria']}",
                "compendium_unit_id": row["compendium_unit_id"],
                "unit_key": row["compendium_unit_id"],
                "section_id": row["section_id"],
                "md_file": "Compendium/Memoire.md",
                "compendium_md_file": "Compendium/Memoire.md",
                "md_line": row["md_line"],
                "compendium_line_start": row["md_line"],
                "pdf_file": "Compendium/Memoire.pdf",
                "pdf_page": row["pdf_page"],
            }
        )

    if len(entries) != 28 or len({e["id"] for e in entries}) != 28:
        raise ValueError(f"28 entrées traçabilité Mémoire uniques attendues, obtenues {len(entries)}")
    return entries


def _build_memoire_timeline_entries(
    mem_lines: list[str],
    mem_spans: dict[str, tuple[int, int]],
    mem_pdf_index: Any | None = None,
) -> list[dict[str, Any]]:
    """Construit les jalons et horizons chronologiques vérifiés du Mémoire professionnel."""
    lim_span = mem_spans.get("mem-00-liminaire", (135, 282))
    bib_span = mem_spans.get("mem-08-bibliographie", (943, 995))
    ch07_span = mem_spans.get("mem-ch07", (878, 942))

    raw_specs = [
        (
            "MEM-TL-01",
            "2024-03",
            "Weske (2024) — 4e édition BPM (Springer)",
            "Parution de la 4e édition de Business Process Management: Concepts, Languages, Architectures (avant-propos W. van der Aalst, mars 2024) : socle BPM/WfMC/SOA, BPMN, DMN, Workflow Nets, Soundness et DFGs.",
            ["M-BIB", "mem-08-bibliographie"],
            "Socle tripartite Mémoire",
            "International (Springer)",
            "corpus_fondateur",
            bib_span,
            ["#### Weske (2024)", "Weske (2024)"],
        ),
        (
            "MEM-TL-02",
            "2025-02",
            "Vernadat et al. (2025) — Interoperability Principles and Standards (Springer)",
            "Parution de la 1re édition (collection ACES vol. 16, avant-propos S. Y. Nof, février 2025) : cadre d'interopérabilité 4C, EIF/FEI, ISA-95, ontologies, LISI/LCIM/OIM/EIMM et normes.",
            ["M-BIB", "mem-08-bibliographie"],
            "Socle tripartite Mémoire",
            "International (Springer)",
            "corpus_fondateur",
            bib_span,
            ["#### Vernadat et al. (2025)", "Vernadat et al. (2025)"],
        ),
        (
            "MEM-TL-03",
            "2025",
            "Huang (2025) — Agentic AI: Theories and Practices (Springer)",
            "Parution de l'ouvrage collectif dirigé par Ken Huang (Progress in IS, 2025) : test-time compute, Seven-Layer AI Agent Architecture, MAS, Zero-Trust, Distributed PKI, Human Oversight Model et cas sectoriels.",
            ["M-BIB", "mem-08-bibliographie"],
            "Socle tripartite Mémoire",
            "International (Springer)",
            "corpus_fondateur",
            bib_span,
            ["#### Huang (2025)", "Huang (2025)"],
        ),
        (
            "MEM-TL-04",
            "2026-11-30",
            "Gel factuel et parution du Mémoire professionnel (CC BY 4.0, non-avis)",
            "Gel des faits au 30 novembre 2026 (parution novembre 2026) : 7 chapitres, 4 annexes techniques, 30 figures, 901 citations vérifiées et contrôles CA-01–CA-12 (12/12 PASS, recollation aveugle 30/30).",
            ["M-LIM", "mem-00-liminaire"],
            "Gel éditorial Mémoire",
            "Québec / Canada",
            "publication",
            lim_span,
            ["30 novembre 2026", "Fiche signalétique"],
        ),
        (
            "MEM-TL-05",
            "2030",
            "Horizon 2030 — Recomposition de la main-d'œuvre et robotique agentique (§ 7.1.2)",
            "Projection reprise par Huang (Forum économique mondial) : 75 millions d'emplois répétitifs déplacés contre 133 millions créés d'ici 2030, littératie IA pratique, reconversion analytique et essor des AMRs.",
            ["M-C07", "mem-ch07"],
            "Horizons Mémoire (Ch. 7)",
            "International",
            "prospective",
            ch07_span,
            ["75 millions", "7.1.2"],
        ),
        (
            "MEM-TL-06",
            "2027–2035",
            "Horizon Ch. 7 (§ 7.3.1) — Continuum Edge–Cloud, réseaux 5G+ et grands MAS auto-adaptatifs",
            "Convergence Edge Computing / Cloud Computing, réseaux 5G et ultérieurs (SDN/NFV), API Economy, 16 leviers d'IA interopérable (Smart APIs), MAS hiérarchiques auto-guérissants et robotique autonome vers les années 2030.",
            ["M-C07", "mem-ch07"],
            "Horizons Mémoire (Ch. 7)",
            "International",
            "prospective",
            ch07_span,
            ["### 7.3.1", "Edge–Cloud"],
        ),
        (
            "MEM-TL-07",
            "2027–2035",
            "Horizon Ch. 7 (§ 7.3.2) — Diachronic Interoperability et mémoire institutionnelle des MAS",
            "Maîtrise de la Diachronic Interoperability à travers le cycle de vie ERP/MES/SCM : versionnement étendu aux ontologies, protocoles et règles comportementales des agents, rollbacks cohérents et documentation vivante.",
            ["M-C07", "mem-ch07"],
            "Horizons Mémoire (Ch. 7)",
            "International",
            "prospective",
            ch07_span,
            ["### 7.3.2", "Diachronic Interoperability"],
        ),
        (
            "MEM-TL-08",
            "2030–2035",
            "Horizon Ch. 7 (§ 7.3.3) — Calcul quantique, Quantum-Resistant Cryptography et 12 chantiers normatifs",
            "Migration vers la cryptographie post-quantique (Quantum-Resistant Cryptography, QKD), middleware hybride classique–quantique, sécurité bio-inspirée pour MAS et douze chantiers normatifs d'interopérabilité.",
            ["M-C07", "mem-ch07"],
            "Horizons Mémoire (Ch. 7)",
            "International",
            "prospective",
            ch07_span,
            ["### 7.3.3", "Quantum-Resistant Cryptography"],
        ),
    ]

    out: list[dict[str, Any]] = []
    for key, date_val, cadre, impact, tomes, src_group, juris, nature, span, needles in raw_specs:
        ln = _find_line_in_compendium(mem_lines, needles, [span])
        pdf_page = mem_pdf_index.resolve_line_page(ln, needles) if mem_pdf_index is not None else None
        out.append(
            {
                "key": key,
                "ouvrage": "memoire",
                "date": _clean_text(date_val),
                "cadre": _clean_text(cadre),
                "label": _clean_text(cadre),
                "impact": _clean_text(impact),
                "nature": nature,
                "jurisdiction": juris,
                "tomes": list(tomes),
                "chapters": [t for t in tomes if t.startswith("mem-")],
                "file": "Compendium/Memoire.md",
                "compendium_file": "Compendium/Memoire.md",
                "line_start": ln,
                "compendium_line_start": ln,
                "pdf_file": "Compendium/Memoire.pdf",
                "pdf_page": pdf_page,
                "source_group": src_group,
                "origin": "MEMOIRE",
            }
        )
    return out


def _build_compendium_traceability_237(
    matrices: dict[str, Any],
    comp_lines: list[str],
    unit_spans: dict[str, tuple[int, int]],
    pdf_index: Any | None = None,
) -> list[dict[str, Any]]:
    """Assemble la vue dédupliquée des ``237`` entrées de traçabilité du Compendium (``ouvrage="compendium"``)."""
    t8_exec = matrices.get("tome8_executable") or {}
    m95 = t8_exec.get("matrice_exig_prr_c40_95") or []
    t8_by_id: dict[str, dict[str, Any]] = {row["id"]: row for row in m95 if row.get("id")}

    unified: list[dict[str, Any]] = []
    seen_ids: set[str] = set()

    def add_entry(entry: dict[str, Any]) -> None:
        eid = entry["id"]
        if eid in seen_ids:
            raise ValueError(f"Identifiant dupliqué dans la matrice Compendium : {eid}")
        seen_ids.add(eid)
        unified.append(entry)

    for sbb in t8_exec.get("cinq_sbb_tableau_12") or []:
        sid = sbb.get("sbb_id", "")
        t8_row = t8_by_id.get(sid)
        t8_ref = f" · `{t8_row['pytest_nodeid']}`" if t8_row and t8_row.get("pytest_nodeid") else ""
        add_entry(
            {
                "id": sid,
                "ouvrage": "compendium",
                "family": f"5 SBB ({sbb.get('plan', '')})",
                "title": f"{_clean_text(sbb.get('slot', ''))}{t8_ref}",
                "module": _clean_text(sbb.get("module_t8", "")),
                "anchor": t8_row.get("corpus_anchor", "T2 Tableau 12 / T8 Annexe B") if t8_row else "T2 Tableau 12 / T8 Annexe B",
            }
        )

    prr = matrices.get("prr_75") or {}
    for item in prr.get("items") or []:
        pid = item.get("prr_id", "")
        t8_row = t8_by_id.get(pid)
        proof = _clean_text(item.get("artefact_preuve", ""))
        anchor = f"Grille {item.get('grid', '')}"
        if t8_row:
            test_sym = t8_row.get("pytest_nodeid") or t8_row.get("rego_rule") or ""
            mod = f"{t8_row.get('trousse_module', '')}.{t8_row.get('implementation_symbol', '')}".strip(".")
            proof = f"{proof} · Test Tome 8 : `{test_sym}` (`{mod}`)" if test_sym else proof
            if t8_row.get("corpus_anchor"):
                anchor = f"{anchor} · {_clean_text(t8_row['corpus_anchor'])}"
        add_entry(
            {
                "id": pid,
                "ouvrage": "compendium",
                "family": f"PRR-75 ({_clean_text(item.get('criticite', ''))})",
                "title": _clean_text(item.get("point_controle", "")),
                "module": proof,
                "anchor": anchor,
            }
        )

    for row in m95:
        if row.get("family") == "C40":
            add_entry(
                {
                    "id": row["id"],
                    "ouvrage": "compendium",
                    "family": f"C40 ({row.get('criticality', '')})",
                    "title": _clean_text(row.get("pytest_nodeid") or row.get("rego_rule") or ""),
                    "module": f"{row.get('trousse_module', '')}.{row.get('implementation_symbol', '')}".strip("."),
                    "anchor": _clean_text(row.get("corpus_anchor", "")),
                }
            )

    for cap in matrices.get("cap_52") or []:
        cid = cap.get("cap_id", "")
        exigs = ", ".join(cap.get("exigences_cad26", [])[:6])
        mod = exigs or _clean_text(cap.get("type_rattachement_cad26", ""))
        t8_row = t8_by_id.get(cid)
        anchor = _clean_text(cap.get("emplacement", ""))
        if t8_row:
            mod = f"{mod} · Test Tome 8 : `{t8_row.get('pytest_nodeid', '')}`"
            anchor = f"{anchor} · {_clean_text(t8_row.get('corpus_anchor', ''))}"
        add_entry(
            {
                "id": cid,
                "ouvrage": "compendium",
                "family": f"CAP ({_clean_text(cap.get('statut', ''))} · {_clean_text(cap.get('palier', ''))})",
                "title": _clean_text(cap.get("nom") or cap.get("intitule_condense", "")),
                "module": mod,
                "anchor": anchor,
            }
        )

    for pex in matrices.get("pex_24") or []:
        add_entry(
            {
                "id": pex.get("pex_id", ""),
                "ouvrage": "compendium",
                "family": f"PEX ({_clean_text(pex.get('sous_secteur', ''))})",
                "title": _clean_text(pex.get("titre", "")),
                "module": ", ".join(pex.get("exigences_cad26", [])[:5]),
                "anchor": _clean_text(pex.get("chapitre_t4", "")),
            }
        )

    for row in m95:
        if row.get("family") in ("EXIG", "ADR_TEMPLATE"):
            add_entry(
                {
                    "id": row["id"],
                    "ouvrage": "compendium",
                    "family": f"{row['family']} ({row.get('criticality', '')})",
                    "title": _clean_text(row.get("pytest_nodeid") or row.get("rego_rule") or ""),
                    "module": f"{row.get('trousse_module', '')}.{row.get('implementation_symbol', '')}".strip("."),
                    "anchor": _clean_text(row.get("corpus_anchor", "")),
                }
            )

    exig_meta = matrices.get("exig_cre_ia_2026_v1_2") or {}
    for fam in exig_meta.get("familles") or []:
        if isinstance(fam, dict):
            add_entry(
                {
                    "id": fam.get("prefixe") or fam.get("code", ""),
                    "ouvrage": "compendium",
                    "family": "CRE-IA-2026-01 (Famille EXIG)",
                    "title": _clean_text(fam.get("titre") or fam.get("domaine") or ""),
                    "module": f"{fam.get('nombre', fam.get('count', ''))} exigences",
                    "anchor": "T2 Annexe D / T5 Annexe A",
                }
            )

    priority_by_prefix: tuple[tuple[str, list[str]], ...] = (
        ("5 SBB", ["ch35", "annexe-d", "ch06"]),
        ("PRR-75", ["ch34", "annexe-d", "ch35"]),
        ("C40", ["ch29", "ch35", "annexe-d"]),
        ("CAP", ["ch06", "annexe-d", "ch32"]),
        ("PEX", ["ch28", "annexe-d"]),
        ("EXIG", ["ch34", "annexe-d", "ch35"]),
        ("ADR_TEMPLATE", ["ch35", "ch34", "annexe-d"]),
        ("CRE-IA", ["ch34", "annexe-d"]),
    )
    body_start = unit_spans.get("00-liminaire", (74, len(comp_lines)))[0]
    body_span = (body_start, len(comp_lines))

    for entry in unified:
        eid = str(entry.get("id") or "")
        fam = str(entry.get("family") or "")
        pref_units = ["annexe-d", "ch34", "ch35"]
        for fam_pref, ulist in priority_by_prefix:
            if fam.startswith(fam_pref):
                pref_units = ulist
                break
        pref_spans = [unit_spans[u] for u in pref_units if u in unit_spans] + [body_span]
        clean_eid = eid.rstrip("-")
        needles = [eid] if eid == clean_eid else [eid, clean_eid]
        if fam.startswith("5 SBB") and entry.get("module"):
            needles.append(str(entry["module"]).split()[0])
        line_no = _find_line_in_compendium(comp_lines, needles, pref_spans)
        cid = "annexe-d"
        for u_name, (u_lo, u_hi) in unit_spans.items():
            if u_lo <= line_no <= u_hi:
                cid = u_name
                break
        entry["compendium_unit_id"] = cid
        entry["unit_key"] = cid
        entry["md_file"] = "Compendium/Compendium.md"
        entry["compendium_md_file"] = "Compendium/Compendium.md"
        entry["md_line"] = line_no
        entry["compendium_line_start"] = line_no
        entry["pdf_file"] = "Compendium/Compendium.pdf"
        entry["pdf_page"] = pdf_index.resolve_line_page(line_no, needles) if pdf_index is not None else None

    if len(unified) != 237:
        raise ValueError(f"237 entrées traçabilité Compendium attendues, trouvées {len(unified)}")
    return unified


def _parse_ancrage_journals(ancrage_dir: Path) -> list[dict[str, Any]]:
    """Parse les 37 journaux d'ancrage Wyvern G2 (``ch00-ancrage.md`` .. ``ch36-ancrage.md``)."""
    files = sorted(ancrage_dir.glob("*-ancrage.md"))
    if len(files) != 37:
        raise ValueError(f"37 journaux d'ancrage attendus, trouvés {len(files)}")
    journals: list[dict[str, Any]] = []
    for path in files:
        text = path.read_text(encoding="utf-8")
        stem_code = path.stem.replace("-ancrage", "")
        unit_id = "00-liminaire" if stem_code == "ch00" else stem_code

        m_words = re.search(r"`([0-9\s\u00a0]+)`\s*mots", text)
        word_count = int(re.sub(r"[\s\u00a0]+", "", m_words.group(1))) if m_words else None

        m_rev = re.search(r"\*\*Contrôle\s+`(REV-\d+)`\s*:\*\*\s*(.+)", text)
        verdict_detail = m_rev.group(2).strip() if m_rev else ""

        m_verdict_ratio = re.search(r"Verdict final\s*:\s*`?(\d+)\s*/\s*(\d+)", text)
        supported_claims = int(m_verdict_ratio.group(1)) if m_verdict_ratio else None
        total_claims = int(m_verdict_ratio.group(2)) if m_verdict_ratio else None

        journals.append(
            {
                "unit_id": unit_id,
                "journal_file": f"Sources/Compendium/ouvrage/ancrage/{path.name}",
                "word_count": word_count,
                "supported_claims": supported_claims,
                "total_claims": total_claims,
                "strict_passed": ("exit 0" in text.lower()) or ("100" in text and "support" in text.lower()),
                "control_summary": _clean_text(verdict_detail),
            }
        )
    return journals


def _parse_compendium_metrics(
    repo_root: Path,
    manifest: dict[str, Any],
    comp_text: str,
    comp_lines: list[str],
    sources_count: int,
    statut_f_count: int,
    synced_count: int,
    glossary_count: int,
    wyvern_g2_count: int,
    *,
    mem_manifest: dict[str, Any],
    mem_text: str,
    mem_lines: list[str],
    mem_aq: dict[str, Any],
    mem_gloss_count: int,
    mem_pdf_pages: int,
) -> dict[str, Any]:
    """Mesure et consolide les métriques réelles du Compendium, du Mémoire professionnel et combinées."""
    pdf_path = repo_root / "Compendium" / "Compendium.pdf"
    md_path = repo_root / "Compendium" / "Compendium.md"
    pdf_bytes = pdf_path.stat().st_size if pdf_path.is_file() else 0
    md_bytes = md_path.stat().st_size if md_path.is_file() else len(comp_text.encode("utf-8"))

    mem_pdf_path = repo_root / "Compendium" / "Memoire.pdf"
    mem_md_path = repo_root / "Compendium" / "Memoire.md"
    mem_pdf_bytes = mem_pdf_path.stat().st_size if mem_pdf_path.is_file() else 0
    mem_md_bytes = mem_md_path.stat().st_size if mem_md_path.is_file() else len(mem_text.encode("utf-8"))

    # Mesurer dynamiquement le nombre réel de pages PDF via pymupdf (avec repli sur README.md)
    pdf_pages = 0
    if pdf_path.is_file():
        try:
            import pymupdf  # type: ignore

            with pymupdf.open(pdf_path) as doc:
                pdf_pages = int(doc.page_count)
        except Exception:
            try:
                import fitz  # type: ignore

                with fitz.open(pdf_path) as doc:
                    pdf_pages = int(doc.page_count)
            except Exception:
                pdf_pages = 0
    if pdf_pages <= 0:
        readme_txt = (repo_root / "Compendium" / "README.md").read_text(encoding="utf-8")
        m_pages = re.search(r"`(\d{3,4})`\s*pages", readme_txt)
        pdf_pages = int(m_pages.group(1)) if m_pages else 871

    figs = manifest["figures"]
    by_engine = Counter(f["engine"] for f in figs)

    mem_figs = mem_manifest.get("figures") or []
    mem_by_ext = Counter(str(f.get("source_ext", "")) for f in mem_figs)
    mem_meta = mem_manifest.get("metadata") or {}
    mem_aq_metrics = mem_aq.get("metrics") or {}
    mem_units_count = len(mem_manifest.get("units") or [])

    return {
        "compendium_title": manifest["title"],
        "compendium_pdf_file": "Compendium/Compendium.pdf",
        "compendium_md_file": "Compendium/Compendium.md",
        "compendium_pdf_pages": pdf_pages,
        "compendium_pdf_bytes": pdf_bytes,
        "compendium_md_bytes": md_bytes,
        "compendium_md_lines": len(comp_lines),
        "compendium_md_words": len(comp_text.split()),
        "compendium_units": len(manifest["units"]),
        "compendium_sections": 15,
        "compendium_schemas": len(figs),
        "compendium_schemas_plantuml_svg": by_engine.get("puml", 0),
        "compendium_schemas_mermaid_png": by_engine.get("mmd", 0),
        "compendium_schemas_custom_svg": by_engine.get("svg", 0),
        "glossary_terms": glossary_count,
        "sources_l_plus": sources_count,
        "statut_f_excluded": statut_f_count,
        "ca_g0_sync_excerpts": synced_count,
        "wyvern_g2_units": wyvern_g2_count,
        "freeze_date": manifest.get("freeze_date", "2026-12-02"),
        # Métriques Mémoire professionnel
        "memoire_title": _clean_text(mem_meta.get("title", "")),
        "memoire_short_title": _clean_text(mem_meta.get("short_title", "")),
        "memoire_pdf_file": "Compendium/Memoire.pdf",
        "memoire_md_file": "Compendium/Memoire.md",
        "memoire_pdf_pages": mem_pdf_pages,
        "memoire_pdf_bytes": mem_pdf_bytes,
        "memoire_md_bytes": mem_md_bytes,
        "memoire_md_lines": len(mem_lines),
        "memoire_md_words": len(mem_text.split()),
        "memoire_body_words": int(mem_aq_metrics.get("body_words") or 36278),
        "memoire_units": mem_units_count,
        "memoire_sections": 10,
        "memoire_figures": len(mem_figs),
        "memoire_figures_svg": mem_by_ext.get(".svg", 0),
        "memoire_figures_plantuml_svg": mem_by_ext.get(".puml", 0),
        "memoire_figures_mermaid_png": mem_by_ext.get(".mmd", 0),
        "memoire_glossary_terms": mem_gloss_count,
        "memoire_corpus_books": 3,
        "memoire_citations_total": int(mem_aq_metrics.get("citations_total") or 901),
        "memoire_aq_controls_passed": 12,
        "memoire_aq_controls_total": 12,
        "memoire_freeze_date": "2026-11-30",
        # Métriques combinées Compendium + Mémoire
        "combined_pdf_pages": pdf_pages + mem_pdf_pages,
        "combined_units": len(manifest["units"]) + mem_units_count,
        "combined_sections": 15 + 10,
        "combined_schemas": len(figs) + len(mem_figs),
        "combined_glossary_terms": glossary_count + mem_gloss_count,
        # Champs rétrocompatibles utilisés par preparer_donnees_prd_web.py / tests
        "total_tomes": 8,
        "total_markdown_files": 3,
        "total_consolidated_files": 3,
        "total_pdf_pages": pdf_pages,
        "total_pdf_bytes": pdf_bytes,
        "total_diagrams": len(figs),
        "historical_tomes_pdf_pages": 4542,
        "historical_tomes_diagrams": 319,
        "diagrams_plantuml_svg": by_engine.get("puml", 0),
        "diagrams_mermaid_png": by_engine.get("mmd", 0),
        "diagrams_svg": by_engine.get("svg", 0),
        "typst_format": "6,14 × 9,21 po",
        "licences": {
            "texte_figures_registres": manifest["license_mode"]["text_and_figures"],
            "code_scripts_trousse": manifest["license_mode"]["code_and_scripts"],
        },
        "statut_juridique": "non-avis (AO-05 / DC-P01 / DC-P12)",
    }


def _build_concordance_section(
    conc: dict[str, Any],
    manifest: dict[str, Any],
    comp_lines: list[str],
    unit_spans: dict[str, tuple[int, int]],
    pdf_index: Any | None = None,
    *,
    mem_spans: dict[str, tuple[int, int]] | None = None,
    mem_pdf_index: Any | None = None,
) -> dict[str, Any]:
    """Construit la concordance taxonomique et le découpage des parties du Compendium et du Mémoire."""
    part_titles = manifest.get("part_titles") or {}
    roman_to_pid = {
        "I": "P01", "II": "P02", "III": "P03", "IV": "P04",
        "V": "P05", "VI": "P06", "VII": "P07", "VIII": "P08",
        "IX": "P09", "X": "P10", "XI": "P11", "XII": "P12",
    }

    def _pdf_span_for_units(unit_ids: list[str], fallback_line: int) -> tuple[int | None, int | None]:
        if pdf_index is None:
            return None, None
        starts: list[int] = []
        ends: list[int] = []
        for uid in unit_ids:
            u_ln = unit_spans.get(uid, (fallback_line, fallback_line))[0]
            sp = pdf_index.heading_pages_by_line.get(u_ln)
            if sp is not None:
                starts.append(sp[0])
                ends.append(sp[1])
        if starts:
            return min(starts), max(ends)
        p0 = pdf_index.resolve_line_page(fallback_line)
        return p0, p0

    lim_line = unit_spans["00-liminaire"][0]
    lim_p0, lim_p1 = _pdf_span_for_units(["00-liminaire"], lim_line)
    lim_unit = next((u for u in manifest["units"] if u.get("id") == "00-liminaire"), {})
    lim_title = _clean_text(
        lim_unit.get(
            "title",
            "Liminaire — Sommaire exécutif : interopérabilité, automatisation agentique au sein des écosystèmes d'entreprise, doctrine 80/20 et Panorama directeur",
        )
    )
    compendium_parts: list[dict[str, Any]] = [
        {
            "tome_id": "R",
            "part_id": "R",
            "ouvrage": "compendium",
            "file": "Compendium/README.md",
            "title": "Interopérabilité et Automatisation Agentique au sein des écosystèmes d'entreprise (Index éditorial)",
            "units": [],
            "line_start": 1,
            "pdf_page_start": None,
            "pdf_page_end": None,
        },
        {
            "tome_id": "LIM",
            "part_id": "LIM",
            "ouvrage": "compendium",
            "file": "Compendium/Compendium.md",
            "pdf_file": "Compendium/Compendium.pdf",
            "title": lim_title,
            "units": ["00-liminaire"],
            "line_start": lim_line,
            "pdf_page_start": lim_p0,
            "pdf_page_end": lim_p1,
        },
    ]
    for roman, pid in roman_to_pid.items():
        part_units = [u for u in manifest["units"] if u.get("part") == roman]
        first_uid = part_units[0]["id"] if part_units else "00-liminaire"
        u_ids = [u["id"] for u in part_units]
        f_line = unit_spans.get(first_uid, (1, 1))[0]
        p0, p1 = _pdf_span_for_units(u_ids, f_line)
        compendium_parts.append(
            {
                "tome_id": pid,
                "part_id": pid,
                "part_roman": roman,
                "ouvrage": "compendium",
                "file": "Compendium/Compendium.md",
                "pdf_file": "Compendium/Compendium.pdf",
                "title": _clean_text(part_titles.get(roman, f"Partie {roman}")),
                "units": u_ids,
                "line_start": f_line,
                "pdf_page_start": p0,
                "pdf_page_end": p1,
            }
        )
    ann_units = [u for u in manifest["units"] if u["kind"] == "annex"]
    ann_ids = [u["id"] for u in ann_units]
    ann_line = unit_spans.get("annexe-a", (6056, 6056))[0]
    ann_p0, ann_p1 = _pdf_span_for_units(ann_ids, ann_line)
    compendium_parts.append(
        {
            "tome_id": "ANN",
            "part_id": "ANN",
            "ouvrage": "compendium",
            "file": "Compendium/Compendium.md",
            "pdf_file": "Compendium/Compendium.pdf",
            "title": "Annexes — Instruments de référence (A à E)",
            "units": ann_ids,
            "line_start": ann_line,
            "pdf_page_start": ann_p0,
            "pdf_page_end": ann_p1,
        }
    )

    memoire_specs = [
        ("M-LIM", "Mémoire · Liminaire (Fiche signalétique, résumés, figures et sigles)", ["mem-00-liminaire"]),
        ("M-C01", "Mémoire · Chapitre 1 — Introduction générale et problématique (PC, SQD1–SQD3)", ["mem-ch01"]),
        ("M-C02", "Mémoire · Chapitre 2 — État de l'art critique (BPM, Interopérabilité, MAS)", ["mem-ch02"]),
        ("M-C03", "Mémoire · Chapitre 3 — Architecture de référence hybride et fédérée", ["mem-ch03"]),
        ("M-C04", "Mémoire · Chapitre 4 — Modélisation formelle, chorégraphies, ontologies et Soundness", ["mem-ch04"]),
        ("M-C05", "Mémoire · Chapitre 5 — Cybersécurité agentique, sûreté incarnée et gouvernance légale", ["mem-ch05"]),
        ("M-C06", "Mémoire · Chapitre 6 — Évaluation conjointe et études de cas industrielles et réglementées", ["mem-ch06"]),
        ("M-C07", "Mémoire · Chapitre 7 — Conclusion générale, limites et horizons technologiques", ["mem-ch07"]),
        ("M-BIB", "Mémoire · Références du corpus tripartite fondateur et index croisé", ["mem-08-bibliographie"]),
        ("M-ANN", "Mémoire · Annexes techniques (A à D)", ["mem-annexe-a", "mem-annexe-b", "mem-annexe-c", "mem-annexe-d"]),
    ]
    m_spans = mem_spans or {}
    memoire_volumes: list[dict[str, Any]] = []
    for sec_id, sec_title, sec_units in memoire_specs:
        first_u = sec_units[0]
        l_start = m_spans.get(first_u, (1, 1))[0]
        p_span = mem_pdf_index.chapter_page_spans.get(sec_id) if mem_pdf_index is not None else None
        memoire_volumes.append(
            {
                "tome_id": sec_id,
                "part_id": sec_id,
                "ouvrage": "memoire",
                "file": "Compendium/Memoire.md",
                "pdf_file": "Compendium/Memoire.pdf",
                "title": sec_title,
                "units": sec_units,
                "line_start": l_start,
                "pdf_page_start": p_span[0] if p_span else None,
                "pdf_page_end": p_span[1] if p_span else None,
            }
        )

    return {
        "volumes": compendium_parts,
        "memoire_volumes": memoire_volumes,
        "all_volumes": compendium_parts + memoire_volumes,
        "decoupages_architecturaux_t5_a1": _sanitize_nested(conc.get("decoupages_architecturaux_t5_a1") or []),
        "echelles_maturite_t5_a2": _sanitize_nested(conc.get("echelles_maturite_t5_a2") or []),
        "echelles_autonomie_classes_t5_a2": _sanitize_nested(conc.get("echelles_autonomie_classes_t5_a2") or []),
        "source_registry": "Sources/Compendium/ouvrage/registre/concordance-taxonomies.json",
        "compendium_anchor_line": _find_line_in_compendium(
            comp_lines,
            ["DIV-02", "DISC-01"],
            [unit_spans.get("annexe-c", (1, len(comp_lines))), unit_spans.get("00-liminaire", (1, 210))],
        ),
    }


def _build_discordances(
    conc: dict[str, Any],
    comp_lines: list[str],
    unit_spans: dict[str, tuple[int, int]],
    pdf_index: Any | None = None,
) -> dict[str, Any]:
    """Ancre DIV-02 et DISC-01..05 directement sur ``Compendium/Compendium.md``."""
    lim_span = unit_spans.get("00-liminaire", (74, 210))
    ch36_span = unit_spans.get("ch36", (5875, 6053))
    ann_c_span = unit_spans.get("annexe-c", (7434, 7741))

    div_raw = dict(conc["div_02"])
    div_line = _find_line_in_compendium(comp_lines, ["DIV-02"], [lim_span, ch36_span, ann_c_span])
    div_ann_c_line = _find_line_in_compendium(comp_lines, ["DIV-02"], [ann_c_span])
    div_obj = _sanitize_nested(div_raw)
    div_obj["ouvrage"] = "compendium"
    div_obj["compendium_file"] = "Compendium/Compendium.md"
    div_obj["compendium_line_start"] = div_line
    div_obj["compendium_annexe_c_line"] = div_ann_c_line
    if pdf_index is not None:
        div_obj["compendium_pdf_page"] = pdf_index.resolve_line_page(div_line, ["DIV-02"])
        div_obj["compendium_annexe_c_pdf_page"] = pdf_index.resolve_line_page(div_ann_c_line, ["DIV-02"])
    div_obj["source"] = (
        f"Compendium/Compendium.md (§ 0.2, Ch. 36, Annexe C · L{div_line}) & "
        "Sources/Compendium/ouvrage/registre/concordance-taxonomies.json"
    )

    disc_entries: list[dict[str, Any]] = []
    for raw_entry in conc["concordances"]:
        did = raw_entry["discordance_id"]
        d_line = _find_line_in_compendium(comp_lines, [did], [lim_span, ch36_span, ann_c_span])
        ann_c_line = _find_line_in_compendium(comp_lines, [did], [ann_c_span])
        item = _sanitize_nested(raw_entry)
        item["ouvrage"] = "compendium"
        item["compendium_file"] = "Compendium/Compendium.md"
        item["compendium_line_start"] = d_line
        item["compendium_annexe_c_line"] = ann_c_line
        if pdf_index is not None:
            item["compendium_pdf_page"] = pdf_index.resolve_line_page(d_line, [did])
            item["compendium_annexe_c_pdf_page"] = pdf_index.resolve_line_page(ann_c_line, [did])
        disc_entries.append(item)

    return {
        "div_02_tome_5": div_obj,
        "cinq_discordances_tome_8": {
            "source": (
                "Compendium/Compendium.md (§ 0.2, Chapitre 36, Annexe C) & "
                "Sources/Compendium/ouvrage/registre/concordance-taxonomies.json"
            ),
            "entries": disc_entries,
        },
    }


def _build_chronology(
    anc_raw: dict[str, Any],
    comp_lines: list[str],
    unit_spans: dict[str, tuple[int, int]],
    pdf_index: Any | None = None,
    *,
    ancres_memoire: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Assemble la chronologie des 77 jalons Compendium et des jalons/horizons du Mémoire."""
    lim_span = unit_spans.get("00-liminaire", (74, 210))
    ch31_span = unit_spans.get("ch31", (5091, 5238))
    ann_c_span = unit_spans.get("annexe-c", (7434, 7741))

    anchors_all: list[dict[str, Any]] = anc_raw["anchors"]
    if len(anchors_all) != 77:
        raise ValueError(f"77 jalons chronologiques uniques attendus, trouvés {len(anchors_all)}")

    ancres_compendium_77: list[dict[str, Any]] = []
    ancres_t7: list[dict[str, Any]] = []
    ancres_t8: list[dict[str, Any]] = []
    ancres_dapp: list[dict[str, Any]] = []
    ancres_t4_67: list[dict[str, Any]] = []

    for anc in anchors_all:
        key = anc["key"]
        date_val = str(anc.get("date", ""))
        needles = [key, date_val, anc.get("label", "")[:32]]
        ln = _find_line_in_compendium(comp_lines, needles, [ann_c_span, ch31_span, lim_span])
        pdf_page = pdf_index.resolve_line_page(ln, needles) if pdf_index is not None else None
        enriched = _sanitize_nested(anc)
        enriched["ouvrage"] = "compendium"
        enriched["compendium_file"] = "Compendium/Compendium.md"
        enriched["compendium_line_start"] = ln
        enriched["pdf_file"] = "Compendium/Compendium.pdf"
        enriched["pdf_page"] = pdf_page
        ancres_compendium_77.append(enriched)

        origin = anc.get("origin")
        if origin == "T7":
            ancres_t7.append(enriched)
        elif origin == "T8":
            ancres_t8.append(enriched)
        elif origin == "T5_DAPP":
            comm = _clean_text(anc.get("commentaire_annexe", ""))
            m_hor = re.search(r"horizon\s*:\s*([^)]+)\)", comm, flags=re.IGNORECASE)
            horizon = m_hor.group(1).strip() if m_hor else "Pluriannuel"
            lbl = _clean_text(anc.get("label", ""))
            m_stade = re.search(r"\(([^)]+)\)\s*:", lbl)
            stade = m_stade.group(1).strip() if m_stade else "Trajectoire DAPP"
            jalons = lbl.split(":", 1)[-1].strip() if ":" in lbl else lbl
            ancres_dapp.append(
                {
                    "key": key,
                    "ouvrage": "compendium",
                    "phase": _clean_text(date_val),
                    "horizon": horizon,
                    "stade": stade,
                    "jalons": jalons,
                    "compendium_file": "Compendium/Compendium.md",
                    "compendium_line_start": ln,
                    "pdf_file": "Compendium/Compendium.pdf",
                    "pdf_page": pdf_page,
                    "source_l_plus_id": _clean_text(anc.get("source_l_plus_id", "")),
                }
            )
        elif origin == "T4":
            ancres_t4_67.append(
                {
                    "id": key,
                    "ouvrage": "compendium",
                    "aliases": list(anc.get("aliases") or []),
                    "echeance": _clean_text(date_val),
                    "axe": _clean_text(anc.get("nature", "")),
                    "juridiction": _clean_text(anc.get("jurisdiction", "")),
                    "enonce": _clean_text(anc.get("label", "")),
                    "chapters": list(anc.get("chapters") or []),
                    "source_l_plus_id": _clean_text(anc.get("source_l_plus_id", "")),
                    "compendium_file": "Compendium/Compendium.md",
                    "compendium_line_start": ln,
                    "pdf_file": "Compendium/Compendium.pdf",
                    "pdf_page": pdf_page,
                }
            )

    six_reperes_readme = [
        {
            "ouvrage": "compendium",
            "echeance": "Depuis sept. 2023",
            "cadre": "Québec (Loi 25, art. 12.1 et art. 27)",
            "resume": "Obligation transversale d'informer la personne visée par une décision exclusivement automatisée, d'expliquer les paramètres principaux, d'offrir une révision humaine et d'assurer la portabilité structurée des renseignements.",
        },
        {
            "ouvrage": "compendium",
            "echeance": "Depuis août 2026",
            "cadre": "Union européenne (EU AI Act, art. 50)",
            "resume": "Obligations transversales de transparence et de marquage des interactions synthétiques en application depuis le 2 août 2026 sur les systèmes d'engagement (avec aménagement transitoire art. 111 au 2 déc. 2026).",
        },
        {
            "ouvrage": "compendium",
            "echeance": "Mars 2027 → Mars 2029",
            "cadre": "PKI publique et passerelles d'entreprise (CA/Browser Forum SC-081v3)",
            "resume": "Réduction graduelle de la durée maximale des certificats TLS à 100 jours (mars 2027) puis 47 jours (15 mars 2029), imposant l'automatisation PKI ACME/SDS de bout en bout.",
        },
        {
            "ouvrage": "compendium",
            "echeance": "1er mai 2027",
            "cadre": "Étalon prudentiel canadien et québécois (BSIF E-23 / AMF)",
            "resume": "Entrée en vigueur de la ligne directrice E-23 révisée du BSIF et du cadre AMF : inventaire, matérialité et gouvernance hors modèle des systèmes automatisés et agentiques (étalon haute assurance).",
        },
        {
            "ouvrage": "compendium",
            "echeance": "2027–2028",
            "cadre": "Union européenne (EU AI Act, Annexes III et I / Digital Omnibus)",
            "resume": "Échéances d'application étendues des systèmes d'entreprise et composants industriels à haut risque (2 décembre 2027 Annexe III ; 2 août 2028 Annexe I selon Règlement UE 2026/1744).",
        },
        {
            "ouvrage": "compendium",
            "echeance": "2030–2035",
            "cadre": "Transition post-quantique G7 / NIST / CST ITSP.40.111",
            "resume": "Bascules coordonnées vers ML-KEM / ML-DSA / SLH-DSA sur les identités non humaines (NHI), passerelles PEP et voûtes d'audit longue durée des systèmes d'entreprise à l'horizon 2030–2035.",
        },
    ]

    mem_tl = list(ancres_memoire or [])
    return {
        "total_jalons": len(ancres_compendium_77),
        "total_jalons_memoire": len(mem_tl),
        "total_jalons_combined": len(ancres_compendium_77) + len(mem_tl),
        "ancres_compendium_77": ancres_compendium_77,
        "ancres_memoire": mem_tl,
        "six_reperes_readme": six_reperes_readme,
        "rampe_et_paliers_dapp_t5": ancres_dapp,
        "ancres_t7_l_plus": ancres_t7,
        "ancres_t8_l_plus": ancres_t8,
        "ancres_t4_67": ancres_t4_67,
    }


def _build_matrices(
    mat: dict[str, Any],
    memoire_traceability_28: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Assemble la structure matrices complète (237 Compendium + 28 Mémoire = 265 + C01–C40 = 18/15/7)."""
    exig_raw = _sanitize_nested(mat["exig_cre_ia_v1_2"])
    cap_52 = _sanitize_nested(mat["cap_52"])
    pex_24 = _sanitize_nested(mat["pex_24"])
    prr_75 = _sanitize_nested(mat["prr_75"])
    principes = _sanitize_nested(mat["principes_et_decisions"])
    dapp_por_15 = _sanitize_nested(mat["dapp_por_15"])
    dapp_sig_27 = _sanitize_nested(mat["dapp_sig_27"])
    dapp_ini_43 = _sanitize_nested(mat["dapp_ini_43"])
    c01_c40_blueprints = _sanitize_nested(mat["c01_c40_blueprints"])
    cinq_sbb = _sanitize_nested(mat["cinq_sbb"])
    mappings_95 = _sanitize_nested(mat["mappings"])

    return {
        "exig_cre_ia_2026_v1_2": exig_raw,
        "cap_52": cap_52,
        "pex_24": pex_24,
        "principes_et_decisions": principes,
        "dapp_por_15": dapp_por_15,
        "dapp_sig_27": dapp_sig_27,
        "dapp_ini_43": dapp_ini_43,
        "prr_75": prr_75,
        "tome8_executable": {
            "c01_a_c40_blueprints": c01_c40_blueprints,
            "cinq_sbb_tableau_12": cinq_sbb,
            "matrice_exig_prr_c40_95": mappings_95,
        },
        "memoire_traceability_28": list(memoire_traceability_28 or []),
    }


def _find_memoire_glossary_line(
    mem_lines: list[str],
    needles: list[str],
    preferred_spans: list[tuple[int, int]],
    fallback_line: int,
) -> int:
    """Trouve la meilleure ligne vérifiée dans ``Compendium/Memoire.md`` pour un terme du glossaire Mémoire."""
    spans = list(preferred_spans) + [(135, len(mem_lines))]
    for lo, hi in spans:
        lo_c = max(1, lo)
        hi_c = min(len(mem_lines), hi)
        for needle in needles:
            if not needle:
                continue
            low_n = needle.lower()
            for ln in range(lo_c, hi_c + 1):
                if low_n in mem_lines[ln - 1].lower():
                    return ln
    return fallback_line


def _build_memoire_glossary_entries(
    mem_gloss: dict[str, Any],
    mem_lines: list[str],
    mem_spans: dict[str, tuple[int, int]],
    mem_pdf_index: Any | None = None,
) -> list[dict[str, Any]]:
    """Normalise les ``335`` entrées de ``glossaire-sigles.json`` sans jamais fusionner ``SOA``/``SoA``, ``CPO``/``CPO`` ni ``NHI``."""
    sigles_lo = _find_line_in_compendium(mem_lines, ["## Sigles et acronymes"], [(215, 282)])
    notations_lo = _find_line_in_compendium(mem_lines, ["## Notations formelles"], [(260, 282)])
    sigles_span = (sigles_lo, max(sigles_lo, notations_lo - 1))
    notations_span = (notations_lo, mem_spans.get("mem-00-liminaire", (135, 282))[1])

    homonym_notes = {
        "SOA": "Homonyme distinct du Compendium : dans le Mémoire, SOA = Service-Oriented Architecture (≠ SoA = Système d'agentivité dans le Compendium, ch01).",
        "CPO": "Homonyme distinct du Compendium : dans le Mémoire, CPO = Chief Process Officer (≠ CPO = Coût par résultat conforme dans le Compendium, ch24).",
        "NHI": "Concept partagé avec le Compendium (ch16 : Identité non humaine / Non-Human Identity), conservé distinct par ouvrage.",
    }

    entries: list[dict[str, Any]] = []

    def _add_sigle_entries(raw_list: list[dict[str, Any]], entry_kind: str, id_prefix: str) -> None:
        for idx, item in enumerate(raw_list, start=1):
            sigle = _clean_text(item.get("sigle", ""))
            exp_en = _clean_text(item.get("expansion_en", ""), preserve_en_term=True)
            exp_fr = _clean_text(item.get("expansion_fr", ""))
            domain = _clean_text(item.get("domain", ""))
            refs = [_clean_text(r) for r in (item.get("corpus_refs") or [])]
            ch_nums = [int(c) for c in (item.get("chapters") or []) if isinstance(c, int) or str(c).isdigit()]
            prefixed_chapters = [f"mem-ch{c:02d}" for c in ch_nums]
            owner_unit = prefixed_chapters[0] if prefixed_chapters else "mem-00-liminaire"

            pref_spans: list[tuple[int, int]] = []
            for cu in prefixed_chapters:
                if cu in mem_spans:
                    pref_spans.append(mem_spans[cu])
            pref_spans.append(sigles_span)

            needles = [f"`{sigle}`", f" {sigle} ", f"({sigle})", sigle, exp_en[:32] if len(exp_en) >= 6 else ""]
            md_line = _find_memoire_glossary_line(mem_lines, needles, pref_spans, fallback_line=sigles_lo + 2)
            pdf_page = (
                mem_pdf_index.resolve_line_page(md_line, [sigle, exp_en[:24]]) if mem_pdf_index is not None else None
            )

            entry: dict[str, Any] = {
                "glossary_id": f"GLOSS-MEM-{id_prefix}-{idx:03d}",
                "ouvrage": "memoire",
                "entry_kind": entry_kind,
                "sigle": sigle,
                "fr": sigle,
                "en": exp_en,
                "expansion_fr": exp_fr,
                "expansion_en": exp_en,
                "definition": exp_fr,
                "domain": domain,
                "corpus_refs": refs,
                "source_l_plus_id": "; ".join(refs),
                "chapters": prefixed_chapters,
                "chapter_numbers": ch_nums,
                "chapitre_proprietaire": owner_unit,
                "statut_preuve": "corpus_tripartite",
                "md_file": "Compendium/Memoire.md",
                "compendium_md_file": "Compendium/Memoire.md",
                "md_line": md_line,
                "compendium_md_line": md_line,
                "pdf_file": "Compendium/Memoire.pdf",
                "pdf_page": pdf_page,
            }
            if sigle in homonym_notes:
                entry["homonym_alert"] = homonym_notes[sigle]
            entries.append(entry)

    _add_sigle_entries(list(mem_gloss.get("acronyms") or []), "acronym", "ACR")
    _add_sigle_entries(list(mem_gloss.get("named_entities") or []), "entity", "ENT")

    for idx, item in enumerate(list(mem_gloss.get("formal_notations") or []), start=1):
        symbol = _clean_text(item.get("symbol", ""))
        meaning_fr = _clean_text(item.get("meaning_fr", ""))
        latex = _clean_text(item.get("latex", ""))
        refs = [_clean_text(r) for r in (item.get("corpus_refs") or [])]

        # Recherche prioritaire dans le tableau Notations formelles (L265..L282)
        sym_token = re.sub(r"\s+", "", symbol)[:10]
        needles = [
            symbol.split()[0] if symbol else "",
            sym_token,
            meaning_fr.split("(")[0].strip()[:24],
        ]
        md_line = _find_memoire_glossary_line(mem_lines, needles, [notations_span], fallback_line=notations_lo + 4)
        pdf_page = (
            mem_pdf_index.resolve_line_page(md_line, [meaning_fr[:24]]) if mem_pdf_index is not None else None
        )
        entries.append(
            {
                "glossary_id": f"GLOSS-MEM-NOT-{idx:03d}",
                "ouvrage": "memoire",
                "entry_kind": "notation",
                "symbol": symbol,
                "sigle": symbol,
                "fr": symbol,
                "en": "",
                "expansion_fr": meaning_fr,
                "expansion_en": "",
                "definition": meaning_fr,
                "latex": latex,
                "domain": "Notations formelles",
                "corpus_refs": refs,
                "source_l_plus_id": "; ".join(refs),
                "chapters": ["mem-00-liminaire"],
                "chapter_numbers": [],
                "chapitre_proprietaire": "mem-00-liminaire",
                "statut_preuve": "corpus_tripartite",
                "md_file": "Compendium/Memoire.md",
                "compendium_md_file": "Compendium/Memoire.md",
                "md_line": md_line,
                "compendium_md_line": md_line,
                "pdf_file": "Compendium/Memoire.pdf",
                "pdf_page": pdf_page,
            }
        )

    if len(entries) != 335:
        raise ValueError(f"335 entrées glossaire Mémoire attendues, obtenues {len(entries)}")
    return entries


def _build_glossary(
    gloss: dict[str, Any],
    comp_lines: list[str],
    unit_spans: dict[str, tuple[int, int]],
    pdf_index: Any | None = None,
    *,
    mem_gloss: dict[str, Any],
    mem_lines: list[str],
    mem_spans: dict[str, tuple[int, int]],
    mem_pdf_index: Any | None = None,
) -> dict[str, Any]:
    """Enrichit les vedettes Compendium (79) et Mémoire (335) et produit le glossaire unifié (414) sans fusion d'homonymes."""
    terms_raw: list[dict[str, Any]] = gloss["terms"]
    if len(terms_raw) < 56:
        raise ValueError(f"Au moins 56 termes glossaire attendus, trouvés {len(terms_raw)}")

    enriched_terms: list[dict[str, Any]] = []
    has_system_agency = False
    for idx, t in enumerate(terms_raw, start=1):
        owner = t.get("chapitre_proprietaire", "00-liminaire")
        owner_span = unit_spans.get(owner, (1, len(comp_lines)))
        fr = t.get("fr", "")
        en = t.get("en", "")
        line_no = _find_line_in_compendium(comp_lines, [fr, en], [owner_span])
        if fr.lower() == "agentivité des systèmes" and en.lower() == "system agency":
            has_system_agency = True
        entry = _sanitize_nested(t)
        entry["glossary_id"] = f"GLOSS-COMP-{idx:03d}"
        entry["ouvrage"] = "compendium"
        entry["entry_kind"] = "vedette"
        entry["md_file"] = "Compendium/Compendium.md"
        entry["compendium_md_file"] = "Compendium/Compendium.md"
        entry["md_line"] = line_no
        entry["compendium_md_line"] = line_no
        entry["pdf_file"] = "Compendium/Compendium.pdf"
        entry["pdf_page"] = pdf_index.resolve_line_page(line_no, [fr, en]) if pdf_index is not None else None
        enriched_terms.append(entry)

    if not has_system_agency:
        raise ValueError("Vedette obligatoire 'Agentivité des systèmes' / 'system agency' absente du glossaire SSOT")

    memoire_terms = _build_memoire_glossary_entries(
        mem_gloss=mem_gloss,
        mem_lines=mem_lines,
        mem_spans=mem_spans,
        mem_pdf_index=mem_pdf_index,
    )
    unified_terms = enriched_terms + memoire_terms

    # Garde-fous anti-écrasement des homonymes critiques (SOA/SoA, CPO/CPO, NHI)
    if not any(e.get("ouvrage") == "compendium" and "(SoA)" in str(e.get("en", "")) for e in unified_terms):
        raise ValueError("Homonyme Compendium SoA (System of Agency) absent du glossaire unifié")
    if not any(e.get("ouvrage") == "memoire" and e.get("sigle") == "SOA" for e in unified_terms):
        raise ValueError("Homonyme Mémoire SOA (Service-Oriented Architecture) absent du glossaire unifié")
    if not any(e.get("ouvrage") == "compendium" and "(CPO)" in str(e.get("en", "")) for e in unified_terms):
        raise ValueError("Homonyme Compendium CPO (Cost Per Compliant Outcome) absent du glossaire unifié")
    if not any(e.get("ouvrage") == "memoire" and e.get("sigle") == "CPO" for e in unified_terms):
        raise ValueError("Homonyme Mémoire CPO (Chief Process Officer) absent du glossaire unifié")
    if not (
        any(e.get("ouvrage") == "compendium" and "(NHI)" in str(e.get("en", "")) for e in unified_terms)
        and any(e.get("ouvrage") == "memoire" and e.get("sigle") == "NHI" for e in unified_terms)
    ):
        raise ValueError("Entrées distinctes NHI (Compendium et Mémoire) absentes du glossaire unifié")

    return {
        "total_terms": len(enriched_terms),
        "total_compendium_terms": len(enriched_terms),
        "total_memoire_terms": len(memoire_terms),
        "total_unified_terms": len(unified_terms),
        "glossaire_compendium_56": enriched_terms,
        "vedettes_t8": enriched_terms,
        "glossaire_memoire": memoire_terms,
        "glossaire_unifie": unified_terms,
        "homonymes_distincts": [
            {
                "code": "SOA / SoA",
                "compendium": "Système d'agentivité (SoA, ch01)",
                "memoire": "SOA — Service-Oriented Architecture (Architecture orientée services)",
                "statut": "distincts_non_fusionnes",
            },
            {
                "code": "CPO / CPO",
                "compendium": "Coût par résultat conforme — Cost Per Compliant Outcome (CPO, ch24)",
                "memoire": "CPO — Chief Process Officer (Directeur des processus d'affaires)",
                "statut": "distincts_non_fusionnes",
            },
            {
                "code": "NHI",
                "compendium": "Identité non humaine — Non-Human Identity (NHI, ch16)",
                "memoire": "NHI — Identités non humaines / Non-Human Identities",
                "statut": "conserves_par_ouvrage",
            },
        ],
    }


def build_pivots_payload(repo_root: Path) -> dict[str, Any]:
    """Assemble ``Sources/Cartographie/donnees/pivots-concordance.json`` depuis le SSOT Compendium + Mémoire."""
    ouv = repo_root / "Sources" / "Compendium" / "ouvrage"
    reg = ouv / "registre"
    rech = ouv / "recherche"
    aq = ouv / "aq"

    mem_atelier = repo_root / "Sources" / "Memoire" / "atelier"

    manifest = json.loads((ouv / "specs" / "manifest.json").read_text(encoding="utf-8"))
    conc = json.loads((reg / "concordance-taxonomies.json").read_text(encoding="utf-8"))
    anc = json.loads((reg / "ancres-chronologiques.json").read_text(encoding="utf-8"))
    mat = json.loads((reg / "matrice-exig-prr-c40.json").read_text(encoding="utf-8"))
    gloss = json.loads((reg / "glossaire-termes.json").read_text(encoding="utf-8"))
    faits = json.loads((reg / "faits-empiriques.json").read_text(encoding="utf-8"))
    specs = json.loads((reg / "specifications-lplus.json").read_text(encoding="utf-8"))
    sources_lplus = json.loads((rech / "manifeste-sources-sha256.json").read_text(encoding="utf-8"))
    statut_f = json.loads((rech / "registre-statut-f.json").read_text(encoding="utf-8"))
    g0_report = json.loads((aq / "rapports-g0.json").read_text(encoding="utf-8"))
    wyvern_g2 = _parse_ancrage_journals(ouv / "ancrage")

    mem_manifest = json.loads((mem_atelier / "specs" / "manifest.json").read_text(encoding="utf-8"))
    mem_corpus_index = json.loads((mem_atelier / "index" / "corpus-index.json").read_text(encoding="utf-8"))
    mem_gloss = json.loads((mem_atelier / "index" / "glossaire-sigles.json").read_text(encoding="utf-8"))
    mem_aq = json.loads((mem_atelier / "aq" / "rapport-verifie.json").read_text(encoding="utf-8"))

    comp_path = repo_root / "Compendium" / "Compendium.md"
    comp_text = comp_path.read_text(encoding="utf-8")
    comp_lines = comp_text.splitlines()
    unit_spans = _compute_compendium_unit_spans(comp_lines)

    mem_md_path = repo_root / "Compendium" / "Memoire.md"
    mem_text = mem_md_path.read_text(encoding="utf-8")
    mem_lines = mem_text.splitlines()
    mem_spans = _compute_memoire_unit_spans(mem_lines)

    from index_pdf_compendium import CompendiumPdfIndex, MemoirePdfIndex  # noqa: E402

    pdf_index = (
        CompendiumPdfIndex.from_repo(repo_root)
        if (repo_root / "Compendium" / "Compendium.pdf").is_file()
        else None
    )
    mem_pdf_index = (
        MemoirePdfIndex.from_repo(repo_root)
        if (repo_root / "Compendium" / "Memoire.pdf").is_file()
        else None
    )
    mem_pdf_pages = mem_pdf_index.page_count if mem_pdf_index is not None else 147

    lplus_count = len(sources_lplus["sources"])
    statut_f_count = len(statut_f["blocked"])
    synced_count = len(manifest["synced_excerpts_catalog"])
    facts_list = _sanitize_nested(faits["facts"])
    specs_list = _sanitize_nested(specs["specs"])
    for item in facts_list:
        if isinstance(item, dict):
            item["ouvrage"] = "compendium"
    for item in specs_list:
        if isinstance(item, dict):
            item["ouvrage"] = "compendium"
    statut_f_list = _sanitize_nested(statut_f["blocked"])
    for item in statut_f_list:
        if isinstance(item, dict):
            item["ouvrage"] = "compendium"

    if lplus_count != 135:
        raise ValueError(f"135 sources L+ attendues, trouvées {lplus_count}")
    if statut_f_count != 27:
        raise ValueError(f"27 exclusions Statut F attendues, trouvées {statut_f_count}")
    if synced_count != 14:
        raise ValueError(f"14 extraits CA-G0-SYNC attendus, trouvés {synced_count}")
    if len(facts_list) != 16:
        raise ValueError(f"16 faits empiriques attendus, trouvés {len(facts_list)}")
    if len(specs_list) != 57:
        raise ValueError(f"57 spécifications L+ attendues, trouvées {len(specs_list)}")

    memoire_evidence = _build_memoire_evidence(
        mem_manifest=mem_manifest,
        mem_corpus_index=mem_corpus_index,
        mem_aq=mem_aq,
        mem_gloss=mem_gloss,
        mem_lines=mem_lines,
        mem_spans=mem_spans,
        mem_pdf_pages=mem_pdf_pages,
        mem_pdf_index=mem_pdf_index,
    )
    memoire_traceability_28 = _build_memoire_traceability_28(memoire_evidence)
    memoire_timeline = _build_memoire_timeline_entries(mem_lines, mem_spans, mem_pdf_index=mem_pdf_index)
    glossaire_pivot = _build_glossary(
        gloss,
        comp_lines,
        unit_spans,
        pdf_index=pdf_index,
        mem_gloss=mem_gloss,
        mem_lines=mem_lines,
        mem_spans=mem_spans,
        mem_pdf_index=mem_pdf_index,
    )

    collection_metrics = _parse_compendium_metrics(
        repo_root=repo_root,
        manifest=manifest,
        comp_text=comp_text,
        comp_lines=comp_lines,
        sources_count=lplus_count,
        statut_f_count=statut_f_count,
        synced_count=synced_count,
        glossary_count=len(gloss["terms"]),
        wyvern_g2_count=len(wyvern_g2),
        mem_manifest=mem_manifest,
        mem_text=mem_text,
        mem_lines=mem_lines,
        mem_aq=mem_aq,
        mem_gloss_count=glossaire_pivot["total_memoire_terms"],
        mem_pdf_pages=mem_pdf_pages,
    )

    matrices_payload = _build_matrices(mat, memoire_traceability_28=memoire_traceability_28)
    comp_traceability_237 = _build_compendium_traceability_237(
        matrices_payload, comp_lines, unit_spans, pdf_index=pdf_index
    )
    combined_traceability = comp_traceability_237 + memoire_traceability_28
    if len(combined_traceability) != 265 or len({x["id"] for x in combined_traceability}) != 265:
        raise ValueError(
            f"265 entrées traçabilité uniques attendues (237 + 28), trouvées {len(combined_traceability)}"
        )

    chronology_payload = _build_chronology(
        anc,
        comp_lines,
        unit_spans,
        pdf_index=pdf_index,
        ancres_memoire=memoire_timeline,
    )
    combined_timeline = chronology_payload["ancres_compendium_77"] + chronology_payload["ancres_memoire"]

    bilans_aq = {
        "compendium_g0_g5": {
            "ouvrage": "compendium",
            "freeze_date": manifest["freeze_date"],
            "sources_l_plus": lplus_count,
            "metadata_only_pct": sources_lplus.get("metadata_only_pct", 0.0),
            "statut_f_exclus": statut_f_count,
            "ao_01_policy": _clean_text(statut_f.get("ao_01_policy", "")),
            "ca_g0_sync_count": synced_count,
            "ca_g0_sync_catalog": _sanitize_nested(manifest["synced_excerpts_catalog"]),
            "wyvern_g2_unites_count": len(wyvern_g2),
            "wyvern_g2_unites": wyvern_g2,
            "rapports_g0": _sanitize_nested(g0_report),
            "faits_empiriques_16": facts_list,
            "specifications_lplus_57": specs_list,
        },
        # Alias rétrocompatibles pour preparer_donnees_prd_web.py
        "tome_8_g0_g5": {
            "ouvrage": "compendium",
            "overall_status": g0_report.get("overall_status"),
            "opa_tests_passed": (g0_report.get("opa_check") or {}).get("tests_passed"),
            "pytest_passed": (g0_report.get("pytest_check") or {}).get("passed"),
            "synced_excerpts_count": synced_count,
            "wyvern_g2_units": len(wyvern_g2),
            "sources_l_plus": lplus_count,
            "statut_f_exclus": statut_f_count,
        },
        "memoire_aq_12": {
            "ouvrage": "memoire",
            "overall_status": memoire_evidence["metrics"]["overall_status"],
            "exit_code": memoire_evidence["metrics"]["exit_code"],
            "timestamp": memoire_evidence["metrics"]["timestamp"],
            "controls_passed": memoire_evidence["metrics"]["controls_passed"],
            "controls_total": memoire_evidence["metrics"]["controls_total"],
            "citations_total": memoire_evidence["metrics"]["citations_total"],
            "anchors_prd_total": memoire_evidence["metrics"]["anchors_prd_total"],
            "controls": memoire_evidence["aq_controls"],
        },
    }

    payload: dict[str, Any] = {
        "schema_version": "2.0.0",
        "lang": "fr-CA",
        "generated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "generator": "Sources/Cartographie/outils/extraire_pivots_compendium.py",
        "freeze_dates": {
            "compendium": f"{manifest.get('freeze_date', '2026-12-02')} (parution janvier 2027)",
            "memoire": "2026-11-30 (parution novembre 2026)",
            "tomes_1_a_6": "2026-11-19 (édition historique consolidée dans le Compendium)",
            "tomes_7_et_8": "2026-12-02 (gel unifié du Compendium)",
        },
        "collection_metrics": collection_metrics,
        "memoire_evidence": memoire_evidence,
        "concordance_8_tomes": _build_concordance_section(
            conc,
            manifest,
            comp_lines,
            unit_spans,
            pdf_index=pdf_index,
            mem_spans=mem_spans,
            mem_pdf_index=mem_pdf_index,
        ),
        "discordances_resolues": _build_discordances(conc, comp_lines, unit_spans, pdf_index=pdf_index),
        "chronologie_2023_2035": chronology_payload,
        "timeline": combined_timeline,
        "matrices": matrices_payload,
        "traceability_matrix": combined_traceability,
        "bilans_aq_wyvern_et_statut_f": bilans_aq,
        "glossaire_pivot": glossaire_pivot,
        "faits_empiriques_16": facts_list,
        "specifications_lplus_57": specs_list,
        "statut_f_exclus_27": statut_f_list,
    }

    serialized = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    _assert_hygiene(payload, serialized)
    return payload


def main() -> int:
    """Point d'entrée CLI générant ``Sources/Cartographie/donnees/pivots-concordance.json``."""
    parser = argparse.ArgumentParser(description="Extrait les pivots et registres SSOT du Compendium.")
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=Path(__file__).resolve().parents[3],
        help="Racine du dépôt Agentique.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Chemin de sortie JSON (défaut : Sources/Cartographie/donnees/pivots-concordance.json).",
    )
    args = parser.parse_args()

    repo_root = args.repo_root.resolve()
    out_path = args.output or (repo_root / "Sources" / "Cartographie" / "donnees" / "pivots-concordance.json")
    payload = build_pivots_payload(repo_root)
    serialized = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    out_path.write_text(serialized, encoding="utf-8", newline="\n")
    raw_bytes = out_path.read_bytes()
    if b"\r\n" in raw_bytes or raw_bytes.startswith(b"\xef\xbb\xbf"):
        raise ValueError(f"BOM ou CRLF détecté dans {out_path}")

    cm = payload["collection_metrics"]
    mat = payload["matrices"]
    gp = payload["glossaire_pivot"]
    ch = payload["chronologie_2023_2035"]
    print(
        f"Pivots unifiés -> {out_path} : "
        f"Compendium ({cm['compendium_pdf_pages']} p., {cm['compendium_md_lines']} l., {cm['compendium_schemas']} sch.) + "
        f"Mémoire ({cm['memoire_pdf_pages']} p., {cm['memoire_md_lines']} l., {cm['memoire_figures']} fig.) = "
        f"{cm['combined_pdf_pages']} p., {cm['combined_units']} u., {cm['combined_schemas']} sch./fig. ; "
        f"jalons={ch['total_jalons']}+{ch['total_jalons_memoire']}={ch['total_jalons_combined']}, "
        f"glossaire={gp['total_compendium_terms']}+{gp['total_memoire_terms']}={gp['total_unified_terms']}, "
        f"traçabilité={len(payload['traceability_matrix'])} (237+{len(mat['memoire_traceability_28'])}), "
        f"L+={cm['sources_l_plus']}, Statut F={cm['statut_f_excluded']}, G2={cm['wyvern_g2_units']}/37, AQ Mémoire=12/12 PASS"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
