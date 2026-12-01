#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Générateur d'échantillon stratifié déterministe pour la recollation aveugle `CA-09`.

Usage (depuis c:\\Github\\Agentique) :
    python -B Sources/Memoire/atelier/outils/echantillon_aq.py [--seed 20261130] [--count 30] [--output Sources/Memoire/atelier/aq/echantillon-ca09.json]

Codes de sortie :
    0 : succès
    1 : pool de phrases citables insuffisant pour satisfaire la stratification
    2 : prérequis manquant (chapitre ch01..ch07, manifest.json, corpus-index.json ou corpus-texte/*.jsonl)
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import random
import re
import sys
import tempfile
from typing import Any

TOOLS_DIR = Path(__file__).resolve().parent
DEFAULT_MEMOIRE_ROOT = TOOLS_DIR.parents[1]
DEFAULT_OUTPUT = DEFAULT_MEMOIRE_ROOT / "atelier" / "aq" / "echantillon-ca09.json"

if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from verifie_memoire import (  # noqa: E402
    JSONL_FILES_BY_BOOK,
    _IMAGE_RE,
    _MD_LINK_RE,
    mask_fenced_code_preserve_lines,
    mask_inline_code_preserve_lines,
    page_in_section_range,
    parse_corpus_citation_segment,
    parse_page_token,
    strip_yaml_frontmatter,
)

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

EXIT_OK = 0
EXIT_INSUFFICIENT_POOL = 1
EXIT_MISSING_PREREQ = 2

BOOKS_ORDER = ("WESKE", "VERNADAT", "HUANG")

_ABBR_PATTERNS = (
    (re.compile(r"\bet al\.", re.IGNORECASE), "et al<DOT>"),
    (re.compile(r"\b(pp?)\.", re.IGNORECASE), r"\1<DOT>"),
    (re.compile(r"\b(Fig|Chap|Sec|Vol|No|Cf|Ex|Ed|Art|Ref)\.", re.IGNORECASE), r"\1<DOT>"),
)


class MissingPrerequisiteError(RuntimeError):
    """Prérequis manquant (code 2)."""


class InsufficientPoolError(RuntimeError):
    """Pool de candidats insuffisant pour la stratification (code 1)."""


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


def split_sentences(text: str) -> list[str]:
    """Découpe un texte narratif en phrases en protégeant abréviations, §, décimales et `[...]`."""
    protected = text
    # Protéger les points à l'intérieur des crochets [...] et des spans `...`
    protected = re.sub(
        r"\[[^\]\n]+\]",
        lambda m: m.group(0).replace(".", "<DOT>"),
        protected,
    )
    protected = re.sub(
        r"`[^`\n]+`",
        lambda m: m.group(0).replace(".", "<DOT>"),
        protected,
    )
    for pat, repl in _ABBR_PATTERNS:
        protected = pat.sub(repl, protected)
    # Protéger les nombres décimaux et numéros hiérarchiques (1.2.3)
    protected = re.sub(r"(?<=\d)\.(?=\d)", "<DOT>", protected)

    parts = re.split(r"(?<=[.!?])\s+(?=[A-ZÀ-ÖØ-Þ«\"“(\[])", protected.strip())
    sentences: list[str] = []
    for part in parts:
        restored = part.replace("<DOT>", ".").strip()
        if restored:
            sentences.append(restored)
    return sentences


def _extract_candidates_from_chapter(
    *,
    unit_id: str,
    chapter_num: int,
    raw_text: str,
    corpus_index: dict[str, Any],
) -> list[dict[str, Any]]:
    body, yaml_offset = strip_yaml_frontmatter(raw_text)
    masked = mask_fenced_code_preserve_lines(body)
    books = corpus_index.get("books", {})

    candidates: list[dict[str, Any]] = []
    for rel_ln_idx, line in enumerate(masked.splitlines(), 1):
        line_no = yaml_offset + rel_ln_idx
        st = line.strip()
        if not st:
            continue
        # Ignorer titres, séparateurs de tableaux et images
        if st.startswith("#") or re.match(r"^\|?[\s:-]+\|[\s|:-]*$", st) or st.startswith("!["):
            continue

        for sentence in split_sentences(st):
            search_sent = mask_inline_code_preserve_lines(sentence)
            search_sent = _IMAGE_RE.sub(lambda m: " " * len(m.group(0)), search_sent)
            search_sent = _MD_LINK_RE.sub(lambda m: " " * len(m.group(0)), search_sent)
            for bm in re.finditer(r"\[([^\[\]\n]+)\]", search_sent):
                citation_raw = bm.group(0)
                inner = bm.group(1).strip()
                segments = [s.strip() for s in inner.split(";") if s.strip()]
                if not segments:
                    continue
                parsed_segs: list[dict[str, Any]] = []
                all_valid = True
                for seg in segments:
                    parsed = parse_corpus_citation_segment(seg)
                    if parsed is None:
                        all_valid = False
                        break
                    b_secs = books.get(parsed["book_id"], {}).get("sections", {})
                    sec_info = b_secs.get(parsed["section_id"])
                    if sec_info is None or not page_in_section_range(parsed["page_spec"], sec_info):
                        all_valid = False
                        break
                    parsed_segs.append(parsed)
                if not all_valid or not parsed_segs:
                    continue

                is_grouped = len(parsed_segs) > 1
                for pseg in parsed_segs:
                    candidates.append(
                        {
                            "unit_id": unit_id,
                            "chapter": chapter_num,
                            "line_number": line_no,
                            "sentence": sentence,
                            "citation_raw": citation_raw,
                            "is_grouped_citation": is_grouped,
                            "book_id": pseg["book_id"],
                            "section_id": pseg["section_id"],
                            "cited_page": pseg["page_spec"],
                        }
                    )
    return candidates


def _load_jsonl_by_book(texte_dir: Path) -> dict[str, list[dict[str, Any]]]:
    records: dict[str, list[dict[str, Any]]] = {}
    for bid in BOOKS_ORDER:
        jp = texte_dir / JSONL_FILES_BY_BOOK[bid]
        book_recs: list[dict[str, Any]] = []
        with jp.open("r", encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    book_recs.append(json.loads(line))
        records[bid] = book_recs
    return records


def _extract_corpus_excerpts(
    *,
    book_id: str,
    section_id: str,
    cited_page: str,
    corpus_index: dict[str, Any],
    jsonl_by_book: dict[str, list[dict[str, Any]]],
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    sec_info = corpus_index["books"][book_id]["sections"][section_id]
    b_start = str(sec_info["book_page_start"])
    b_end = str(sec_info["book_page_end"])
    p_start = int(sec_info["pdf_page_start"])
    p_end = int(sec_info["pdf_page_end"])
    page_range = {
        "book_start": b_start,
        "book_end": b_end,
        "pdf_start": p_start,
        "pdf_end": p_end,
    }

    section_recs = [
        r for r in jsonl_by_book[book_id] if p_start <= int(r["pdf_page"]) <= p_end
    ]

    # Identifier la ou les pages exactes demandées
    bounds = [p.strip() for p in re.split(r"[-–]", cited_page.strip()) if p.strip()]
    parsed_bounds = [parse_page_token(b) for b in bounds]

    exact_recs: list[dict[str, Any]] = []
    for r in section_recs:
        bp = str(r["book_page"]).strip()
        if bp.lower() in [b.lower() for b in bounds]:
            exact_recs.append(r)
            continue
        if len(parsed_bounds) == 2 and parsed_bounds[0] is not None and parsed_bounds[1] is not None:
            r_tok = parse_page_token(bp)
            if r_tok is not None and r_tok[0] == parsed_bounds[0][0] == parsed_bounds[1][0]:
                if parsed_bounds[0][1] <= r_tok[1] <= parsed_bounds[1][1]:
                    exact_recs.append(r)

    chosen_recs = exact_recs if exact_recs else section_recs[:2]
    # Si la page exacte est très courte et que la section s'étend, joindre un voisin dans la plage
    if len(chosen_recs) == 1 and len(str(chosen_recs[0].get("text", "")).strip()) < 200 and len(section_recs) > 1:
        idx = section_recs.index(chosen_recs[0])
        if idx + 1 < len(section_recs):
            chosen_recs.append(section_recs[idx + 1])
        elif idx - 1 >= 0:
            chosen_recs.insert(0, section_recs[idx - 1])

    excerpts = [
        {
            "book_page": str(r["book_page"]),
            "pdf_page": int(r["pdf_page"]),
            "text": str(r["text"]),
        }
        for r in chosen_recs
    ]
    return page_range, excerpts


def run_sampling(
    *,
    memoire_root: Path = DEFAULT_MEMOIRE_ROOT,
    seed: int = 20261130,
    count: int = 30,
    output: Path | None = None,
) -> tuple[int, dict[str, Any], Path]:
    """Exécute la sélection stratifiée déterministe et écrit le fichier JSON."""
    if count <= 0:
        raise InsufficientPoolError(f"--count doit être > 0 (reçu {count})")

    atelier_root = memoire_root / "atelier"
    manifest_path = atelier_root / "specs" / "manifest.json"
    corpus_index_path = atelier_root / "index" / "corpus-index.json"
    texte_dir = atelier_root / "corpus-texte"
    manuscrit_dir = atelier_root / "manuscrit"

    if not manifest_path.is_file():
        raise MissingPrerequisiteError(f"Manifeste introuvable : {manifest_path}")
    if not corpus_index_path.is_file():
        raise MissingPrerequisiteError(f"Index corpus introuvable : {corpus_index_path}")

    for bid in BOOKS_ORDER:
        jp = texte_dir / JSONL_FILES_BY_BOOK[bid]
        if not jp.is_file():
            raise MissingPrerequisiteError(f"Extraction JSONL manquante : {jp}")

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    corpus_index = json.loads(corpus_index_path.read_text(encoding="utf-8"))
    jsonl_by_book = _load_jsonl_by_book(texte_dir)

    chapter_units = [u for u in manifest.get("units", []) if u.get("kind") == "chapter"]
    chapter_units.sort(key=lambda u: int(u["chapter_number"]))
    if len(chapter_units) < 7:
        raise MissingPrerequisiteError(f"7 chapitres attendus dans manifest.json, trouvé {len(chapter_units)}")

    all_candidates: list[dict[str, Any]] = []
    for u in chapter_units:
        target_name = u.get("target_file") or Path(u["file"]).name
        upath = manuscrit_dir / target_name
        if not upath.is_file():
            raise MissingPrerequisiteError(f"Chapitre manquant sur disque : {upath}")
        raw_text = upath.read_text(encoding="utf-8")
        all_candidates.extend(
            _extract_candidates_from_chapter(
                unit_id=u["unit_id"],
                chapter_num=int(u["chapter_number"]),
                raw_text=raw_text,
                corpus_index=corpus_index,
            )
        )

    # Tri déterministe puis mélange par (book_id, chapter) avec seed fixe
    all_candidates.sort(
        key=lambda c: (
            c["chapter"],
            c["line_number"],
            c["sentence"],
            c["book_id"],
            c["section_id"],
            c["cited_page"],
        )
    )

    rng = random.Random(seed)
    pools: dict[tuple[str, int], list[dict[str, Any]]] = {}
    for c in all_candidates:
        pools.setdefault((c["book_id"], c["chapter"]), []).append(c)
    for key in sorted(pools):
        rng.shuffle(pools[key])

    # Quotas par ouvrage
    base, rem = divmod(count, 3)
    quotas = {bid: base + (1 if idx < rem else 0) for idx, bid in enumerate(BOOKS_ORDER)}
    remaining = dict(quotas)

    used_sentences: set[tuple[str, int, str]] = set()
    selected: list[dict[str, Any]] = []

    def _pop_unused(book_id: str, chapter: int) -> dict[str, Any] | None:
        bucket = pools.get((book_id, chapter), [])
        for idx, cand in enumerate(bucket):
            skey = (cand["unit_id"], cand["line_number"], cand["sentence"])
            if skey not in used_sentences:
                bucket.pop(idx)
                used_sentences.add(skey)
                return cand
        return None

    # Phase 1 : assurer la couverture des 7 chapitres
    chapters_list = [int(u["chapter_number"]) for u in chapter_units]
    for chap_idx, chap in enumerate(chapters_list):
        if len(selected) >= count:
            break
        # Prioriser les ouvrages ayant le plus grand quota restant (rotation déterministe)
        ordered_books = sorted(
            BOOKS_ORDER,
            key=lambda b: (-remaining[b], (BOOKS_ORDER.index(b) - chap_idx) % 3),
        )
        picked: dict[str, Any] | None = None
        for bid in ordered_books:
            if remaining[bid] <= 0:
                continue
            cand = _pop_unused(bid, chap)
            if cand is not None:
                picked = cand
                remaining[bid] -= 1
                break
        if picked is None:
            raise InsufficientPoolError(
                f"Impossible de couvrir le Chapitre {chap} avec les quotas disponibles ({remaining})."
            )
        selected.append(picked)

    # Phase 2 : compléter les quotas par ouvrage en tourniquet sur les 7 chapitres
    chap_cursor = {bid: 0 for bid in BOOKS_ORDER}
    while sum(remaining.values()) > 0:
        progress = False
        ordered_books = sorted(BOOKS_ORDER, key=lambda b: (-remaining[b], BOOKS_ORDER.index(b)))
        for bid in ordered_books:
            if remaining[bid] <= 0:
                continue
            for offset in range(len(chapters_list)):
                chap = chapters_list[(chap_cursor[bid] + offset) % len(chapters_list)]
                cand = _pop_unused(bid, chap)
                if cand is not None:
                    selected.append(cand)
                    remaining[bid] -= 1
                    chap_cursor[bid] = (chap_cursor[bid] + offset + 1) % len(chapters_list)
                    progress = True
                    break
        if not progress:
            raise InsufficientPoolError(
                f"Pool insuffisant pour satisfaire les quotas restants : {remaining} "
                f"(sélectionnés={len(selected)}/{count})."
            )

    # Trier les items sélectionnés par ordre de chapitre/ligne pour lisibilité déterministe
    selected.sort(key=lambda c: (c["chapter"], c["line_number"], c["book_id"], c["section_id"]))

    final_items: list[dict[str, Any]] = []
    by_book_counts = {b: 0 for b in BOOKS_ORDER}
    covered_chapters: set[int] = set()

    for idx, item in enumerate(selected, 1):
        page_range, excerpts = _extract_corpus_excerpts(
            book_id=item["book_id"],
            section_id=item["section_id"],
            cited_page=item["cited_page"],
            corpus_index=corpus_index,
            jsonl_by_book=jsonl_by_book,
        )
        by_book_counts[item["book_id"]] += 1
        covered_chapters.add(item["chapter"])
        final_items.append(
            {
                "sample_id": f"CA09-{idx:02d}",
                "unit_id": item["unit_id"],
                "chapter": item["chapter"],
                "line_number": item["line_number"],
                "sentence": item["sentence"],
                "citation_raw": item["citation_raw"],
                "is_grouped_citation": item["is_grouped_citation"],
                "book_id": item["book_id"],
                "section_id": item["section_id"],
                "cited_page": item["cited_page"],
                "section_page_range": page_range,
                "corpus_excerpts": excerpts,
            }
        )

    payload = {
        "schema_version": "1.0.0",
        "seed": seed,
        "count": len(final_items),
        "stratification": {
            "by_book": by_book_counts,
            "chapters_covered": sorted(covered_chapters),
        },
        "items": final_items,
    }

    out_path = output if output is not None else (atelier_root / "aq" / "echantillon-ca09.json")
    _atomic_write_text(out_path, json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
    return EXIT_OK, payload, out_path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Extrait un échantillon stratifié déterministe pour la recollation aveugle CA-09."
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=20261130,
        help="Graine aléatoire déterministe (défaut : 20261130).",
    )
    parser.add_argument(
        "--count",
        type=int,
        default=30,
        help="Nombre total d'items à extraire (défaut : 30).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Chemin du fichier JSON de sortie (défaut : Sources/Memoire/atelier/aq/echantillon-ca09.json).",
    )
    parser.add_argument(
        "--memoire-root",
        type=Path,
        default=DEFAULT_MEMOIRE_ROOT,
        help="Racine Sources/Memoire/ (utile pour les tests isolés).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    mroot = args.memoire_root.resolve()
    out_path = args.output.resolve() if args.output is not None else (mroot / "atelier" / "aq" / "echantillon-ca09.json")

    try:
        rc, payload, written = run_sampling(
            memoire_root=mroot,
            seed=args.seed,
            count=args.count,
            output=out_path,
        )
    except MissingPrerequisiteError as exc:
        print(f"PRÉREQUIS MANQUANT : {exc}", file=sys.stderr)
        return EXIT_MISSING_PREREQ
    except InsufficientPoolError as exc:
        print(f"POOL INSUFFISANT : {exc}", file=sys.stderr)
        return EXIT_INSUFFICIENT_POOL

    print(
        f"Échantillon CA-09 généré : {written} "
        f"(items={payload['count']}, seed={payload['seed']}, "
        f"by_book={payload['stratification']['by_book']}, "
        f"chapters={payload['stratification']['chapters_covered']})"
    )
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
