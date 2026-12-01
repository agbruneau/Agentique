#!/usr/bin/env python3
"""Ingestion hors ligne, extraction JSONL et indexation du corpus tripartite.

Usage (depuis c:\\Github\\Agentique) :
    python -B Sources/Memoire/atelier/outils/ingere_corpus.py [--pdf-dir <path>] [--force] [--verify]

Codes de sortie :
    0 : succès
    1 : échec de validation (--verify, parité TDM ou fuite de texte protégé)
    2 : prérequis manquant ou illisible (PDF ou fiche .md)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
import unicodedata
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pymupdf

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

TOOLS_DIR = Path(__file__).resolve().parent
DEFAULT_MEMOIRE_ROOT = TOOLS_DIR.parents[1]
REPO_ROOT = TOOLS_DIR.parents[3]
DEFAULT_PROSPECTION_DIR = Path(r"C:\Github\Prospection")

EXIT_OK = 0
EXIT_VALIDATION_ERROR = 1
EXIT_MISSING_PREREQ = 2

MIN_LEAK_NGRAM_WORDS = 15
MIN_ACRONYMS_COUNT = 54
MIN_FORMAL_NOTATIONS_COUNT = 6

TOC_LINE_RE = re.compile(r"^(\s*)-\s+(.+?)\s+\*\(p\.\s+([^)]+)\)\*\s*$")
PART_RE = re.compile(r"^Part\s+[IVXLC]+\b", re.IGNORECASE)
CHAPTER_RE = re.compile(r"^(?:Chapter\s+)?(\d+)(?::\s+|\s+(?!\d+\.))(.+)$")
SECTION_RE = re.compile(r"^(\d+(?:\.\d+)+)\s+(.+)$")
ROMAN_PAGE_RE = re.compile(r"^[ivxlcdm]+$", re.IGNORECASE)
ARABIC_PAGE_RE = re.compile(r"^\d{1,4}$")
WORD_RE = re.compile(r"[0-9A-Za-zÀ-ÖØ-öø-ÿŒœÆæ']+")


@dataclass(frozen=True)
class BookSpec:
    book_id: str
    citation_author: str
    year: int
    title: str
    edition: str
    authors: tuple[str, ...]
    publisher: str
    isbn_print: str
    isbn_ebook: str
    doi: str
    pdf_filename: str
    fiche_filename: str
    jsonl_filename: str


BOOK_SPECS: tuple[BookSpec, ...] = (
    BookSpec(
        book_id="WESKE",
        citation_author="Weske",
        year=2024,
        title="Business Process Management: Concepts, Languages, Architectures",
        edition="4th ed.",
        authors=("Mathias Weske",),
        publisher="Springer-Verlag GmbH, DE",
        isbn_print="978-3-662-69517-3",
        isbn_ebook="978-3-662-69518-0",
        doi="https://doi.org/10.1007/978-3-662-69518-0",
        pdf_filename="Business_Process_Management_Concepts_Languages_Architectures__4e__Mathias_Weske.pdf",
        fiche_filename="Business_Process_Management_Concepts_Languages_Architectures__4e__Mathias_Weske.md",
        jsonl_filename="weske.jsonl",
    ),
    BookSpec(
        book_id="VERNADAT",
        citation_author="Vernadat et al.",
        year=2025,
        title="Interoperability Principles and Standards: Applications to Collaborative and Automated Systems",
        edition="1st ed.",
        authors=("François Vernadat", "Arturo Molina", "Hervé Panetto", "Georg Weichhart"),
        publisher="Springer Nature Switzerland AG",
        isbn_print="978-3-031-81496-9",
        isbn_ebook="978-3-031-81497-6",
        doi="https://doi.org/10.1007/978-3-031-81497-6",
        pdf_filename="Interoperability_Principles_and_Standards_Applications_to_Collaborative_and_Automated_Systems.pdf",
        fiche_filename="Interoperability_Principles_and_Standards_Applications_to_Collaborative_and_Automated_Systems.md",
        jsonl_filename="vernadat.jsonl",
    ),
    BookSpec(
        book_id="HUANG",
        citation_author="Huang",
        year=2025,
        title="Agentic AI: Theories and Practices",
        edition="1st ed.",
        authors=("Ken Huang",),
        publisher="Springer Nature Switzerland AG",
        isbn_print="978-3-031-90025-9",
        isbn_ebook="978-3-031-90026-6",
        doi="https://doi.org/10.1007/978-3-031-90026-6",
        pdf_filename="Agentic_AI_Theories_and_Practices.pdf",
        fiche_filename="Agentic_AI_Theories_and_Practices.md",
        jsonl_filename="huang.jsonl",
    ),
)

FRONT_MATTER_SECTION_KEYS = frozenset({"Preface", "Preface to Fourth Edition", "Abbreviations"})
FRONT_MATTER_TITLES = frozenset(
    {
        "Foreword",
        "Foreword to Fourth Edition",
        "Series Editor’s Foreword",
        "Series Editor's Foreword",
        "Preface to Fourth Edition",
        "Preface to Third Edition",
        "Preface to Second Edition",
        "Preface",
        "Short Recommendations",
        "Acknowledgements",
        "Contents",
        "Abbreviations",
        "About the Editor",
    }
)


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _normalize_text(text: str) -> str:
    return unicodedata.normalize("NFC", text)


def _normalize_title(title: str) -> str:
    cleaned = unicodedata.normalize("NFC", title).replace("\xa0", " ").replace("\u2003", " ")
    return re.sub(r"\s+", " ", cleaned).strip()


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _atomic_write_text(target: Path, content: str) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{target.name}.", suffix=".tmp", dir=str(target.parent))
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(content)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp_path, target)
    except Exception:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
        raise


def _atomic_write_json(target: Path, payload: Any) -> None:
    serialized = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    _atomic_write_text(target, serialized)


def _resolve_pdf_dirs(
    memoire_root: Path,
    pdf_dir_arg: str | Path | None,
    prospection_dir: Path | None,
) -> tuple[list[Path], str]:
    if pdf_dir_arg is not None:
        explicit = Path(pdf_dir_arg)
        return [explicit], str(explicit)
    env_dir = os.environ.get("MEMOIRE_CORPUS_PDF_DIR")
    if env_dir:
        env_path = Path(env_dir)
        return [env_path], str(env_path)
    default_dir = memoire_root / "atelier" / "corpus-pdf"
    dirs = [default_dir]
    if prospection_dir is not None and prospection_dir.exists():
        dirs.append(prospection_dir)
    return dirs, "Sources/Memoire/atelier/corpus-pdf"


def _find_pdf_for_book(spec: BookSpec, search_dirs: list[Path]) -> Path | None:
    for directory in search_dirs:
        if not directory.is_dir():
            continue
        candidate = directory / spec.pdf_filename
        if candidate.is_file():
            return candidate
    # Fallback: match by DOI or title inside PDF metadata / first 3 pages
    doi_suffix = spec.doi.split("doi.org/")[-1]
    for directory in search_dirs:
        if not directory.is_dir():
            continue
        for pdf_path in sorted(directory.glob("*.pdf")):
            try:
                with pymupdf.open(pdf_path) as doc:
                    meta_blob = " ".join(str(v) for v in (doc.metadata or {}).values())
                    first_pages = "\n".join(doc[i].get_text("text") for i in range(min(4, len(doc))))
                    if doi_suffix in meta_blob or doi_suffix in first_pages:
                        return pdf_path
            except Exception:
                continue
    return None


def _ensure_fiche(
    spec: BookSpec,
    memoire_root: Path,
    prospection_dir: Path | None,
) -> tuple[Path | None, bool]:
    fiches_dir = memoire_root / "atelier" / "sources-fiches"
    target = fiches_dir / spec.fiche_filename
    if target.is_file():
        return target, False
    if prospection_dir is not None:
        src = prospection_dir / spec.fiche_filename
        if src.is_file():
            fiches_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, target)
            return target, True
    return None, False


def _fallback_page_label(text: str, pdf_page: int) -> str:
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    candidates = lines[:3] + lines[-3:]
    for ln in candidates:
        if ARABIC_PAGE_RE.match(ln) or (ROMAN_PAGE_RE.match(ln) and len(ln) <= 8):
            return ln
    return str(pdf_page)


def _parse_fiche_toc(fiche_path: Path) -> list[dict[str, Any]]:
    content = fiche_path.read_text(encoding="utf-8")
    in_toc = False
    entries: list[dict[str, Any]] = []
    for line in content.splitlines():
        stripped = line.strip()
        if stripped == "## Table des matières":
            in_toc = True
            continue
        if in_toc:
            if stripped.startswith("## "):
                break
            match = TOC_LINE_RE.match(line)
            if match:
                indent, raw_title, raw_page = match.groups()
                entries.append(
                    {
                        "raw_level": len(indent) // 2 + 1,
                        "title": _normalize_title(raw_title),
                        "book_page": raw_page.strip(),
                    }
                )
    return entries


def _check_toc_parity(doc: pymupdf.Document, entries: list[dict[str, Any]]) -> tuple[bool, list[str]]:
    pdf_toc = doc.get_toc()
    if not pdf_toc:
        return True, []
    errors: list[str] = []
    if len(pdf_toc) != len(entries):
        errors.append(f"Nombre d'entrées TDM différent: PDF={len(pdf_toc)} vs fiche={len(entries)}")
        return False, errors
    for idx, (pdf_item, md_item) in enumerate(zip(pdf_toc, entries)):
        pdf_lvl, pdf_title, pdf_page = int(pdf_item[0]), _normalize_title(str(pdf_item[1])), int(pdf_item[2])
        if (pdf_lvl, pdf_title, pdf_page) != (md_item["raw_level"], md_item["title"], md_item["pdf_page"]):
            errors.append(
                f"Écart TDM index {idx}: PDF=({pdf_lvl}, {pdf_title!r}, {pdf_page}) "
                f"vs fiche=({md_item['raw_level']}, {md_item['title']!r}, {md_item['pdf_page']})"
            )
            if len(errors) >= 5:
                break
    return len(errors) == 0, errors


def _starts_at_top_of_page(page: pymupdf.Page, title: str) -> bool:
    height = float(page.rect.height) if page.rect else 800.0
    text_blocks = [
        b for b in page.get_text("blocks") if len(b) >= 7 and b[6] == 0 and str(b[4]).strip()
    ]
    text_blocks.sort(key=lambda b: (b[1], b[0]))
    body_blocks = [b for b in text_blocks if b[1] > height * 0.075 and b[3] < height * 0.93]
    if not body_blocks:
        body_blocks = text_blocks
    if not body_blocks:
        return True
    first_txt = " ".join(str(body_blocks[0][4]).split())
    if len(first_txt) < 25 and len(body_blocks) > 1:
        first_txt = first_txt + " " + " ".join(str(body_blocks[1][4]).split())
    first_norm = _normalize_title(first_txt).lower()
    clean_title = _normalize_title(title).lower()
    if clean_title in first_norm:
        return True
    no_num = re.sub(r"^(?:chapter\s+)?\d+(?:\.\d+)*[:\s]+", "", clean_title).strip()
    return len(no_num) >= 4 and no_num in first_norm


def _natural_section_sort_key(section_key: str) -> tuple[int, tuple[Any, ...]]:
    if re.match(r"^\d+(?:\.\d+)*$", section_key):
        return (1, tuple(int(p) for p in section_key.split(".")))
    return (0, (section_key,))


def _build_book_index_and_pages(
    spec: BookSpec,
    pdf_path: Path,
    fiche_path: Path,
) -> tuple[dict[str, Any], list[dict[str, Any]], dict[str, Any], list[str]]:
    sha256 = _sha256_file(pdf_path)
    errors: list[str] = []

    with pymupdf.open(pdf_path) as doc:
        total_pages = len(doc)
        if total_pages == 0:
            raise ValueError(f"PDF vide: {pdf_path}")

        page_map: dict[str, str] = {}
        label_to_pdf: dict[str, int] = {}
        raw_texts: list[str] = []
        non_empty_labels = 0
        first_arabic_pdf_page: int | None = None

        for idx in range(total_pages):
            pdf_page = idx + 1
            page = doc[idx]
            text = _normalize_text(page.get_text("text"))
            raw_texts.append(text)
            label = page.get_label().strip()
            if label:
                non_empty_labels += 1
                book_page = label
            else:
                book_page = _fallback_page_label(text, pdf_page)
            page_map[str(pdf_page)] = book_page
            if book_page not in label_to_pdf:
                label_to_pdf[book_page] = pdf_page
            if first_arabic_pdf_page is None and book_page == "1":
                first_arabic_pdf_page = pdf_page

        if first_arabic_pdf_page is None:
            for idx in range(total_pages):
                if page_map[str(idx + 1)].isdigit():
                    first_arabic_pdf_page = idx + 1
                    break

        toc_entries = _parse_fiche_toc(fiche_path)
        if not toc_entries:
            errors.append(f"Aucune entrée TDM trouvée dans {fiche_path}")

        for entry in toc_entries:
            bp = entry["book_page"]
            if bp in label_to_pdf:
                entry["pdf_page"] = label_to_pdf[bp]
            elif bp.isdigit() and int(bp) <= total_pages:
                entry["pdf_page"] = int(bp)
                errors.append(f"{spec.book_id}: page imprimée '{bp}' absente de page_map pour {entry['title']!r}")
            else:
                entry["pdf_page"] = 1
                errors.append(f"{spec.book_id}: impossible de résoudre la page '{bp}' pour {entry['title']!r}")

        toc_parity, parity_errs = _check_toc_parity(doc, toc_entries)
        if not toc_parity:
            errors.extend(parity_errs)

        has_parts = any(e["raw_level"] == 1 and PART_RE.match(e["title"]) for e in toc_entries)
        chapter_level = 2 if has_parts else 1

        current_chapter: str | None = None
        foreword_seen = 0
        for entry in toc_entries:
            lvl = entry["raw_level"]
            title = entry["title"]
            if lvl == 1 and PART_RE.match(title):
                entry["kind"] = "part"
                entry["key"] = title
            elif lvl == 1 and title in {"References", "Index"}:
                entry["kind"] = "back_matter"
                entry["key"] = title
                current_chapter = None
            elif current_chapter is not None and (
                title == "Bibliographical Notes" or (title == "References" and lvl >= 2)
            ):
                entry["kind"] = "chapter_bib"
                entry["chapter"] = current_chapter
                entry["key"] = f"{current_chapter}:bib"
            elif lvl == chapter_level and CHAPTER_RE.match(title):
                m_chap = CHAPTER_RE.match(title)
                assert m_chap is not None
                chap_id, chap_title = m_chap.group(1), m_chap.group(2).strip()
                entry["kind"] = "chapter"
                entry["key"] = chap_id
                entry["clean_title"] = chap_title
                entry["norm_level"] = 1
                current_chapter = chap_id
            elif SECTION_RE.match(title):
                m_sec = SECTION_RE.match(title)
                assert m_sec is not None
                sec_id, sec_title = m_sec.group(1), m_sec.group(2).strip()
                entry["kind"] = "section"
                entry["key"] = sec_id
                entry["clean_title"] = sec_title
                entry["norm_level"] = sec_id.count(".") + 1
            elif current_chapter is None:
                entry["kind"] = "front_matter"
                if title == "Foreword":
                    foreword_seen += 1
                    entry["front_id"] = "Foreword" if spec.book_id != "HUANG" else f"Foreword ({foreword_seen})"
                else:
                    entry["front_id"] = title
                entry["key"] = title
                entry["clean_title"] = title
                entry["norm_level"] = lvl
            else:
                entry["kind"] = "unnumbered"
                entry["key"] = title

        # Compute [pdf_page_start, pdf_page_end] for every entry
        for i, entry in enumerate(toc_entries):
            p_start = int(entry["pdf_page"])
            next_peer: dict[str, Any] | None = None
            for j in range(i + 1, len(toc_entries)):
                if toc_entries[j]["raw_level"] <= entry["raw_level"]:
                    next_peer = toc_entries[j]
                    break
            if next_peer is None:
                p_end = total_pages
            else:
                p_next = int(next_peer["pdf_page"])
                if p_next <= p_start:
                    p_end = p_start
                elif next_peer["kind"] in {"chapter", "part", "back_matter"} or (
                    next_peer["kind"] == "front_matter" and next_peer["raw_level"] == 1
                ):
                    p_end = max(p_start, p_next - 1)
                elif _starts_at_top_of_page(doc[p_next - 1], next_peer["title"]):
                    p_end = max(p_start, p_next - 1)
                else:
                    p_end = p_next
            entry["pdf_page_start"] = p_start
            entry["pdf_page_end"] = p_end
            entry["book_page_start"] = page_map[str(p_start)]
            entry["book_page_end"] = page_map[str(p_end)]

        # Fix Huang duplicate Foreword id if count > 1 or keep consistent
        if foreword_seen == 1 and spec.book_id == "HUANG":
            for entry in toc_entries:
                if entry.get("kind") == "front_matter" and entry["title"] == "Foreword":
                    entry["front_id"] = "Foreword"

        front_matter: list[dict[str, Any]] = []
        sections: dict[str, dict[str, Any]] = {}
        chapter_bibliographies: list[dict[str, Any]] = []
        back_matter: list[dict[str, Any]] = []

        for entry in toc_entries:
            kind = entry["kind"]
            if kind == "front_matter":
                if entry["raw_level"] == 1 or entry["title"] in FRONT_MATTER_TITLES:
                    front_matter.append(
                        {
                            "id": entry["front_id"],
                            "title": entry["title"],
                            "book_page_start": entry["book_page_start"],
                            "book_page_end": entry["book_page_end"],
                            "pdf_page_start": entry["pdf_page_start"],
                            "pdf_page_end": entry["pdf_page_end"],
                        }
                    )
                if entry["title"] in FRONT_MATTER_SECTION_KEYS:
                    sections[entry["title"]] = {
                        "title": entry["title"],
                        "level": 1,
                        "book_page_start": entry["book_page_start"],
                        "book_page_end": entry["book_page_end"],
                        "pdf_page_start": entry["pdf_page_start"],
                        "pdf_page_end": entry["pdf_page_end"],
                    }
            elif kind in {"chapter", "section"}:
                sections[entry["key"]] = {
                    "title": entry["clean_title"],
                    "level": entry["norm_level"],
                    "book_page_start": entry["book_page_start"],
                    "book_page_end": entry["book_page_end"],
                    "pdf_page_start": entry["pdf_page_start"],
                    "pdf_page_end": entry["pdf_page_end"],
                }
            elif kind == "chapter_bib":
                chapter_bibliographies.append(
                    {
                        "chapter": entry["chapter"],
                        "kind": entry["title"],
                        "book_page_start": entry["book_page_start"],
                        "book_page_end": entry["book_page_end"],
                        "pdf_page_start": entry["pdf_page_start"],
                        "pdf_page_end": entry["pdf_page_end"],
                    }
                )
            elif kind == "back_matter":
                back_matter.append(
                    {
                        "id": entry["title"],
                        "title": entry["title"],
                        "book_page_start": entry["book_page_start"],
                        "book_page_end": entry["book_page_end"],
                        "pdf_page_start": entry["pdf_page_start"],
                        "pdf_page_end": entry["pdf_page_end"],
                    }
                )

    ordered_sections = sorted(
        sections.items(),
        key=lambda kv: (kv[1]["pdf_page_start"], kv[1]["level"], _natural_section_sort_key(kv[0])),
    )
    jsonl_records: list[dict[str, Any]] = []
    for idx in range(total_pages):
        pdf_page = idx + 1
        active_sections = [
            sec_id
            for sec_id, info in ordered_sections
            if info["pdf_page_start"] <= pdf_page <= info["pdf_page_end"]
        ]
        jsonl_records.append(
            {
                "book_id": spec.book_id,
                "pdf_page": pdf_page,
                "book_page": page_map[str(pdf_page)],
                "section_ids": active_sections,
                "text": raw_texts[idx],
            }
        )

    book_index = {
        "book_id": spec.book_id,
        "citation_author": spec.citation_author,
        "year": spec.year,
        "title": spec.title,
        "edition": spec.edition,
        "authors": list(spec.authors),
        "publisher": spec.publisher,
        "isbn_print": spec.isbn_print,
        "isbn_ebook": spec.isbn_ebook,
        "doi": spec.doi,
        "pdf_filename": spec.pdf_filename,
        "fiche_filename": spec.fiche_filename,
        "pdf_pages": total_pages,
        "sha256": sha256,
        "first_arabic_pdf_page": first_arabic_pdf_page,
        "page_map": page_map,
        "front_matter": front_matter,
        "sections": sections,
        "chapter_bibliographies": chapter_bibliographies,
        "back_matter": back_matter,
    }

    book_report = {
        "pdf_pages": total_pages,
        "jsonl_lines": len(jsonl_records),
        "sha256": sha256,
        "sections_indexed": len(sections),
        "chapter_bibliographies": len(chapter_bibliographies),
        "page_label_coverage": round(non_empty_labels / total_pages, 4),
        "toc_parity": toc_parity,
    }
    return book_index, jsonl_records, book_report, errors


def _default_glossaire_payload() -> dict[str, Any]:
    acronyms: list[dict[str, Any]] = [
        {"sigle": "4C", "expansion_en": "Communication, Coordination, Cooperation, Collaboration", "expansion_fr": "Modèle collaboratif 4C (Communication, Coordination, Coopération, Collaboration)", "domain": "Interopérabilité", "corpus_refs": ["Vernadat et al., 2025, §2.3.2"], "chapters": [1, 2, 3, 6, 7]},
        {"sigle": "ACLs", "expansion_en": "Agent Communication Languages", "expansion_fr": "Langages de communication entre agents", "domain": "MAS", "corpus_refs": ["Huang, 2025, §3.3.2"], "chapters": [2, 3]},
        {"sigle": "AI", "expansion_en": "Artificial Intelligence", "expansion_fr": "Intelligence artificielle", "domain": "Agentic AI", "corpus_refs": ["Huang, 2025, §1.1"], "chapters": [1, 2, 3, 4, 5, 6, 7]},
        {"sigle": "AI16z", "expansion_en": "AI16z Autonomous Investment Ecosystem", "expansion_fr": "Écosystème d'investissement autonome AI16z", "domain": "Économie agentique", "corpus_refs": ["Huang, 2025, §4.6"], "chapters": [3]},
        {"sigle": "AlphaFold 3", "expansion_en": "AlphaFold 3 Biomolecular Structure Prediction System", "expansion_fr": "Système de prédiction biomoléculaire AlphaFold 3", "domain": "Santé", "corpus_refs": ["Huang, 2025, §10.1.3"], "chapters": [6]},
        {"sigle": "API", "expansion_en": "Application Programming Interface", "expansion_fr": "Interface de programmation applicative", "domain": "Architecture logicielle", "corpus_refs": ["Huang, 2025, §3.10", "Vernadat et al., 2025, §6.4.2"], "chapters": [1, 2, 3, 5, 6, 7]},
        {"sigle": "B2MML", "expansion_en": "Business To Manufacturing Markup Language", "expansion_fr": "Langage de balisage B2MML (ERP–MES)", "domain": "Industrie manufacturière", "corpus_refs": ["Vernadat et al., 2025, §6.5"], "chapters": [6]},
        {"sigle": "BPM", "expansion_en": "Business Process Management", "expansion_fr": "Gestion des processus d'affaires", "domain": "BPM", "corpus_refs": ["Weske, 2024, §1.1"], "chapters": [1, 2, 3, 4, 5, 6, 7]},
        {"sigle": "BPMN", "expansion_en": "Business Process Model and Notation", "expansion_fr": "Modèle et notation des processus d'affaires", "domain": "BPM", "corpus_refs": ["Weske, 2024, §4.7"], "chapters": [3, 4, 6]},
        {"sigle": "Burpference", "expansion_en": "Burpference AI Red-Teaming Extension", "expansion_fr": "Extension de red teaming agentique Burpference", "domain": "Cybersécurité", "corpus_refs": ["Huang, 2025, §6.1.5"], "chapters": [5]},
        {"sigle": "CDE", "expansion_en": "Common Data Environment", "expansion_fr": "Environnement de données partagé", "domain": "Persistance et interopérabilité", "corpus_refs": ["Vernadat et al., 2025, §6.4.3"], "chapters": [3, 6]},
        {"sigle": "CI/CD", "expansion_en": "Continuous Integration / Continuous Delivery", "expansion_fr": "Intégration continue / Livraison continue", "domain": "Cybersécurité", "corpus_refs": ["Huang, 2025, §6.3.3"], "chapters": [5]},
        {"sigle": "CNO", "expansion_en": "Collaborative Networked Organizations", "expansion_fr": "Organisations collaboratives en réseau", "domain": "Interopérabilité", "corpus_refs": ["Vernadat et al., 2025, §2.3.5"], "chapters": [1, 2, 4]},
        {"sigle": "COiN", "expansion_en": "JP Morgan Contract Intelligence Platform", "expansion_fr": "Plateforme d'intelligence contractuelle JP Morgan COiN", "domain": "Finance", "corpus_refs": ["Huang, 2025, §8.3.2"], "chapters": [6]},
        {"sigle": "Composabl", "expansion_en": "Composabl Industrial Process Optimization Agents", "expansion_fr": "Agents d'optimisation industrielle Composabl", "domain": "Industrie manufacturière", "corpus_refs": ["Huang, 2025, §5.6.5"], "chapters": [6]},
        {"sigle": "CPS", "expansion_en": "Cyber-Physical Systems", "expansion_fr": "Systèmes cyber-physiques", "domain": "Automatisation", "corpus_refs": ["Vernadat et al., 2025, §2.2.4"], "chapters": [1, 2, 3, 5, 6]},
        {"sigle": "DeepFuzz", "expansion_en": "DeepFuzz Vulnerability Discovery Agent", "expansion_fr": "Agent de découverte de vulnérabilités DeepFuzz", "domain": "Cybersécurité", "corpus_refs": ["Huang, 2025, §6.5.2"], "chapters": [5]},
        {"sigle": "DeepSeek R1", "expansion_en": "DeepSeek R1 Reasoning Optimization Model", "expansion_fr": "Modèle d'optimisation du raisonnement DeepSeek R1", "domain": "Agentic AI", "corpus_refs": ["Huang, 2025, §4.1.3"], "chapters": [1]},
        {"sigle": "DFG", "expansion_en": "Directly Follows Graph", "expansion_fr": "Graphe de succession directe", "domain": "Process Mining", "corpus_refs": ["Weske, 2024, §4.8"], "chapters": [4, 6, 7]},
        {"sigle": "DFGs", "expansion_en": "Directly Follows Graphs", "expansion_fr": "Graphes de succession directe", "domain": "Process Mining", "corpus_refs": ["Weske, 2024, §4.8"], "chapters": [4, 6, 7]},
        {"sigle": "DMN", "expansion_en": "Decision Model and Notation", "expansion_fr": "Modèle et notation de décision", "domain": "BPM", "corpus_refs": ["Weske, 2024, §5.2"], "chapters": [4, 6]},
        {"sigle": "DOI", "expansion_en": "Digital Object Identifier", "expansion_fr": "Identifiant d'objet numérique", "domain": "Bibliographie", "corpus_refs": ["Weske, 2024, Preface"], "chapters": [7]},
        {"sigle": "DoS", "expansion_en": "Denial of Service", "expansion_fr": "Déni de service", "domain": "Cybersécurité", "corpus_refs": ["Huang, 2025, §12.3.2"], "chapters": [5]},
        {"sigle": "DRD", "expansion_en": "Decision Requirements Diagram", "expansion_fr": "Diagramme d'exigences décisionnelles", "domain": "BPM", "corpus_refs": ["Weske, 2024, §5.2.2"], "chapters": [4]},
        {"sigle": "EAI", "expansion_en": "Enterprise Application Integration", "expansion_fr": "Intégration d'applications d'entreprise", "domain": "BPM", "corpus_refs": ["Weske, 2024, §2.2.2"], "chapters": [1, 2]},
        {"sigle": "EIF", "expansion_en": "European Interoperability Framework", "expansion_fr": "Cadre européen d'interopérabilité", "domain": "Interopérabilité", "corpus_refs": ["Vernadat et al., 2025, §3.3.1"], "chapters": [2, 5]},
        {"sigle": "EIMM", "expansion_en": "Enterprise Interoperability Maturity Model", "expansion_fr": "Modèle de maturité d'interopérabilité d'entreprise", "domain": "Interopérabilité", "corpus_refs": ["Vernadat et al., 2025, §3.3.2"], "chapters": [6]},
        {"sigle": "EIS", "expansion_en": "Enterprise Information Systems", "expansion_fr": "Systèmes d'information d'entreprise", "domain": "Interopérabilité", "corpus_refs": ["Vernadat et al., 2025, §6.4"], "chapters": [6]},
        {"sigle": "EPC", "expansion_en": "Event-driven Process Chains", "expansion_fr": "Chaînes de processus événementielles", "domain": "BPM", "corpus_refs": ["Weske, 2024, §4.3"], "chapters": [4]},
        {"sigle": "ERP", "expansion_en": "Enterprise Resource Planning", "expansion_fr": "Progiciel de gestion intégré", "domain": "BPM / Interopérabilité", "corpus_refs": ["Weske, 2024, §2.2.1", "Vernadat et al., 2025, §6.2"], "chapters": [1, 2, 3, 6]},
        {"sigle": "ESB", "expansion_en": "Enterprise Services Bus", "expansion_fr": "Bus de services d'entreprise", "domain": "BPM", "corpus_refs": ["Weske, 2024, §2.6.3"], "chapters": [2]},
        {"sigle": "FEI", "expansion_en": "Framework for Enterprise Interoperability", "expansion_fr": "Cadre d'interopérabilité d'entreprise (ISO 11354)", "domain": "Interopérabilité", "corpus_refs": ["Vernadat et al., 2025, §3.3.1"], "chapters": [2, 5]},
        {"sigle": "GOAT", "expansion_en": "Generative Offensive Agent Tester", "expansion_fr": "Testeur d'agent offensif génératif (Meta)", "domain": "Cybersécurité", "corpus_refs": ["Huang, 2025, §6.1.1"], "chapters": [5]},
        {"sigle": "IA", "expansion_en": "Artificial Intelligence", "expansion_fr": "Intelligence artificielle", "domain": "Agentic AI", "corpus_refs": ["Huang, 2025, Preface"], "chapters": [1, 2, 3, 4, 5, 6, 7]},
        {"sigle": "IIoT", "expansion_en": "Industrial Internet of Things", "expansion_fr": "Internet industriel des objets", "domain": "Automatisation", "corpus_refs": ["Vernadat et al., 2025, §2.2.5"], "chapters": [1, 2, 3]},
        {"sigle": "IoT", "expansion_en": "Internet of Things", "expansion_fr": "Internet des objets", "domain": "Systèmes connectés", "corpus_refs": ["Vernadat et al., 2025, §7.7.2", "Huang, 2025, §10.2.1"], "chapters": [3, 6]},
        {"sigle": "ISA-95", "expansion_en": "Enterprise-Control System Integration (IEC 62264)", "expansion_fr": "Pyramide d'intégration entreprise–contrôle ISA-95", "domain": "Automatisation", "corpus_refs": ["Vernadat et al., 2025, §2.2.3"], "chapters": [2, 3, 6]},
        {"sigle": "ISBN", "expansion_en": "International Standard Book Number", "expansion_fr": "Numéro international normalisé du livre", "domain": "Bibliographie", "corpus_refs": ["Weske, 2024, Preface"], "chapters": [7]},
        {"sigle": "ISO-OSI", "expansion_en": "Open Systems Interconnection Reference Model", "expansion_fr": "Modèle de référence d'interconnexion des systèmes ouverts", "domain": "Réseaux", "corpus_refs": ["Vernadat et al., 2025, §7.6.1"], "chapters": [3]},
        {"sigle": "ISSN", "expansion_en": "International Standard Serial Number", "expansion_fr": "Numéro international normalisé des publications en série", "domain": "Bibliographie", "corpus_refs": ["Vernadat et al., 2025, Preface"], "chapters": [7]},
        {"sigle": "Klarna", "expansion_en": "Klarna AI Customer Service Deployment", "expansion_fr": "Déploiement d'agent de service client Klarna", "domain": "Finance", "corpus_refs": ["Huang, 2025, §8.2.3"], "chapters": [6]},
        {"sigle": "LCIM", "expansion_en": "Levels of Conceptual Interoperability Model", "expansion_fr": "Modèle des niveaux d'interopérabilité conceptuelle", "domain": "Interopérabilité", "corpus_refs": ["Vernadat et al., 2025, §3.3.3"], "chapters": [5, 6, 7]},
        {"sigle": "LISI", "expansion_en": "Levels of Information Systems Interoperability", "expansion_fr": "Niveaux d'interopérabilité des systèmes d'information", "domain": "Interopérabilité", "corpus_refs": ["Vernadat et al., 2025, §3.3.2"], "chapters": [6]},
        {"sigle": "MAS", "expansion_en": "Multi-Agent Systems", "expansion_fr": "Systèmes multi-agents", "domain": "Agentic AI", "corpus_refs": ["Huang, 2025, §3.1.1"], "chapters": [1, 2, 3, 4, 5, 6, 7]},
        {"sigle": "MES", "expansion_en": "Manufacturing Execution System", "expansion_fr": "Système de pilotage de la production", "domain": "Industrie manufacturière", "corpus_refs": ["Vernadat et al., 2025, §6.4", "Vernadat et al., 2025, §6.5"], "chapters": [1, 3, 6]},
        {"sigle": "MITM", "expansion_en": "Man-in-the-Middle", "expansion_fr": "Attaque de l'homme du milieu", "domain": "Cybersécurité", "corpus_refs": ["Huang, 2025, §12.3.2"], "chapters": [5]},
        {"sigle": "Norm AI", "expansion_en": "Norm AI Regulatory Compliance Platform", "expansion_fr": "Plateforme de conformité réglementaire Norm AI", "domain": "Finance / Conformité", "corpus_refs": ["Huang, 2025, §5.6.4"], "chapters": [6]},
        {"sigle": "OIM", "expansion_en": "Organizational Interoperability Model", "expansion_fr": "Modèle d'interopérabilité organisationnelle", "domain": "Interopérabilité", "corpus_refs": ["Vernadat et al., 2025, §3.3.2"], "chapters": [6]},
        {"sigle": "OpenAI o3", "expansion_en": "OpenAI o3 Reasoning Foundation Model", "expansion_fr": "Modèle de fondation à raisonnement OpenAI o3", "domain": "Agentic AI", "corpus_refs": ["Huang, 2025, Preface"], "chapters": [1]},
        {"sigle": "OWASP", "expansion_en": "Open Worldwide Application Security Project", "expansion_fr": "Projet ouvert de sécurité applicative OWASP", "domain": "Cybersécurité", "corpus_refs": ["Huang, 2025, §12.1.2"], "chapters": [5]},
        {"sigle": "OWASP Top 10 for AI Agents", "expansion_en": "OWASP Top 10 for AI Agents", "expansion_fr": "Référentiel des dix vulnérabilités critiques des agents d'IA", "domain": "Cybersécurité", "corpus_refs": ["Huang, 2025, §12.1.2"], "chapters": [5]},
        {"sigle": "PC", "expansion_en": "Central Research Problem", "expansion_fr": "Problématique centrale", "domain": "Méthodologie", "corpus_refs": ["Weske, 2024, §1.4", "Vernadat et al., 2025, §1.7", "Huang, 2025, Preface"], "chapters": [1, 7]},
        {"sigle": "PDF", "expansion_en": "Portable Document Format", "expansion_fr": "Format de document portable", "domain": "Outillage", "corpus_refs": ["Weske, 2024, Preface"], "chapters": [1]},
        {"sigle": "PKI", "expansion_en": "Public Key Infrastructure", "expansion_fr": "Infrastructure à clés publiques", "domain": "Cybersécurité", "corpus_refs": ["Huang, 2025, §12.4.1"], "chapters": [5]},
        {"sigle": "PLM", "expansion_en": "Product Lifecycle Management", "expansion_fr": "Gestion du cycle de vie des produits", "domain": "Industrie manufacturière", "corpus_refs": ["Vernadat et al., 2025, §6.4"], "chapters": [1, 3, 6]},
        {"sigle": "PyRIT", "expansion_en": "Python Risk Identification Tool for Generative AI", "expansion_fr": "Outil d'identification des risques PyRIT (Microsoft)", "domain": "Cybersécurité", "corpus_refs": ["Huang, 2025, §6.1.4"], "chapters": [5]},
        {"sigle": "RPA", "expansion_en": "Robotic Process Automation", "expansion_fr": "Automatisation robotisée des processus", "domain": "BPM", "corpus_refs": ["Weske, 2024, §2.5"], "chapters": [1, 2]},
        {"sigle": "SMPC", "expansion_en": "Secure Multi-party Computation", "expansion_fr": "Calcul multipartite sécurisé", "domain": "Cybersécurité", "corpus_refs": ["Huang, 2025, §12.3.3"], "chapters": [5]},
        {"sigle": "SOA", "expansion_en": "Service-Oriented Architecture", "expansion_fr": "Architecture orientée services", "domain": "BPM / Interopérabilité", "corpus_refs": ["Weske, 2024, §2.6.1", "Vernadat et al., 2025, §7.6.5"], "chapters": [1, 2, 3]},
        {"sigle": "SQD1", "expansion_en": "Guiding Sub-Question 1", "expansion_fr": "Sous-question directrice 1 (Architecture hybride fédérée)", "domain": "Méthodologie", "corpus_refs": ["Weske, 2024, §8.1.3", "Vernadat et al., 2025, §3.1.2", "Huang, 2025, §2.1"], "chapters": [1, 3, 7]},
        {"sigle": "SQD2", "expansion_en": "Guiding Sub-Question 2", "expansion_fr": "Sous-question directrice 2 — Modélisation formelle et correction (Soundness)", "domain": "Méthodologie", "corpus_refs": ["Weske, 2024, §4.4", "Vernadat et al., 2025, §5.5", "Huang, 2025, §3.2"], "chapters": [1, 4, 7]},
        {"sigle": "SQD3", "expansion_en": "Guiding Sub-Question 3", "expansion_fr": "Sous-question directrice 3 (Sécurité, gouvernance et évaluation)", "domain": "Méthodologie", "corpus_refs": ["Weske, 2024, §4.8.6", "Vernadat et al., 2025, §3.3.3", "Huang, 2025, §12.3"], "chapters": [1, 5, 6, 7]},
        {"sigle": "TCP/IP", "expansion_en": "Transmission Control Protocol / Internet Protocol", "expansion_fr": "Suite protocolaire TCP/IP", "domain": "Réseaux", "corpus_refs": ["Vernadat et al., 2025, §7.6.1"], "chapters": [3]},
        {"sigle": "TI", "expansion_en": "Information Technology", "expansion_fr": "Technologies de l'information", "domain": "Architecture logicielle", "corpus_refs": ["Vernadat et al., 2025, §7.5.3"], "chapters": [2, 3]},
        {"sigle": "ToT", "expansion_en": "Terminal of Truth", "expansion_fr": "Étude de cas Terminal of Truth (économie tokenisée)", "domain": "Économie agentique", "corpus_refs": ["Huang, 2025, §4.8"], "chapters": [3]},
        {"sigle": "Unitree", "expansion_en": "Unitree Robotics Platform", "expansion_fr": "Plateforme robotique Unitree Robotics", "domain": "Robotique", "corpus_refs": ["Huang, 2025, §11.7.3"], "chapters": [6]},
        {"sigle": "Virtuals", "expansion_en": "Virtuals Co-Ownership and Tokenized AI Agents", "expansion_fr": "Écosystème d'agents tokenisés Virtuals", "domain": "Économie agentique", "corpus_refs": ["Huang, 2025, §4.4.5"], "chapters": [3]},
        {"sigle": "WfMC", "expansion_en": "Workflow Management Coalition", "expansion_fr": "Coalition de gestion des flux de travaux", "domain": "BPM", "corpus_refs": ["Weske, 2024, §8.1.3"], "chapters": [3]},
        {"sigle": "WfMS", "expansion_en": "Workflow Management Systems", "expansion_fr": "Systèmes de gestion de flux de travaux", "domain": "BPM", "corpus_refs": ["Weske, 2024, §2.4", "Weske, 2024, §8.1.2"], "chapters": [1, 2, 3]},
        {"sigle": "YAWL", "expansion_en": "Yet Another Workflow Language", "expansion_fr": "Langage formel de flux de travaux YAWL", "domain": "BPM", "corpus_refs": ["Weske, 2024, §4.5"], "chapters": [4]},
    ]
    formal_notations: list[dict[str, Any]] = [
        {"symbol": "N = (P, T, F)", "meaning_fr": "Réseau de Petri / Workflow Net (places P, transitions T, relation de flux F)", "latex": "$N = (P, T, F)$", "corpus_refs": ["Weske, 2024, §4.2", "Weske, 2024, §4.4"]},
        {"symbol": "M : P -> N_0", "meaning_fr": "Marquage d'un réseau de Petri et places source i / puits o d'un Workflow Net", "latex": "$M : P \\to \\mathbb{N}_0,\\; i,\\; o$", "corpus_refs": ["Weske, 2024, §4.2.2", "Weske, 2024, §4.4.1"]},
        {"symbol": "M_1 ->^t M_2", "meaning_fr": "Franchissement d'une transition t et relation d'accessibilité dans un réseau de Petri", "latex": "$M_1 \\xrightarrow{t} M_2,\\; M_1 \\xrightarrow{*} M_2$", "corpus_refs": ["Weske, 2024, §4.2.2", "Weske, 2024, §7.4.2"]},
        {"symbol": ">_L", "meaning_fr": "Relation directly-follows induite par un journal d'événements L dans un DFG", "latex": "$>_L$", "corpus_refs": ["Weske, 2024, §4.8.4"]},
        {"symbol": "PC, SQD_1..SQD_3", "meaning_fr": "Problématique centrale et sous-questions directrices structurant le mémoire", "latex": "$\\text{PC},\\; \\text{SQD}_1, \\text{SQD}_2, \\text{SQD}_3$", "corpus_refs": ["Weske, 2024, §1.4", "Vernadat et al., 2025, §1.7", "Huang, 2025, Preface"]},
        {"symbol": "LCIM_0..LCIM_6", "meaning_fr": "Niveaux de maturité du Levels of Conceptual Interoperability Model", "latex": "$\\text{LCIM}_0\\text{–}\\text{LCIM}_6$", "corpus_refs": ["Vernadat et al., 2025, §3.3.3"]},
    ]
    return {
        "schema_version": "1.0",
        "source": "Sources/Memoire/PRD.md + Sources/Memoire/PLAN.md (socle M0, enrichissable M5)",
        "acronyms": acronyms,
        "formal_notations": formal_notations,
    }


def _merge_glossaire(existing_path: Path) -> dict[str, Any]:
    seed = _default_glossaire_payload()
    if not existing_path.is_file():
        return seed
    try:
        existing = json.loads(existing_path.read_text(encoding="utf-8"))
    except Exception:
        return seed

    merged_acronyms: dict[str, dict[str, Any]] = {item["sigle"]: item for item in seed["acronyms"]}
    for item in existing.get("acronyms", []):
        if isinstance(item, dict) and item.get("sigle"):
            merged_acronyms[str(item["sigle"])] = item

    merged_notations: dict[str, dict[str, Any]] = {item["symbol"]: item for item in seed["formal_notations"]}
    for item in existing.get("formal_notations", []):
        if isinstance(item, dict) and item.get("symbol"):
            merged_notations[str(item["symbol"])] = item

    return {
        "schema_version": str(existing.get("schema_version", seed["schema_version"])),
        "source": str(existing.get("source", seed["source"])),
        "acronyms": sorted(merged_acronyms.values(), key=lambda x: str(x["sigle"]).lower()),
        "formal_notations": list(merged_notations.values()),
    }


def _detect_copyright_leaks(
    jsonl_paths: list[Path],
    corpus_index_obj: dict[str, Any],
    ngram_size: int = MIN_LEAK_NGRAM_WORDS,
) -> list[dict[str, Any]]:
    corpus_ngrams: set[tuple[str, ...]] = set()
    for path in jsonl_paths:
        with path.open("r", encoding="utf-8") as fh:
            for line in fh:
                if not line.strip():
                    continue
                rec = json.loads(line)
                words = [w.lower() for w in WORD_RE.findall(str(rec.get("text", "")))]
                if len(words) >= ngram_size:
                    for idx in range(len(words) - ngram_size + 1):
                        corpus_ngrams.add(tuple(words[idx : idx + ngram_size]))

    def _collect_strings(node: Any) -> list[str]:
        if isinstance(node, str):
            return [node]
        if isinstance(node, list):
            out: list[str] = []
            for item in node:
                out.extend(_collect_strings(item))
            return out
        if isinstance(node, dict):
            out = []
            for val in node.values():
                out.extend(_collect_strings(val))
            return out
        return []

    leaks: list[dict[str, Any]] = []
    for text_val in _collect_strings(corpus_index_obj):
        words = [w.lower() for w in WORD_RE.findall(text_val)]
        if len(words) >= ngram_size:
            for idx in range(len(words) - ngram_size + 1):
                gram = tuple(words[idx : idx + ngram_size])
                if gram in corpus_ngrams:
                    leaks.append({"ngram": " ".join(gram)})
                    if len(leaks) >= 10:
                        return leaks
    return leaks


def run_ingestion(
    memoire_root: Path = DEFAULT_MEMOIRE_ROOT,
    pdf_dir: str | Path | None = None,
    prospection_dir: Path | None = DEFAULT_PROSPECTION_DIR,
    force: bool = False,
) -> int:
    search_dirs, pdf_dir_label = _resolve_pdf_dirs(memoire_root, pdf_dir, prospection_dir)
    resolved_pdfs: dict[str, Path] = {}
    resolved_fiches: dict[str, Path] = {}
    fiches_copied = 0

    for spec in BOOK_SPECS:
        pdf_path = _find_pdf_for_book(spec, search_dirs)
        if pdf_path is None:
            expected_path = search_dirs[0] / spec.pdf_filename
            print(
                f"[ERREUR] Prérequis PDF manquant pour {spec.book_id} : {expected_path}",
                file=sys.stderr,
            )
            return EXIT_MISSING_PREREQ
        try:
            with pymupdf.open(pdf_path) as doc:
                if len(doc) == 0:
                    raise ValueError("PDF vide")
        except Exception as exc:
            print(
                f"[ERREUR] PDF illisible pour {spec.book_id} ({pdf_path}) : {exc}",
                file=sys.stderr,
            )
            return EXIT_MISSING_PREREQ
        resolved_pdfs[spec.book_id] = pdf_path

        fiche_path, copied = _ensure_fiche(spec, memoire_root, prospection_dir)
        if fiche_path is None:
            expected_fiche = memoire_root / "atelier" / "sources-fiches" / spec.fiche_filename
            print(
                f"[ERREUR] Prérequis fiche .md manquante pour {spec.book_id} : {expected_fiche}",
                file=sys.stderr,
            )
            return EXIT_MISSING_PREREQ
        if copied:
            fiches_copied += 1
        resolved_fiches[spec.book_id] = fiche_path

    index_path = memoire_root / "atelier" / "index" / "corpus-index.json"
    glossaire_path = memoire_root / "atelier" / "index" / "glossaire-sigles.json"
    rapport_path = memoire_root / "atelier" / "aq" / "rapport-ingestion.json"
    texte_dir = memoire_root / "atelier" / "corpus-texte"

    if not force and index_path.is_file() and glossaire_path.is_file() and rapport_path.is_file():
        try:
            existing_index = json.loads(index_path.read_text(encoding="utf-8"))
            all_unchanged = all(
                existing_index.get("books", {}).get(spec.book_id, {}).get("sha256")
                == _sha256_file(resolved_pdfs[spec.book_id])
                and (texte_dir / spec.jsonl_filename).is_file()
                for spec in BOOK_SPECS
            )
            if all_unchanged:
                print("Ingestion déjà à jour (empreintes SHA-256 inchangées). Exécutez --verify ou --force.")
                return EXIT_OK
        except Exception:
            pass

    books_index: dict[str, Any] = {}
    books_report: dict[str, Any] = {}
    all_errors: list[str] = []
    jsonl_paths: list[Path] = []

    for spec in BOOK_SPECS:
        book_idx, jsonl_records, book_rep, errs = _build_book_index_and_pages(
            spec,
            resolved_pdfs[spec.book_id],
            resolved_fiches[spec.book_id],
        )
        all_errors.extend(errs)
        books_index[spec.book_id] = book_idx
        books_report[spec.book_id] = book_rep

        jsonl_path = texte_dir / spec.jsonl_filename
        jsonl_content = "".join(
            json.dumps(record, ensure_ascii=False) + "\n" for record in jsonl_records
        )
        _atomic_write_text(jsonl_path, jsonl_content)
        jsonl_paths.append(jsonl_path)

    timestamp = _utc_now_iso()
    corpus_index_payload = {
        "schema_version": "1.0",
        "generated_at_utc": timestamp,
        "books": books_index,
    }
    _atomic_write_json(index_path, corpus_index_payload)

    glossaire_payload = _merge_glossaire(glossaire_path)
    _atomic_write_json(glossaire_path, glossaire_payload)

    leaks = _detect_copyright_leaks(jsonl_paths, corpus_index_payload)
    status = "PASS" if (not all_errors and len(leaks) == 0) else "FAIL"
    rapport_payload = {
        "schema_version": "1.0",
        "status": status,
        "timestamp_utc": timestamp,
        "pdf_dir": pdf_dir_label,
        "fiches_copied": fiches_copied,
        "books": books_report,
        "copyright_leak_check": {
            "checked": True,
            "leaks_detected": len(leaks),
        },
        "errors": all_errors,
    }
    _atomic_write_json(rapport_path, rapport_payload)

    if status != "PASS":
        for err in all_errors:
            print(f"[ERREUR] {err}", file=sys.stderr)
        if leaks:
            print(f"[ERREUR] Fuite de texte protégé détectée: {leaks}", file=sys.stderr)
        return EXIT_VALIDATION_ERROR

    print(
        f"Ingestion réussie (3/3 PDF indexés : "
        + ", ".join(f"{bid}={books_report[bid]['pdf_pages']}p/{books_report[bid]['sections_indexed']}sec" for bid in ("WESKE", "VERNADAT", "HUANG"))
        + ")."
    )
    return EXIT_OK


def verify_ingestion(
    memoire_root: Path = DEFAULT_MEMOIRE_ROOT,
    pdf_dir: str | Path | None = None,
    prospection_dir: Path | None = DEFAULT_PROSPECTION_DIR,
) -> int:
    search_dirs, _ = _resolve_pdf_dirs(memoire_root, pdf_dir, prospection_dir)
    resolved_pdfs: dict[str, Path] = {}

    for spec in BOOK_SPECS:
        pdf_path = _find_pdf_for_book(spec, search_dirs)
        if pdf_path is None:
            print(
                f"[ERREUR] Prérequis PDF manquant pour {spec.book_id} dans {search_dirs[0]}",
                file=sys.stderr,
            )
            return EXIT_MISSING_PREREQ
        resolved_pdfs[spec.book_id] = pdf_path

        fiche_path = memoire_root / "atelier" / "sources-fiches" / spec.fiche_filename
        if not fiche_path.is_file():
            print(f"[ERREUR] Fiche .md manquante : {fiche_path}", file=sys.stderr)
            return EXIT_MISSING_PREREQ

    index_path = memoire_root / "atelier" / "index" / "corpus-index.json"
    glossaire_path = memoire_root / "atelier" / "index" / "glossaire-sigles.json"
    rapport_path = memoire_root / "atelier" / "aq" / "rapport-ingestion.json"
    texte_dir = memoire_root / "atelier" / "corpus-texte"

    for required in (index_path, glossaire_path, rapport_path):
        if not required.is_file():
            print(f"[ERREUR] Artefact d'indexation manquant : {required}", file=sys.stderr)
            return EXIT_VALIDATION_ERROR

    try:
        corpus_index = json.loads(index_path.read_text(encoding="utf-8"))
        glossaire = json.loads(glossaire_path.read_text(encoding="utf-8"))
        rapport = json.loads(rapport_path.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"[ERREUR] JSON invalide dans les artefacts : {exc}", file=sys.stderr)
        return EXIT_VALIDATION_ERROR

    errors: list[str] = []
    if corpus_index.get("schema_version") != "1.0" or not isinstance(corpus_index.get("books"), dict):
        errors.append("Schéma corpus-index.json invalide")

    jsonl_paths: list[Path] = []
    required_jsonl_fields = {"book_id", "pdf_page", "book_page", "section_ids", "text"}

    for spec in BOOK_SPECS:
        book_entry = corpus_index.get("books", {}).get(spec.book_id)
        if not isinstance(book_entry, dict):
            errors.append(f"Livre absent de corpus-index.json : {spec.book_id}")
            continue

        pdf_path = resolved_pdfs[spec.book_id]
        actual_sha = _sha256_file(pdf_path)
        if book_entry.get("sha256") != actual_sha:
            errors.append(f"SHA-256 discordant pour {spec.book_id}")

        try:
            with pymupdf.open(pdf_path) as doc:
                actual_pages = len(doc)
        except Exception as exc:
            print(f"[ERREUR] PDF illisible ({pdf_path}) : {exc}", file=sys.stderr)
            return EXIT_MISSING_PREREQ

        if book_entry.get("pdf_pages") != actual_pages:
            errors.append(f"Nombre de pages discordant pour {spec.book_id}: {book_entry.get('pdf_pages')} != {actual_pages}")

        if not book_entry.get("sections") or not isinstance(book_entry.get("sections"), dict):
            errors.append(f"Sections absentes dans corpus-index.json pour {spec.book_id}")

        jsonl_path = texte_dir / spec.jsonl_filename
        if not jsonl_path.is_file():
            errors.append(f"Fichier JSONL manquant : {jsonl_path}")
            continue
        jsonl_paths.append(jsonl_path)

        line_count = 0
        with jsonl_path.open("r", encoding="utf-8") as fh:
            for line_no, raw_line in enumerate(fh, 1):
                if not raw_line.strip():
                    errors.append(f"{jsonl_path.name}:{line_no} ligne vide")
                    continue
                try:
                    obj = json.loads(raw_line)
                except Exception as exc:
                    errors.append(f"{jsonl_path.name}:{line_no} JSON invalide ({exc})")
                    break
                missing = required_jsonl_fields - set(obj.keys())
                if missing:
                    errors.append(f"{jsonl_path.name}:{line_no} champs manquants: {sorted(missing)}")
                    break
                if obj.get("book_id") != spec.book_id or obj.get("pdf_page") != line_no:
                    errors.append(f"{jsonl_path.name}:{line_no} incohérence book_id/pdf_page")
                    break
                line_count += 1
        if line_count != actual_pages:
            errors.append(f"{jsonl_path.name}: {line_count} lignes != {actual_pages} pages PDF")

    if len(glossaire.get("acronyms", [])) < MIN_ACRONYMS_COUNT:
        errors.append(
            f"glossaire-sigles.json incomplet: {len(glossaire.get('acronyms', []))} < {MIN_ACRONYMS_COUNT} sigles"
        )
    if len(glossaire.get("formal_notations", [])) < MIN_FORMAL_NOTATIONS_COUNT:
        errors.append(
            f"glossaire-sigles.json incomplet: {len(glossaire.get('formal_notations', []))} < {MIN_FORMAL_NOTATIONS_COUNT} notations"
        )
    if rapport.get("status") != "PASS":
        errors.append(f"rapport-ingestion.json status != PASS ({rapport.get('status')})")

    if len(jsonl_paths) == len(BOOK_SPECS):
        leaks = _detect_copyright_leaks(jsonl_paths, corpus_index)
        if leaks:
            errors.append(f"Fuite de texte protégé détectée dans corpus-index.json: {leaks[0]['ngram']!r}")

    if errors:
        for err in errors:
            print(f"[ERREUR] {err}", file=sys.stderr)
        return EXIT_VALIDATION_ERROR

    print("Vérification OK : 3/3 PDF indexés, JSONL valides, glossaire conforme, 0 fuite de texte protégé.")
    return EXIT_OK


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Ingestion et vérification hors ligne du corpus PDF.")
    parser.add_argument("--pdf-dir", type=str, default=None, help="Répertoire explicite contenant les 3 PDF.")
    parser.add_argument("--verify", action="store_true", help="Vérifie les artefacts sans réécrire.")
    parser.add_argument("--force", action="store_true", help="Force la ré-extraction complète.")
    parser.add_argument("--memoire-root", type=str, default=None, help=argparse.SUPPRESS)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    memoire_root = Path(args.memoire_root) if args.memoire_root else DEFAULT_MEMOIRE_ROOT
    if args.verify:
        return verify_ingestion(memoire_root=memoire_root, pdf_dir=args.pdf_dir)
    return run_ingestion(memoire_root=memoire_root, pdf_dir=args.pdf_dir, force=args.force)


if __name__ == "__main__":
    raise SystemExit(main())
