#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Suite de tests unitaires (37 tests) isolés dans `tmp_path` pour l'outillage éditorial."""

from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import sys
import time
from typing import Any

from PIL import Image
import pymupdf
import pytest

TOOLS_DIR = Path(__file__).resolve().parent
REAL_MEMOIRE_ROOT = TOOLS_DIR.parents[1]
REAL_REPO_ROOT = TOOLS_DIR.parents[3]
REAL_MANIFEST_PATH = REAL_MEMOIRE_ROOT / "atelier" / "specs" / "manifest.json"
REAL_CORPUS_INDEX_PATH = REAL_MEMOIRE_ROOT / "atelier" / "index" / "corpus-index.json"

if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import assemble_memoire  # noqa: E402
import compile_figures  # noqa: E402
import echantillon_aq  # noqa: E402
import ingere_corpus  # noqa: E402
import lot_integrateur  # noqa: E402
import verifie_memoire  # noqa: E402


def _write_valid_svg(path: Path, width: int = 1200, height: int = 800) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}">\n'
        f'  <rect x="0" y="0" width="{width}" height="{height}" fill="#F8FAFC"/>\n'
        f'  <text x="40" y="60" font-family="Segoe UI" font-size="24" fill="#132238">Diagramme test</text>\n'
        f"</svg>\n"
    )
    path.write_text(svg, encoding="utf-8")


def _write_valid_png(path: Path, width: int = 1800, height: int = 1200) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (width, height), color=(248, 250, 252))
    img.save(path, format="PNG")


def _load_real_manifest() -> dict[str, Any]:
    return json.loads(REAL_MANIFEST_PATH.read_text(encoding="utf-8"))


def _make_filler_prose(target_words: int, seed_word: str = "analyse") -> str:
    """Génère une prose neutre sans clichés ni marqueurs résiduels ni collision corpus."""
    sentence = (
        f"L'architecture fédérée articule l'{seed_word} formelle, la gouvernance "
        "organisationnelle et le contrôle déterministe des flux critiques en entreprise."
    )
    paras: list[str] = []
    total = 0
    idx = 0
    while total < target_words:
        idx += 1
        para = f"Paragraphe {idx} : {sentence}"
        pw = verifie_memoire.count_prose_words(para)
        if total + pw > target_words and total > 0:
            rem = target_words - total
            tokens = para.split()
            paras.append(" ".join(tokens[:rem]) + ".")
            break
        paras.append(para)
        total += pw
    return "\n\n".join(paras)


def _format_anchor_citation(book_id: str, sec_id: str, corpus_index: dict[str, Any]) -> str:
    sec_info = corpus_index["books"][book_id]["sections"][sec_id]
    author_map = {"WESKE": "Weske, 2024", "VERNADAT": "Vernadat et al., 2025", "HUANG": "Huang, 2025"}
    ref = f"§{sec_id}" if sec_id[0].isdigit() else sec_id
    return f"[{author_map[book_id]}, {ref}, p. {sec_info['book_page_start']}]"


