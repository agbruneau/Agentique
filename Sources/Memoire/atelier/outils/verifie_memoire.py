#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Vérificateur mécanique complet des 12 critères d'acceptation (`CA-01` à `CA-12`).

Usage (depuis c:\\Github\\Agentique) :
    python -B Sources/Memoire/atelier/outils/verifie_memoire.py [--partiel] [--units <csv>] [--strict] [--check-deliverables]

Codes de sortie :
    0 : PASS (tous les contrôles actifs réussis)
    1 : FAIL (au moins un contrôle CA-* en échec)
    2 : PRÉREQUIS MANQUANT (manifest.json, corpus-index.json ou corpus-texte/*.jsonl absent)
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unicodedata
from typing import Any, Callable

import pymupdf

TOOLS_DIR = Path(__file__).resolve().parent
DEFAULT_MEMOIRE_ROOT = TOOLS_DIR.parents[1]
DEFAULT_REPO_ROOT = TOOLS_DIR.parents[3]

if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from compile_figures import validate_png_file, validate_svg_file  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

EXIT_OK = 0
EXIT_FAIL = 1
EXIT_MISSING_PREREQ = 2

EXPECTED_GITIGNORE_PATTERNS = (
    "atelier/corpus-pdf/",
    "atelier/corpus-texte/",
    "atelier/build/",
    "__pycache__/",
    "*.py[cod]",
    ".pytest_cache/",
)

ALLOWED_CA12_EXACT_PATHS = frozenset({
    "Compendium/Memoire.md",
    "Compendium/Memoire.pdf",
    "Compendium/README.md",
    "Sources/README.md",
    "Sources/gabarit-pdf/README.md",
    "README.md",
})

FORBIDDEN_CA12_EXACT_PATHS = frozenset({
    "Sources/Memoire/PRD.md",
    "Memoire/PRD.md",
})


def _resolve_deliverables_dir(
    memoire_root: Path,
    repo_root: Path | None = None,
    deliverables_dir: Path | None = None,
) -> Path:
    if deliverables_dir is not None:
        return deliverables_dir.resolve()
    if repo_root is not None:
        return repo_root.resolve() / "Compendium"
    resolved_mroot = memoire_root.resolve()
    if resolved_mroot.parent.name == "Sources":
        return resolved_mroot.parents[1] / "Compendium"
    return resolved_mroot.parent / "Compendium"

AUTHOR_TO_BOOK = {
    "weske": ("WESKE", 2024),
    "vernadat et al.": ("VERNADAT", 2025),
    "huang": ("HUANG", 2025),
}

JSONL_FILES_BY_BOOK = {
    "WESKE": "weske.jsonl",
    "VERNADAT": "vernadat.jsonl",
    "HUANG": "huang.jsonl",
}

_FENCE_RE = re.compile(r"^[ \t]*(`{3,}|~{3,})")
_WORD_TOKEN_RE = re.compile(r"\S+")
_ALPHA_NUM_RE = re.compile(r"[0-9A-Za-zÀ-ÖØ-öø-ÿŒœÆæ]")
_HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
_IMAGE_RE = re.compile(r"!\[((?:[^\[\]\n]|\[[^\[\]\n]*\])*)\]\(([^)\n]+)\)")
_MD_LINK_RE = re.compile(r"(?<!!)\[((?:[^\[\]\n]|\[[^\[\]\n]*\])+)\]\([^)\n]+\)")
_INLINE_CODE_RE = re.compile(r"`[^`\n]+`")
_ROMAN_MAP = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
_ROMAN_VALID_RE = re.compile(
    r"^M{0,4}(CM|CD|D?C{0,3})(XC|XL|L?X{0,3})(IX|IV|V?I{0,3})$",
    re.IGNORECASE,
)

CORPUS_SEGMENT_RE = re.compile(
    r"^\s*(Weske|Vernadat\s+et\s+al\.|Huang)\s*,\s*(\d{4})\s*,\s*(.+?)\s*,\s*pp?\.\s*"
    r"([0-9ivxlcdmIVXLCDM]+(?:\s*[-–]\s*[0-9ivxlcdmIVXLCDM]+)?)\s*$"
)
_IEEE_SEGMENT = (
    r"\d+(?:\s*[-–,]\s*\d+)*"
    r"(?:\s*,\s*(?:pp?\.?|ch\.?|chap\.?|sec\.?|sect\.?|fig\.?|vol\.?|s\.?)\s*"
    r"[0-9ivxlcdmIVXLCDM]+(?:\s*[-–]\s*[0-9ivxlcdmIVXLCDM]+)?)?"
)
IEEE_BRACKET_RE = re.compile(
    rf"^\s*{_IEEE_SEGMENT}(?:\s*;\s*{_IEEE_SEGMENT})*\s*$",
    re.IGNORECASE,
)
_PAREN_PARTICLE = r"(?:[Vv]an|[Vv]on|[Dd]e|[Dd]el|[Dd]er|[Dd]en|[Ll]a|[Ll]e|[Dd]u|[Dd]es|[Dd]i|[Dd]a|[Dd]os)"
_PAREN_INITIAL = r"[A-ZÀ-ÖØ-Þ]\.\s+"
_PAREN_SURNAME = r"[A-ZÀ-ÖØ-Þ][A-ZÀ-ÖØ-Þ'-]*[a-zà-öø-ÿ][A-Za-zÀ-ÖØ-öø-ÿ'-]*"
_PAREN_AUTHOR = rf"(?:{_PAREN_INITIAL})*(?:{_PAREN_PARTICLE}\s+)*{_PAREN_SURNAME}"
_PAREN_AUTHOR_LIST = (
    rf"{_PAREN_AUTHOR}"
    rf"(?:\s*,\s*{_PAREN_AUTHOR})*(?:\s*(?:&|et)\s*{_PAREN_AUTHOR}|\s+et\s+al\.)?"
)
_PAREN_CITE_PREFIX = (
    r"(?:(?:[Vv]oir(?:\s+aussi)?|[Cc]f\.?,?|[Ee]\.g\.?,?|[Ss]elon"
    r"|[Dd]['’]après|[Pp]\.\s*ex\.?,?|[Pp]ar\s+exemple|[Aa]dapted\s+from)\s+)?"
)
_PAREN_CITE_SEGMENT_PATTERN = (
    rf"{_PAREN_CITE_PREFIX}"
    rf"({_PAREN_AUTHOR_LIST})"
    rf"(?:\s*,\s*|\s+)((?:19|20)\d{{2}})[a-z]?"
    rf"(?:\s*,\s*(?:[^();]*[^\s();])?|\s+pp?\.\s*(?:[^();]*[^\s();])?)?"
)
_PAREN_CITE_SEG_RE = re.compile(_PAREN_CITE_SEGMENT_PATTERN)
PAREN_EXTERNAL_CITE_RE = re.compile(
    rf"\(\s*{_PAREN_CITE_SEGMENT_PATTERN}\s*\)"
)
_PAREN_NON_AUTHOR_WORDS = frozenset({
    "janvier", "février", "mars", "avril", "mai", "juin",
    "juillet", "août", "septembre", "octobre", "novembre", "décembre",
    "tableau", "figure", "chapitre", "section", "annexe",
    "voir", "depuis", "avant", "après", "entre", "vers",
    "exemple", "version", "édition", "edition",
    "printemps", "été", "automne", "hiver",
})
NGRAM_WORD_RE = re.compile(r"[a-z0-9']+")
QUOTE_WITH_CITE_RE = re.compile(
    r'(«(?:(?!\n\s*\n)[^»]){1,1500}»|“(?:(?!\n\s*\n)[^”]){1,1500}”|"(?:(?!\n\s*\n)[^"]){1,1500}")(\s*\[[^\]\n]+\])?'
)


class MissingPrerequisiteError(RuntimeError):
    """Prérequis SSOT ou indexation manquant (code 2)."""


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _atomic_write_text(dest: Path, text: str) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{dest.stem}_", suffix=".tmp", dir=str(dest.parent))
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(text.encode("utf-8"))
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp_path, dest)
    except Exception:
        tmp_path.unlink(missing_ok=True)
        raise


def strip_yaml_frontmatter(text: str) -> tuple[str, int]:
    """Retire le frontmatter YAML initial et retourne `(body, offset_lines)`."""
    lines = text.splitlines(keepends=True)
    if lines and lines[0].rstrip("\r\n") == "---":
        for idx in range(1, len(lines)):
            if lines[idx].rstrip("\r\n") in ("---", "..."):
                return "".join(lines[idx + 1 :]), idx + 1
    return text, 0


def mask_fenced_code_preserve_lines(text: str) -> str:
    """Remplace les blocs clôturés ```/~~~ par des lignes vides pour préserver les numéros de ligne."""
    out: list[str] = []
    fence_char: str | None = None
    fence_len = 0
    for ln in text.splitlines(keepends=True):
        raw = ln.rstrip("\r\n")
        eol = ln[len(raw) :]
        if fence_char is None:
            m = _FENCE_RE.match(raw)
            if m:
                fence_char = m.group(1)[0]
                fence_len = len(m.group(1))
                out.append(eol)
            else:
                out.append(ln)
        else:
            out.append(eol)
            st = raw.strip()
            if st.startswith(fence_char * fence_len) and st == fence_char * len(st):
                fence_char = None
                fence_len = 0
    return "".join(out)


def mask_inline_code_preserve_lines(text: str) -> str:
    """Remplace le code inline `...` par des espaces."""
    return _INLINE_CODE_RE.sub(lambda m: " " * len(m.group(0)), text)


def mask_math_preserve_lines(text: str) -> str:
    """Remplace les formules `$$...$$` et `$...$` par des espaces en préservant les sauts de ligne."""
    def _blank_keep_nl(m: re.Match[str]) -> str:
        return re.sub(r"[^\n]", " ", m.group(0))

    out = re.sub(r"(?<!\\)\$\$.*?(?<!\\)\$\$", _blank_keep_nl, text, flags=re.DOTALL)
    out = re.sub(r"(?<!\\)\$(?!\s)(?:\\.|[^$\\\n])*(?<!\s)(?<!\\)\$", _blank_keep_nl, out)
    return out


def count_prose_words(md_body: str) -> int:
    """Compte les mots de prose selon la règle `CA-01`."""
    body, _ = strip_yaml_frontmatter(md_body)
    no_code = mask_fenced_code_preserve_lines(body)
    no_comments = re.sub(r"<!--.*?-->", " ", no_code, flags=re.DOTALL)
    no_imgs = _IMAGE_RE.sub(r" \1 ", no_comments)
    no_links = _MD_LINK_RE.sub(r" \1 ", no_imgs)
    no_urls = re.sub(r"https?://\S+", " ", no_links)
    no_pipes = no_urls.replace("|", " ")
    return sum(1 for tok in _WORD_TOKEN_RE.findall(no_pipes) if _ALPHA_NUM_RE.search(tok))


def normalize_heading_text(raw: str) -> str:
    """Normalise un titre Markdown pour comparaison structurelle `CA-02`/`CA-05`."""
    s = unicodedata.normalize("NFC", raw)
    s = s.replace("\u00a0", " ").replace("\u202f", " ").replace("\u2003", " ")
    s = s.replace("’", "'").replace("‘", "'")
    s = s.replace("`", "").replace("*", "")
    s = re.sub(r"(?:^|(?<=[\s(\[—-]))_([^_\n]+)_(?=$|[\s).,;:!?\]—-])", r"\1", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def normalize_quotes_spaces(text: str) -> str:
    """Normalise apostrophes courbes et espaces insécables pour `CA-07`."""
    s = unicodedata.normalize("NFC", text)
    s = s.replace("’", "'").replace("‘", "'").replace("`", "")
    s = s.replace("\u00a0", " ").replace("\u202f", " ").replace("\u2003", " ")
    s = re.sub(r"[ \t]+", " ", s)
    return s


def parse_page_token(raw: str) -> tuple[bool, int] | None:
    """Parse un numéro de page arabe ou romain (`is_roman`, `int_value`)."""
    tok = raw.strip()
    if not tok:
        return None
    if tok.isdigit():
        return (False, int(tok))
    if _ROMAN_VALID_RE.match(tok):
        total = 0
        prev = 0
        for ch in reversed(tok.upper()):
            val = _ROMAN_MAP[ch]
            if val < prev:
                total -= val
            else:
                total += val
                prev = val
        if total > 0:
            return (True, total)
    return None


def page_in_section_range(page_spec: str, sec_info: dict[str, Any]) -> bool:
    """Vérifie qu'une page ou plage `p. N` / `p. N-M` appartient à `[book_page_start, book_page_end]`."""
    parts = [p.strip() for p in re.split(r"[-–]", page_spec.strip()) if p.strip()]
    if not parts or len(parts) > 2:
        return False
    b_start_raw = str(sec_info.get("book_page_start", "")).strip()
    b_end_raw = str(sec_info.get("book_page_end", "")).strip()
    p_start = parse_page_token(b_start_raw)
    p_end = parse_page_token(b_end_raw)

    for part in parts:
        parsed = parse_page_token(part)
        if parsed is None or p_start is None or p_end is None:
            if part.lower() not in (b_start_raw.lower(), b_end_raw.lower()):
                return False
            continue
        is_rom, val = parsed
        s_rom, s_val = p_start
        e_rom, e_val = p_end
        if s_rom and e_rom:
            if not is_rom or not (s_val <= val <= e_val):
                return False
        elif not s_rom and not e_rom:
            if is_rom or not (s_val <= val <= e_val):
                return False
        elif s_rom and not e_rom:
            if is_rom and val < s_val:
                return False
            if not is_rom and val > e_val:
                return False
        else:
            return False
    return True


def parse_corpus_citation_segment(seg: str) -> dict[str, Any] | None:
    """Parse un segment de citation `[Auteur, Année, §Ref, p. N]`."""
    m = CORPUS_SEGMENT_RE.match(seg.strip())
    if not m:
        return None
    raw_author, raw_year, raw_ref, raw_page = m.groups()
    norm_author = re.sub(r"\s+", " ", raw_author.strip()).lower()
    if norm_author not in AUTHOR_TO_BOOK:
        return None
    book_id, expected_year = AUTHOR_TO_BOOK[norm_author]
    if int(raw_year) != expected_year:
        return None
    sec_key = re.sub(r"\s+", " ", raw_ref.strip().lstrip("§").strip())
    return {
        "book_id": book_id,
        "author": raw_author.strip(),
        "year": int(raw_year),
        "section_id": sec_key,
        "page_spec": re.sub(r"\s+", "", raw_page.strip()),
        "raw_segment": seg.strip(),
    }


def _extract_headings(body_no_yaml: str) -> list[tuple[int, int, str]]:
    """Retourne `[(line_no, level, title)]` pour les titres `#`..`######` hors code clôturé."""
    masked = mask_fenced_code_preserve_lines(body_no_yaml)
    out: list[tuple[int, int, str]] = []
    for idx, ln in enumerate(masked.splitlines(), 1):
        m = _HEADING_RE.match(ln)
        if m:
            out.append((idx, len(m.group(1)), m.group(2).strip()))
    return out


def _check_ca01(
    *,
    units_to_check: list[dict[str, Any]],
    unit_texts: dict[str, str],
    is_partial: bool,
    check_deliverables: bool,
    manifest: dict[str, Any],
    memoire_root: Path,
    deliverables_dir: Path | None = None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    errors: list[str] = []
    word_counts: dict[str, int] = {}

    for u in units_to_check:
        uid = u["unit_id"]
        if uid not in unit_texts:
            errors.append(f"Unité manquante sur disque : {uid} ({u['file']})")
            continue
        wc = count_prose_words(unit_texts[uid])
        word_counts[uid] = wc
        min_w = int(u["min_words"])
        max_w = int(u["max_words"])
        if not (min_w <= wc <= max_w):
            errors.append(f"[{uid}] Volumétrie hors plage [{min_w}, {max_w}] : {wc} mots")

    body_words = sum(wc for uid, wc in word_counts.items() if uid != "liminaire")
    total_words = sum(word_counts.values())

    budgets = manifest.get("global_budgets", {})
    if not is_partial:
        nb_cfg = budgets.get("numbered_body_words", {"min": 35000, "max": 44000})
        tot_cfg = budgets.get("total_document_words", {"min": 37500, "max": 47000})
        if not (nb_cfg["min"] <= body_words <= nb_cfg["max"]):
            errors.append(
                f"Corps numéroté hors plage [{nb_cfg['min']}, {nb_cfg['max']}] : {body_words} mots"
            )
        if not (tot_cfg["min"] <= total_words <= tot_cfg["max"]):
            errors.append(
                f"Total document hors plage [{tot_cfg['min']}, {tot_cfg['max']}] : {total_words} mots"
            )

    pdf_total_pages: int | None = None
    pdf_numbered_pages: int | None = None
    if check_deliverables:
        deliv_dir = _resolve_deliverables_dir(memoire_root, deliverables_dir=deliverables_dir)
        pdf_path = deliv_dir / "Memoire.pdf"
        if not pdf_path.is_file():
            errors.append(f"Livrable PDF manquant pour CA-01 : {pdf_path}")
        else:
            try:
                with pymupdf.open(pdf_path) as doc:
                    pdf_total_pages = doc.page_count
                    pdf_numbered_pages = sum(1 for p in doc if p.get_label().strip().isdigit())
                np_cfg = budgets.get("numbered_pdf_pages", {"min": 105, "max": 135})
                tp_cfg = budgets.get("total_pdf_pages", {"min": 115, "max": 150})
                if not (np_cfg["min"] <= pdf_numbered_pages <= np_cfg["max"]):
                    errors.append(
                        f"Pages PDF numérotées hors plage [{np_cfg['min']}, {np_cfg['max']}] : {pdf_numbered_pages}"
                    )
                if not (tp_cfg["min"] <= pdf_total_pages <= tp_cfg["max"]):
                    errors.append(
                        f"Pages PDF totales hors plage [{tp_cfg['min']}, {tp_cfg['max']}] : {pdf_total_pages}"
                    )
            except Exception as exc:
                errors.append(f"Impossible de lire Memoire.pdf via pymupdf : {exc}")

    metrics = {
        "word_counts_by_unit": word_counts,
        "body_words": body_words,
        "total_words": total_words,
        "pdf_total_pages": pdf_total_pages,
        "pdf_numbered_pages": pdf_numbered_pages,
    }
    status = "PASS" if not errors else "FAIL"
    summary = (
        f"{len(word_counts)}/{len(units_to_check)} unités dans les bornes"
        if not errors
        else f"{len(errors)} écart(s) de volumétrie/pagination"
    )
    return {"status": status, "errors": errors, "summary": summary}, metrics


def _expected_headings_for_unit(unit: dict[str, Any]) -> list[tuple[int, str]]:
    kind = unit["kind"]
    if kind == "chapter":
        seq: list[tuple[int, str]] = [(1, unit["h1_title"])]
        for sec in unit["sections"]:
            seq.append((2, sec["h2_heading"]))
            for sub in sec["subsections"]:
                seq.append((3, sub["h3_heading"]))
        return seq
    if kind == "biblio":
        seq = [(1, unit["h1_title"])]
        for h2 in unit.get("sections_h2", []):
            seq.append((2, h2))
        return seq
    if kind == "annexe":
        return [(2, h2) for h2 in unit.get("sections_h2", [])]
    return []


def _check_ca02(
    *,
    units_to_check: list[dict[str, Any]],
    unit_texts: dict[str, str],
    is_partial: bool,
    check_deliverables: bool,
    manifest: dict[str, Any],
    memoire_root: Path,
    deliverables_dir: Path | None = None,
) -> dict[str, Any]:
    errors: list[str] = []

    for u in units_to_check:
        uid = u["unit_id"]
        if uid not in unit_texts:
            errors.append(f"Unité absente pour CA-02 : {uid}")
            continue
        body, _ = strip_yaml_frontmatter(unit_texts[uid])
        headings = _extract_headings(body)

        if u["kind"] == "liminaire":
            h1s = [normalize_heading_text(title) for _, lvl, title in headings if lvl == 1]
            lead_accepted = [normalize_heading_text(x) for x in u.get("lead_h1_accepted", [])]
            req_h1 = [normalize_heading_text(x) for x in u.get("required_h1", [])]
            if not h1s:
                errors.append("[liminaire] Aucun titre H1 détecté dans 00-liminaire.md")
                continue
            if lead_accepted and h1s[0] not in lead_accepted:
                errors.append(
                    f"[liminaire] Premier titre H1 inattendu : {h1s[0]!r} (attendu parmi {lead_accepted})"
                )
            pos = -1
            for req in req_h1:
                try:
                    found_idx = h1s.index(req, pos + 1)
                    pos = found_idx
                except ValueError:
                    errors.append(f"[liminaire] Rubrique H1 manquante ou mal ordonnée : {req!r}")
            # Fiche signalétique en H1 ou H2
            all_norm = [normalize_heading_text(t) for _, _, t in headings]
            if not any("fiche signalétique" in h.lower() for h in all_norm):
                errors.append("[liminaire] Titre 'Fiche signalétique' manquant")
        else:
            expected = [(lvl, normalize_heading_text(t)) for lvl, t in _expected_headings_for_unit(u)]
            actual = [(lvl, normalize_heading_text(t)) for _, lvl, t in headings if lvl <= 3]
            if actual != expected:
                # Diagnostic précis : manquant, surnuméraire ou désordonné
                exp_set = set(expected)
                act_set = set(actual)
                missing = [e for e in expected if e not in act_set]
                extra = [a for a in actual if a not in exp_set]
                if missing:
                    errors.append(f"[{uid}] Titre(s) PRD manquant(s) : {missing[:5]}")
                if extra:
                    errors.append(f"[{uid}] Titre(s) hors PRD : {extra[:5]}")
                if not missing and not extra:
                    errors.append(f"[{uid}] Ordre des titres H1/H2/H3 non conforme au PRD")

    if check_deliverables:
        deliv_dir = _resolve_deliverables_dir(memoire_root, deliverables_dir=deliverables_dir)
        md_path = deliv_dir / "Memoire.md"
        if not md_path.is_file():
            errors.append(f"Livrable Memoire.md manquant pour CA-02 : {md_path}")
        else:
            md_body, _ = strip_yaml_frontmatter(md_path.read_text(encoding="utf-8"))
            md_headings = [(lvl, normalize_heading_text(t)) for _, lvl, t in _extract_headings(md_body) if lvl <= 3]
            annex_div = (1, normalize_heading_text("Annexes techniques"))
            annex_a_list = [
                u for u in manifest.get("units", []) if u["unit_id"] == "annexe-a"
            ]
            if annex_div not in md_headings:
                errors.append("[Memoire.md] Intercalaire `# Annexes techniques` absent")
            elif annex_a_list:
                annex_a_h2 = (2, normalize_heading_text(annex_a_list[0]["sections_h2"][0]))
                if annex_a_h2 not in md_headings:
                    errors.append("[Memoire.md] `Annexe A` absente")
                elif md_headings.index(annex_div) > md_headings.index(annex_a_h2):
                    errors.append("[Memoire.md] `# Annexes techniques` doit précéder `Annexe A`")

    status = "PASS" if not errors else "FAIL"
    summary = (
        f"Structure PRD conforme sur {len(units_to_check)} unité(s)"
        if not errors
        else f"{len(errors)} écart(s) structurel(s)"
    )
    return {"status": status, "errors": errors, "summary": summary}


def _check_ca03(
    *,
    units_to_check: list[dict[str, Any]],
    unit_texts: dict[str, str],
    corpus_index: dict[str, Any],
) -> tuple[dict[str, Any], dict[str, list[dict[str, Any]]], int]:
    """Vérifie 100 % des citations et collecte les citations valides par unité."""
    errors: list[str] = []
    valid_by_unit: dict[str, list[dict[str, Any]]] = {}
    citations_total = 0
    books = corpus_index.get("books", {})

    for u in units_to_check:
        uid = u["unit_id"]
        valid_by_unit[uid] = []
        if uid not in unit_texts:
            continue
        body, yaml_offset = strip_yaml_frontmatter(unit_texts[uid])
        masked = mask_math_preserve_lines(
            mask_inline_code_preserve_lines(mask_fenced_code_preserve_lines(body))
        )
        # Retirer images et liens Markdown [txt](url) pour ne pas confondre avec des crochets
        cleaned = _IMAGE_RE.sub(lambda m: " " * len(m.group(0)), masked)
        cleaned = _MD_LINK_RE.sub(lambda m: " " * len(m.group(0)), cleaned)

        for rel_ln_idx, line in enumerate(cleaned.splitlines(), 1):
            line_no = yaml_offset + rel_ln_idx
            for bm in re.finditer(r"\[([^\[\]\n]+)\]", line):
                inner = bm.group(1).strip()
                if inner.upper() == "À COMPLÉTER":
                    continue
                if IEEE_BRACKET_RE.match(inner):
                    errors.append(f"[{uid}:L{line_no}] Citation IEEE externe interdite : [{inner}]")
                    continue

                looks_like_cite = bool(
                    re.search(r"\b(?:19|20)\d{2}\b", inner)
                    or re.search(r"\b(?:Weske|Vernadat|Huang)\b", inner, re.IGNORECASE)
                    or "et al." in inner
                    or "§" in inner
                )
                if not looks_like_cite:
                    continue

                segments = [s.strip() for s in inner.split(";") if s.strip()]
                if not segments:
                    errors.append(f"[{uid}:L{line_no}] Citation vide : [{inner}]")
                    continue

                for seg in segments:
                    parsed = parse_corpus_citation_segment(seg)
                    if parsed is None:
                        errors.append(
                            f"[{uid}:L{line_no}] Citation invalide ou externe hors corpus tripartite : [{seg}]"
                        )
                        continue
                    book_id = parsed["book_id"]
                    sec_id = parsed["section_id"]
                    book_data = books.get(book_id, {})
                    sections = book_data.get("sections", {})
                    if sec_id not in sections:
                        errors.append(
                            f"[{uid}:L{line_no}] Section §{sec_id} introuvable dans {book_id} : [{seg}]"
                        )
                        continue
                    sec_info = sections[sec_id]
                    if not page_in_section_range(parsed["page_spec"], sec_info):
                        errors.append(
                            f"[{uid}:L{line_no}] Page p. {parsed['page_spec']} hors plage "
                            f"[{sec_info.get('book_page_start')}..{sec_info.get('book_page_end')}] "
                            f"pour {book_id} §{sec_id}"
                        )
                        continue
                    parsed["line_number"] = line_no
                    valid_by_unit[uid].append(parsed)
                    citations_total += 1

            # Détection de citations parenthétiques externes (Nom, YYYY ; multi-auteurs ; particules)
            if re.search(r"\b(?:19|20)\d{2}[a-z]?\b", line):
                for pm in re.finditer(r"\(([^()\n]+)\)", line):
                    inner_parens = pm.group(1)
                    if not re.search(r"\b(?:19|20)\d{2}[a-z]?\b", inner_parens):
                        continue
                    has_external = False
                    for raw_seg in inner_parens.split(";"):
                        seg = raw_seg.strip()
                        if not seg:
                            continue
                        sm = _PAREN_CITE_SEG_RE.fullmatch(seg)
                        if not sm:
                            continue
                        author_str = re.sub(r"\s+", " ", sm.group(1).strip()).lower()
                        year_val = int(sm.group(2))
                        if author_str in _PAREN_NON_AUTHOR_WORDS:
                            continue
                        if author_str in AUTHOR_TO_BOOK and AUTHOR_TO_BOOK[author_str][1] == year_val:
                            continue
                        has_external = True
                        break
                    if has_external:
                        errors.append(
                            f"[{uid}:L{line_no}] Citation parenthétique externe interdite : ({inner_parens})"
                        )

    status = "PASS" if not errors else "FAIL"
    summary = (
        f"{citations_total} citation(s) valide(s), 0 source externe"
        if not errors
        else f"{len(errors)} erreur(s) de citation"
    )
    return {"status": status, "errors": errors, "summary": summary}, valid_by_unit, citations_total


def _anchor_covered(req_sec: str, cited_sections: set[str]) -> bool:
    if req_sec in cited_sections:
        return True
    prefix = req_sec + "."
    return any(cs.startswith(prefix) for cs in cited_sections)


def _check_ca04(
    *,
    units_to_check: list[dict[str, Any]],
    valid_by_unit: dict[str, list[dict[str, Any]]],
) -> dict[str, Any]:
    errors: list[str] = []
    total_anchors = 0
    covered_anchors = 0

    for u in units_to_check:
        if u["kind"] != "chapter":
            continue
        uid = u["unit_id"]
        cited_by_book: dict[str, set[str]] = {"WESKE": set(), "VERNADAT": set(), "HUANG": set()}
        for cite in valid_by_unit.get(uid, []):
            cited_by_book[cite["book_id"]].add(cite["section_id"])

        for sec in u.get("sections", []):
            req_map = sec.get("required_anchors", {})
            for book_id, req_list in req_map.items():
                for req_sec in req_list:
                    total_anchors += 1
                    if _anchor_covered(req_sec, cited_by_book.get(book_id, set())):
                        covered_anchors += 1
                    else:
                        errors.append(
                            f"[{uid} §{sec['id']}] Ancrage obligatoire manquant : {book_id} §{req_sec}"
                        )

    status = "PASS" if not errors else "FAIL"
    summary = (
        f"{covered_anchors}/{total_anchors} ancrages PRD couverts"
        if not errors
        else f"{len(errors)} ancrage(s) PRD manquant(s) ({covered_anchors}/{total_anchors})"
    )
    return {"status": status, "errors": errors, "summary": summary}


def _check_ca05(
    *,
    units_to_check: list[dict[str, Any]],
    unit_texts: dict[str, str],
    is_partial: bool,
    manifest: dict[str, Any],
    memoire_root: Path,
) -> dict[str, Any]:
    errors: list[str] = []
    all_figures = manifest.get("figures", [])
    checked_unit_ids = {u["unit_id"] for u in units_to_check}

    if is_partial:
        figures_to_check = [f for f in all_figures if f["unit_id"] in checked_unit_ids]
    else:
        figures_to_check = list(all_figures)

    rendus_dir = memoire_root / "atelier" / "figures" / "rendus"

    # Collecter toutes les insertions ![...](...) par unité vérifiée
    insertions_by_fig: dict[str, list[tuple[str, int, int, str, str]]] = {f["id"]: [] for f in all_figures}
    callouts_by_unit: dict[str, dict[str, list[tuple[int, int]]]] = {}

    for u in units_to_check:
        uid = u["unit_id"]
        if uid not in unit_texts:
            continue
        body, yaml_offset = strip_yaml_frontmatter(unit_texts[uid])
        masked = mask_fenced_code_preserve_lines(body)
        callouts_by_unit[uid] = {}

        for rel_ln_idx, line in enumerate(masked.splitlines(), 1):
            line_no = yaml_offset + rel_ln_idx
            # Masquer les balises images avant de chercher les appels en prose
            line_no_imgs = _IMAGE_RE.sub(lambda m: " " * len(m.group(0)), line)
            for fm in re.finditer(r"\bFigure\s+(\d+\.\d+)\b", line_no_imgs):
                fid = f"Fig-{fm.group(1)}"
                callouts_by_unit[uid].setdefault(fid, []).append((line_no, fm.start()))

            for im in _IMAGE_RE.finditer(line):
                alt, target = im.group(1), im.group(2).strip()
                m_fig = re.search(r"(Fig-\d+\.\d+)\.(svg|png)$", target)
                if m_fig:
                    fid = m_fig.group(1)
                    insertions_by_fig.setdefault(fid, []).append((uid, line_no, im.start(), alt, target))

    for fig in figures_to_check:
        fid = fig["id"]
        expected_uid = fig["unit_id"]
        fig_num = fid.removeprefix("Fig-")
        bounds_raw = fig.get("ratio_bounds", [0.85, 2.20])
        ratio_bounds = (float(bounds_raw[0]), float(bounds_raw[1]))

        # 1. Validation du fichier rendu via compile_figures.py
        expected_ext = fig.get("render_ext", ".svg")
        cand_primary = rendus_dir / f"{fid}{expected_ext}"
        cand_fallback = rendus_dir / f"{fid}.svg"
        if cand_primary.is_file():
            render_path = cand_primary
        elif expected_ext != ".svg" and cand_fallback.is_file():
            render_path = cand_fallback
        else:
            render_path = cand_primary

        if not render_path.is_file():
            errors.append(f"[{fid}] Fichier rendu manquant : {render_path}")
        else:
            v_errs, _, _ = (
                validate_png_file(render_path, ratio_bounds)
                if render_path.suffix.lower() == ".png"
                else validate_svg_file(render_path, ratio_bounds)
            )
            errors.extend(f"[{fid}] {e}" for e in v_errs)

        # 2. Validation d'insertion et appel en prose dans l'unité cible
        if expected_uid in unit_texts:
            hits = insertions_by_fig.get(fid, [])
            in_expected = [h for h in hits if h[0] == expected_uid]
            elsewhere = [h for h in hits if h[0] != expected_uid]
            if elsewhere:
                errors.append(
                    f"[{fid}] Figure insérée dans une mauvaise unité : {[h[0] for h in elsewhere]}"
                )
            if len(in_expected) == 0:
                errors.append(f"[{fid}] Figure non insérée dans {expected_uid}")
            elif len(in_expected) > 1:
                errors.append(f"[{fid}] Figure insérée {len(in_expected)} fois dans {expected_uid} (1 attendue)")
            else:
                _, ins_line, ins_col, alt, target = in_expected[0]
                expected_prefix = f"../atelier/figures/rendus/{fid}."
                if not target.startswith(expected_prefix):
                    errors.append(
                        f"[{fid}] Chemin d'image invalide dans {expected_uid}:L{ins_line} : {target!r}"
                    )
                norm_alt = normalize_heading_text(alt)
                expected_caption = normalize_heading_text(f"Figure {fig_num} — {fig['title']}")
                if norm_alt != expected_caption:
                    errors.append(
                        f"[{fid}] Légende non conforme dans {expected_uid}:L{ins_line} : {alt!r}"
                    )
                callouts = callouts_by_unit.get(expected_uid, {}).get(fid, [])
                prior_callouts = [
                    pos for pos in callouts if (pos[0] < ins_line) or (pos[0] == ins_line and pos[1] < ins_col)
                ]
                if not prior_callouts:
                    errors.append(
                        f"[{fid}] Appel en prose `Figure {fig_num}` manquant avant l'insertion (L{ins_line})"
                    )

    # 3. Vérification de la Liste des figures dans 00-liminaire.md si présent
    if "liminaire" in unit_texts:
        lim_body, _ = strip_yaml_frontmatter(unit_texts["liminaire"])
        lim_headings = _extract_headings(lim_body)
        lim_lines = lim_body.splitlines()
        fig_sec_start: int | None = None
        fig_sec_end = len(lim_lines)
        for line_no, lvl, title in lim_headings:
            if lvl == 1 and normalize_heading_text(title) == normalize_heading_text("Liste des figures"):
                fig_sec_start = line_no
            elif fig_sec_start is not None and lvl == 1:
                fig_sec_end = line_no - 1
                break
        if fig_sec_start is None:
            errors.append("[liminaire] Section `# Liste des figures` introuvable")
        else:
            fig_list_text = normalize_heading_text("\n".join(lim_lines[fig_sec_start:fig_sec_end]))
            for fig in all_figures:
                fig_num = fig["id"].removeprefix("Fig-")
                if not re.search(rf"\bFigure\s+{re.escape(fig_num)}\b", fig_list_text):
                    errors.append(f"[liminaire] `Figure {fig_num}` absente de `# Liste des figures`")

    status = "PASS" if not errors else "FAIL"
    summary = (
        f"{len(figures_to_check)} figure(s) valides, appelées et liées"
        if not errors
        else f"{len(errors)} erreur(s) sur les figures"
    )
    return {"status": status, "errors": errors, "summary": summary}


def _check_ca06(
    *,
    units_to_check: list[dict[str, Any]],
    unit_texts: dict[str, str],
    manifest: dict[str, Any],
) -> dict[str, Any]:
    errors: list[str] = []

    # 1. Traçabilité PC / SQD1 / SQD2 / SQD3
    rq_patterns = {
        "PC": re.compile(r"\bPC\b"),
        "SQD1": re.compile(r"\bSQD[_ ]?1\b"),
        "SQD2": re.compile(r"\bSQD[_ ]?2\b"),
        "SQD3": re.compile(r"\bSQD[_ ]?3\b"),
    }
    for u in units_to_check:
        uid = u["unit_id"]
        if uid not in unit_texts:
            continue
        body, _ = strip_yaml_frontmatter(unit_texts[uid])
        masked = mask_fenced_code_preserve_lines(body)
        required_rqs: list[str] = []
        for key in ("research_questions_defined", "research_questions_addressed", "research_questions_synthesized"):
            required_rqs.extend(u.get(key, []))
        for rq in required_rqs:
            pat = rq_patterns.get(rq)
            if pat and not pat.search(masked):
                errors.append(f"[{uid}] Marqueur de traçabilité {rq} absent")

    # 2. Validation des renvois internes
    valid_chapters = {
        str(u["chapter_number"]) for u in manifest.get("units", []) if u.get("kind") == "chapter"
    }
    valid_sections: set[str] = set()
    for u in manifest.get("units", []):
        if u.get("kind") == "chapter":
            for sec in u.get("sections", []):
                valid_sections.add(sec["id"])
                for sub in sec.get("subsections", []):
                    valid_sections.add(sub["id"])
    valid_figures = {f["id"].removeprefix("Fig-") for f in manifest.get("figures", [])}
    valid_annexes = {
        str(u["annex_letter"]) for u in manifest.get("units", []) if u.get("kind") == "annexe"
    }

    for u in units_to_check:
        uid = u["unit_id"]
        if uid not in unit_texts:
            continue
        body, yaml_offset = strip_yaml_frontmatter(unit_texts[uid])
        masked = mask_inline_code_preserve_lines(mask_fenced_code_preserve_lines(body))
        # Supprimer les crochets de citations/liens et les images pour ne garder que la prose interne
        cleaned = _IMAGE_RE.sub(" ", masked)
        cleaned = _MD_LINK_RE.sub(r"\1", cleaned)
        cleaned = re.sub(r"\[[^\]\n]+\]", " ", cleaned)

        for rel_ln_idx, line in enumerate(cleaned.splitlines(), 1):
            line_no = yaml_offset + rel_ln_idx
            for cm in re.finditer(r"\bChapitre\s+(\d+)\b", line):
                if cm.group(1) not in valid_chapters:
                    errors.append(f"[{uid}:L{line_no}] Renvoi interne invalide : {cm.group(0)}")
            for cms in re.finditer(r"\bChapitres\s+(\d+)\s*(?:à|et|[-–,])\s*(\d+)\b", line):
                for g in (cms.group(1), cms.group(2)):
                    if g not in valid_chapters:
                        errors.append(f"[{uid}:L{line_no}] Renvoi interne invalide : {cms.group(0)}")
            for sm in re.finditer(r"§\s*(\d+(?:\.\d+)*)", line):
                sec_id = sm.group(1)
                if sec_id not in valid_sections and sec_id not in valid_chapters:
                    errors.append(f"[{uid}:L{line_no}] Renvoi interne vers section inexistante : §{sec_id}")
            for fm in re.finditer(r"\b(?:Figure|Fig\.)\s*(\d+\.\d+)\b", line):
                if fm.group(1) not in valid_figures:
                    errors.append(f"[{uid}:L{line_no}] Renvoi interne vers figure inexistante : {fm.group(0)}")
            for am in re.finditer(r"\bAnnexe\s+([A-Z])\b", line):
                if am.group(1) not in valid_annexes:
                    errors.append(f"[{uid}:L{line_no}] Renvoi interne vers annexe inexistante : {am.group(0)}")

    status = "PASS" if not errors else "FAIL"
    summary = (
        "Traçabilité PC/SQD1–3 et renvois internes conformes"
        if not errors
        else f"{len(errors)} erreur(s) de traçabilité ou renvoi interne"
    )
    return {"status": status, "errors": errors, "summary": summary}


def _check_unescaped_dollars(uid: str, body: str, yaml_offset: int) -> list[str]:
    """Détecte les `$` monétaires non échappés susceptibles de casser `+tex_math_dollars`."""
    errors: list[str] = []
    masked = mask_inline_code_preserve_lines(mask_fenced_code_preserve_lines(body))
    # Retirer les blocs $$...$$ (math display) tout en préservant les sauts de ligne
    masked_no_display = re.sub(
        r"(?<!\\)\$\$.*?(?<!\\)\$\$",
        lambda m: re.sub(r"[^\n]", " ", m.group(0)),
        masked,
        flags=re.DOTALL,
    )

    para_spans: list[tuple[int, int]] = []
    cursor = 0
    for sep_m in re.finditer(r"\r?\n(?:[ \t]*\r?\n)+", masked_no_display):
        para_spans.append((cursor, sep_m.start()))
        cursor = sep_m.end()
    if cursor <= len(masked_no_display):
        para_spans.append((cursor, len(masked_no_display)))

    for p_start, p_end in para_spans:
        para = masked_no_display[p_start:p_end]
        if not para.strip():
            continue
        # Ignorer les \$ échappés
        para_no_esc = para.replace(r"\$", "  ")
        dollar_positions = [m.start() for m in re.finditer(r"\$", para_no_esc)]
        if dollar_positions:
            if len(dollar_positions) % 2 != 0:
                err_offset = dollar_positions[-1]
                err_line = yaml_offset + 1 + masked_no_display.count("\n", 0, p_start + err_offset)
                errors.append(
                    f"[{uid}:L{err_line}] Signe `$` isolé non échappé détecté (risque +tex_math_dollars ; utiliser `\\$`)"
                )
            else:
                flagged_para = False
                for i in range(0, len(dollar_positions), 2):
                    start = dollar_positions[i]
                    end = dollar_positions[i + 1]
                    inner = para_no_esc[start + 1 : end]
                    after = para_no_esc[end + 1 : end + 2]
                    after_tail = para_no_esc[end + 1 :]
                    is_numeric_before_currency = bool(
                        re.fullmatch(r"\d+(?:[.,]\d+)?", inner.strip())
                        and re.match(r"\s*(?:USD|CAD|EUR)\b", after_tail, re.IGNORECASE)
                    )
                    # Heuristique : $100 ... $200, intervalle monétaire ($50 et 60$, $50 - 60$), $50USD$, $50$ CAD ou espace autour de $
                    if (
                        inner.startswith((" ", "\t"))
                        or inner.endswith((" ", "\t"))
                        or (after.isdigit())
                        or is_numeric_before_currency
                        or (
                            bool(
                                re.match(
                                    r"^\s*\d+(?:[.,]\d+)?(?:\s+(?:et|à|ou|[-–])\s+\d|\s*(?:USD|CAD|EUR)\b)",
                                    inner,
                                    re.IGNORECASE,
                                )
                            )
                            and not re.search(r"[=<>\\^_{}]", inner)
                        )
                        or (re.match(r"^\d", inner) and len(inner) > 25 and not re.search(r"[=<>\\^_{}]", inner))
                    ):
                        err_line = yaml_offset + 1 + masked_no_display.count("\n", 0, p_start + start)
                        errors.append(
                            f"[{uid}:L{err_line}] Signe `$` non mathématique suspect détecté (utiliser `\\$`)"
                        )
                        flagged_para = True
                        break
                if not flagged_para:
                    pair_m = re.search(
                        r"(?<!\\)\$\d+(?:[.,]\d+)?\$\s*(?:et|à|ou|[-–])\s*(?<!\\)\$\d+(?:[.,]\d+)?\$",
                        para,
                        re.IGNORECASE,
                    )
                    if pair_m:
                        err_line = yaml_offset + 1 + masked_no_display.count("\n", 0, p_start + pair_m.start())
                        errors.append(
                            f"[{uid}:L{err_line}] Signe `$` non mathématique suspect détecté (utiliser `\\$`)"
                        )
    return errors


def _check_ca07(
    *,
    units_to_check: list[dict[str, Any]],
    unit_texts: dict[str, str],
    manifest: dict[str, Any],
) -> tuple[dict[str, Any], dict[str, float]]:
    errors: list[str] = []
    bullet_ratios: dict[str, float] = {}

    residual_res = [
        re.compile(pat, 0 if "TODO" in pat else re.IGNORECASE)
        for pat in manifest.get("residual_marker_regexes", [r"\b(TODO|TBD|FIXME|XXX)\b", r"\[À COMPLÉTER\]", r"\bLorem\b"])
    ]
    # Assurer la détection explicite de \bLorem\b même sans "ipsum"
    if not any(r.pattern == r"\bLorem\b" for r in residual_res):
        residual_res.append(re.compile(r"\bLorem\b", re.IGNORECASE))

    forbidden_res = [
        re.compile(normalize_quotes_spaces(pat), re.IGNORECASE)
        for pat in manifest.get("forbidden_prose_regexes", [])
    ]
    max_bullet_ratio = float(manifest.get("global_budgets", {}).get("max_bullet_line_ratio", 0.25))

    for u in units_to_check:
        uid = u["unit_id"]
        if uid not in unit_texts:
            continue
        body, yaml_offset = strip_yaml_frontmatter(unit_texts[uid])
        masked = mask_fenced_code_preserve_lines(body)

        # 1. Marqueurs résiduels
        for rel_ln_idx, line in enumerate(masked.splitlines(), 1):
            line_no = yaml_offset + rel_ln_idx
            for pat in residual_res:
                m = pat.search(line)
                if m:
                    errors.append(f"[{uid}:L{line_no}] Marqueur résiduel interdit : {m.group(0)!r}")

        # 2. Clichés interdits (normalisation apostrophes & espaces)
        norm_body = normalize_quotes_spaces(masked)
        for pat in forbidden_res:
            m = pat.search(norm_body)
            if m:
                errors.append(f"[{uid}] Expression cliché interdite détectée : {m.group(0)!r}")

        # 3. Ratio de lignes à puces dans ch01..ch07
        if u["kind"] == "chapter":
            bullet_lines = 0
            non_empty_lines = 0
            for ln in masked.splitlines():
                st = ln.strip()
                if not st:
                    continue
                if st.startswith("|") or re.match(r"^\|?[\s:-]+\|[\s|:-]*$", st):
                    continue
                non_empty_lines += 1
                if st.startswith(">"):
                    continue
                if re.match(r"^\s*(?:[-*+]|\d+\.)\s+", ln):
                    bullet_lines += 1
            ratio = round((bullet_lines / non_empty_lines) if non_empty_lines > 0 else 0.0, 4)
            bullet_ratios[uid] = ratio
            if ratio > max_bullet_ratio:
                errors.append(
                    f"[{uid}] Ratio de lignes à puces trop élevé : {ratio:.3f} > {max_bullet_ratio:.2f} "
                    f"({bullet_lines}/{non_empty_lines})"
                )

        # 4. Détection des $ monétaires non échappés
        errors.extend(_check_unescaped_dollars(uid, body, yaml_offset))

    status = "PASS" if not errors else "FAIL"
    summary = (
        f"0 marqueur, 0 cliché, ratios puces <= {max_bullet_ratio:.2f}"
        if not errors
        else f"{len(errors)} erreur(s) de qualité rédactionnelle"
    )
    return {"status": status, "errors": errors, "summary": summary}, bullet_ratios


def _dehyphenate_corpus_text(text: str) -> str:
    """Réunit les mots césurés en fin de ligne dans les extractions PDF JSONL."""
    s = re.sub(r"(?<=\S)-\xad\r?\n\s*", "-", text)
    s = re.sub(r"(?<=\S)[\xad-]\r?\n\s*", "", s)
    return s.replace("\xad", "")


def _normalize_ngram_words(text: str) -> list[str]:
    norm = unicodedata.normalize("NFKC", text.replace("\xad", "")).replace("’", "'").replace("‘", "'").lower()
    return NGRAM_WORD_RE.findall(norm)


def _rolling_hash_64(words: list[str], start: int, length: int) -> int:
    mask = (1 << 64) - 1
    h = 0
    for i in range(start, start + length):
        # FNV-1a mix per token
        th = 14695981039346656037
        for ch in words[i]:
            th = ((th ^ ord(ch)) * 1099511628211) & mask
        h = ((h * 1315423911) ^ th) & mask
    return h


def _build_corpus_ngram_index(
    jsonl_paths: list[Path],
    ngram_size: int,
) -> dict[int, set[tuple[str, ...]]]:
    index: dict[int, set[tuple[str, ...]]] = {}
    for path in jsonl_paths:
        with path.open("r", encoding="utf-8") as fh:
            for line in fh:
                if not line.strip():
                    continue
                rec = json.loads(line)
                words = _normalize_ngram_words(_dehyphenate_corpus_text(str(rec.get("text", ""))))
                if len(words) >= ngram_size:
                    for i in range(len(words) - ngram_size + 1):
                        gram = tuple(words[i : i + ngram_size])
                        h = _rolling_hash_64(words, i, ngram_size)
                        index.setdefault(h, set()).add(gram)
    return index


def _check_ca08(
    *,
    units_to_check: list[dict[str, Any]],
    unit_texts: dict[str, str],
    jsonl_paths: list[Path],
    manifest: dict[str, Any],
) -> dict[str, Any]:
    errors: list[str] = []
    budgets = manifest.get("global_budgets", {})
    max_ngram = int(budgets.get("max_verbatim_ngram_words", 12))
    ngram_size = max_ngram + 1
    max_quote_words = int(budgets.get("max_quoted_citation_words", 40))

    corpus_index = _build_corpus_ngram_index(jsonl_paths, ngram_size)

    for u in units_to_check:
        uid = u["unit_id"]
        if uid not in unit_texts:
            continue
        body, yaml_offset = strip_yaml_frontmatter(unit_texts[uid])
        masked = mask_inline_code_preserve_lines(mask_fenced_code_preserve_lines(body))

        # Traitement des citations courtes guillemetées
        def _quote_repl(match: re.Match[str]) -> str:
            quoted_full = match.group(1)
            cite_tail = match.group(2) or ""
            inner = quoted_full[1:-1].strip()
            q_words = [tok for tok in _WORD_TOKEN_RE.findall(inner) if _ALPHA_NUM_RE.search(tok)]
            if len(q_words) > max_quote_words:
                errors.append(
                    f"[{uid}] Citation guillemetée > {max_quote_words} mots ({len(q_words)} mots)"
                )
                return match.group(0)
            has_valid_page_cite = False
            if cite_tail:
                bracket_inner = cite_tail.strip()[1:-1]
                segs = [s.strip() for s in bracket_inner.split(";") if s.strip()]
                if segs and all(parse_corpus_citation_segment(s) is not None for s in segs):
                    has_valid_page_cite = True
            if 1 <= len(q_words) <= max_quote_words and has_valid_page_cite:
                return " __QUOTE_BREAK__ "
            return match.group(0)

        scrubbed = QUOTE_WITH_CITE_RE.sub(_quote_repl, masked)

        # Découper sur les séparateurs de citations courtes ou sauts de paragraphe
        segments = re.split(r"__QUOTE_BREAK__|\n\s*\n", scrubbed)
        for seg in segments:
            words = _normalize_ngram_words(seg)
            if len(words) < ngram_size:
                continue
            for i in range(len(words) - ngram_size + 1):
                h = _rolling_hash_64(words, i, ngram_size)
                bucket = corpus_index.get(h)
                if bucket is not None:
                    gram = tuple(words[i : i + ngram_size])
                    if gram in bucket:
                        errors.append(
                            f"[{uid}] Recopie verbatim détectée ({ngram_size} mots) : {' '.join(gram)!r}"
                        )
                        break

    status = "PASS" if not errors else "FAIL"
    summary = (
        f"0 collision {ngram_size}-gramme verbatim"
        if not errors
        else f"{len(errors)} violation(s) anti-verbatim CA-08"
    )
    return {"status": status, "errors": errors, "summary": summary}


def _check_ca09(
    *,
    check_deliverables: bool,
    memoire_root: Path,
) -> dict[str, Any]:
    if not check_deliverables:
        return {
            "status": "SKIPPED",
            "errors": [],
            "summary": "Ignoré hors mode --check-deliverables",
        }

    errors: list[str] = []
    aq_dir = memoire_root / "atelier" / "aq"
    sample_path = aq_dir / "echantillon-ca09.json"
    recoll_path = aq_dir / "recollation-aveugle.md"

    if not sample_path.is_file():
        errors.append(f"Échantillon CA-09 manquant : {sample_path}")
    else:
        try:
            sample = json.loads(sample_path.read_text(encoding="utf-8"))
            if sample.get("seed") != 20261130:
                errors.append(f"Seed CA-09 invalide : {sample.get('seed')} (attendu 20261130)")
            items = sample.get("items", [])
            if len(items) != 30:
                errors.append(f"Nombre d'items CA-09 invalide : {len(items)} (attendu 30)")
            by_book = {"WESKE": 0, "VERNADAT": 0, "HUANG": 0}
            chapters: set[int] = set()
            for it in items:
                bid = it.get("book_id")
                if bid in by_book:
                    by_book[bid] += 1
                ch = it.get("chapter")
                if isinstance(ch, int):
                    chapters.add(ch)
            if by_book != {"WESKE": 10, "VERNADAT": 10, "HUANG": 10}:
                errors.append(f"Stratification par ouvrage invalide : {by_book} (attendu 10/10/10)")
            if chapters != {1, 2, 3, 4, 5, 6, 7}:
                errors.append(f"Chapitres couverts incomplets : {sorted(chapters)} (attendu 1..7)")
        except Exception as exc:
            errors.append(f"JSON invalide dans echantillon-ca09.json : {exc}")

    if not recoll_path.is_file():
        errors.append(f"Rapport de recollation aveugle manquant : {recoll_path}")
    else:
        recoll_txt = recoll_path.read_text(encoding="utf-8")
        if not recoll_txt.strip():
            errors.append("recollation-aveugle.md est vide")
        if "auditor_aveugle" not in recoll_txt:
            errors.append("Signature `auditor_aveugle` absente de recollation-aveugle.md")

        verdicts: dict[str, str] = {}
        for line in recoll_txt.splitlines():
            m_id = re.search(r"\b(CA09-(?:0[1-9]|[12]\d|30))\b", line)
            if not m_id:
                continue
            sid = m_id.group(1)
            m_v = re.search(r"\b(HALLUCINATION|ECART_MINEUR|ÉCART_MINEUR|CONFORME)\b", line)
            if m_v:
                verdicts[sid] = m_v.group(1).replace("ÉCART_MINEUR", "ECART_MINEUR")

        missing_ids = [f"CA09-{i:02d}" for i in range(1, 31) if f"CA09-{i:02d}" not in verdicts]
        if missing_ids:
            errors.append(f"Verdicts manquants dans recollation-aveugle.md ({len(missing_ids)}) : {missing_ids[:5]}")
        else:
            hallu = sum(1 for v in verdicts.values() if v == "HALLUCINATION")
            conforme = sum(1 for v in verdicts.values() if v == "CONFORME")
            if hallu > 0:
                errors.append(f"Hallucinations détectées en recollation aveugle : {hallu}")
            if conforme < 29:
                errors.append(f"Conformité directe insuffisante : {conforme}/30 < 29/30 (95 %)")

    status = "PASS" if not errors else "FAIL"
    summary = (
        "Recollation aveugle 30/30 validée (0 hallucination, >= 95 % conforme)"
        if not errors
        else f"{len(errors)} écart(s) sur CA-09"
    )
    return {"status": status, "errors": errors, "summary": summary}


def _default_git_runner(args: list[str], cwd: Path) -> tuple[int, str, str]:
    proc = subprocess.run(
        ["git", *args],
        cwd=str(cwd),
        shell=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
    )
    return proc.returncode, proc.stdout, proc.stderr


def _default_gabarit_runner(repo_root: Path) -> tuple[int, str]:
    test_path = repo_root / "Sources" / "gabarit-pdf" / "test_gabarit_pdf.py"
    proc = subprocess.run(
        [sys.executable, "-B", "-m", "pytest", "-p", "no:cacheprovider", str(test_path), "-q"],
        cwd=str(repo_root),
        shell=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=300,
    )
    return proc.returncode, (proc.stdout + "\n" + proc.stderr)


def _check_ca10(
    *,
    unit_texts: dict[str, str],
    memoire_root: Path,
    repo_root: Path,
    git_runner: Callable[[list[str], Path], tuple[int, str, str]],
) -> dict[str, Any]:
    errors: list[str] = []

    gitignore_path = memoire_root / ".gitignore"
    if not gitignore_path.is_file():
        errors.append(f"Fichier .gitignore manquant : {gitignore_path}")
    else:
        lines = [
            ln.strip()
            for ln in gitignore_path.read_text(encoding="utf-8").splitlines()
            if ln.strip() and not ln.strip().startswith("#")
        ]
        for pat in EXPECTED_GITIGNORE_PATTERNS:
            if pat not in lines:
                errors.append(f"Motif manquant dans Sources/Memoire/.gitignore : {pat!r}")

    try:
        memoire_rel = memoire_root.resolve().relative_to(repo_root.resolve()).as_posix()
    except ValueError:
        memoire_rel = "Sources/Memoire"
    protected_paths = [
        f"{memoire_rel}/atelier/corpus-pdf",
        f"{memoire_rel}/atelier/corpus-texte",
        f"{memoire_rel}/atelier/build",
    ]
    rc_ls, out_ls, err_ls = git_runner(["ls-files", "--", *protected_paths], repo_root)
    if rc_ls != 0:
        errors.append(f"Erreur `git ls-files` ({rc_ls}) : {err_ls.strip()}")
    elif out_ls.strip():
        errors.append(f"Fichiers protégés suivis par Git (ls-files) : {out_ls.strip().splitlines()[:5]}")

    rc_st, out_st, err_st = git_runner(["status", "--porcelain", "--", *protected_paths], repo_root)
    if rc_st != 0:
        errors.append(f"Erreur `git status` ({rc_st}) : {err_st.strip()}")
    elif out_st.strip():
        errors.append(f"Fichiers protégés visibles dans git status : {out_st.strip().splitlines()[:5]}")

    if "liminaire" in unit_texts:
        lim_body, _ = strip_yaml_frontmatter(unit_texts["liminaire"])
        lim_headings = _extract_headings(lim_body)
        lim_lines = lim_body.splitlines()
        av_start: int | None = None
        av_end = len(lim_lines)
        for line_no, lvl, title in lim_headings:
            if lvl == 1 and normalize_heading_text(title) == normalize_heading_text("Avant-propos et portée du document"):
                av_start = line_no
            elif av_start is not None and lvl == 1:
                av_end = line_no - 1
                break
        if av_start is None:
            errors.append("[liminaire] Section `# Avant-propos et portée du document` manquante")
        else:
            av_text = normalize_quotes_spaces("\n".join(lim_lines[av_start:av_end])).lower()
            if not re.search(r"\bnon-avis\b", av_text):
                errors.append("[liminaire] Mention de portée consultative `non-avis` manquante dans l'Avant-propos")
            has_human_spec = ("cahier des charges" in av_text or "prd" in av_text)
            has_multi_agent = ("multi-agent" in av_text or "agents" in av_text)
            if not (has_human_spec and has_multi_agent):
                errors.append(
                    "[liminaire] Mention de transparence (cahier des charges humain + rédaction/vérification multi-agents) incomplète"
                )

    status = "PASS" if not errors else "FAIL"
    summary = (
        ".gitignore, isolation copyright Git et transparence conformes"
        if not errors
        else f"{len(errors)} erreur(s) de transparence ou protection Git"
    )
    return {"status": status, "errors": errors, "summary": summary}


def _check_ca11(
    *,
    check_deliverables: bool,
    memoire_root: Path,
    deliverables_dir: Path | None = None,
) -> dict[str, Any]:
    if not check_deliverables:
        return {
            "status": "SKIPPED",
            "errors": [],
            "summary": "Ignoré hors mode --check-deliverables",
        }

    errors: list[str] = []
    deliv_dir = _resolve_deliverables_dir(memoire_root, deliverables_dir=deliverables_dir)
    md_path = deliv_dir / "Memoire.md"
    pdf_path = deliv_dir / "Memoire.pdf"
    visuel_path = memoire_root / "atelier" / "aq" / "rapport-visuel-pdf.md"

    if not md_path.is_file() or md_path.stat().st_size == 0:
        errors.append(f"Livrable Memoire.md manquant ou vide : {md_path}")
    if not pdf_path.is_file() or pdf_path.stat().st_size == 0:
        errors.append(f"Livrable Memoire.pdf manquant ou vide : {pdf_path}")

    input_mtimes: list[float] = []
    for folder in (memoire_root / "atelier" / "manuscrit", memoire_root / "atelier" / "figures" / "rendus"):
        if folder.is_dir():
            for p in folder.iterdir():
                if p.is_file():
                    input_mtimes.append(p.stat().st_mtime)
    max_input_mtime = max(input_mtimes) if input_mtimes else 0.0

    if md_path.is_file() and md_path.stat().st_mtime + 1e-3 < max_input_mtime:
        errors.append("Memoire.md est obsolète par rapport à manuscrit/ ou figures/rendus/")
    if pdf_path.is_file() and pdf_path.stat().st_mtime + 1e-3 < max_input_mtime:
        errors.append("Memoire.pdf est obsolète par rapport à manuscrit/ ou figures/rendus/")

    if pdf_path.is_file() and pdf_path.stat().st_size > 0:
        try:
            with pymupdf.open(pdf_path) as doc:
                if doc.page_count == 0:
                    errors.append("Memoire.pdf ne contient aucune page")
                if len(doc.get_toc()) == 0:
                    errors.append("Memoire.pdf ne contient aucun signet TOC (get_toc() vide)")
                for idx in range(doc.page_count):
                    txt = doc[idx].get_text("text")
                    if "Syntax Error" in txt or r"\(" in txt or r"\)" in txt:
                        errors.append(f"Artefact Typst/Pandoc détecté à la page PDF {idx + 1}")
                        break
        except Exception as exc:
            errors.append(f"Erreur d'ouverture pymupdf sur Memoire.pdf : {exc}")

    if not visuel_path.is_file() or not visuel_path.read_text(encoding="utf-8").strip():
        errors.append(f"Rapport d'inspection visuelle manquant ou vide : {visuel_path}")

    status = "PASS" if not errors else "FAIL"
    summary = (
        "Livrables Memoire.md/.pdf à jour, signets présents et rapport visuel valide"
        if not errors
        else f"{len(errors)} erreur(s) sur les livrables compilés"
    )
    return {"status": status, "errors": errors, "summary": summary}


def _is_allowed_ca12_path(path: str) -> bool:
    p = path.strip().strip('"').replace("\\", "/")
    if not p or p in FORBIDDEN_CA12_EXACT_PATHS:
        return False
    return p.startswith("Sources/Memoire/") or p in ALLOWED_CA12_EXACT_PATHS


def _parse_porcelain_entries(output: str) -> list[tuple[str, str | None, str]]:
    entries: list[tuple[str, str | None, str]] = []
    for raw_ln in output.splitlines():
        if not raw_ln.strip():
            continue
        xy = raw_ln[:2] if len(raw_ln) >= 2 else "  "
        body = raw_ln[3:] if len(raw_ln) > 3 else raw_ln.strip()
        src: str | None = None
        if " -> " in body:
            src_raw, dst_raw = body.split(" -> ", 1)
            src = src_raw.strip().strip('"').replace("\\", "/")
            dst = dst_raw.strip().strip('"').replace("\\", "/")
        else:
            dst = body.strip().strip('"').replace("\\", "/")
        if dst:
            entries.append((xy, src, dst))
    return entries


def _parse_porcelain_paths(output: str) -> list[str]:
    return [dst for _, _, dst in _parse_porcelain_entries(output)]


def _check_ca12(
    *,
    check_deliverables: bool,
    repo_root: Path,
    git_runner: Callable[[list[str], Path], tuple[int, str, str]],
    gabarit_runner: Callable[[Path], tuple[int, str]],
) -> dict[str, Any]:
    errors: list[str] = []

    rc_st, out_st, err_st = git_runner(["status", "--porcelain"], repo_root)
    if rc_st != 0:
        errors.append(f"Erreur `git status --porcelain` ({rc_st}) : {err_st.strip()}")
    else:
        for xy, src, dst in _parse_porcelain_entries(out_st):
            if xy == "R " and src == "Memoire/PRD.md" and dst == "Sources/Memoire/PRD.md":
                continue
            if not _is_allowed_ca12_path(dst):
                errors.append(f"Modification/fichier non autorisé dans git status : {dst}")

    rc_df, out_df, err_df = git_runner(["diff", "--name-status", "HEAD"], repo_root)
    if rc_df != 0:
        # HEAD peut être absent dans un dépôt nouvellement initialisé sans commit
        if "ambiguous argument 'HEAD'" not in err_df and "unknown revision" not in err_df:
            errors.append(f"Erreur `git diff --name-status HEAD` ({rc_df}) : {err_df.strip()}")
    else:
        for raw_ln in out_df.splitlines():
            ln = raw_ln.strip()
            if not ln:
                continue
            parts = ln.split("\t")
            if len(parts) == 1:
                p = parts[0].strip().strip('"').replace("\\", "/")
                if not _is_allowed_ca12_path(p):
                    errors.append(f"Modification détectée dans git diff HEAD : {p}")
                continue
            status_code = parts[0].strip()
            if status_code.startswith("R") and len(parts) >= 3:
                src = parts[1].strip().strip('"').replace("\\", "/")
                dst = parts[2].strip().strip('"').replace("\\", "/")
                if src == "Memoire/PRD.md" and dst == "Sources/Memoire/PRD.md":
                    if status_code != "R100":
                        errors.append(f"Modification du contenu de PRD.md détectée ({status_code}) : {dst}")
                    continue
                if not _is_allowed_ca12_path(dst):
                    errors.append(f"Renommage non autorisé dans git diff HEAD : {src} -> {dst}")
            elif status_code == "D" and len(parts) >= 2:
                p = parts[1].strip().strip('"').replace("\\", "/")
                if p.startswith("Memoire/") and p != "Memoire/PRD.md":
                    continue
                if not _is_allowed_ca12_path(p):
                    errors.append(f"Suppression non autorisée dans git diff HEAD : {p}")
            else:
                p = parts[-1].strip().strip('"').replace("\\", "/")
                if not _is_allowed_ca12_path(p):
                    errors.append(f"Modification détectée dans git diff HEAD : {p}")

    if check_deliverables:
        rc_gab, out_gab = gabarit_runner(repo_root)
        if rc_gab != 0 or "19 passed" not in out_gab:
            errors.append(
                f"Échec de non-régression Sources/gabarit-pdf/test_gabarit_pdf.py (code={rc_gab})"
            )

    status = "PASS" if not errors else "FAIL"
    summary = (
        "Isolation Git intacte" + (" et test_gabarit_pdf.py 19/19 PASS" if check_deliverables else "")
        if not errors
        else f"{len(errors)} erreur(s) d'isolation ou de non-régression"
    )
    return {"status": status, "errors": errors, "summary": summary}


def run_verification(
    *,
    memoire_root: Path = DEFAULT_MEMOIRE_ROOT,
    repo_root: Path = DEFAULT_REPO_ROOT,
    deliverables_dir: Path | None = None,
    partiel: bool = False,
    units: list[str] | None = None,
    strict: bool = False,
    check_deliverables: bool = False,
    git_runner: Callable[[list[str], Path], tuple[int, str, str]] | None = None,
    gabarit_runner: Callable[[Path], tuple[int, str]] | None = None,
) -> tuple[int, dict[str, Any]]:
    """Exécute la suite de contrôles `CA-01` à `CA-12` et écrit `aq/rapport-verifie.json`."""
    atelier_root = memoire_root / "atelier"
    manifest_path = atelier_root / "specs" / "manifest.json"
    corpus_index_path = atelier_root / "index" / "corpus-index.json"
    texte_dir = atelier_root / "corpus-texte"

    if not manifest_path.is_file():
        raise MissingPrerequisiteError(f"Manifeste SSOT introuvable : {manifest_path}")
    if not corpus_index_path.is_file():
        raise MissingPrerequisiteError(f"Index corpus introuvable : {corpus_index_path}")

    jsonl_paths = [texte_dir / JSONL_FILES_BY_BOOK[b] for b in ("WESKE", "VERNADAT", "HUANG")]
    for jp in jsonl_paths:
        if not jp.is_file():
            raise MissingPrerequisiteError(f"Extraction JSONL manquante pour CA-08 : {jp}")

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    corpus_index = json.loads(corpus_index_path.read_text(encoding="utf-8"))

    all_units: list[dict[str, Any]] = manifest.get("units", [])
    units_map = {u["unit_id"]: u for u in all_units}
    manuscrit_dir = atelier_root / "manuscrit"

    units_filter = [u.strip() for u in units if u.strip()] if units else []
    if units_filter:
        unknown = [u for u in units_filter if u not in units_map]
        if unknown:
            raise MissingPrerequisiteError(f"Unités inconnues dans --units : {unknown}")
        units_to_check = [units_map[u] for u in units_filter]
        is_partial = partiel or (len(units_to_check) < len(all_units)) or not strict
    elif partiel:
        units_to_check = [
            u for u in all_units if (manuscrit_dir / (u.get("target_file") or Path(u["file"]).name)).is_file()
        ]
        is_partial = True
    else:
        units_to_check = list(all_units)
        is_partial = False

    unit_texts: dict[str, str] = {}
    for u in units_to_check:
        target_name = u.get("target_file") or Path(u["file"]).name
        upath = manuscrit_dir / target_name
        if upath.is_file():
            unit_texts[u["unit_id"]] = upath.read_text(encoding="utf-8")

    g_runner = git_runner or _default_git_runner
    gab_runner = gabarit_runner or _default_gabarit_runner
    deliv_dir = _resolve_deliverables_dir(memoire_root, repo_root, deliverables_dir)

    ca01, ca01_metrics = _check_ca01(
        units_to_check=units_to_check,
        unit_texts=unit_texts,
        is_partial=is_partial,
        check_deliverables=check_deliverables,
        manifest=manifest,
        memoire_root=memoire_root,
        deliverables_dir=deliv_dir,
    )
    ca02 = _check_ca02(
        units_to_check=units_to_check,
        unit_texts=unit_texts,
        is_partial=is_partial,
        check_deliverables=check_deliverables,
        manifest=manifest,
        memoire_root=memoire_root,
        deliverables_dir=deliv_dir,
    )
    ca03, valid_by_unit, citations_total = _check_ca03(
        units_to_check=units_to_check,
        unit_texts=unit_texts,
        corpus_index=corpus_index,
    )
    ca04 = _check_ca04(
        units_to_check=units_to_check,
        valid_by_unit=valid_by_unit,
    )
    ca05 = _check_ca05(
        units_to_check=units_to_check,
        unit_texts=unit_texts,
        is_partial=is_partial,
        manifest=manifest,
        memoire_root=memoire_root,
    )
    ca06 = _check_ca06(
        units_to_check=units_to_check,
        unit_texts=unit_texts,
        manifest=manifest,
    )
    ca07, bullet_ratios = _check_ca07(
        units_to_check=units_to_check,
        unit_texts=unit_texts,
        manifest=manifest,
    )
    ca08 = _check_ca08(
        units_to_check=units_to_check,
        unit_texts=unit_texts,
        jsonl_paths=jsonl_paths,
        manifest=manifest,
    )
    ca09 = _check_ca09(
        check_deliverables=check_deliverables,
        memoire_root=memoire_root,
    )
    ca10 = _check_ca10(
        unit_texts=unit_texts,
        memoire_root=memoire_root,
        repo_root=repo_root,
        git_runner=g_runner,
    )
    ca11 = _check_ca11(
        check_deliverables=check_deliverables,
        memoire_root=memoire_root,
        deliverables_dir=deliv_dir,
    )
    ca12 = _check_ca12(
        check_deliverables=check_deliverables,
        repo_root=repo_root,
        git_runner=g_runner,
        gabarit_runner=gab_runner,
    )

    checks = {
        "CA-01": ca01,
        "CA-02": ca02,
        "CA-03": ca03,
        "CA-04": ca04,
        "CA-05": ca05,
        "CA-06": ca06,
        "CA-07": ca07,
        "CA-08": ca08,
        "CA-09": ca09,
        "CA-10": ca10,
        "CA-11": ca11,
        "CA-12": ca12,
    }
    any_fail = any(c["status"] == "FAIL" for c in checks.values())
    overall_status = "FAIL" if any_fail else "PASS"
    exit_code = EXIT_FAIL if any_fail else EXIT_OK

    report = {
        "schema_version": "1.0.0",
        "timestamp": _utc_now_iso(),
        "mode": "partiel" if is_partial else "strict",
        "check_deliverables": check_deliverables,
        "units_checked": [u["unit_id"] for u in units_to_check],
        "overall_status": overall_status,
        "exit_code": exit_code,
        "metrics": {
            "word_counts_by_unit": ca01_metrics["word_counts_by_unit"],
            "body_words": ca01_metrics["body_words"],
            "total_words": ca01_metrics["total_words"],
            "pdf_total_pages": ca01_metrics["pdf_total_pages"],
            "pdf_numbered_pages": ca01_metrics["pdf_numbered_pages"],
            "bullet_ratios": bullet_ratios,
            "citations_total": citations_total,
        },
        "checks": checks,
    }

    report_path = atelier_root / "aq" / "rapport-verifie.json"
    _atomic_write_text(report_path, json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    return exit_code, report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Vérifie les 12 critères mécaniques CA-01 à CA-12 du mémoire."
    )
    parser.add_argument(
        "--partiel",
        action="store_true",
        help="Mode partiel : vérifie uniquement les unités présentes ou listées dans --units.",
    )
    parser.add_argument(
        "--units",
        type=str,
        default=None,
        help="Liste CSV des unités à vérifier (ex. ch01,ch02).",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Active le contrôle strict sur les 13 unités.",
    )
    parser.add_argument(
        "--check-deliverables",
        action="store_true",
        help="Valide également Compendium/Memoire.md, Compendium/Memoire.pdf, CA-09, CA-11 et test_gabarit_pdf.py.",
    )
    parser.add_argument(
        "--memoire-root",
        type=Path,
        default=DEFAULT_MEMOIRE_ROOT,
        help="Racine Sources/Memoire/ (utile pour les tests isolés).",
    )
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=DEFAULT_REPO_ROOT,
        help="Racine Git du dépôt (utile pour les tests isolés).",
    )
    parser.add_argument(
        "--deliverables-dir",
        type=Path,
        default=None,
        help="Dossier des livrables Memoire.md/.pdf (défaut : <repo-root>/Compendium).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    units_list = [u.strip() for u in args.units.split(",") if u.strip()] if args.units else None

    try:
        exit_code, report = run_verification(
            memoire_root=args.memoire_root.resolve(),
            repo_root=args.repo_root.resolve(),
            deliverables_dir=args.deliverables_dir.resolve() if args.deliverables_dir else None,
            partiel=args.partiel,
            units=units_list,
            strict=args.strict,
            check_deliverables=args.check_deliverables,
        )
    except MissingPrerequisiteError as exc:
        print(f"PRÉREQUIS MANQUANT : {exc}", file=sys.stderr)
        return EXIT_MISSING_PREREQ

    print(
        f"Vérification ({report['mode']}, deliverables={report['check_deliverables']}) : "
        f"{report['overall_status']} (unités={len(report['units_checked'])}, citations={report['metrics']['citations_total']})"
    )
    for cid, cdata in report["checks"].items():
        print(f"  [{cdata['status']:7s}] {cid} : {cdata['summary']}")
        for err in cdata["errors"][:10]:
            print(f"    - {err}", file=sys.stderr)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