def _build_valid_unit_markdown(
    unit: dict[str, Any],
    manifest: dict[str, Any],
    corpus_index: dict[str, Any],
) -> str:
    uid = unit["unit_id"]
    kind = unit["kind"]
    target_words = int(unit["target_words"])

    if kind == "liminaire":
        lines = [
            "# Fiche signalétique",
            "",
            "- **Nature du document** : Mémoire professionnel (non-avis).",
            "",
            "# Résumé",
            "",
            _make_filler_prose(650, "synthèse"),
            "",
            "# Abstract",
            "",
            _make_filler_prose(650, "overview"),
            "",
            "# Avant-propos et portée du document",
            "",
            "Ce mémoire analytique à portée consultative (non-avis) est conçu sur cahier des charges humain (`Sources/Memoire/PRD.md`) et produit par orchestration multi-agents avec vérification contradictoire.",
            "",
            _make_filler_prose(600, "méthode"),
            "",
            "# Liste des figures",
            "",
        ]
        for fig in manifest["figures"]:
            fig_num = fig["id"].removeprefix("Fig-")
            lines.append(f"- Figure {fig_num} — {fig['title']}")
        lines.extend(
            [
                "",
                "# Liste des sigles, acronymes et notations formelles",
                "",
                "| Sigle | Définition |",
                "| :--- | :--- |",
                "| BPM | Business Process Management |",
                "| MAS | Multi-Agent Systems |",
                "",
                _make_filler_prose(400, "terminologie"),
                "",
            ]
        )
        return "\n".join(lines)

    if kind == "chapter":
        lines = [f"# {unit['h1_title']}", ""]
        figs_by_sub: dict[str, list[dict[str, Any]]] = {}
        for fig in manifest["figures"]:
            if fig["unit_id"] == uid:
                figs_by_sub.setdefault(fig["call_section"], []).append(fig)

        rqs: list[str] = []
        for k in ("research_questions_defined", "research_questions_addressed", "research_questions_synthesized"):
            rqs.extend(unit.get(k, []))

        sub_count = sum(len(s["subsections"]) for s in unit["sections"])
        rq_injected = False
        sub_blocks: list[list[str]] = []

        for sec in unit["sections"]:
            sec_header = f"## {sec['h2_heading']}"
            first_in_sec = True
            for sub in sec["subsections"]:
                block: list[str] = []
                if first_in_sec:
                    block.extend([sec_header, ""])
                    first_in_sec = False
                block.extend([f"### {sub['h3_heading']}", ""])
                anchors = sub.get("required_anchors", {})
                cites: list[str] = []
                for bid in ("WESKE", "VERNADAT", "HUANG"):
                    for sec_id in anchors.get(bid, []):
                        cites.append(_format_anchor_citation(bid, sec_id, corpus_index))
                cite_line = (
                    "Les fondements examinés reposent sur " + " ".join(cites) + "."
                    if cites
                    else "Analyse complémentaire."
                )
                if not rq_injected and rqs:
                    rq_prefix = "Dans le cadre de " + ", ".join(rqs) + ", "
                    rq_injected = True
                else:
                    rq_prefix = ""
                block.append(f"{rq_prefix}{cite_line}")
                block.append("")
                for fig in figs_by_sub.get(sub["id"], []):
                    fig_num = fig["id"].removeprefix("Fig-")
                    block.append(f"La Figure {fig_num} synthétise cette articulation conceptuelle.")
                    block.append("")
                    ext = fig.get("render_ext", ".svg")
                    block.append(
                        f"![Figure {fig_num} — {fig['title']}](../atelier/figures/rendus/{fig['id']}{ext})"
                    )
                    block.append("")
                sub_blocks.append(block)

        base_words = verifie_memoire.count_prose_words("\n".join(lines + [ln for b in sub_blocks for ln in b]))
        remaining_words = max(100, target_words - base_words)
        words_per_sub = max(30, remaining_words // max(1, sub_count))
        for idx, block in enumerate(sub_blocks):
            lines.extend(block)
            lines.append(_make_filler_prose(words_per_sub, f"sub_{uid}_{idx}"))
            lines.append("")
        return "\n".join(lines)

    if kind == "biblio":
        lines = [f"# {unit['h1_title']}", ""]
        for h2 in unit["sections_h2"]:
            lines.extend([f"## {h2}", "", _make_filler_prose(target_words // 2, "bibliographie"), ""])
        return "\n".join(lines)

    # annexe
    lines = [f"## {unit['sections_h2'][0]}", "", _make_filler_prose(target_words, f"annexe_{uid}"), ""]
    return "\n".join(lines)


def _setup_synthetic_memoire(tmp_path: Path, *, with_all_units: bool = True, with_figures: bool = True) -> tuple[Path, Path]:
    """Crée un dépôt synthétique complet et isolé dans `tmp_path`."""
    repo_root = tmp_path / "repo"
    mroot = repo_root / "Sources" / "Memoire"
    atelier = mroot / "atelier"
    (repo_root / "Compendium").mkdir(parents=True, exist_ok=True)
    (atelier / "specs").mkdir(parents=True, exist_ok=True)
    (atelier / "index").mkdir(parents=True, exist_ok=True)
    (atelier / "corpus-texte").mkdir(parents=True, exist_ok=True)
    (atelier / "manuscrit").mkdir(parents=True, exist_ok=True)
    (atelier / "figures" / "rendus").mkdir(parents=True, exist_ok=True)
    (atelier / "aq").mkdir(parents=True, exist_ok=True)

    # .gitignore complet
    (mroot / ".gitignore").write_text(
        "\n".join(verifie_memoire.EXPECTED_GITIGNORE_PATTERNS) + "\n",
        encoding="utf-8",
    )

    # Copier manifest.json et corpus-index.json réels (lecture seule depuis le dépôt)
    manifest = _load_real_manifest()
    (atelier / "specs" / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    corpus_index = json.loads(REAL_CORPUS_INDEX_PATH.read_text(encoding="utf-8"))
    (atelier / "index" / "corpus-index.json").write_text(
        json.dumps(corpus_index, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    # JSONL synthétiques mais complets par rapport à page_map de corpus-index.json
    for bid, fname in verifie_memoire.JSONL_FILES_BY_BOOK.items():
        book_data = corpus_index["books"][bid]
        page_map = book_data["page_map"]
        lines_jsonl: list[str] = []
        for pdf_p_str, book_p in page_map.items():
            pdf_p = int(pdf_p_str)
            lines_jsonl.append(
                json.dumps(
                    {
                        "book_id": bid,
                        "pdf_page": pdf_p,
                        "book_page": str(book_p),
                        "section_ids": [],
                        "text": f"Synthetic reference excerpt for {bid} page {book_p}.",
                    },
                    ensure_ascii=False,
                )
            )
        (atelier / "corpus-texte" / fname).write_text("\n".join(lines_jsonl) + "\n", encoding="utf-8")

    if with_figures:
        for fig in manifest["figures"]:
            ext = fig.get("render_ext", ".svg")
            out = atelier / "figures" / "rendus" / f"{fig['id']}{ext}"
            if ext == ".png":
                _write_valid_png(out)
            else:
                _write_valid_svg(out)

    if with_all_units:
        for u in manifest["units"]:
            target_name = u.get("target_file") or Path(u["file"]).name
            (atelier / "manuscrit" / target_name).write_text(
                _build_valid_unit_markdown(u, manifest, corpus_index),
                encoding="utf-8",
            )

    return repo_root, mroot


def _ok_git_runner(args: list[str], cwd: Path) -> tuple[int, str, str]:
    return 0, "", ""


def _ok_gabarit_runner(repo_root: Path) -> tuple[int, str]:
    return 0, "19 passed in 1.23s\n"


def _create_synthetic_pdf_with_pages(pdf_path: Path, total_pages: int, roman_count: int = 5) -> None:
    """Crée un PDF pymupdf avec page de garde, TDM romaine, corps arabe et signets TOC."""
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    with pymupdf.open() as doc:
        for idx in range(total_pages):
            page = doc.new_page(width=442, height=663)
            page.insert_text((72, 72), f"Page synthétique {idx + 1}")
        labels = [
            {"startpage": 0, "prefix": "", "style": "none"},
        ]
        if roman_count > 0:
            labels.append({"startpage": 2, "prefix": "", "style": "r", "firstpagenum": 1})
            labels.append({"startpage": 2 + roman_count, "prefix": "", "style": "D", "firstpagenum": 1})
        else:
            labels.append({"startpage": 2, "prefix": "", "style": "D", "firstpagenum": 1})
        doc.set_page_labels(labels)
        doc.set_toc([[1, "Chapitre 1 — Test", min(total_pages, 3 + roman_count)]])
        doc.save(pdf_path)


# =============================================================================
# 1–2 : ingere_corpus.py
# =============================================================================


def test_ingere_corpus_missing_pdf_returns_2(tmp_path: Path) -> None:
    mroot = tmp_path / "Memoire"
    empty_pdf_dir = tmp_path / "empty_pdfs"
    empty_pdf_dir.mkdir(parents=True)
    rc = ingere_corpus.main(["--memoire-root", str(mroot), "--pdf-dir", str(empty_pdf_dir)])
    assert rc == 2


def test_ingere_corpus_synthetic_pdf_and_verify(tmp_path: Path) -> None:
    mroot = tmp_path / "Memoire"
    pdf_dir = tmp_path / "pdfs"
    fiches_dir = mroot / "atelier" / "sources-fiches"
    pdf_dir.mkdir(parents=True)
    fiches_dir.mkdir(parents=True)

    for spec in ingere_corpus.BOOK_SPECS:
        pdf_path = pdf_dir / spec.pdf_filename
        with pymupdf.open() as doc:
            for pno, txt in enumerate(
                [
                    f"Cover {spec.book_id}",
                    "Preface\nIntroductory remarks on the book scope and structure.",
                    "Chapter 1 Foundations\n1.1 Core Concepts\nThis section presents foundational concepts cleanly.",
                    "1.2 Advanced Topics\nThis section explores advanced architectural topics in depth.",
                ],
                1,
            ):
                page = doc.new_page()
                page.insert_text((72, 100), txt)
            doc.set_page_labels(
                [
                    {"startpage": 0, "prefix": "C", "style": "D", "firstpagenum": 1},
                    {"startpage": 1, "prefix": "", "style": "r", "firstpagenum": 5},
                    {"startpage": 2, "prefix": "", "style": "D", "firstpagenum": 1},
                ]
            )
            doc.set_toc(
                [
                    [1, "Preface", 2],
                    [1, "1 Foundations", 3],
                    [2, "1.1 Core Concepts", 3],
                    [2, "1.2 Advanced Topics", 4],
                ]
            )
            doc.save(pdf_path)

        fiche_content = (
            f"# {spec.title}\n\n"
            "## Table des matières\n"
            "- Preface *(p. v)*\n"
            "- 1 Foundations *(p. 1)*\n"
            "  - 1.1 Core Concepts *(p. 1)*\n"
            "  - 1.2 Advanced Topics *(p. 2)*\n"
        )
        (fiches_dir / spec.fiche_filename).write_text(fiche_content, encoding="utf-8")

    rc_ing = ingere_corpus.run_ingestion(
        memoire_root=mroot,
        pdf_dir=pdf_dir,
        prospection_dir=None,
        force=True,
    )
    assert rc_ing == 0
    assert (mroot / "atelier" / "corpus-texte" / "weske.jsonl").is_file()
    idx_data = json.loads((mroot / "atelier" / "index" / "corpus-index.json").read_text(encoding="utf-8"))
    assert set(idx_data["books"].keys()) == {"WESKE", "VERNADAT", "HUANG"}
    assert "1.1" in idx_data["books"]["WESKE"]["sections"]

    rc_ver = ingere_corpus.verify_ingestion(
        memoire_root=mroot,
        pdf_dir=pdf_dir,
        prospection_dir=None,
    )
    assert rc_ver == 0


# =============================================================================
# 3–5 : compile_figures.py
# =============================================================================


def test_compile_figures_svg_native_valid_and_ratio(tmp_path: Path) -> None:
    _, mroot = _setup_synthetic_memoire(tmp_path, with_all_units=False, with_figures=False)
    _write_valid_svg(mroot / "atelier" / "figures" / "Fig-1.1.svg", width=1200, height=800)
    _write_valid_svg(mroot / "atelier" / "figures" / "Fig-1.2.svg", width=1200, height=800)
    _write_valid_svg(mroot / "atelier" / "figures" / "Fig-1.3.svg", width=1200, height=800)

    rc, report = compile_figures.run_compile_figures(memoire_root=mroot, units=["ch01"], strict=True)
    assert rc == 0
    assert report["summary"]["copied_svg"] == 3
    assert (mroot / "atelier" / "figures" / "rendus" / "Fig-1.1.svg").is_file()
    assert (mroot / "atelier" / "aq" / "rapport-figures.json").is_file()


def test_compile_figures_rejects_script_http_and_bad_ratio(tmp_path: Path) -> None:
    _, mroot = _setup_synthetic_memoire(tmp_path, with_all_units=False, with_figures=False)
    fig_dir = mroot / "atelier" / "figures"
    # Fig-1.1 : balise <script>
    (fig_dir / "Fig-1.1.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 800"><script>alert(1)</script></svg>',
        encoding="utf-8",
    )
    # Fig-1.2 : image externe HTTP
    (fig_dir / "Fig-1.2.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 800"><image href="https://evil.example/x.png"/></svg>',
        encoding="utf-8",
    )
    # Fig-1.3 : ratio hors plage [0.85, 2.20] (ratio = 0.5)
    _write_valid_svg(fig_dir / "Fig-1.3.svg", width=500, height=1000)

    rc, report = compile_figures.run_compile_figures(memoire_root=mroot, units=["ch01"], strict=True)
    assert rc == 1
    assert report["summary"]["failed"] == 3


def test_compile_figures_png_validation_and_check_only(tmp_path: Path) -> None:
    _, mroot = _setup_synthetic_memoire(tmp_path, with_all_units=False, with_figures=False)
    rendus = mroot / "atelier" / "figures" / "rendus"
    # Fig-4.5 est .png dans manifest.json ; autres figures de ch04 sont .svg
    for fig in _load_real_manifest()["figures"]:
        if fig["unit_id"] == "ch04":
            if fig["id"] == "Fig-4.5":
                _write_valid_png(rendus / "Fig-4.5.png", width=1800, height=1200)
            else:
                _write_valid_svg(rendus / f"{fig['id']}.svg")

    rc_ok, _ = compile_figures.run_compile_figures(memoire_root=mroot, units=["ch04"], check_only=True)
    assert rc_ok == 0

    # PNG tronqué / corrompu
    (rendus / "Fig-4.5.png").write_bytes(b"\x89PNG\r\n\x1a\nCORRUPT")
    rc_bad, _ = compile_figures.run_compile_figures(memoire_root=mroot, units=["ch04"], check_only=True)
    assert rc_bad == 1

    # PNG avec ratio hors plage (2.8)
    _write_valid_png(rendus / "Fig-4.5.png", width=2800, height=1000)
    rc_ratio, _ = compile_figures.run_compile_figures(memoire_root=mroot, units=["ch04"], check_only=True)
    assert rc_ratio == 1


def test_compile_figures_rejects_external_use_and_style_urls(tmp_path: Path) -> None:
    base = '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1000 800">'
    bad_cases = [
        ("use_xlink_http.svg", f'{base}<use xlink:href="http://evil.example/s.svg#a"/></svg>'),
        ("use_proto_rel.svg", f'{base}<use href="//evil.example/s.svg#a"/></svg>'),
        ("a_data_html.svg", f'{base}<a href="data:text/html,<script>alert(1)</script>"><rect width="10" height="10"/></a></svg>'),
        ("style_tag_url.svg", f'{base}<style>*{{background:url(http://evil.com/a)}}</style><rect width="10" height="10"/></svg>'),
        ("style_attr_url.svg", f'{base}<rect width="10" height="10" style="fill:url(//evil.com/a)"/></svg>'),
    ]
    for fname, content in bad_cases:
        p = tmp_path / fname
        p.write_text(content, encoding="utf-8")
        errs, _, _ = compile_figures.validate_svg_file(p)
        assert errs, f"Attendait un rejet SVG pour {fname}"

    ok_svg = tmp_path / "use_local.svg"
    ok_svg.write_text(
        f'{base}<defs><rect id="local-id" width="20" height="20"/></defs><use href="#local-id"/></svg>',
        encoding="utf-8",
    )
    ok_errs, _, _ = compile_figures.validate_svg_file(ok_svg)
    assert ok_errs == []


def test_compile_figures_rejects_css_obfuscated_imports_and_comments(tmp_path: Path) -> None:
    base = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 800">'
    bad_cases = [
        ("import_no_space_dq.svg", f'{base}<style>@import"https://evil.example/x.css";</style></svg>'),
        ("import_no_space_sq.svg", f"{base}<style>@import'https://evil.example/x.css';</style></svg>"),
        ("url_comment.svg", f'{base}<style>*{{background:url(/*x*/https://evil.example/bg.png)}}</style></svg>'),
        ("import_comment.svg", f'{base}<style>@im/*x*/port"https://evil.example/x.css";</style></svg>'),
        ("style_data_svg.svg", f'{base}<style>*{{background:url(data:image/svg+xml;base64,PHN2Zy8+)}}</style></svg>'),
        ("a_data_svg.svg", f'{base}<a href="data:image/svg+xml;base64,PHN2Zy8+"><rect width="10" height="10"/></a></svg>'),
        ("attr_style_abs_win.svg", f'{base}<rect width="10" height="10" style="fill:url(/*x*/C:\\evil\\a.svg)"/></svg>'),
        ("attr_style_abs_posix.svg", f'{base}<rect width="10" height="10" style="fill:url(/etc/passwd)"/></svg>'),
    ]
    for fname, content in bad_cases:
        p = tmp_path / fname
        p.write_text(content, encoding="utf-8")
        errs, _, _ = compile_figures.validate_svg_file(p)
        assert errs, f"Attendait un rejet CSS/SVG pour {fname}"

    # Ancre locale #grad doit rester valide dans <style> et style=
    ok_grad = tmp_path / "grad_local.svg"
    ok_grad.write_text(
        f'{base}<defs><linearGradient id="grad"><stop offset="0%"/></linearGradient></defs>'
        '<style>.b{fill:url(#grad);}</style>'
        '<rect class="b" width="20" height="20" style="fill:url(#grad)"/></svg>',
        encoding="utf-8",
    )
    ok_errs, _, _ = compile_figures.validate_svg_file(ok_grad)
    assert ok_errs == []


def test_compile_figures_puml_real_compilation(tmp_path: Path) -> None:
    _, mroot = _setup_synthetic_memoire(tmp_path, with_all_units=False, with_figures=False)
    fig_dir = mroot / "atelier" / "figures"
    (fig_dir / "Fig-1.1.puml").write_text(
        "@startuml\n"
        "skinparam backgroundColor #FFFFFF\n"
        "participant Agent\n"
        "participant Orchestrateur\n"
        "participant Outil\n"
        "Agent -> Orchestrateur : Requête planifiée\n"
        "Orchestrateur -> Outil : Appel déterministe\n"
        "Outil --> Orchestrateur : Résultat vérifié\n"
        "Orchestrateur --> Agent : État mis à jour\n"
        "@enduml\n",
        encoding="utf-8",
    )
    _write_valid_svg(fig_dir / "Fig-1.2.svg", width=1200, height=800)
    _write_valid_svg(fig_dir / "Fig-1.3.svg", width=1200, height=800)

    rc, report = compile_figures.run_compile_figures(memoire_root=mroot, units=["ch01"], strict=True)
    assert rc == 0, report["errors"]
    assert report["summary"]["compiled"] == 1
    assert report["summary"]["copied_svg"] == 2
    fig11 = next(f for f in report["figures"] if f["id"] == "Fig-1.1")
    assert fig11["status"] == "compiled"
    rendered_svg = mroot / "atelier" / "figures" / "rendus" / "Fig-1.1.svg"
    assert rendered_svg.is_file()
    v_errs, _, _ = compile_figures.validate_svg_file(rendered_svg)
    assert v_errs == []


# =============================================================================
# 6–7 : lot_integrateur.py
# =============================================================================


def test_lot_integrateur_apply_atomic_and_status(tmp_path: Path) -> None:
    _, mroot = _setup_synthetic_memoire(tmp_path, with_all_units=False, with_figures=False)
    lot_path = mroot / "atelier" / "lots" / "m1-ch01.md"
    lot_path.parent.mkdir(parents=True, exist_ok=True)
    lot_content = (
        "---\n"
        "unit_id: ch01\n"
        "milestone: M1\n"
        "target_file: manuscrit/ch01-introduction.md\n"
        'figures: ["Fig-1.1", "Fig-1.2", "Fig-1.3"]\n'
        "author_worker: W-CH01\n"
        "---\n\n"
        "# Chapitre 1 — Test\n\nContenu analytique valide.\n"
    )
    lot_path.write_text(lot_content, encoding="utf-8")

    entry = lot_integrateur.apply_lot(lot_path, memoire_root=mroot)
    assert entry["unit_id"] == "ch01"
    dest = mroot / "atelier" / "manuscrit" / "ch01-introduction.md"
    assert dest.is_file()
    assert not dest.read_text(encoding="utf-8").startswith("---")
    assert (mroot / "atelier" / "lots" / "registre.json").is_file()

    rc_status, summary = lot_integrateur.check_status(memoire_root=mroot)
    assert rc_status == 0
    assert summary["applied"] == 1


def test_lot_integrateur_rejects_bom_and_manifest_mismatch(tmp_path: Path) -> None:
    _, mroot = _setup_synthetic_memoire(tmp_path, with_all_units=False, with_figures=False)
    lots_dir = mroot / "atelier" / "lots"
    lots_dir.mkdir(parents=True, exist_ok=True)

    # BOM UTF-8
    bom_lot = lots_dir / "bom.md"
    bom_lot.write_bytes(
        b"\xef\xbb\xbf"
        + (
            "---\nunit_id: ch01\nmilestone: M1\ntarget_file: manuscrit/ch01-introduction.md\n"
            'figures: ["Fig-1.1", "Fig-1.2", "Fig-1.3"]\nauthor_worker: W-CH01\n---\n\nTexte.\n'
        ).encode("utf-8")
    )
    with pytest.raises(lot_integrateur.LotValidationError):
        lot_integrateur.apply_lot(bom_lot, memoire_root=mroot)
    assert not (mroot / "atelier" / "manuscrit" / "ch01-introduction.md").exists()

    # Incompatibilité target_file
    bad_target_lot = lots_dir / "bad_target.md"
    bad_target_lot.write_text(
        "---\nunit_id: ch01\nmilestone: M1\ntarget_file: manuscrit/ch02-etat-de-lart.md\n"
        'figures: ["Fig-1.1", "Fig-1.2", "Fig-1.3"]\nauthor_worker: W-CH01\n---\n\nTexte.\n',
        encoding="utf-8",
    )
    with pytest.raises(lot_integrateur.LotValidationError):
        lot_integrateur.apply_lot(bad_target_lot, memoire_root=mroot)


# =============================================================================
# 8–9 : assemble_memoire.py
# =============================================================================


def test_assemble_memoire_md_only_order_toc_and_annex_divider(tmp_path: Path) -> None:
    repo_root, mroot = _setup_synthetic_memoire(tmp_path, with_all_units=True, with_figures=True)
    md_path, _, _ = assemble_memoire.assemble_markdown(memoire_root=mroot, repo_root=repo_root)
    assert md_path == (repo_root / "Compendium" / "Memoire.md").resolve()
    assert md_path.is_file()
    txt = md_path.read_text(encoding="utf-8")
    assert "## Table des matières" in txt
    assert "# Annexes techniques" in txt
    assert txt.index("# Annexes techniques") < txt.index("## Annexe A")
    assert "../Sources/Memoire/atelier/figures/rendus/Fig-1.1.svg" in txt
    assert "../atelier/figures/rendus/" not in txt
    assert (md_path.parent / "../Sources/Memoire/atelier/figures/rendus/Fig-1.1.svg").resolve().is_file()


def test_assemble_memoire_pdf_pipeline_typst(tmp_path: Path) -> None:
    repo_root, mroot = _setup_synthetic_memoire(tmp_path, with_all_units=True, with_figures=True)
    outputs = assemble_memoire.run_assemble(memoire_root=mroot, repo_root=repo_root)
    assert outputs["md"] == (repo_root / "Compendium" / "Memoire.md").resolve()
    assert outputs["pdf"] == (repo_root / "Compendium" / "Memoire.pdf").resolve()
    assert outputs["md"].is_file()
    assert outputs["typ"].is_file()
    assert outputs["pdf"].is_file()
    with pymupdf.open(outputs["pdf"]) as doc:
        assert doc.page_count >= 15
        assert len(doc.get_toc()) > 0

    # Vérifie également l'émission de #import "/Sources/gabarit-pdf/gabarit-collection.typ" lorsque repo_root == dépôt réel
    typ_with_import = assemble_memoire.render_typst_document(
        "= Test\n",
        {"title": "T", "author": "A"},
        typst_root=REAL_REPO_ROOT,
    )
    assert '#import "/Sources/gabarit-pdf/gabarit-collection.typ"' in typ_with_import


def test_assemble_memoire_gfm_slug_italics_and_snake_case() -> None:
    assert assemble_memoire._gfm_slug("1.1 Bascule du _test-time compute_") == "11-bascule-du-test-time-compute"
    assert assemble_memoire._gfm_slug("1.1 Titre __gras__") == "11-titre-gras"
    assert assemble_memoire._gfm_slug("1.1 Identifiant `foo_bar`") == "11-identifiant-foo_bar"
    assert assemble_memoire._gfm_slug("Cas _foo_bar_ en italique") == "cas-foo_bar-en-italique"
    assert assemble_memoire._gfm_slug("Cas __foo_bar__ en gras") == "cas-foo_bar-en-gras"
    assert assemble_memoire._gfm_slug("Cas «_guillemets_» et '_apostrophe_'") == "cas-guillemets-et-apostrophe"
    assert assemble_memoire._gfm_slug("Méthode `foo_bar` avec `_baz_`") == "méthode-foo_bar-avec-_baz_"


# =============================================================================
# 10–22 : verifie_memoire.py (CA-01 à CA-12 + mode partiel)
# =============================================================================


def test_verifie_ca01_word_bounds_and_pdf_pages(tmp_path: Path) -> None:
    repo_root, mroot = _setup_synthetic_memoire(tmp_path)
    # Positif en partiel sur ch01
    rc_ok, rep_ok = verifie_memoire.run_verification(
        memoire_root=mroot,
        repo_root=repo_root,
        partiel=True,
        units=["ch01"],
        git_runner=_ok_git_runner,
    )
    assert rep_ok["checks"]["CA-01"]["status"] == "PASS", rep_ok["checks"]["CA-01"]["errors"]
    assert rc_ok == 0

    # Négatif : ch01 sous min_words
    (mroot / "atelier" / "manuscrit" / "ch01-introduction.md").write_text("# Chapitre 1\n\nTrop court.\n", encoding="utf-8")
    rc_short, rep_short = verifie_memoire.run_verification(
        memoire_root=mroot,
        repo_root=repo_root,
        partiel=True,
        units=["ch01"],
        git_runner=_ok_git_runner,
    )
    assert rc_short == 1
    assert rep_short["checks"]["CA-01"]["status"] == "FAIL"

    # Négatif + positif sur comptage de pages PDF via pymupdf
    manifest = _load_real_manifest()
    deliv_dir = repo_root / "Compendium"
    _create_synthetic_pdf_with_pages(deliv_dir / "Memoire.pdf", total_pages=122, roman_count=5)
    c_pdf_ok, m_pdf_ok = verifie_memoire._check_ca01(
        units_to_check=[],
        unit_texts={},
        is_partial=True,
        check_deliverables=True,
        manifest=manifest,
        memoire_root=mroot,
        deliverables_dir=deliv_dir,
    )
    assert c_pdf_ok["status"] == "PASS"
    assert m_pdf_ok["pdf_total_pages"] == 122
    assert m_pdf_ok["pdf_numbered_pages"] == 115

    _create_synthetic_pdf_with_pages(deliv_dir / "Memoire.pdf", total_pages=80, roman_count=5)
    c_pdf_bad, _ = verifie_memoire._check_ca01(
        units_to_check=[],
        unit_texts={},
        is_partial=True,
        check_deliverables=True,
        manifest=manifest,
        memoire_root=mroot,
        deliverables_dir=deliv_dir,
    )
    assert c_pdf_bad["status"] == "FAIL"


def test_verifie_ca02_prd_headings_order(tmp_path: Path) -> None:
    repo_root, mroot = _setup_synthetic_memoire(tmp_path)
    ch01_path = mroot / "atelier" / "manuscrit" / "ch01-introduction.md"
    orig = ch01_path.read_text(encoding="utf-8")
    # Supprimer un H3 obligatoire
    broken = orig.replace("### 1.1.2 ", "### 1.1.9 ")
    ch01_path.write_text(broken, encoding="utf-8")

    rc, rep = verifie_memoire.run_verification(
        memoire_root=mroot,
        repo_root=repo_root,
        partiel=True,
        units=["ch01"],
        git_runner=_ok_git_runner,
    )
    assert rc == 1
    assert rep["checks"]["CA-02"]["status"] == "FAIL"


def test_verifie_ca03_citations_simple_grouped_and_bounds(tmp_path: Path) -> None:
    repo_root, mroot = _setup_synthetic_memoire(tmp_path)
    ch01_path = mroot / "atelier" / "manuscrit" / "ch01-introduction.md"
    orig = ch01_path.read_text(encoding="utf-8")

    # Cas positif avec citation groupée ; et préface en chiffres romains
    ch01_path.write_text(
        orig + "\n\nSynthèse croisée [Weske, 2024, §2.4.4, p. 55 ; Huang, 2025, Preface, p. xi].\n",
        encoding="utf-8",
    )
    _, rep_ok = verifie_memoire.run_verification(
        memoire_root=mroot,
        repo_root=repo_root,
        partiel=True,
        units=["ch01"],
        git_runner=_ok_git_runner,
    )
    assert rep_ok["checks"]["CA-03"]["status"] == "PASS", rep_ok["checks"]["CA-03"]["errors"]

    # Cas négatif : section inexistante + page hors plage + auteur externe [Smith, 2023]
    ch01_path.write_text(
        orig
        + "\n\nErreur 1 [Weske, 2024, §99.9, p. 55].\n"
        + "Erreur 2 [Weske, 2024, §2.4.4, p. 999].\n"
        + "Erreur 3 [Smith, 2023] et (Dupont, 2022) et [1].\n",
        encoding="utf-8",
    )
    rc_bad, rep_bad = verifie_memoire.run_verification(
        memoire_root=mroot,
        repo_root=repo_root,
        partiel=True,
        units=["ch01"],
        git_runner=_ok_git_runner,
    )
    assert rc_bad == 1
    assert rep_bad["checks"]["CA-03"]["status"] == "FAIL"
    assert len(rep_bad["checks"]["CA-03"]["errors"]) >= 4


def test_verifie_ca03_math_brackets_and_external_bypasses(tmp_path: Path) -> None:
    repo_root, mroot = _setup_synthetic_memoire(tmp_path)
    ch01_path = mroot / "atelier" / "manuscrit" / "ch01-introduction.md"
    orig = ch01_path.read_text(encoding="utf-8")

    # Cas positif : bornes mathématiques et mentions normatives légitimes
    ch01_path.write_text(
        orig
        + "\n\nLa probabilité appartient à $[0, 1]$ et $$[1, 2]$$ selon (ISO 9001), (ISO 2024) et (Figure 1.1).\n",
        encoding="utf-8",
    )
    _, rep_ok = verifie_memoire.run_verification(
        memoire_root=mroot,
        repo_root=repo_root,
        partiel=True,
        units=["ch01"],
        git_runner=_ok_git_runner,
    )
    assert rep_ok["checks"]["CA-03"]["status"] == "PASS", rep_ok["checks"]["CA-03"]["errors"]

    # Cas négatif : contournements (Dupont 2023) sans virgule et [1, p. 12]
    ch01_path.write_text(
        orig + "\n\nContournement externe (Dupont 2023) et style numérique [1, p. 12].\n",
        encoding="utf-8",
    )
    rc_bad, rep_bad = verifie_memoire.run_verification(
        memoire_root=mroot,
        repo_root=repo_root,
        partiel=True,
        units=["ch01"],
        git_runner=_ok_git_runner,
    )
    assert rc_bad == 1
    assert rep_bad["checks"]["CA-03"]["status"] == "FAIL"
    errs = rep_bad["checks"]["CA-03"]["errors"]
    assert any("Dupont 2023" in e for e in errs)
    assert any("1, p. 12" in e for e in errs)


def test_verifie_ca03_particles_multi_authors_semicolon_and_month_exclusions(tmp_path: Path) -> None:
    repo_root, mroot = _setup_synthetic_memoire(tmp_path)
    ch01_path = mroot / "atelier" / "manuscrit" / "ch01-introduction.md"
    orig = ch01_path.read_text(encoding="utf-8")

    # Cas positif : mois français, noms de repères et citations corpus légitimes
    ch01_path.write_text(
        orig
        + "\n\nDonnées publiées en (Décembre 2024), (Tableau 2024), (Chapitre 2025), "
        + "(Édition 2024) et (Printemps 2025) selon [Weske, 2024, §1.1, p. 4].\n",
        encoding="utf-8",
    )
    _, rep_ok = verifie_memoire.run_verification(
        memoire_root=mroot,
        repo_root=repo_root,
        partiel=True,
        units=["ch01"],
        git_runner=_ok_git_runner,
    )
    assert rep_ok["checks"]["CA-03"]["status"] == "PASS", rep_ok["checks"]["CA-03"]["errors"]

    # Cas négatif : particule minuscule, liste de 3 auteurs, multi-segments ; et IEEE multi-segments
    ch01_path.write_text(
        orig
        + "\n\nFuites (van der Aalst, 2016), (Dupont, Martin & Lee, 2021), "
        + "(Dupont 2023; Martin 2024) et [1, p. 12; 2, p. 15].\n",
        encoding="utf-8",
    )
    rc_bad, rep_bad = verifie_memoire.run_verification(
        memoire_root=mroot,
        repo_root=repo_root,
        partiel=True,
        units=["ch01"],
        git_runner=_ok_git_runner,
    )
    assert rc_bad == 1
    assert rep_bad["checks"]["CA-03"]["status"] == "FAIL"
    errs = rep_bad["checks"]["CA-03"]["errors"]
    assert any("van der Aalst, 2016" in e for e in errs), errs
    assert any("Dupont, Martin & Lee, 2021" in e for e in errs), errs
    assert any("Dupont 2023; Martin 2024" in e for e in errs), errs
    assert any("1, p. 12; 2, p. 15" in e for e in errs), errs


def test_verifie_ca03_no_redos_on_long_parenthetical_lists(tmp_path: Path) -> None:
    payloads = [
        "(" + ", ".join(["Gouvernance"] * 25) + " sans date)",
        "(" + ", ".join(["De La Gouvernance"] * 25) + " sans date)",
        "(" + " ".join(["Gouvernance"] * 25) + " sans date)",
    ]
    for payload in payloads:
        t0 = time.perf_counter()
        match = verifie_memoire.PAREN_EXTERNAL_CITE_RE.search(payload)
        dt = time.perf_counter() - t0
        assert match is None
        assert dt < 0.05, f"Latence ReDoS excessive ({dt:.4f}s) sur {payload[:40]!r}"

    repo_root, mroot = _setup_synthetic_memoire(tmp_path)
    ch01_path = mroot / "atelier" / "manuscrit" / "ch01-introduction.md"
    orig = ch01_path.read_text(encoding="utf-8")

    # Cas positifs : préfixe devant repère interne, conjonction temporelle, sigle, auteur corpus
    ch01_path.write_text(
        orig
        + "\n\nSynthèse (voir Tableau 2024), (Tableau 2024), (Depuis 2024, cela change), "
        + "(ISO 2024) et (Weske, 2024).\n",
        encoding="utf-8",
    )
    _, rep_ok = verifie_memoire.run_verification(
        memoire_root=mroot,
        repo_root=repo_root,
        partiel=True,
        units=["ch01"],
        git_runner=_ok_git_runner,
    )
    assert rep_ok["checks"]["CA-03"]["status"] == "PASS", rep_ok["checks"]["CA-03"]["errors"]

    # Cas négatifs : citations externes précédées de voir / cf. / e.g.
    ch01_path.write_text(
        orig
        + "\n\nFuites (voir Dupont, 2023), (cf. Martin, 2024) et (e.g. Lee, 2022).\n",
        encoding="utf-8",
    )
    rc_bad, rep_bad = verifie_memoire.run_verification(
        memoire_root=mroot,
        repo_root=repo_root,
        partiel=True,
        units=["ch01"],
        git_runner=_ok_git_runner,
    )
    assert rc_bad == 1
    assert rep_bad["checks"]["CA-03"]["status"] == "FAIL"
    errs = rep_bad["checks"]["CA-03"]["errors"]
    assert any("voir Dupont, 2023" in e for e in errs), errs
    assert any("cf. Martin, 2024" in e for e in errs), errs
    assert any("e.g. Lee, 2022" in e for e in errs), errs


def test_verifie_ca03_semicolon_vectors_no_redos_and_extended_prefixes(tmp_path: Path) -> None:
    semicolon_vectors = [
        ("vec_a_unclosed", "(" + "; ".join(["Gouvernance, 2024,  "] * 50), False),
        ("vec_b_unclosed", "(" + "; ".join(["Dupont, 2024, p. 1 "] * 50), False),
        ("vec_b_closed", "(" + "; ".join(["Dupont, 2024, p. 1 "] * 50) + "; note)", True),
    ]
    for label, payload, expect_ca03_fail in semicolon_vectors:
        t0 = time.perf_counter()
        _ = verifie_memoire.PAREN_EXTERNAL_CITE_RE.search(payload)
        dt_re = time.perf_counter() - t0
        assert dt_re < 0.05, f"Latence PAREN_EXTERNAL_CITE_RE excessive ({dt_re:.4f}s) sur {label}"

        t1 = time.perf_counter()
        ca03_res, _, _ = verifie_memoire._check_ca03(
            units_to_check=[{"unit_id": "ch01", "kind": "chapter"}],
            unit_texts={"ch01": payload},
            corpus_index={"books": {}},
        )
        dt_ca03 = time.perf_counter() - t1
        assert dt_ca03 < 0.05, f"Latence _check_ca03 excessive ({dt_ca03:.4f}s) sur {label}"
        assert ca03_res["status"] == ("FAIL" if expect_ca03_fail else "PASS")

    # Non-ReDoS de mask_math_preserve_lines sur chaîne non fermée de backslashes
    t_math = time.perf_counter()
    masked = verifie_memoire.mask_math_preserve_lines("$" + ("\\" * 50))
    dt_math = time.perf_counter() - t_math
    assert dt_math < 0.05, f"Latence mask_math_preserve_lines excessive ({dt_math:.4f}s)"
    assert masked == "$" + ("\\" * 50)

    repo_root, mroot = _setup_synthetic_memoire(tmp_path)
    ch01_path = mroot / "atelier" / "manuscrit" / "ch01-introduction.md"
    orig = ch01_path.read_text(encoding="utf-8")

    # Cas positifs : exclusions préservées
    ch01_path.write_text(
        orig
        + "\n\nContrôle (Décembre 2024), (Tableau 2024), (Depuis 2024, cela change), "
        + "(ISO 2024), (voir aussi Tableau 2024) et (Weske, 2024).\n",
        encoding="utf-8",
    )
    _, rep_ok = verifie_memoire.run_verification(
        memoire_root=mroot,
        repo_root=repo_root,
        partiel=True,
        units=["ch01"],
        git_runner=_ok_git_runner,
    )
    assert rep_ok["checks"]["CA-03"]["status"] == "PASS", rep_ok["checks"]["CA-03"]["errors"]

    # Cas négatifs : initiales et préfixes étendus
    ch01_path.write_text(
        orig
        + "\n\nFuites (J. Smith, 2021), (selon Dupont, 2023), (voir aussi Dupont, 2023), "
        + "(p. ex. Dupont, 2023), (par exemple Dupont, 2023), (d'après Martin, 2024), "
        + "(adapted from Lee, 2022) et (cf., Martin, 2024).\n",
        encoding="utf-8",
    )
    rc_bad, rep_bad = verifie_memoire.run_verification(
        memoire_root=mroot,
        repo_root=repo_root,
        partiel=True,
        units=["ch01"],
        git_runner=_ok_git_runner,
    )
    assert rc_bad == 1
    assert rep_bad["checks"]["CA-03"]["status"] == "FAIL"
    errs = rep_bad["checks"]["CA-03"]["errors"]
    for expected in (
        "J. Smith, 2021",
        "selon Dupont, 2023",
        "voir aussi Dupont, 2023",
        "p. ex. Dupont, 2023",
        "par exemple Dupont, 2023",
        "d'après Martin, 2024",
        "adapted from Lee, 2022",
        "cf., Martin, 2024",
    ):
        assert any(expected in e for e in errs), f"Manquant {expected!r} dans {errs}"


def test_verifie_ca04_required_prd_anchors_coverage(tmp_path: Path) -> None:
    import re as _re

    repo_root, mroot = _setup_synthetic_memoire(tmp_path)
    ch01_path = mroot / "atelier" / "manuscrit" / "ch01-introduction.md"
    txt = ch01_path.read_text(encoding="utf-8")
    # Retirer toute référence à Weske 2.6.1
    txt = _re.sub(r"\[Weske,\s*2024,\s*§2\.6\.1[^\]]*\]", "", txt)
    ch01_path.write_text(txt, encoding="utf-8")

    rc, rep = verifie_memoire.run_verification(
        memoire_root=mroot,
        repo_root=repo_root,
        partiel=True,
        units=["ch01"],
        git_runner=_ok_git_runner,
    )
    assert rc == 1
    assert rep["checks"]["CA-04"]["status"] == "FAIL"
    assert any("2.6.1" in e for e in rep["checks"]["CA-04"]["errors"])


def test_verifie_ca05_figure_callout_before_image_and_liminaire(tmp_path: Path) -> None:
    repo_root, mroot = _setup_synthetic_memoire(tmp_path)
    ch01_path = mroot / "atelier" / "manuscrit" / "ch01-introduction.md"
    txt = ch01_path.read_text(encoding="utf-8")
    # Retirer l'appel en prose avant Fig-1.1
    txt = txt.replace("La Figure 1.1 synthétise cette articulation conceptuelle.", "Le schéma ci-dessous illustre ce point.")
    ch01_path.write_text(txt, encoding="utf-8")

    rc1, rep1 = verifie_memoire.run_verification(
        memoire_root=mroot,
        repo_root=repo_root,
        partiel=True,
        units=["ch01"],
        git_runner=_ok_git_runner,
    )
    assert rc1 == 1
    assert rep1["checks"]["CA-05"]["status"] == "FAIL"

    # Retirer Figure 7.3 de la Liste des figures dans 00-liminaire.md
    lim_path = mroot / "atelier" / "manuscrit" / "00-liminaire.md"
    lim_txt = lim_path.read_text(encoding="utf-8").replace("Figure 7.3", "Entrée supprimée")
    lim_path.write_text(lim_txt, encoding="utf-8")
    rc2, rep2 = verifie_memoire.run_verification(
        memoire_root=mroot,
        repo_root=repo_root,
        partiel=True,
        units=["liminaire"],
        git_runner=_ok_git_runner,
    )
    assert rc2 == 1
    assert any("7.3" in e for e in rep2["checks"]["CA-05"]["errors"])


def test_verifie_ca06_pc_sqd_and_broken_internal_refs(tmp_path: Path) -> None:
    repo_root, mroot = _setup_synthetic_memoire(tmp_path)
    ch04_path = mroot / "atelier" / "manuscrit" / "ch04-modelisation.md"
    txt = ch04_path.read_text(encoding="utf-8")
    # Supprimer SQD2 et injecter un renvoi cassé §9.9 et Annexe Z
    txt = txt.replace("SQD2", "Question locale")
    txt += "\n\nVoir la section §9.9 ainsi que l'Annexe Z et le Chapitre 9.\n"
    ch04_path.write_text(txt, encoding="utf-8")

    rc, rep = verifie_memoire.run_verification(
        memoire_root=mroot,
        repo_root=repo_root,
        partiel=True,
        units=["ch04"],
        git_runner=_ok_git_runner,
    )
    assert rc == 1
    errs = rep["checks"]["CA-06"]["errors"]
    assert any("SQD2" in e for e in errs)
    assert any("9.9" in e for e in errs)
    assert any("Annexe Z" in e for e in errs)


def test_verifie_ca07_markers_cliches_and_bullet_ratio(tmp_path: Path) -> None:
    repo_root, mroot = _setup_synthetic_memoire(tmp_path)
    ch01_path = mroot / "atelier" / "manuscrit" / "ch01-introduction.md"
    orig = ch01_path.read_text(encoding="utf-8")

    # Cas positif avec math LaTeX valide et dollar échappé
    ch01_path.write_text(
        orig + "\n\nLe modèle $N = (P, T, F)$ coûte 50 \\$ par exécution.\n",
        encoding="utf-8",
    )
    _, rep_ok = verifie_memoire.run_verification(
        memoire_root=mroot,
        repo_root=repo_root,
        partiel=True,
        units=["ch01"],
        git_runner=_ok_git_runner,
    )
    assert rep_ok["checks"]["CA-07"]["status"] == "PASS", rep_ok["checks"]["CA-07"]["errors"]

    # Cas négatif : TODO, cliché avec apostrophe courbe, ratio puces > 25 %, $100 non échappé
    bullets = "\n".join(f"- Point énuméré {i} sur l'architecture agentique." for i in range(600))
    ch01_path.write_text(
        orig
        + "\n\nTODO : compléter.\n\nÀ l’ère du numérique, le coût est de $100.\n\n"
        + bullets
        + "\n",
        encoding="utf-8",
    )
    rc_bad, rep_bad = verifie_memoire.run_verification(
        memoire_root=mroot,
        repo_root=repo_root,
        partiel=True,
        units=["ch01"],
        git_runner=_ok_git_runner,
    )
    assert rc_bad == 1
    assert rep_bad["checks"]["CA-07"]["status"] == "FAIL"
    assert len(rep_bad["checks"]["CA-07"]["errors"]) >= 4


def test_verifie_ca07_dollar_exact_line_numbers() -> None:
    body = (
        "Paragraphe initial.\n"
        "\n\n\n"
        "$$\n"
        "x = 1\n"
        "y = 2\n"
        "$$\n"
        "\n"
        "Coût observé : $100 non échappé.\n"
    )
    # yaml_offset = 4 -> ligne 1 du body = L5 ; ligne 10 du body = L14
    errs = verifie_memoire._check_unescaped_dollars("ch01", body, yaml_offset=4)
    assert len(errs) == 1
    assert "[ch01:L14]" in errs[0], errs

    # Intervalle monétaire sans espace autour de $ : doit être signalé, sans faux positif sur $1 - p$ / $1 - \alpha$ / $0,94$ / $x = 1$
    errs_range = verifie_memoire._check_unescaped_dollars("ch01", "Coût entre $50 et 60$ ici.\n", yaml_offset=0)
    assert len(errs_range) == 1
    assert "[ch01:L1]" in errs_range[0], errs_range
    errs_dash = verifie_memoire._check_unescaped_dollars("ch01", "Coût de $50 - 60$ ici.\n", yaml_offset=0)
    assert len(errs_dash) == 1
    assert "[ch01:L1]" in errs_dash[0], errs_dash
    assert verifie_memoire._check_unescaped_dollars("ch01", r"Probabilité complémentaire $1 - p$ et seuil $1 - \alpha$." + "\n", yaml_offset=0) == []
    assert verifie_memoire._check_unescaped_dollars("ch01", "Précision $0,94$ avec $x = 1$.\n", yaml_offset=0) == []
    assert verifie_memoire._check_unescaped_dollars("ch01", "Indice $0,94$ valide.\n", yaml_offset=0) == []
    assert len(verifie_memoire._check_unescaped_dollars("ch01", "Le coût est de $50$ et $60$.\n", yaml_offset=0)) == 1
    assert len(verifie_memoire._check_unescaped_dollars("ch01", "Coût unitaire de $50$ CAD.\n", yaml_offset=0)) == 1
    assert len(verifie_memoire._check_unescaped_dollars("ch01", "Budget de $50USD$ estimé.\n", yaml_offset=0)) == 1


def test_verifie_ca08_ngram_13_and_quote_40_limit(tmp_path: Path) -> None:
    repo_root, mroot = _setup_synthetic_memoire(tmp_path)
    # Placer un passage anglais de 20 mots dans weske.jsonl
    weske_jsonl = mroot / "atelier" / "corpus-texte" / "weske.jsonl"
    english_20 = (
        "business process management encompasses concepts methods and techniques to support "
        "the design administration configuration enactment and analysis of operational processes"
    )
    weske_jsonl.write_text(
        json.dumps({"book_id": "WESKE", "pdf_page": 21, "book_page": "4", "section_ids": ["1.1"], "text": english_20})
        + "\n",
        encoding="utf-8",
    )

    ch01_path = mroot / "atelier" / "manuscrit" / "ch01-introduction.md"
    orig = ch01_path.read_text(encoding="utf-8")

    # Cas positif : citation guillemetée <= 40 mots avec page exacte tolérée
    ch01_path.write_text(
        orig + f'\n\nComme le définit l\'auteur : "{english_20}" [Weske, 2024, §1.1, p. 4].\n',
        encoding="utf-8",
    )
    _, rep_ok = verifie_memoire.run_verification(
        memoire_root=mroot,
        repo_root=repo_root,
        partiel=True,
        units=["ch01"],
        git_runner=_ok_git_runner,
    )
    assert rep_ok["checks"]["CA-08"]["status"] == "PASS", rep_ok["checks"]["CA-08"]["errors"]

    # Cas négatif 1 : 13-gramme verbatim sans guillemets
    ch01_path.write_text(orig + f"\n\nSans guillemets : {english_20}.\n", encoding="utf-8")
    rc_ng, rep_ng = verifie_memoire.run_verification(
        memoire_root=mroot,
        repo_root=repo_root,
        partiel=True,
        units=["ch01"],
        git_runner=_ok_git_runner,
    )
    assert rc_ng == 1
    assert rep_ng["checks"]["CA-08"]["status"] == "FAIL"

    # Cas négatif 2 : citation guillemetée > 40 mots
    long_quote = " ".join(["mot"] * 45)
    ch01_path.write_text(
        orig + f'\n\n«{long_quote}» [Weske, 2024, §1.1, p. 4].\n',
        encoding="utf-8",
    )
    rc_q, rep_q = verifie_memoire.run_verification(
        memoire_root=mroot,
        repo_root=repo_root,
        partiel=True,
        units=["ch01"],
        git_runner=_ok_git_runner,
    )
    assert rc_q == 1
    assert rep_q["checks"]["CA-08"]["status"] == "FAIL"


def test_verifie_ca08_inline_code_masked_and_dehyphenated_jsonl(tmp_path: Path) -> None:
    repo_root, mroot = _setup_synthetic_memoire(tmp_path)
    weske_jsonl = mroot / "atelier" / "corpus-texte" / "weske.jsonl"
    huang_jsonl = mroot / "atelier" / "corpus-texte" / "huang.jsonl"

    weske_raw = (
        "a number of activi-\nties performed business processes are the key instrument to organize work"
    )
    huang_raw = (
        "modern block\xad\nchain architectures integrate real-\xad\nworld autonomous enterprise agent pipelines seamlessly across distributed systems"
    )
    weske_jsonl.write_text(
        json.dumps({"book_id": "WESKE", "pdf_page": 21, "book_page": "4", "section_ids": ["1.1"], "text": weske_raw})
        + "\n",
        encoding="utf-8",
    )
    huang_jsonl.write_text(
        json.dumps({"book_id": "HUANG", "pdf_page": 10, "book_page": "1", "section_ids": ["1.1"], "text": huang_raw})
        + "\n",
        encoding="utf-8",
    )

    ch01_path = mroot / "atelier" / "manuscrit" / "ch01-introduction.md"
    orig = ch01_path.read_text(encoding="utf-8")

    # Cas positif : 13-gramme placé dans du code inline ``...`` doit être masqué (PASS)
    inline_13 = "a number of activities performed business processes are the key instrument to organize"
    ch01_path.write_text(orig + f"\n\nExemple technique : `{inline_13}`.\n", encoding="utf-8")
    _, rep_ok = verifie_memoire.run_verification(
        memoire_root=mroot,
        repo_root=repo_root,
        partiel=True,
        units=["ch01"],
        git_runner=_ok_git_runner,
    )
    assert rep_ok["checks"]["CA-08"]["status"] == "PASS", rep_ok["checks"]["CA-08"]["errors"]

    # Cas négatif 1 : 13-gramme Weske dé-césuré (`activi-\nties` -> `activities`) en prose -> FAIL
    ch01_path.write_text(orig + f"\n\nEn prose : {inline_13}.\n", encoding="utf-8")
    rc_w, rep_w = verifie_memoire.run_verification(
        memoire_root=mroot,
        repo_root=repo_root,
        partiel=True,
        units=["ch01"],
        git_runner=_ok_git_runner,
    )
    assert rc_w == 1
    assert rep_w["checks"]["CA-08"]["status"] == "FAIL"

    # Cas négatif 2 : 13-gramme Huang dé-césuré (`block\xad\nchain` -> `blockchain`, `real-\xad\nworld` -> `real-world`) -> FAIL
    huang_13 = "modern blockchain architectures integrate real-world autonomous enterprise agent pipelines seamlessly across distributed"
    ch01_path.write_text(orig + f"\n\nEn prose : {huang_13} systems.\n", encoding="utf-8")
    rc_h, rep_h = verifie_memoire.run_verification(
        memoire_root=mroot,
        repo_root=repo_root,
        partiel=True,
        units=["ch01"],
        git_runner=_ok_git_runner,
    )
    assert rc_h == 1
    assert rep_h["checks"]["CA-08"]["status"] == "FAIL"


def test_verifie_ca09_blind_recollation_thresholds(tmp_path: Path) -> None:
    _, mroot = _setup_synthetic_memoire(tmp_path, with_all_units=False, with_figures=False)
    aq = mroot / "atelier" / "aq"

    items = [
        {"sample_id": f"CA09-{i:02d}", "book_id": ("WESKE", "VERNADAT", "HUANG")[(i - 1) // 10], "chapter": ((i - 1) % 7) + 1}
        for i in range(1, 31)
    ]
    (aq / "echantillon-ca09.json").write_text(
        json.dumps({"seed": 20261130, "count": 30, "items": items}),
        encoding="utf-8",
    )

    # Positif : 29 CONFORME + 1 ECART_MINEUR, 0 HALLUCINATION
    verdicts_ok = ["# Recollation aveugle (auditor_aveugle)"] + [
        f"- CA09-{i:02d} : {'CONFORME' if i < 30 else 'ECART_MINEUR'}" for i in range(1, 31)
    ]
    (aq / "recollation-aveugle.md").write_text("\n".join(verdicts_ok), encoding="utf-8")
    res_ok = verifie_memoire._check_ca09(check_deliverables=True, memoire_root=mroot)
    assert res_ok["status"] == "PASS"

    # Négatif 1 : 1 HALLUCINATION
    verdicts_h = ["# Recollation aveugle (auditor_aveugle)"] + [
        f"- CA09-{i:02d} : {'CONFORME' if i < 30 else 'HALLUCINATION'}" for i in range(1, 31)
    ]
    (aq / "recollation-aveugle.md").write_text("\n".join(verdicts_h), encoding="utf-8")
    res_h = verifie_memoire._check_ca09(check_deliverables=True, memoire_root=mroot)
    assert res_h["status"] == "FAIL"

    # Négatif 2 : 28/30 CONFORME (< 95 %)
    verdicts_low = ["# Recollation aveugle (auditor_aveugle)"] + [
        f"- CA09-{i:02d} : {'CONFORME' if i <= 28 else 'ECART_MINEUR'}" for i in range(1, 31)
    ]
    (aq / "recollation-aveugle.md").write_text("\n".join(verdicts_low), encoding="utf-8")
    res_low = verifie_memoire._check_ca09(check_deliverables=True, memoire_root=mroot)
    assert res_low["status"] == "FAIL"


def test_verifie_ca10_gitignore_and_transparency(tmp_path: Path) -> None:
    repo_root, mroot = _setup_synthetic_memoire(tmp_path)
    lim_txt = (mroot / "atelier" / "manuscrit" / "00-liminaire.md").read_text(encoding="utf-8")

    # 1. .gitignore incomplet
    (mroot / ".gitignore").write_text("atelier/corpus-pdf/\n", encoding="utf-8")
    res_gi = verifie_memoire._check_ca10(
        unit_texts={"liminaire": lim_txt},
        memoire_root=mroot,
        repo_root=repo_root,
        git_runner=_ok_git_runner,
    )
    assert res_gi["status"] == "FAIL"

    # Restaurer .gitignore, simuler fichier suivi dans corpus-texte/
    (mroot / ".gitignore").write_text("\n".join(verifie_memoire.EXPECTED_GITIGNORE_PATTERNS) + "\n", encoding="utf-8")

    def _leaked_git(args: list[str], cwd: Path) -> tuple[int, str, str]:
        if args[0] == "ls-files":
            return 0, "Sources/Memoire/atelier/corpus-texte/weske.jsonl\n", ""
        return 0, "", ""

    res_leak = verifie_memoire._check_ca10(
        unit_texts={"liminaire": lim_txt},
        memoire_root=mroot,
        repo_root=repo_root,
        git_runner=_leaked_git,
    )
    assert res_leak["status"] == "FAIL"

    # 3. Absence de `non-avis` dans l'Avant-propos
    res_no_na = verifie_memoire._check_ca10(
        unit_texts={"liminaire": lim_txt.replace("non-avis", "document général")},
        memoire_root=mroot,
        repo_root=repo_root,
        git_runner=_ok_git_runner,
    )
    assert res_no_na["status"] == "FAIL"


def test_verifie_ca11_deliverables_freshness_and_toc(tmp_path: Path) -> None:
    repo_root, mroot = _setup_synthetic_memoire(tmp_path)
    deliv_dir = repo_root / "Compendium"
    _create_synthetic_pdf_with_pages(deliv_dir / "Memoire.pdf", total_pages=120, roman_count=5)
    (deliv_dir / "Memoire.md").write_text("# Mémoire\n", encoding="utf-8")
    (mroot / "atelier" / "aq" / "rapport-visuel-pdf.md").write_text("# Visuel OK\n", encoding="utf-8")

    # Positif
    assert verifie_memoire._check_ca11(check_deliverables=True, memoire_root=mroot, deliverables_dir=deliv_dir)["status"] == "PASS"

    # Négatif 1 : rapport-visuel-pdf.md absent
    (mroot / "atelier" / "aq" / "rapport-visuel-pdf.md").unlink()
    assert verifie_memoire._check_ca11(check_deliverables=True, memoire_root=mroot, deliverables_dir=deliv_dir)["status"] == "FAIL"
    (mroot / "atelier" / "aq" / "rapport-visuel-pdf.md").write_text("# Visuel OK\n", encoding="utf-8")

    # Négatif 2 : Memoire.pdf sans signets TOC
    with pymupdf.open() as doc:
        doc.new_page().insert_text((72, 72), "Sans TOC")
        doc.save(deliv_dir / "Memoire.pdf")
    assert verifie_memoire._check_ca11(check_deliverables=True, memoire_root=mroot, deliverables_dir=deliv_dir)["status"] == "FAIL"

    # Négatif 3 : Memoire.pdf plus ancien que ch01
    _create_synthetic_pdf_with_pages(deliv_dir / "Memoire.pdf", total_pages=120, roman_count=5)
    ch01 = mroot / "atelier" / "manuscrit" / "ch01-introduction.md"
    now = time.time()
    os.utime(deliv_dir / "Memoire.pdf", (now - 100, now - 100))
    os.utime(ch01, (now, now))
    assert verifie_memoire._check_ca11(check_deliverables=True, memoire_root=mroot, deliverables_dir=deliv_dir)["status"] == "FAIL"


def test_verifie_ca12_git_isolation_detection(tmp_path: Path) -> None:
    repo_root, _ = _setup_synthetic_memoire(tmp_path, with_all_units=False, with_figures=False)

    # Positif : modifications uniquement sous Sources/Memoire/ (hors PRD.md), Compendium/Memoire.{md,pdf} et README autorisés
    def _git_allowed_only(args: list[str], cwd: Path) -> tuple[int, str, str]:
        if args[0] == "status":
            return (
                0,
                " M Sources/Memoire/atelier/outils/verifie_memoire.py\n"
                " M Compendium/Memoire.md\n"
                " M Compendium/Memoire.pdf\n"
                " M Compendium/README.md\n"
                " M Sources/README.md\n"
                " M Sources/gabarit-pdf/README.md\n"
                " M README.md\n"
                "R  Memoire/PRD.md -> Sources/Memoire/PRD.md\n",
                "",
            )
        return (
            0,
            "M\tSources/Memoire/atelier/outils/verifie_memoire.py\n"
            "M\tCompendium/Memoire.md\n"
            "M\tCompendium/Memoire.pdf\n"
            "M\tCompendium/README.md\n"
            "M\tSources/README.md\n"
            "M\tSources/gabarit-pdf/README.md\n"
            "M\tREADME.md\n"
            "R100\tMemoire/PRD.md\tSources/Memoire/PRD.md\n",
            "",
        )

    res_ok = verifie_memoire._check_ca12(
        check_deliverables=True,
        repo_root=repo_root,
        git_runner=_git_allowed_only,
        gabarit_runner=_ok_gabarit_runner,
    )
    assert res_ok["status"] == "PASS", res_ok["errors"]

    # Négatif 1 : modifications interdites hors périmètre (gabarit-pdf, Compendium.*, Tomes, Sources/Compendium, etc.)
    for forbidden_path in (
        "Sources/gabarit-pdf/compile_pdf.py",
        "Compendium/Compendium.pdf",
        "Compendium/Compendium.md",
        "Tomes/Tome 1.md",
        "Sources/Compendium/README.md",
        "Sources/Tomes/Tome 1/doc.md",
        "Sources/Cartographie/README.md",
    ):
        def _git_outside(args: list[str], cwd: Path, _p: str = forbidden_path) -> tuple[int, str, str]:
            if args[0] == "status":
                return 0, f" M {_p}\n", ""
            return 0, f"M\t{_p}\n", ""

        res_out = verifie_memoire._check_ca12(
            check_deliverables=False,
            repo_root=repo_root,
            git_runner=_git_outside,
            gabarit_runner=_ok_gabarit_runner,
        )
        assert res_out["status"] == "FAIL", f"Attendait FAIL pour {forbidden_path}"

    # Négatif 2 : modification de Sources/Memoire/PRD.md
    def _git_prd(args: list[str], cwd: Path) -> tuple[int, str, str]:
        if args[0] == "status":
            return 0, " M Sources/Memoire/PRD.md\n", ""
        return 0, "M\tSources/Memoire/PRD.md\n", ""

    res_prd = verifie_memoire._check_ca12(
        check_deliverables=False,
        repo_root=repo_root,
        git_runner=_git_prd,
        gabarit_runner=_ok_gabarit_runner,
    )
    assert res_prd["status"] == "FAIL"

    # Négatif 3 : renommage altéré de PRD.md (R099 != R100)
    def _git_prd_altered_rename(args: list[str], cwd: Path) -> tuple[int, str, str]:
        if args[0] == "status":
            return 0, "R  Memoire/PRD.md -> Sources/Memoire/PRD.md\n", ""
        return 0, "R099\tMemoire/PRD.md\tSources/Memoire/PRD.md\n", ""

    res_prd_alt = verifie_memoire._check_ca12(
        check_deliverables=False,
        repo_root=repo_root,
        git_runner=_git_prd_altered_rename,
        gabarit_runner=_ok_gabarit_runner,
    )
    assert res_prd_alt["status"] == "FAIL"


def test_verifie_mode_partiel_units_subset(tmp_path: Path) -> None:
    repo_root, mroot = _setup_synthetic_memoire(tmp_path, with_all_units=False, with_figures=True)
    manifest = _load_real_manifest()
    corpus_index = json.loads((mroot / "atelier" / "index" / "corpus-index.json").read_text(encoding="utf-8"))
    for u in manifest["units"]:
        if u["unit_id"] in ("ch01", "ch02"):
            (mroot / "atelier" / "manuscrit" / u["target_file"]).write_text(
                _build_valid_unit_markdown(u, manifest, corpus_index),
                encoding="utf-8",
            )

    rc, report = verifie_memoire.run_verification(
        memoire_root=mroot,
        repo_root=repo_root,
        partiel=True,
        units=["ch01", "ch02"],
        git_runner=_ok_git_runner,
    )
    assert rc == 0, report["checks"]
    assert report["units_checked"] == ["ch01", "ch02"]
    assert report["checks"]["CA-09"]["status"] == "SKIPPED"
    assert report["checks"]["CA-11"]["status"] == "SKIPPED"
    assert (mroot / "atelier" / "aq" / "rapport-verifie.json").is_file()


# =============================================================================
# 23–24 : echantillon_aq.py
# =============================================================================


def test_echantillon_aq_stratified_deterministic_and_grouped(tmp_path: Path) -> None:
    _, mroot = _setup_synthetic_memoire(tmp_path, with_all_units=True, with_figures=True)
    # Ajouter des phrases distinctes dans chaque chapitre (dont citations groupées ;)
    extra_sentences = [
        "La médiation formelle unifie les flux d'exécution [Weske, 2024, §2.4.4, p. 55].",
        "L'alignement fédéré préserve l'autonomie locale [Vernadat et al., 2025, §3.1.2, p. 83].",
        "La couche cognitive planifie les actions [Huang, 2025, §2.1, p. 24].",
        "La chorégraphie croisée couple processus et agents [Weske, 2024, §4.7.2, p. 198 ; Vernadat et al., 2025, §4.4.1, p. 115 ; Huang, 2025, §3.2.4, p. 57].",
        "Le contrôle zéro-confiance sécurise les échanges [Huang, 2025, §12.3, p. 385].",
        "La gouvernance industrielle relie les systèmes patrimoniaux [Vernadat et al., 2025, §1.1, p. 4].",
        "Les fondements BPM encadrent la terminaison [Weske, 2024, §1.1, p. 4].",
    ]
    for ch_idx in range(1, 8):
        u = next(x for x in _load_real_manifest()["units"] if x["unit_id"] == f"ch0{ch_idx}")
        p = mroot / "atelier" / "manuscrit" / u["target_file"]
        p.write_text(p.read_text(encoding="utf-8") + "\n\n" + "\n\n".join(extra_sentences) + "\n", encoding="utf-8")

    out1 = tmp_path / "out1.json"
    out2 = tmp_path / "out2.json"
    rc1, p1, _ = echantillon_aq.run_sampling(memoire_root=mroot, seed=20261130, count=30, output=out1)
    rc2, p2, _ = echantillon_aq.run_sampling(memoire_root=mroot, seed=20261130, count=30, output=out2)

    assert rc1 == 0 and rc2 == 0
    assert out1.read_bytes() == out2.read_bytes()
    assert p1["count"] == 30
    assert p1["stratification"]["by_book"] == {"WESKE": 10, "VERNADAT": 10, "HUANG": 10}
    assert p1["stratification"]["chapters_covered"] == [1, 2, 3, 4, 5, 6, 7]

    # Vérifier unicité des phrases tirées et présence des extraits JSONL
    seen_sentences: set[tuple[str, int, str]] = set()
    for it in p1["items"]:
        skey = (it["unit_id"], it["line_number"], it["sentence"])
        assert skey not in seen_sentences
        seen_sentences.add(skey)
        assert len(it["corpus_excerpts"]) >= 1
        assert it["corpus_excerpts"][0]["text"]


def test_echantillon_aq_insufficient_pool_returns_1(tmp_path: Path) -> None:
    _, mroot = _setup_synthetic_memoire(tmp_path, with_all_units=True, with_figures=True)
    # Remplacer tous les chapitres par du texte contenant uniquement des citations WESKE (0 HUANG, 0 VERNADAT)
    for u in _load_real_manifest()["units"]:
        if u["kind"] == "chapter":
            p = mroot / "atelier" / "manuscrit" / u["target_file"]
            p.write_text(
                f"# {u['h1_title']}\n\nUne seule phrase citée [Weske, 2024, §1.1, p. 4].\n",
                encoding="utf-8",
            )

    rc = echantillon_aq.main(
        ["--memoire-root", str(mroot), "--seed", "20261130", "--count", "30", "--output", str(tmp_path / "out.json")]
    )
    assert rc == 1


def test_echantillon_aq_ignores_inline_code_and_markdown_links(tmp_path: Path) -> None:
    _, mroot = _setup_synthetic_memoire(tmp_path, with_all_units=False, with_figures=False)
    corpus_index = json.loads((mroot / "atelier" / "index" / "corpus-index.json").read_text(encoding="utf-8"))
    raw = (
        "Exemple `[Weske, 2024, §1.1, p. 4]` dans `config.json` suivi d'un texte. "
        "Voir aussi [texte [Weske, 2024, §1.1, p. 4]](https://example.com) et ![alt [Weske, 2024, §1.1, p. 4]](fig.svg).\n\n"
        "Phrase légitime contenant `v1.2.3` et une citation réelle [Weske, 2024, §1.1, p. 4].\n"
    )
    cands = echantillon_aq._extract_candidates_from_chapter(
        unit_id="ch01",
        chapter_num=1,
        raw_text=raw,
        corpus_index=corpus_index,
    )
    assert len(cands) == 1
    assert cands[0]["sentence"] == "Phrase légitime contenant `v1.2.3` et une citation réelle [Weske, 2024, §1.1, p. 4]."
    assert cands[0]["line_number"] == 3


# =============================================================================
# 25 : manifest.json SSOT + codes de sortie CLI
# =============================================================================


def test_manifest_ssot_completeness_and_cli_exit_codes(tmp_path: Path) -> None:
    manifest = _load_real_manifest()
    units = manifest["units"]
    assert len(units) == 13

    chapters = [u for u in units if u["kind"] == "chapter"]
    assert len(chapters) == 7
    assert sum(len(c["sections"]) for c in chapters) == 26
    assert sum(len(s["subsections"]) for c in chapters for s in c["sections"]) == 73

    biblio = next(u for u in units if u["kind"] == "biblio")
    assert len(biblio["sections_h2"]) == 2
    annexes = [u for u in units if u["kind"] == "annexe"]
    assert len(annexes) == 4

    assert len(manifest["figures"]) == 29
    body_target = sum(int(u["target_words"]) for u in units if u["unit_id"] != "liminaire")
    total_target = sum(int(u["target_words"]) for u in units)
    assert body_target == 40700
    assert total_target == 43200

    corpus_index = json.loads(REAL_CORPUS_INDEX_PATH.read_text(encoding="utf-8"))
    for ch in chapters:
        for sec in ch["sections"]:
            for bid, reqs in sec["required_anchors"].items():
                for req in reqs:
                    assert req in corpus_index["books"][bid]["sections"], f"Ancrage inconnu: {bid} {req}"

    # Codes de sortie 2 lorsque prérequis manquant
    empty_mroot = tmp_path / "missing_all"
    empty_mroot.mkdir()
    assert verifie_memoire.main(["--memoire-root", str(empty_mroot)]) == 2
    assert echantillon_aq.main(["--memoire-root", str(empty_mroot)]) == 2


def test_verifie_strict_full_13_units_and_deliverables(tmp_path: Path) -> None:
    repo_root, mroot = _setup_synthetic_memoire(tmp_path, with_all_units=True, with_figures=True)
    aq = mroot / "atelier" / "aq"
    deliv_dir = repo_root / "Compendium"

    # Assembler Compendium/Memoire.md réel, créer PDF 122 p. valide et artefacts CA-09 / CA-11
    assemble_memoire.assemble_markdown(memoire_root=mroot, repo_root=repo_root)
    _create_synthetic_pdf_with_pages(deliv_dir / "Memoire.pdf", total_pages=122, roman_count=5)
    (aq / "rapport-visuel-pdf.md").write_text("# Rapport visuel PDF\n\nInspection OK.\n", encoding="utf-8")

    items = [
        {"sample_id": f"CA09-{i:02d}", "book_id": ("WESKE", "VERNADAT", "HUANG")[(i - 1) // 10], "chapter": ((i - 1) % 7) + 1}
        for i in range(1, 31)
    ]
    (aq / "echantillon-ca09.json").write_text(
        json.dumps({"seed": 20261130, "count": 30, "items": items}),
        encoding="utf-8",
    )
    (aq / "recollation-aveugle.md").write_text(
        "# Recollation aveugle (auditor_aveugle)\n\n"
        + "\n".join(f"- CA09-{i:02d} : CONFORME" for i in range(1, 31))
        + "\n",
        encoding="utf-8",
    )

    rc, report = verifie_memoire.run_verification(
        memoire_root=mroot,
        repo_root=repo_root,
        strict=True,
        check_deliverables=True,
        git_runner=_ok_git_runner,
        gabarit_runner=_ok_gabarit_runner,
    )
    assert rc == 0, {k: v["errors"] for k, v in report["checks"].items() if v["status"] != "PASS"}
    assert report["overall_status"] == "PASS"
    assert len(report["units_checked"]) == 13
    for cid in (f"CA-{i:02d}" for i in range(1, 13)):
        assert report["checks"][cid]["status"] == "PASS", f"{cid}: {report['checks'][cid]}"
