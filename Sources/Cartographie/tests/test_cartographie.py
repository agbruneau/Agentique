"""Suite de tests automatisés pour la cartographie interactive unifiée
Compendium (« Interopérabilité et Automatisation Agentique au sein des
écosystèmes d'entreprise ») + Mémoire professionnel (« Orchestration formelle
et interopérabilité multidimensionnelle des systèmes multi-agents autonomes »).

Couvre :
- l'extraction structurelle CommonMark stricte des 25 sections (`15` Compendium
  `R`, `LIM`, `P01`–`P12`, `ANN` + `10` Mémoire `M-LIM`, `M-C01`–`M-C07`,
  `M-BIB`, `M-ANN`), `55` unités (`42` Compendium + `13` Mémoire `mem-*`),
  titres et lignes lus dynamiquement sur `Compendium/Compendium.md` et
  `Compendium/Memoire.md`, et parité TOC `126/126` sur `Memoire.pdf` (`147` p.,
  `1 026` p. combinées) ;
- l'absence de faux positifs dans les blocs de code clôturés et la couverture
  des identifiants `SCH-*`, `SRC-*`, `POR-*`, `SIG-*`, `INI-*` ;
- la complétude des `140` schémas compilés du Compendium (`58` PlantUML,
  `23` Mermaid, `59` SVG) et des `30` figures du Mémoire (`FIG-MEM-1.1`..
  `FIG-MEM-7.3` : `17` SVG, `10` PlantUML, `3` Mermaid) = `170` figures ;
- l'intégrité du graphe transversal unifié (`392` nœuds dont `272` thèmes =
  `260` Compendium + `12` `THM_mem-*`, `Niv. 1..4 = 1/13/49/120`, `640`
  relations dont `24` `REL_MEM_*`, `300` cellules `12 × 25`, `414` glossaire
  dont homonymes `SOA`/`SoA` et `CPO`/`CPO` distincts, `memoire_evidence`
  `PC`/`SQD1..3` + `WESKE`/`VERNADAT`/`HUANG` + `CA-01..12` `12/12 PASS` +
  `L1..L7` + `LCIM0..4`, `265` traçabilité, `85` jalons, `6` parcours dont
  `memoire-orchestration`, `0` fuite `corpus-pdf/` ou `corpus-texte/`) ;
- la suppression définitive de l'ancienne carte `...du Corpus.html` et de
  `donnees/shards/` ;
- l'échappement sûr du JSON embarqué dans `<script>` et l'autonomie `file://`
  stricte (`0` CDN / requête réseau, UTF-8 sans BOM, LF stricts) ;
- la validation syntaxique et fonctionnelle DOM complète des `4` vues et
  `6` sous-onglets Concordance sous `Node.js`.
"""

from __future__ import annotations

import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
from urllib.parse import unquote

import pytest

REPO_ROOT = Path(__file__).resolve().parents[3]
CARTO_DIR = REPO_ROOT / "Sources" / "Cartographie"
DONNEES_DIR = CARTO_DIR / "donnees"
OUTILS_DIR = CARTO_DIR / "outils"
HTML_PATH = CARTO_DIR / "MindMap - Cartographie thématique du Compendium.html"
OLD_HTML_PATH = CARTO_DIR / "MindMap - Cartographie thématique du Corpus.html"
OLD_SHARDS_DIR = DONNEES_DIR / "shards"

COMPENDIUM_SECTIONS = [
    "R", "LIM", "P01", "P02", "P03", "P04", "P05", "P06",
    "P07", "P08", "P09", "P10", "P11", "P12", "ANN",
]
MEMOIRE_SECTIONS = [
    "M-LIM", "M-C01", "M-C02", "M-C03", "M-C04",
    "M-C05", "M-C06", "M-C07", "M-BIB", "M-ANN",
]
MEMOIRE_UNITS = [
    "mem-00-liminaire",
    "mem-ch01", "mem-ch02", "mem-ch03", "mem-ch04",
    "mem-ch05", "mem-ch06", "mem-ch07",
    "mem-08-bibliographie",
    "mem-annexe-a", "mem-annexe-b", "mem-annexe-c", "mem-annexe-d",
]

sys.path.insert(0, str(OUTILS_DIR))
import compiler_mindmap as cm  # noqa: E402
import extraire_structure as es  # noqa: E402
import index_pdf_compendium as ipc  # noqa: E402


def _walk_struct_tree(nodes: list[dict]) -> list[dict]:
    out: list[dict] = []
    for n in nodes:
        out.append(n)
        out.extend(_walk_struct_tree(n.get("children", [])))
    return out


def _actual_compendium_pdf_pages() -> int:
    import pymupdf

    pdf_path = REPO_ROOT / "Compendium" / "Compendium.pdf"
    assert pdf_path.is_file(), f"Compendium.pdf introuvable : {pdf_path}"
    with pymupdf.open(pdf_path) as doc:
        return int(doc.page_count)


def _actual_memoire_pdf_info() -> tuple[int, list]:
    import pymupdf

    pdf_path = REPO_ROOT / "Compendium" / "Memoire.pdf"
    assert pdf_path.is_file(), f"Memoire.pdf introuvable : {pdf_path}"
    with pymupdf.open(pdf_path) as doc:
        return int(doc.page_count), list(doc.get_toc())


# ---------------------------------------------------------------------------
# 1. Tests unitaires du parseur CommonMark et de l'échappement HTML/JS
# ---------------------------------------------------------------------------
def test_commonmark_fenced_code_strict_parser() -> None:
    sample = [
        "# Vrai titre 1",
        "```python",
        "# commentaire python",
        "## faux titre",
        "```",
        "````markdown",
        "```bash",
        "# commentaire dans bloc imbriqué 4 backticks",
        "```",
        "# encore dans le bloc 4 backticks",
        "````",
        "~~~yaml",
        "# commentaire tilde",
        "~~~ non-fermeture car info",
        "# toujours dans tilde",
        "~~~~",
        "## Vrai titre 2 ###",
        "### C#",
        "    # bloc indenté 4 espaces ignoré",
        "#hashtag_sans_espace",
    ]
    headings, blocks, _ = es.parse_markdown_lines(sample)
    assert headings == [
        (1, 1, "Vrai titre 1"),
        (17, 2, "Vrai titre 2"),
        (18, 3, "C#"),
    ]
    assert len(blocks) == 3
    assert blocks[1].fence_length == 4
    assert blocks[2].fence_char == "~"


def test_commonmark_backtick_info_string_cannot_contain_backticks() -> None:
    sample = [
        "```foo`bar",
        "# Vrai titre car ligne précédente est du texte inline",
    ]
    headings, blocks, _ = es.parse_markdown_lines(sample)
    assert len(blocks) == 0
    assert headings == [(2, 1, "Vrai titre car ligne précédente est du texte inline")]


def test_script_json_escaping_safety() -> None:
    payload = {"text": "</script><script>alert(1)</script><!--x-->\u2028\u2029"}
    raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    escaped = cm.escape_json_for_script(raw)
    assert "</" not in escaped
    assert "<!--" not in escaped
    assert "\u2028" not in escaped
    assert "\u2029" not in escaped
    assert json.loads(escaped) == payload


# ---------------------------------------------------------------------------
# 2. Suppression des artefacts obsolètes & extraction structurelle unifiée
# ---------------------------------------------------------------------------
def test_legacy_corpus_mindmap_and_tome_shards_removed() -> None:
    assert not OLD_HTML_PATH.exists(), f"Ancien fichier HTML encore présent : {OLD_HTML_PATH}"
    assert not OLD_SHARDS_DIR.exists(), f"Ancien dossier shards/ encore présent : {OLD_SHARDS_DIR}"


def test_structure_covers_compendium_15_sections_and_42_units() -> None:
    struct_path = DONNEES_DIR / "structure-integrale.json"
    assert struct_path.is_file()
    data = json.loads(struct_path.read_text(encoding="utf-8"))

    comp_md_path = REPO_ROOT / "Compendium" / "Compendium.md"
    comp_lines = comp_md_path.read_text(encoding="utf-8").splitlines()
    actual_md_lines = len(comp_lines)
    actual_pdf_pages = _actual_compendium_pdf_pages()
    raw_comp_headings, _, comp_code_lines = es.parse_markdown_lines(comp_lines)
    actual_comp_headings = len(raw_comp_headings)

    mem_md_path = REPO_ROOT / "Compendium" / "Memoire.md"
    mem_lines = mem_md_path.read_text(encoding="utf-8").splitlines()
    actual_mem_lines = len(mem_lines)
    actual_mem_pages, mem_toc = _actual_memoire_pdf_info()
    raw_mem_headings, _, mem_code_lines = es.parse_markdown_lines(mem_lines)
    actual_mem_headings = len(raw_mem_headings)

    assert actual_md_lines >= 7000
    assert actual_pdf_pages >= 700
    assert actual_comp_headings >= 350
    assert actual_mem_pages == 147
    assert len(mem_toc) == 126
    assert actual_pdf_pages + actual_mem_pages == 1026

    totals = data["totals"]
    assert totals["files"] == 25
    assert totals["sections"] == 25
    assert totals["compendium_sections"] == 15
    assert totals["memoire_sections"] == 10
    assert totals["compendium_units_mapped"] == 42
    assert totals["memoire_units_mapped"] == 13
    assert totals["combined_units_mapped"] == 55
    assert totals["compendium_lines"] == actual_md_lines
    assert totals["compendium_headings"] == actual_comp_headings
    assert totals["compendium_pdf_pages"] == actual_pdf_pages
    assert totals["memoire_lines"] == actual_mem_lines
    assert totals["memoire_headings"] == actual_mem_headings
    assert totals["memoire_non_toc_headings"] == 126
    assert totals["memoire_pdf_pages"] == actual_mem_pages
    assert totals["combined_pdf_pages"] == actual_pdf_pages + actual_mem_pages == 1026

    assert len(data["files"]) == 25
    assert [f["tome_id"] for f in data["files"]] == COMPENDIUM_SECTIONS + MEMOIRE_SECTIONS

    comp_mapped_units: set[str] = set()
    mem_mapped_units: set[str] = set()
    all_identifiers: set[str] = set()
    total_lines = 0
    total_words = 0
    total_headings = 0
    compendium_headings = 0
    memoire_headings = 0

    for fmeta in data["files"]:
        md_path = REPO_ROOT / fmeta["file"]
        assert md_path.is_file()
        raw_lines = md_path.read_text(encoding="utf-8").splitlines()
        l_start = int(fmeta["line_start"])
        l_end = int(fmeta["line_end"])
        assert 1 <= l_start <= l_end <= len(raw_lines)
        assert fmeta["line_count"] == l_end - l_start + 1
        flat = _walk_struct_tree(fmeta["tree"])
        assert len(flat) == fmeta["heading_count"]

        for node in flat:
            assert l_start <= node["line_start"] <= node["line_end"] <= l_end
            assert int(node.get("reading_minutes") or 0) >= 1
            if fmeta["file"] == "Compendium/Compendium.md":
                assert node["line_start"] not in comp_code_lines, (
                    f"Faux titre dans bloc de code Compendium à L{node['line_start']}"
                )
                p0 = node.get("pdf_page_start")
                p1 = node.get("pdf_page_end")
                assert isinstance(p0, int) and isinstance(p1, int), f"Pages PDF manquantes sur {node['unit_id']}"
                assert 1 <= p0 <= p1 <= actual_pdf_pages, f"Plage PDF invalide sur {node['unit_id']}: {p0}..{p1}"
                if node.get("kind") in ("chapter", "liminaire") and node.get("compendium_unit_id"):
                    assert node.get("excerpt"), f"Extrait vide sur {node['compendium_unit_id']}"
                    if (node.get("level") == 1 and node.get("kind") == "liminaire") or node.get("kind") == "chapter":
                        assert node.get("guiding_question"), f"Question directrice absente sur {node['compendium_unit_id']}"
            elif fmeta["file"] == "Compendium/Memoire.md":
                assert node["line_start"] not in mem_code_lines, (
                    f"Faux titre dans bloc de code Mémoire à L{node['line_start']}"
                )
                p0 = node.get("pdf_page_start")
                p1 = node.get("pdf_page_end")
                assert isinstance(p0, int) and isinstance(p1, int), f"Pages PDF manquantes sur {node['unit_id']}"
                assert 1 <= p0 <= p1 <= actual_mem_pages, f"Plage PDF invalide sur {node['unit_id']}: {p0}..{p1}"

        if fmeta["ouvrage"] == "compendium":
            if fmeta["tome_id"] != "R":
                compendium_headings += len(flat)
            comp_mapped_units.update(fmeta.get("compendium_units", []))
        else:
            assert fmeta["ouvrage"] == "memoire"
            memoire_headings += len(flat)
            mem_mapped_units.update(fmeta.get("compendium_units", []))

        all_identifiers.update(fmeta.get("identifiers", []))
        total_lines += fmeta["line_count"]
        total_words += fmeta["word_count"]
        total_headings += len(flat)

    assert len(comp_mapped_units) == 42
    assert len(mem_mapped_units) == 13
    assert comp_mapped_units.isdisjoint(mem_mapped_units), "Collision d'unit_id entre Compendium et Mémoire"
    assert sorted(mem_mapped_units) == sorted(MEMOIRE_UNITS)
    assert compendium_headings == actual_comp_headings
    assert memoire_headings == actual_mem_headings
    assert totals["lines"] == total_lines
    assert totals["words"] == total_words
    assert totals["headings"] == total_headings

    # Identifiants pivots extraits (SCH-*, SRC-*, POR-*, SIG-*, INI-*)
    for prefix in ("SCH-", "SRC-", "POR-", "SIG-", "INI-"):
        assert any(ident.startswith(prefix) for ident in all_identifiers), (
            f"Préfixe d'identifiant manquant dans structure-integrale.json : {prefix}"
        )


def test_structure_memoire_10_sections_13_units_and_toc_parity() -> None:
    struct_path = DONNEES_DIR / "structure-integrale.json"
    data = json.loads(struct_path.read_text(encoding="utf-8"))

    mem_md_path = REPO_ROOT / "Compendium" / "Memoire.md"
    mem_lines = mem_md_path.read_text(encoding="utf-8").splitlines()
    raw_mem_headings, _, _ = es.parse_markdown_lines(mem_lines)
    non_tdm_headings = [
        (ln, lvl, title)
        for (ln, lvl, title) in raw_mem_headings
        if not (lvl == 2 and title.strip().lower() == "table des matières")
    ]
    mem_pdf_pages, mem_toc = _actual_memoire_pdf_info()
    assert mem_pdf_pages == 147
    assert len(mem_toc) == 126
    assert len(non_tdm_headings) == 126

    # Parité stricte 126/126 niveaux TOC (toc_lvl == min(md_lvl, 3) pour les 4 H4 bibliographiques)
    for (md_ln, md_lvl, _md_title), (toc_lvl, _toc_title, toc_page) in zip(non_tdm_headings, mem_toc):
        assert toc_lvl == min(md_lvl, 3), f"Écart niveau TOC à L{md_ln}: md=H{md_lvl}, toc=L{toc_lvl}"
        assert 1 <= int(toc_page) <= 147

    mem_idx = ipc.index_memoire_pdf(REPO_ROOT)
    assert mem_idx.page_count == 147
    assert mem_idx.toc_count == 126

    # Les 10 sections Mémoire forment une partition contiguë L1..Llen(Memoire.md)
    mem_files = [f for f in data["files"] if f.get("ouvrage") == "memoire"]
    assert [f["tome_id"] for f in mem_files] == MEMOIRE_SECTIONS
    expected_next_line = 1
    seen_units: set[str] = set()
    for fm in mem_files:
        assert fm["file"] == "Compendium/Memoire.md"
        assert fm["pdf_file"] == "Compendium/Memoire.pdf"
        assert fm["line_start"] == expected_next_line, f"Discontinuité sur {fm['tome_id']}"
        assert fm["line_start"] <= fm["line_end"]
        expected_next_line = fm["line_end"] + 1
        seen_units.update(fm.get("compendium_units", []))
        for u in _walk_struct_tree(fm["tree"]):
            assert u.get("ouvrage") == "memoire"
            assert u["unit_id"].startswith("m-")
            if u.get("compendium_unit_id"):
                assert u["compendium_unit_id"].startswith("mem-")
                assert u.get("unit_key") == u["compendium_unit_id"]
    assert expected_next_line - 1 == len(mem_lines)
    assert sorted(seen_units) == sorted(MEMOIRE_UNITS)


def test_inventaire_139_schemas_compendium_complete() -> None:
    inv_path = DONNEES_DIR / "inventaire-139-schemas-compendium.json"
    assert inv_path.is_file()
    inv = json.loads(inv_path.read_text(encoding="utf-8"))
    totals = inv["totals"]
    assert totals["figures_count"] == 140
    assert totals["verified_sources_on_disk"] == 140
    assert totals["verified_renders_on_disk"] == 140
    assert totals["verified_compendium_lines"] == 140
    assert totals["verified_source_file_lines"] == 140
    assert totals["verified_pdf_pages"] == 140
    assert totals["by_engine"] == {"mmd": 23, "puml": 58, "svg": 59}

    figs = inv["figures"]
    assert len(figs) == 140
    comp_line_count = len((REPO_ROOT / "Compendium" / "Compendium.md").read_text(encoding="utf-8").splitlines())
    actual_pdf_pages = _actual_compendium_pdf_pages()
    for fg in figs:
        assert (REPO_ROOT / fg["source_path"]).is_file(), f"Source absente : {fg['source_path']}"
        assert (REPO_ROOT / fg["rendered_path"]).is_file(), f"Rendu absent : {fg['rendered_path']}"
        assert (REPO_ROOT / fg["source_file"]).is_file(), f"Manuscrit absent : {fg['source_file']}"
        assert 1 <= int(fg["compendium_md_line"]) <= comp_line_count
        assert 1 <= int(fg["pdf_page"]) <= actual_pdf_pages
        src_lines = len((REPO_ROOT / fg["source_file"]).read_text(encoding="utf-8").splitlines())
        assert 1 <= int(fg["source_file_line"]) <= src_lines


def test_inventaire_30_figures_memoire_complete() -> None:
    inv_path = DONNEES_DIR / "inventaire-30-figures-memoire.json"
    assert inv_path.is_file()
    inv = json.loads(inv_path.read_text(encoding="utf-8"))
    assert inv.get("ouvrage") == "memoire"

    totals = inv["totals"]
    assert totals["figures_count"] == 30
    assert totals["verified_sources_on_disk"] == 30
    assert totals["verified_renders_on_disk"] == 30
    assert totals["verified_md_lines"] == 30
    assert totals["verified_source_file_lines"] == 30
    assert totals["verified_pdf_pages"] == 30
    assert totals["memoire_pdf_pages"] == 147
    assert totals["by_engine"] == {"mmd": 3, "puml": 10, "svg": 17}

    figs = inv["figures"]
    assert len(figs) == 30
    assert figs[0]["schema_id"] == "FIG-MEM-1.1"
    assert figs[-1]["schema_id"] == "FIG-MEM-7.3"
    assert len({fg["schema_id"] for fg in figs}) == 30

    mem_line_count = len((REPO_ROOT / "Compendium" / "Memoire.md").read_text(encoding="utf-8").splitlines())
    mem_pdf_pages, _ = _actual_memoire_pdf_info()
    assert mem_pdf_pages == 147

    by_id: dict[str, dict] = {}
    for fg in figs:
        sid = fg["schema_id"]
        by_id[sid] = fg
        assert sid.startswith("FIG-MEM-")
        assert fg.get("ouvrage") == "memoire"
        assert fg.get("exists_on_disk") is True
        assert fg.get("md_file") == "Compendium/Memoire.md"
        assert fg.get("pdf_file") == "Compendium/Memoire.pdf"
        assert (REPO_ROOT / fg["source_path"]).is_file(), f"Source Mémoire absente : {fg['source_path']}"
        assert (REPO_ROOT / fg["rendered_path"]).is_file(), f"Rendu Mémoire absent : {fg['rendered_path']}"
        assert (REPO_ROOT / fg["source_file"]).is_file(), f"Manuscrit Mémoire absent : {fg['source_file']}"
        assert 1 <= int(fg["md_line"]) <= mem_line_count
        assert 1 <= int(fg["pdf_page"]) <= mem_pdf_pages
        src_lines = len((REPO_ROOT / fg["source_file"]).read_text(encoding="utf-8").splitlines())
        assert 1 <= int(fg["source_file_line"]) <= src_lines

    # Vérification ponctuelle des pages PDF clés (SVG + 3 PNG Mermaid)
    assert by_id["FIG-MEM-3.3"]["pdf_page"] == 62
    assert by_id["FIG-MEM-4.5"]["pdf_page"] == 89
    assert by_id["FIG-MEM-6.1"]["pdf_page"] == 113
    assert by_id["FIG-MEM-7.1"]["pdf_page"] == 128


# ---------------------------------------------------------------------------
# 3. Tests d'intégrité du graphe transversal unifié et des pivots
# ---------------------------------------------------------------------------
def test_bundle_graph_referential_and_coverage_integrity() -> None:
    bundle_path = DONNEES_DIR / "corpus-mindmap-data.json"
    assert bundle_path.is_file()
    bundle = json.loads(bundle_path.read_text(encoding="utf-8"))

    comp_lines_disk = (REPO_ROOT / "Compendium" / "Compendium.md").read_text(encoding="utf-8").splitlines()
    actual_md_lines = len(comp_lines_disk)
    actual_pdf_pages = _actual_compendium_pdf_pages()
    mem_lines_disk = (REPO_ROOT / "Compendium" / "Memoire.md").read_text(encoding="utf-8").splitlines()
    actual_mem_lines = len(mem_lines_disk)
    actual_mem_pages, _ = _actual_memoire_pdf_info()
    assert actual_mem_pages == 147

    lim_heading_line = next(
        (idx for idx, ln in enumerate(comp_lines_disk, start=1) if ln.startswith("# Liminaire ")),
        1,
    )
    schema_on_disk = json.loads((DONNEES_DIR / "schema-cartographie.json").read_text(encoding="utf-8"))

    schema = bundle["schema"]
    assert schema == schema_on_disk
    scope = schema["corpus_scope"]
    assert scope["compendium_pdf_pages"] == actual_pdf_pages
    assert scope["compendium_markdown_lines"] == actual_md_lines
    assert scope["compendium_schemas"] == 140
    assert scope["total_pdf_pages"] == actual_pdf_pages
    assert scope["total_diagrams"] == 140
    assert scope["memoire_pdf_pages"] == actual_mem_pages
    assert scope["memoire_markdown_lines"] == actual_mem_lines
    assert scope["memoire_units"] == 13
    assert scope["memoire_sections"] == 10
    assert scope["memoire_figures"] == 30
    assert scope["memoire_glossary_terms"] == 335
    assert scope["combined_pdf_pages"] == actual_pdf_pages + actual_mem_pages == 1026
    assert scope["combined_units"] == 55
    assert scope["combined_sections"] == 25
    assert scope["combined_schemas"] == 170
    assert scope["combined_glossary_terms"] == 414

    nodes = bundle["nodes"]
    relations = bundle["relations"]
    chapters = bundle["chapters"]

    assert len(nodes) == 392
    theme_nodes = [n for n in nodes if n["node_kind"] == "theme"]
    comp_theme_nodes = [n for n in theme_nodes if n.get("ouvrage_origin") == "compendium"]
    mem_theme_nodes = [n for n in theme_nodes if n.get("ouvrage_origin") == "memoire"]
    assert len(theme_nodes) == 272
    assert len(comp_theme_nodes) == 260
    assert len(mem_theme_nodes) == 12
    assert all(n["node_id"].startswith("THM_mem-") for n in mem_theme_nodes)

    # Niveaux 1..4 inchangés (1 / 13 / 49 / 120), Niveau 5 = 392
    assert sum(1 for n in nodes if n["depth"] <= 0) == 1
    assert sum(1 for n in nodes if n["depth"] <= 1) == 13
    assert sum(1 for n in nodes if n["depth"] <= 2) == 49
    assert sum(1 for n in nodes if n["depth"] <= 3) == 120
    assert sum(1 for n in nodes if n["depth"] <= 4) == 392

    # 1 thème dédié Mémoire par domaine D01..D12
    assert {n["domain_id"] for n in mem_theme_nodes} == {f"D{i:02d}" for i in range(1, 13)}

    assert len(relations) == 640
    mem_relations = [r for r in relations if str(r.get("relation_id", "")).startswith("REL_MEM_")]
    assert len(mem_relations) == 24
    assert len(relations) - len(mem_relations) == 616
    assert len(chapters) == 55

    node_by_id = {n["node_id"]: n for n in nodes}
    node_by_slug = {n["canonical_slug"]: n for n in nodes if n.get("canonical_slug")}
    valid_rel_types = {rt["type_id"] for rt in schema["relation_types"]}
    expected_domains = {d["domain_id"] for d in schema["domains"]}
    assert expected_domains.issubset({n["domain_id"] for n in theme_nodes})

    for n in nodes:
        assert 0 <= n["depth"] <= 4
        if n["depth"] > 0:
            assert n["parent_id"] in node_by_id
        for cid in n.get("children_ids") or []:
            assert cid in node_by_id, f"Enfant inexistant {cid!r} dans {n['node_id']}.children_ids"

    root_node = node_by_id["NODE_ROOT"]
    assert len(root_node["children_ids"]) == 12
    assert root_node["children_ids"] == [f"DOM_D{i:02d}" for i in range(1, 13)]
    assert set(root_node.get("ouvrages_present") or []) == {"compendium", "memoire"}

    for n in nodes:
        if n["node_kind"] in ("domain", "subdomain", "family"):
            assert len(n.get("parts_present") or []) >= 1, f"parts_present vide sur {n['node_id']}"
            assert len(n.get("units_present") or []) >= 1, f"units_present vide sur {n['node_id']}"
            assert int(n.get("occurrence_count") or 0) >= 1, f"occurrence_count nul sur {n['node_id']}"
            assert n.get("owner_chapter"), f"owner_chapter absent sur {n['node_id']}"
        if n["node_kind"] == "domain":
            assert set(n.get("ouvrages_present") or []) == {"compendium", "memoire"}

    for rel in relations:
        assert rel["source"] in node_by_id
        assert rel["target"] in node_by_id
        assert rel["source"] != rel["target"]
        assert rel["type"] in valid_rel_types
        assert str(rel.get("justification", "")).strip() != ""
        assert len(rel.get("ouvrages") or []) >= 1

    # Les 24 relations Mémoire couvrent les 8 types (3 par type)
    mem_rel_types_counts: dict[str, int] = {}
    for mr in mem_relations:
        mem_rel_types_counts[mr["type"]] = mem_rel_types_counts.get(mr["type"], 0) + 1
        assert "memoire" in (mr.get("ouvrages") or [])
    assert set(mem_rel_types_counts.keys()) == valid_rel_types
    assert all(cnt == 3 for cnt in mem_rel_types_counts.values())

    # 55/55 unités mappées (42 Compendium + 13 Mémoire, 0 orphelin)
    expected_chap_sections = {
        "LIM", "P01", "P02", "P03", "P04", "P05", "P06",
        "P07", "P08", "P09", "P10", "P11", "P12", "ANN",
    } | set(MEMOIRE_SECTIONS)
    assert {c["tome_id"] for c in chapters} == expected_chap_sections
    comp_chapters = [c for c in chapters if c.get("ouvrage") == "compendium"]
    mem_chapters = [c for c in chapters if c.get("ouvrage") == "memoire"]
    assert len(comp_chapters) == 42
    assert len(mem_chapters) == 13
    assert sorted(c["compendium_unit_id"] for c in mem_chapters) == sorted(MEMOIRE_UNITS)
    for ch in chapters:
        themes_addr = ch.get("themes_addressed", [])
        assert len(themes_addr) >= 1, f"Unité orpheline sans thème : {ch.get('compendium_unit_id')}"
        assert any(slug in node_by_slug for slug in themes_addr)

    # 100 % des 272 thèmes ont des occurrences vérifiées et au moins une occurrence maîtresse
    enriched_comp_themes = 0
    for n in theme_nodes:
        occs = n.get("occurrences") or []
        assert len(occs) >= 1, f"Thème sans occurrence : {n['node_id']}"
        assert any(o.get("is_primary") for o in occs), f"Thème sans occurrence maîtresse is_primary : {n['node_id']}"
        is_mem_theme = n.get("ouvrage_origin") == "memoire"
        if not is_mem_theme and any(o.get("ouvrage") == "memoire" for o in occs):
            enriched_comp_themes += 1
        for occ in occs:
            occ_ouv = occ.get("ouvrage") or ("memoire" if occ["file"] == "Compendium/Memoire.md" else "compendium")
            if occ_ouv == "memoire":
                assert occ["file"] == "Compendium/Memoire.md", f"Occurrence Mémoire hors Memoire.md : {occ}"
                assert 1 <= occ["line_start"] <= occ["line_end"] <= actual_mem_lines
                assert 1 <= int(occ.get("pdf_page_start") or 0) <= actual_mem_pages
            else:
                assert occ["file"] == "Compendium/Compendium.md", f"Occurrence Compendium hors Compendium.md : {occ}"
                assert 1 <= occ["line_start"] <= occ["line_end"] <= actual_md_lines
                assert 1 <= int(occ.get("pdf_page_start") or 0) <= actual_pdf_pages
            assert (REPO_ROOT / occ["source_file"]).is_file(), f"source_file absent : {occ['source_file']}"
            if is_mem_theme:
                assert occ_ouv == "memoire"
    assert enriched_comp_themes >= 100, f"Trop peu de thèmes Compendium enrichis Mémoire : {enriched_comp_themes}"

    # 100 % des 120 nœuds macro (root/domain/subdomain/family) ont un ancrage structurel et PDF direct
    for n in nodes:
        if n["node_kind"] != "theme":
            assert n.get("primary_struct_unit_id"), f"primary_struct_unit_id manquant sur {n['node_id']}"
            assert 1 <= int(n.get("pdf_page_start") or 0) <= actual_pdf_pages

    # 170 schémas & figures unifiés (140 Compendium + 30 Mémoire) + 6 parcours de lecture guidés
    schemas_cat = bundle.get("schemas") or []
    assert len(schemas_cat) == 170
    comp_schemas = [sc for sc in schemas_cat if sc.get("ouvrage") == "compendium"]
    mem_schemas = [sc for sc in schemas_cat if sc.get("ouvrage") == "memoire"]
    assert len(comp_schemas) == 140
    assert len(mem_schemas) == 30
    for sc in comp_schemas:
        assert 1 <= int(sc.get("pdf_page") or 0) <= actual_pdf_pages
        assert (REPO_ROOT / sc["rendered_path"]).is_file()
    for sc in mem_schemas:
        assert sc["schema_id"].startswith("FIG-MEM-")
        assert 1 <= int(sc.get("pdf_page") or 0) <= actual_mem_pages
        assert (REPO_ROOT / sc["rendered_path"]).is_file()

    reading_paths = bundle.get("reading_paths") or []
    assert len(reading_paths) == 6
    assert [rp["path_id"] for rp in reading_paths] == [
        "essentiel",
        "ae-strategie",
        "as-ingenierie",
        "rssi-securite",
        "juridique-2035",
        "memoire-orchestration",
    ]
    for rp in reading_paths:
        assert rp["steps_count"] >= 5 and rp["total_minutes"] > 0
        is_mem_rp = rp.get("ouvrage") == "memoire"
        max_pg = actual_mem_pages if is_mem_rp else actual_pdf_pages
        if rp["path_id"] == "memoire-orchestration":
            assert is_mem_rp
            assert rp["steps_count"] == 10
        for stp in rp["steps"]:
            assert 1 <= int(stp.get("pdf_page_start") or 0) <= max_pg
            assert stp.get("representative_node_id") in node_by_id

    # Matrice de concordance 12 x 25 = 300 cellules (180 Compendium + 120 Mémoire)
    cmat = bundle.get("concordance_matrix") or []
    assert len(cmat) == 300
    assert sum(1 for c in cmat if c.get("ouvrage") == "compendium") == 180
    assert sum(1 for c in cmat if c.get("ouvrage") == "memoire") == 120

    # Pivots unifiés (Compendium 100 % préservé + Mémoire intégré)
    pivots = bundle["pivots"]
    assert pivots["div_02"] is not None
    assert 1 <= int(pivots["div_02"].get("pdf_page") or 0) <= actual_pdf_pages
    assert len(pivots["reconciliations"]) == 5
    for rec in pivots["reconciliations"]:
        assert 1 <= int(rec.get("pdf_page") or 0) <= actual_pdf_pages

    timeline = pivots["timeline"]
    assert len(timeline) == 85
    comp_tl = [ev for ev in timeline if ev.get("ouvrage", "compendium") == "compendium"]
    mem_tl = [ev for ev in timeline if ev.get("ouvrage") == "memoire"]
    assert len(comp_tl) == 77
    assert len(mem_tl) == 8
    for ev in comp_tl:
        assert 1 <= int(ev.get("pdf_page") or 0) <= actual_pdf_pages
    for ev in mem_tl:
        assert 1 <= int(ev.get("pdf_page") or 0) <= actual_mem_pages

    trace_mat = pivots["traceability_matrix"]
    assert len(trace_mat) == 265
    assert len({x["id"] for x in trace_mat}) == 265
    comp_tr = [tr for tr in trace_mat if tr.get("ouvrage", "compendium") == "compendium"]
    mem_tr = [tr for tr in trace_mat if tr.get("ouvrage") == "memoire"]
    assert len(comp_tr) == 237
    assert len(mem_tr) == 28
    for tr in comp_tr:
        assert tr.get("compendium_unit_id")
        assert lim_heading_line <= int(tr.get("compendium_line_start") or 0) <= actual_md_lines
        assert 1 <= int(tr.get("pdf_page") or 0) <= actual_pdf_pages
    for tr in mem_tr:
        assert tr.get("compendium_unit_id")
        assert 1 <= int(tr.get("md_line") or tr.get("compendium_line_start") or 0) <= actual_mem_lines
        assert 1 <= int(tr.get("pdf_page") or 0) <= actual_mem_pages

    assert pivots.get("matrix_totals") == {
        "unique_entries": 265,
        "compendium_unique_entries": 237,
        "memoire_unique_entries": 28,
        "tome8_executable_tests": 95,
        "shared_ids_merged": 30,
    }

    gp = pivots.get("glossaire_pivot") or {}
    gloss_comp = gp.get("glossaire_compendium_56") or []
    gloss_mem = gp.get("glossaire_memoire") or []
    gloss_unif = gp.get("glossaire_unifie") or []
    assert len(gloss_comp) == 79
    assert len(gloss_mem) == 335
    assert len(gloss_unif) == 414
    assert any(
        str(g.get("fr", "")).lower() == "agentivité des systèmes"
        and str(g.get("en", "")).lower() == "system agency"
        and g.get("chapitre_proprietaire") == "ch01"
        for g in gloss_comp
    )

    comp_g0 = (pivots.get("bilans_aq") or {}).get("compendium_g0_g5") or {}
    assert comp_g0.get("sources_l_plus") == 135
    assert comp_g0.get("statut_f_exclus") == 27
    assert comp_g0.get("ca_g0_sync_count") == 14
    assert comp_g0.get("wyvern_g2_unites_count") == 37
    assert len(pivots.get("faits_empiriques_16") or []) == 16
    assert len(pivots.get("specifications_lplus_57") or []) == 57
    assert len(pivots.get("statut_f_exclus_27") or []) == 27
    cmeta = pivots.get("collection_metrics") or {}
    assert cmeta.get("compendium_pdf_pages") == actual_pdf_pages
    assert cmeta.get("memoire_pdf_pages") == actual_mem_pages
    assert cmeta.get("combined_pdf_pages") == actual_pdf_pages + actual_mem_pages == 1026

    bundle_raw = bundle_path.read_text(encoding="utf-8")
    assert r"\$" not in bundle_raw
    assert "AE <-> AS" not in bundle_raw
    for jf in sorted(DONNEES_DIR.rglob("*.json")):
        raw_jbytes = jf.read_bytes()
        assert not raw_jbytes.startswith(b"\xef\xbb\xbf"), f"BOM UTF-8 dans {jf}"
        assert b"\r\n" not in raw_jbytes, f"CRLF résiduel dans {jf}"

    def _has_backtick_key(obj: object) -> list[str]:
        bad: list[str] = []
        if isinstance(obj, dict):
            for k, v in obj.items():
                if "`" in str(k):
                    bad.append(str(k))
                bad.extend(_has_backtick_key(v))
        elif isinstance(obj, list):
            for it in obj:
                bad.extend(_has_backtick_key(it))
        return bad

    pivots_raw = json.loads((DONNEES_DIR / "pivots-concordance.json").read_text(encoding="utf-8"))
    assert not _has_backtick_key(pivots_raw), "Clé littérale avec backtick dans pivots-concordance.json"
    assert "prd" not in bundle
    for removed_path in (
        REPO_ROOT / "Sources" / "Compendium" / "prd.md",
        CARTO_DIR / "PRD - Référentiel directeur de l'entreprise agentique.html",
        DONNEES_DIR / "prd-web-data.json",
        DONNEES_DIR / "schema-prd-shard.json",
        DONNEES_DIR / "prd_shards",
        CARTO_DIR / "outils" / "compiler_prd.py",
        CARTO_DIR / "outils" / "preparer_donnees_prd_web.py",
        CARTO_DIR / "outils" / "compiler_prd_web.py",
        CARTO_DIR / "outils" / "template_prd_web.html",
        CARTO_DIR / "tests" / "test_prd.py",
        REPO_ROOT / "Compendium" / "audit.md",
    ):
        assert not removed_path.exists(), f"Artefact supprimé toujours présent : {removed_path}"
    assert b"\r\n" not in HTML_PATH.read_bytes(), "CRLF détecté dans MindMap HTML"


def test_memoire_pivots_homonyms_and_zero_copyright_leak() -> None:
    bundle = json.loads((DONNEES_DIR / "corpus-mindmap-data.json").read_text(encoding="utf-8"))
    pivots = bundle["pivots"]

    # 1. Glossaire unifié 414 = 79 Compendium + 335 Mémoire, sans écrasement des homonymes
    gp = pivots["glossaire_pivot"]
    gloss_unif = gp["glossaire_unifie"]
    assert len(gloss_unif) == 414
    mem_gloss = [g for g in gloss_unif if g.get("ouvrage") == "memoire"]
    comp_gloss = [g for g in gloss_unif if g.get("ouvrage") == "compendium"]
    assert len(comp_gloss) == 79
    assert len(mem_gloss) == 335
    assert sum(1 for g in mem_gloss if g.get("entry_kind") == "acronym") == 294
    assert sum(1 for g in mem_gloss if g.get("entry_kind") == "entity") == 27
    assert sum(1 for g in mem_gloss if g.get("entry_kind") == "notation") == 14

    # Homonyme critique SOA (Mémoire) vs SoA (Compendium) — strictement distincts
    assert any(
        g.get("ouvrage") == "compendium"
        and "system of agency" in str(g.get("en", "")).lower()
        and g.get("chapitre_proprietaire") == "ch01"
        for g in gloss_unif
    ), "Vedette Compendium SoA (System of Agency) écrasée ou absente"
    assert any(
        g.get("ouvrage") == "memoire"
        and str(g.get("sigle") or g.get("fr")) == "SOA"
        and "service-oriented architecture" in str(g.get("en", "")).lower()
        for g in gloss_unif
    ), "Entrée Mémoire SOA (Service-Oriented Architecture) absente"

    # Homonyme critique CPO (Compendium ch24) vs CPO (Mémoire Chief Process Officer) — distincts
    assert any(
        g.get("ouvrage") == "compendium"
        and "cost per compliant outcome" in str(g.get("en", "")).lower()
        and g.get("chapitre_proprietaire") == "ch24"
        for g in gloss_unif
    ), "Vedette Compendium CPO (Cost Per Compliant Outcome) écrasée ou absente"
    assert any(
        g.get("ouvrage") == "memoire"
        and str(g.get("sigle") or g.get("fr")) == "CPO"
        and "chief process officer" in str(g.get("en", "")).lower()
        for g in gloss_unif
    ), "Entrée Mémoire CPO (Chief Process Officer) absente"

    # Doublon sémantique NHI conservé par ouvrage
    assert any(g.get("ouvrage") == "compendium" and "non-human identity" in str(g.get("en", "")).lower() for g in gloss_unif)
    assert any(g.get("ouvrage") == "memoire" and str(g.get("sigle") or g.get("fr")) == "NHI" for g in gloss_unif)

    # 2. memoire_evidence complet : PC/SQD1..3, WESKE/VERNADAT/HUANG, CA-01..12 PASS, L1..L7, LCIM0..4
    me = pivots["memoire_evidence"]
    assert me.get("ouvrage") == "memoire"

    rqs = me["research_questions"]
    assert [q["id"] for q in rqs] == ["PC", "SQD1", "SQD2", "SQD3"]
    for q in rqs:
        assert 1 <= int(q["pdf_page"]) <= 147
        assert int(q["md_line"]) >= 1

    tri = me["corpus_tripartite"]
    assert [b["book_id"] for b in tri] == ["WESKE", "VERNADAT", "HUANG"]
    for book in tri:
        assert book.get("doi") and "http://" not in book["doi"] and "https://" not in book["doi"]
        assert book.get("isbn_ebook") and book.get("sha256")
        assert 1 <= int(book["pdf_page"]) <= 147

    aqs = me["aq_controls"]
    assert [c["id"] for c in aqs] == [f"CA-{i:02d}" for i in range(1, 13)]
    assert all(str(c.get("status", "")).upper() == "PASS" for c in aqs)

    layers = me["annexe_a_layers"]
    assert [ly["id"] for ly in layers] == [f"L{i}" for i in range(1, 8)]

    lcim = me["annexe_d_lcim"]
    assert [lv["id"] for lv in lcim] == [f"LCIM{i}" for i in range(5)]

    # 3. Garde-fou droit d'auteur (CA-10 / CA-12) : ZERO fuite corpus-pdf/ ou corpus-texte/
    checked_files = list(sorted(DONNEES_DIR.rglob("*.json"))) + [HTML_PATH]
    for fpath in checked_files:
        txt = fpath.read_text(encoding="utf-8")
        assert "corpus-pdf" not in txt, f"Fuite droit d'auteur 'corpus-pdf' détectée dans {fpath}"
        assert "corpus-texte" not in txt, f"Fuite droit d'auteur 'corpus-texte' détectée dans {fpath}"


# ---------------------------------------------------------------------------
# 4. Tests du fichier HTML autonome et des liens relatifs Markdown
# ---------------------------------------------------------------------------
def test_html_standalone_no_external_cdn_and_safe_json() -> None:
    assert HTML_PATH.is_file()
    html = HTML_PATH.read_text(encoding="utf-8")

    assert "__MINDMAP_DATA_JSON__" not in html
    assert "__CORPUS_DATA_JSON__" not in html
    assert "__PAGE_TITLE__" not in html
    assert "MindMap - Cartographie thématique du Corpus.html" not in html
    assert 'id="top-compendium-md-link"' in html
    assert 'id="top-compendium-pdf-link"' in html
    assert 'id="top-memoire-md-link"' in html
    assert 'id="top-memoire-pdf-link"' in html
    assert 'id="f-ouvrage"' in html
    assert 'data-c4-tab="glossary_evidence"' in html

    json_match = re.search(
        r'<script[^>]*id="corpus-mindmap-data"[^>]*>([\s\S]*?)</script>', html
    )
    assert json_match is not None
    embedded_raw = json_match.group(1)
    assert "</" not in embedded_raw
    assert "<!--" not in embedded_raw
    assert "\u2028" not in embedded_raw
    assert "\u2029" not in embedded_raw
    assert 'data-view="prd"' not in html
    assert "5 · PRD Maître" not in html
    for v_name in ("mindmap", "structure", "synaptic", "concordance"):
        assert f'data-view="{v_name}"' in html
    parsed = json.loads(embedded_raw)
    assert parsed["totals"]["files"] == 25
    assert parsed["totals"]["schemas"] == 170
    assert parsed["totals"]["nodes"] == 392
    assert parsed["totals"]["relations"] == 640
    assert parsed["schema"]["corpus_scope"]["compendium_schemas"] == 140
    assert parsed["schema"]["corpus_scope"]["memoire_figures"] == 30
    assert parsed["schema"]["corpus_scope"]["combined_pdf_pages"] == 1026

    html_without_json = html[: json_match.start(1)] + html[json_match.end(1) :]
    assert not re.search(r"<script[^>]+src\s*=", html_without_json, re.IGNORECASE)
    assert not re.search(r"<link[^>]+href\s*=\s*['\"]?https?://", html_without_json, re.IGNORECASE)
    assert not re.search(r"@import\s+url\(", html_without_json, re.IGNORECASE)
    assert not re.search(r"\bfetch\s*\(", html_without_json)
    assert "http://" not in html_without_json
    assert "https://" not in html_without_json
    assert not re.search(r"\bsynthetise\b", html_without_json, re.IGNORECASE)
    assert "mm-xray-btn" not in html_without_json
    assert "Mode Rayon X" not in html_without_json
    assert "Galerie 115" not in html_without_json
    assert "115 schémas" not in html
    assert "corpus-pdf" not in html
    assert "corpus-texte" not in html


def test_markdown_relative_links_valid() -> None:
    top_readmes = [
        REPO_ROOT / "README.md",
        REPO_ROOT / "Compendium" / "README.md",
        REPO_ROOT / "Tomes" / "README.md",
        REPO_ROOT / "Sources" / "README.md",
        REPO_ROOT / "Sources" / "Compendium" / "README.md",
        REPO_ROOT / "Sources" / "Tomes" / "README.md",
        CARTO_DIR / "README.md",
        REPO_ROOT / "Sources" / "gabarit-pdf" / "README.md",
    ]
    all_readmes = sorted(REPO_ROOT.rglob("README.md"))
    assert len(all_readmes) >= len(top_readmes)

    link_re = re.compile(r"\[[^\]]+\]\(([^)#]+)(?:#[^)]*)?\)")
    top_set = set(top_readmes)
    for md_path in all_readmes:
        assert md_path.is_file()
        raw_bytes = md_path.read_bytes()
        assert not raw_bytes.startswith(b"\xef\xbb\xbf"), f"BOM UTF-8 détecté dans {md_path}"
        assert b"\r\n" not in raw_bytes, f"Fins de ligne CRLF détectées dans {md_path}"

        content = raw_bytes.decode("utf-8")
        checked = 0
        for raw_target in link_re.findall(content):
            if raw_target.startswith(("http://", "https://", "mailto:")):
                continue
            target_path = (md_path.parent / unquote(raw_target)).resolve()
            assert target_path.exists(), f"Lien cassé dans {md_path}: {raw_target}"
            checked += 1
        if md_path in top_set:
            assert checked >= 2


# ---------------------------------------------------------------------------
# 5. Validation syntaxique et smoke-test fonctionnel Node.js sur le vrai HTML
# ---------------------------------------------------------------------------
def test_nodejs_syntax_and_functional_smoke() -> None:
    node_exe = shutil.which("node")
    if node_exe is None:
        pytest.skip("Node.js non disponible dans l'environnement")

    readme_headings, _, _ = es.parse_markdown_lines(
        (REPO_ROOT / "Compendium" / "README.md").read_text(encoding="utf-8").splitlines()
    )
    comp_headings, _, _ = es.parse_markdown_lines(
        (REPO_ROOT / "Compendium" / "Compendium.md").read_text(encoding="utf-8").splitlines()
    )
    mem_headings, _, _ = es.parse_markdown_lines(
        (REPO_ROOT / "Compendium" / "Memoire.md").read_text(encoding="utf-8").splitlines()
    )
    expected_total_headings = len(readme_headings) + len(comp_headings) + len(mem_headings)

    node_script = r"""
    const fs = require("fs");
    const vm = require("vm");
    const html = fs.readFileSync(process.argv[1], "utf8");
    const expectedHeadings = Number(process.argv[2]);
    const jsonMatch = html.match(/<script[^>]*id="corpus-mindmap-data"[^>]*>([\s\S]*?)<\/script>/);
    if (!jsonMatch) throw new Error("JSON embarqué introuvable");
    const data = JSON.parse(jsonMatch[1]);
    const jsMatch = html.match(/<script(?![^>]*type="application\/json")[^>]*>([\s\S]*?)<\/script>/);
    if (!jsMatch) throw new Error("Bloc JS introuvable");

    const sandbox = {
      console, Set, Map, Object, Array, Math, String, Number, Boolean, Date, RegExp, JSON,
      encodeURIComponent, decodeURIComponent, globalThis: {}
    };
    sandbox.globalThis = sandbox;
    new vm.Script(jsMatch[1], { filename: "mindmap_runtime.js" }).runInNewContext(sandbox);

    const eng = sandbox.CartographieEngine;
    if (!eng) throw new Error("CartographieEngine non exposé");
    const idx = eng.buildIndexes(data);
    idx.schema = data.schema || {};

    if (idx.nodes.length !== 392) throw new Error("Nombre de nœuds != 392: " + idx.nodes.length);
    if (idx.relations.length !== 640) throw new Error("Nombre de relations != 640: " + idx.relations.length);
    if (idx.structFlat.length !== expectedHeadings || expectedHeadings < 500) {
      throw new Error("Titres H1-H6 != " + expectedHeadings + ": " + idx.structFlat.length);
    }
    if (!idx.glossaryTerms || idx.glossaryTerms.length !== 414) {
      throw new Error("Glossaire unifié != 414: " + (idx.glossaryTerms && idx.glossaryTerms.length));
    }
    if (!idx.glossaryCompendium || idx.glossaryCompendium.length !== 79) throw new Error("Glossaire Compendium != 79");
    if (!idx.glossaryMemoire || idx.glossaryMemoire.length !== 335) throw new Error("Glossaire Mémoire != 335");
    if (!idx.schemas || idx.schemas.length !== 170) throw new Error("Schémas unifiés != 170");
    if (!idx.schemasCompendium || idx.schemasCompendium.length !== 140) throw new Error("Schémas Compendium != 140");
    if (!idx.schemasMemoire || idx.schemasMemoire.length !== 30) throw new Error("Figures Mémoire != 30");

    // Recherche unifiée Compendium + Mémoire
    const s1 = eng.searchCorpus(idx, "Lusser", 10);
    if (s1.length === 0) throw new Error("Recherche 'Lusser' vide");
    const s2 = eng.searchCorpus(idx, "EXIG-MCP-15", 10);
    if (s2.length === 0) throw new Error("Recherche 'EXIG-MCP-15' vide");
    const sGloss = eng.searchCorpus(idx, "Agentivité des systèmes", 10);
    if (!sGloss.some(d => d.kind === "glossary")) {
      throw new Error("Ctrl+K 'Agentivité des systèmes' ne remonte aucune vedette glossary");
    }
    const sSound = eng.searchCorpus(idx, "Soundness", 15);
    if (!sSound.some(d => d.ouvrage === "memoire")) {
      throw new Error("Ctrl+K 'Soundness' ne remonte aucun résultat Mémoire");
    }
    const sFigMem = eng.searchCorpus(idx, "FIG-MEM-3.3", 10);
    if (!sFigMem.some(d => d.kind === "schema" && d.id === "FIG-MEM-3.3")) {
      throw new Error("Ctrl+K 'FIG-MEM-3.3' ne remonte pas la figure Mémoire");
    }

    // Filtrage multi-facettes dont ouvrage et les 25 sections (15 Compendium + 10 Mémoire)
    const fMem = eng.filterNodesAndRelations(idx, { ouvrage: "memoire" });
    if (!fMem.active || fMem.matchingNodeIds.size < 12) {
      throw new Error("Filtrage ouvrage='memoire' insuffisant: " + fMem.matchingNodeIds.size);
    }
    const fComp = eng.filterNodesAndRelations(idx, { ouvrage: "compendium" });
    if (!fComp.active || fComp.matchingNodeIds.size < 260) {
      throw new Error("Filtrage ouvrage='compendium' insuffisant: " + fComp.matchingNodeIds.size);
    }
    if (fMem.matchingNodeIds.size >= fComp.matchingNodeIds.size) {
      throw new Error("Le filtre ouvrage='memoire' doit être plus sélectif que 'compendium'");
    }
    const filtered = eng.filterNodesAndRelations(idx, { domain: "D07", section: "P07" });
    if (filtered.matchingNodeIds.size === 0) throw new Error("Filtrage D07+P07 vide");
    const mismatchSec = eng.filterNodesAndRelations(idx, { domain: "D07", section: "LIM" });
    if (mismatchSec.matchingNodeIds.size === filtered.matchingNodeIds.size) {
      throw new Error("filters.section ignoré par filterNodesAndRelations");
    }
    const all25Sections = [
      "R", "LIM", "P01", "P02", "P03", "P04", "P05", "P06", "P07", "P08", "P09", "P10", "P11", "P12", "ANN",
      "M-LIM", "M-C01", "M-C02", "M-C03", "M-C04", "M-C05", "M-C06", "M-C07", "M-BIB", "M-ANN"
    ];
    for (const secId of all25Sections) {
      const fSec = eng.filterNodesAndRelations(idx, { section: secId });
      if (!fSec.active || fSec.matchingNodeIds.size === 0) {
        throw new Error("Filtrage section vide ou inactif pour: " + secId);
      }
    }
    if (idx.childrenByParent["NODE_ROOT"].length !== 12 || idx.descendantCount["NODE_ROOT"] !== 391) {
      throw new Error("Racine corrompue: branches=" + idx.childrenByParent["NODE_ROOT"].length + ", desc=" + idx.descendantCount["NODE_ROOT"]);
    }

    // Vérification géométrique absence de chevauchement en disposition radiale (Niv. 1, 2, 3)
    for (const maxD of [1, 2, 3]) {
      const expSet = new Set(idx.nodes.filter(n => n.depth < maxD).map(n => n.node_id));
      const rad = eng.computeRadialTreeLayout("NODE_ROOT", nid => idx.childrenByParent[nid] || [], expSet, 320);
      const boxes = rad.visibleIds.map(nid => ({ nid, x: rad.positions[nid].x, y: rad.positions[nid].y, w: 186, h: 44 }));
      for (let i = 0; i < boxes.length; i++) {
        for (let j = i + 1; j < boxes.length; j++) {
          const a = boxes[i], b = boxes[j];
          if (Math.abs(a.x - b.x) < (a.w - 2) && Math.abs(a.y - b.y) < (a.h - 2)) {
            throw new Error(`Chevauchement radial Niv.${maxD} entre ${a.nid} et ${b.nid}`);
          }
        }
      }
    }

    // Plus courts chemins Compendium->Compendium et Mémoire->Compendium
    const nA = idx.nodes.find(n => n.canonical_slug === "loi-de-lusser");
    const nB = idx.nodes.find(n => n.canonical_slug === "trousse-executable-tome-8");
    const pathRes = eng.findShortestPath(idx, nA.node_id, nB.node_id, idx.relations, false);
    if (!pathRes.found || pathRes.hops.length === 0) throw new Error("Plus court chemin A->B introuvable");

    const nMem = idx.nodeById["THM_mem-modelisation-formelle-bpmn-petri-soundness"];
    if (!nMem) throw new Error("Thème Mémoire THM_mem-modelisation-formelle-bpmn-petri-soundness absent");
    const pathMemComp = eng.findShortestPath(idx, nMem.node_id, nA.node_id, idx.relations, false);
    if (!pathMemComp.found || pathMemComp.hops.length === 0) {
      throw new Error("Plus court chemin Mémoire->Compendium introuvable");
    }

    const visDepth1 = new Set(idx.nodes.filter(n => n.depth <= 1).map(n => n.node_id));
    const bundles = eng.projectRelationsToVisible(idx.relations, visDepth1, idx.nodeById);
    if (bundles.length === 0) throw new Error("Projection sur ancêtre visible vide");

    const matDom = eng.computeConcordanceMatrix(idx, "domain");
    const matSub = eng.computeConcordanceMatrix(idx, "subdomain");
    if (matDom.rows.length !== 12) throw new Error("Matrice domaines != 12");
    if (matDom.tomeIds.length !== 25) throw new Error("Matrice sections != 25: " + matDom.tomeIds.length);
    if (matSub.rows.length !== 36) throw new Error("Matrice sous-domaines != 36");
    const matMem = eng.computeConcordanceMatrix(idx, "domain", null, "memoire");
    const matComp = eng.computeConcordanceMatrix(idx, "domain", null, "compendium");
    if (matMem.tomeIds.length !== 10 || matComp.tomeIds.length !== 15) {
      throw new Error("Filtrage ouvrage matrice concordance invalide: mem=" + matMem.tomeIds.length + ", comp=" + matComp.tomeIds.length);
    }

    // Routage liens Compendium & Mémoire (workPdfHref / memoirePdfHref / corpusHref)
    const hrefComp = eng.corpusHref("Compendium/Compendium.md", 215);
    if (hrefComp !== "../../Compendium/Compendium.md#L215") throw new Error("Encodage corpusHref Compendium invalide: " + hrefComp);
    const hrefMem = eng.corpusHref("Compendium/Memoire.md", 524);
    if (hrefMem !== "../../Compendium/Memoire.md#L524") throw new Error("Encodage corpusHref Mémoire invalide: " + hrefMem);
    const pdfHref = eng.compendiumPdfHref(24);
    if (pdfHref !== "../../Compendium/Compendium.pdf#page=24") throw new Error("Encodage compendiumPdfHref invalide: " + pdfHref);
    const memPdfHref = eng.memoirePdfHref(62);
    if (memPdfHref !== "../../Compendium/Memoire.pdf#page=62") throw new Error("Encodage memoirePdfHref invalide: " + memPdfHref);
    if (eng.workPdfHref({ ouvrage: "memoire", pdf_page: 62 }) !== "../../Compendium/Memoire.pdf#page=62") {
      throw new Error("workPdfHref Mémoire invalide");
    }
    if (eng.workPdfHref({ ouvrage: "compendium", pdf_page: 24 }) !== "../../Compendium/Compendium.pdf#page=24") {
      throw new Error("workPdfHref Compendium invalide");
    }
    const builtHash = eng.buildLocationHash({ activeView: "mindmap", selectedKind: "theme", selectedId: "DOM_D01", activeTourId: "essentiel", activeTourStep: 1 });
    if (builtHash !== "#view=mindmap&node=DOM_D01&tour=essentiel&step=1") throw new Error("buildLocationHash invalide: " + builtHash);
    const builtWorkHash = eng.buildLocationHash({ activeView: "mindmap", filters: { ouvrage: "memoire" } });
    if (!builtWorkHash.includes("work=memoire")) throw new Error("buildLocationHash sans work=memoire: " + builtWorkHash);

    // Recherche étendue à 6 catégories (schéma, matrice, jalon, glossaire, thème, structure)
    const sSchema = eng.searchCorpus(idx, "SCH-00-01", 10);
    if (!sSchema.some(d => d.kind === "schema" && d.id === "SCH-00-01")) throw new Error("searchCorpus('SCH-00-01') sans schema");
    const sTrace = eng.searchCorpus(idx, "SBB-SECRETS-VAULT", 10);
    if (!sTrace.some(d => d.kind === "traceability")) throw new Error("searchCorpus('SBB-SECRETS-VAULT') sans traceability");
    const sTime = eng.searchCorpus(idx, "2027-05-01", 10);
    if (!sTime.some(d => d.kind === "timeline")) throw new Error("searchCorpus('2027-05-01') sans timeline");

    // Non-régression facettes Horizon
    const horizons = idx.facets.horizons;
    const seenNorm = new Set();
    for (const h of horizons) {
      if (/[\u2013\u2014]/.test(h)) throw new Error("Horizon non normalisé dans facettes: " + h);
      if (seenNorm.has(h)) throw new Error("Doublon horizon: " + h);
      seenNorm.add(h);
      const resH = eng.filterNodesAndRelations(idx, { horizon: h });
      if (resH.matchingNodeIds.size === 0) throw new Error("Filtre horizon vide pour: " + h);
    }
    if (eng.filterNodesAndRelations(idx, { horizon: "2023–2035" }).matchingNodeIds.size === 0) {
      throw new Error("Filtre 2023–2035 (en-dash) vide");
    }

    // Fonctions pures transversales & indexation recherche
    const pHash = eng.parseLocationHash("#view=concordance&tab=glossary_evidence&q=MCP&work=memoire");
    if (pHash.view !== "concordance" || pHash.tab !== "glossary_evidence" || pHash.q !== "MCP" || pHash.work !== "memoire") {
      throw new Error("parseLocationHash invalide: " + JSON.stringify(pHash));
    }
    const sThm = eng.searchCorpus(idx, "Lusser", 15);
    if (!sThm.some(d => d.kind === "theme")) {
      throw new Error("searchCorpus('Lusser') ne remonte aucun theme");
    }
    const d07Themes = eng.collectDescendantThemeIds(idx, "DOM_D07");
    if (d07Themes.length < 15 || !d07Themes.every(tid => idx.nodeById[tid].domain_id === "D07")) {
      throw new Error("collectDescendantThemeIds DOM_D07 invalide: " + d07Themes.length);
    }
    """

    proc = subprocess.run(
        [node_exe, "-e", node_script, str(HTML_PATH), str(expected_total_headings)],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert proc.returncode == 0, f"Échec Node.js:\nSTDOUT: {proc.stdout}\nSTDERR: {proc.stderr}"


def test_html_css_specificity_and_svg_export_styles() -> None:
    html = HTML_PATH.read_text(encoding="utf-8")
    m_box = re.search(r"\.mm-node-box\s*\{([^}]+)\}", html)
    assert m_box is not None
    assert "stroke:" not in m_box.group(1)
    assert "viewBox" in html
    assert "svg-export-bg" in html
    assert ".mm-toggle-circle{" in html
    assert ".mm-toggle-text{" in html
    assert ".mm-node.dimmed{" in html or ".mm-node.dimmed {" in html
    assert ".mm-edge.dimmed{" in html or ".mm-edge.dimmed {" in html
    assert ".canvas-toolbar" in html and ".stage-container" in html
    assert ".view-toolbar" not in html and ".main-canvas-area" not in html
    m_print = re.search(r"@media\s+print\s*\{([\s\S]+?)\n\s{4}\}", html)
    assert m_print is not None
    print_css = m_print.group(1)
    assert "height: auto !important" in print_css
    assert "overflow: visible !important" in print_css
    assert ".svg-stage" in print_css and "620px" in print_css

    # Améliorations ergonomiques sur le HTML MindMap compilé
    assert '<a class="skip-link" href="#mm-stage">' in html
    assert ".skip-link" in html
    m_td_domain = re.search(r"td\.domain-col\s*\{([^}]+)\}", html)
    assert m_td_domain is not None and "position: sticky" in m_td_domain.group(1)
    m_print_fn = re.search(r"function\s+prepareDomForPrint\s*\(\)\s*\{([\s\S]*?)\n\s{6}\}", html)
    assert m_print_fn is not None and "details.ann-details" in m_print_fn.group(1)
    assert 'id="active-filters-strip"' in html
    readme_bytes = (CARTO_DIR / "README.md").read_bytes()
    assert not readme_bytes.startswith(b"\xef\xbb\xbf") and b"\r\n" not in readme_bytes
    assert not HTML_PATH.read_bytes().startswith(b"\xef\xbb\xbf") and b"\r\n" not in HTML_PATH.read_bytes()


def test_nodejs_all_four_views_dom_smoke() -> None:
    node_exe = shutil.which("node")
    if node_exe is None:
        pytest.skip("Node.js non disponible dans l'environnement")

    node_script = r"""
    const fs = require("fs");
    const vm = require("vm");
    const fsPath = require("path");
    const html = fs.readFileSync(process.argv[1], "utf8");
    const jsonMatch = html.match(/<script[^>]*id="corpus-mindmap-data"[^>]*>([\s\S]*?)<\/script>/);
    const jsMatch = html.match(/<script(?![^>]*type="application\/json")[^>]*>([\s\S]*?)<\/script>/);

    function makeEl(tag, id) {
      const listeners = {};
      const attrs = {};
      const children = [];
      const classes = new Set();
      const el = {
        tagName: (tag || "DIV").toUpperCase(),
        id: id || "",
        textContent: "",
        innerHTML: "",
        value: "",
        checked: false,
        disabled: false,
        scrollTop: 0,
        style: {},
        children,
        classList: {
          add: c => classes.add(c),
          remove: c => classes.delete(c),
          toggle: (c, f) => { if (f === undefined) { if (classes.has(c)) classes.delete(c); else classes.add(c); } else if (f) classes.add(c); else classes.delete(c); },
          contains: c => classes.has(c),
        },
        setAttribute: (k, v) => { attrs[k] = String(v); },
        getAttribute: k => attrs[k] ?? null,
        removeAttribute: k => { delete attrs[k]; },
        appendChild: c => { children.push(c); return c; },
        removeChild: c => { const i = children.indexOf(c); if (i >= 0) children.splice(i, 1); },
        get firstChild() { return children[0] || null; },
        addEventListener: (ev, fn) => { (listeners[ev] = listeners[ev] || []).push(fn); },
        click: () => { (listeners.click || []).forEach(fn => fn({ stopPropagation() {}, preventDefault() {}, currentTarget: el, target: el })); },
        dispatch: (ev) => { (listeners[ev] || []).forEach(fn => fn({ stopPropagation() {}, preventDefault() {}, currentTarget: el, target: el })); },
        querySelector: () => null,
        querySelectorAll: () => [],
        getBoundingClientRect: () => ({ width: 1200, height: 800, left: 0, top: 0 }),
        getBBox: () => ({ x: 0, y: 0, width: 600, height: 400 }),
        closest: () => null,
        cloneNode: () => { const c = makeEl(tag, id); c.value = el.value; c.textContent = el.textContent; c.innerHTML = el.innerHTML; return c; },
        insertBefore: (n) => { children.unshift(n); },
        scrollIntoView() {},
        focus() {}, select() {}, setSelectionRange() {}
      };
      return el;
    }

    function collectOptions(rootEl) {
      const opts = [];
      function walk(node) {
        for (const ch of (node.children || [])) {
          if (ch.tagName === "OPTION") opts.push(ch);
          walk(ch);
        }
      }
      walk(rootEl);
      return opts;
    }

    const allIds = [
      "corpus-mindmap-data", "mm-svg", "mm-stage", "mm-zoom-label", "st-svg", "st-stage", "st-zoom-label",
      "sy-svg", "sy-stage", "sy-zoom-label", "canvas-tooltip", "kpi-strip", "f-ouvrage", "f-tome", "st-file-select",
      "f-domain", "f-autonomy", "f-role", "f-horizon", "f-rel", "mm-legend-grid", "path-start", "path-end",
      "filter-summary", "filter-bar", "filters-toggle-btn", "active-filters-strip",
      "inspector", "inspector-body", "inspector-toggle-btn", "inspector-topbar-btn", "inspector-backdrop",
      "mm-stats-pill", "st-sidebar", "st-list-pane", "st-stats-pill", "st-backdrop", "st-ouvrage-filter",
      "st-read-bar", "st-read-progress", "st-tree-filter",
      "sy-stats-pill", "path-results", "c4-content", "global-search", "search-dropdown", "export-svg-btn",
      "export-json-btn", "theme-toggle-btn", "reset-filters-btn", "mm-expand-all-btn", "mm-collapse-all-btn",
      "mm-toggle-edges-btn", "mm-expand-linked-btn", "st-toggle-list-btn",
      "st-expand-chapters-btn", "st-collapse-tomes-btn", "sy-reheat-btn", "path-find-btn", "path-swap-btn",
      "path-clear-btn", "path-directed", "mm-legend-toggle", "mm-legend",
      "top-compendium-md-link", "top-compendium-pdf-link", "top-memoire-md-link", "top-memoire-pdf-link",
      "c4-gloss-search", "c4-gloss-ouvrage", "c4-gloss-body", "c4-gloss-count",
      "c4-hm-ouvrage", "c4-tl-ouvrage", "c4-tl-search", "c4-tl-body", "c4-tl-count",
      "c4-trace-ouvrage", "c4-trace-search", "c4-trace-body", "c4-trace-count",
      "c4-schema-ouvrage", "c4-schema-search", "c4-schema-dom", "c4-schema-aud", "c4-schema-grid", "c4-schema-count",
      "reading-path-select", "reading-path-banner", "schema-modal-backdrop",
      "schema-modal-title", "schema-modal-sub", "schema-modal-counter", "schema-modal-body",
      "schema-modal-img-wrap", "schema-modal-meta", "schema-modal-close-btn", "schema-modal-prev-btn",
      "schema-modal-next-btn", "schema-modal-surface-btn", "schema-modal-zoom-group"
    ];
    const byId = {};
    for (const id of allIds) byId[id] = makeEl(id.endsWith("-svg") ? "svg" : "div", id);
    byId["corpus-mindmap-data"].textContent = jsonMatch[1];
    byId["f-ouvrage"].setAttribute("data-filter", "ouvrage");
    byId["f-tome"].setAttribute("data-filter", "section");
    byId["top-compendium-md-link"].setAttribute("href", "../../Compendium/Compendium.md");
    byId["top-compendium-pdf-link"].setAttribute("href", "../../Compendium/Compendium.pdf");
    byId["top-memoire-md-link"].setAttribute("href", "../../Compendium/Memoire.md");
    byId["top-memoire-pdf-link"].setAttribute("href", "../../Compendium/Memoire.pdf");

    const viewTabs = ["mindmap", "structure", "synaptic", "concordance"].map(v => {
      const b = makeEl("button");
      b.setAttribute("data-view", v);
      return b;
    });
    const c4Tabs = ["heatmap", "reconciliations", "timeline", "traceability", "glossary_evidence", "schemas_gallery"].map(t => {
      const b = makeEl("button");
      b.setAttribute("data-c4-tab", t);
      return b;
    });
    const mmDepthBtns = [1, 2, 3, 4, 5].map(lvl => {
      const b = makeEl("button");
      b.setAttribute("data-mm-depth", String(lvl));
      return b;
    });
    const stOuvrageBtns = ["all", "compendium", "memoire"].map(ouv => {
      const b = makeEl("button");
      b.setAttribute("data-st-ouvrage", ouv);
      return b;
    });

    const memStorage = {};
    const documentStub = {
      readyState: "complete",
      documentElement: makeEl("html"),
      body: makeEl("body"),
      activeElement: null,
      getElementById: id => byId[id] || null,
      createElement: tag => makeEl(tag),
      createElementNS: (ns, tag) => makeEl(tag),
      addEventListener() {},
      querySelector: () => null,
      querySelectorAll: sel => {
        if (sel === ".view-tab") return viewTabs;
        if (sel === "[data-c4-tab]") return c4Tabs;
        if (sel === "[data-mm-depth]") return mmDepthBtns;
        if (sel === "[data-st-ouvrage]") return stOuvrageBtns;
        return [];
      }
    };
    const sandbox = {
      console, Set, Map, Object, Array, Math, String, Number, Boolean, Date, RegExp, JSON,
      encodeURIComponent, decodeURIComponent, document: documentStub,
      window: {
        innerWidth: 1400, innerHeight: 900, location: { hash: "" }, addEventListener() {}, print() {},
        localStorage: {
          getItem: k => (k in memStorage ? memStorage[k] : null),
          setItem: (k, v) => { memStorage[k] = String(v); }
        },
        history: {
          pushState: (_s, _t, u) => { sandbox.window.location.hash = String(u || ""); },
          replaceState: (_s, _t, u) => { sandbox.window.location.hash = String(u || ""); }
        }
      },
      globalThis: {}
    };
    sandbox.globalThis = sandbox;
    new vm.Script(jsMatch[1], { filename: "runtime_all4_smoke.js" }).runInNewContext(sandbox);

    const app = sandbox.CartographieApp;
    const eng = sandbox.CartographieEngine;
    if (!app || !eng) throw new Error("CartographieApp/Engine manquant");

    // Invariants au démarrage : Niv. 2 (13 nœuds), filtres repliés par défaut, bouton cibles liées désactivé, inspecteur ouvert sur desktop
    if (app.getState().mmDepth !== 2 || !byId["mm-stats-pill"].textContent.startsWith("13 nœud")) {
      throw new Error("Démarrage attendu à Niv. 2 (13 nœuds), obtenu: depth=" + app.getState().mmDepth + " / " + byId["mm-stats-pill"].textContent);
    }
    if (app.getState().filtersOpen !== false) {
      throw new Error("filtersOpen attendu à false au démarrage sans filtre actif");
    }
    if (byId["mm-expand-linked-btn"].disabled !== true) {
      throw new Error("mm-expand-linked-btn devrait être désactivé sans sélection");
    }
    if (byId["inspector"].classList.contains("collapsed")) {
      throw new Error("Inspecteur devrait être ouvert par défaut en Vue 1 sur desktop");
    }

    // Liens en-tête Compendium + Mémoire + workPdfHref / memoirePdfHref
    if (!byId["top-compendium-md-link"].getAttribute("href").includes("Compendium/Compendium.md") ||
        !byId["top-compendium-pdf-link"].getAttribute("href").includes("Compendium/Compendium.pdf") ||
        !byId["top-memoire-md-link"].getAttribute("href").includes("Compendium/Memoire.md") ||
        !byId["top-memoire-pdf-link"].getAttribute("href").includes("Compendium/Memoire.pdf")) {
      throw new Error("Liens en-tête Compendium ou Mémoire invalides");
    }
    if (eng.memoirePdfHref(62) !== "../../Compendium/Memoire.pdf#page=62" ||
        eng.workPdfHref({ ouvrage: "memoire", pdf_page: 62 }) !== "../../Compendium/Memoire.pdf#page=62") {
      throw new Error("memoirePdfHref/workPdfHref défaillant");
    }

    // 1. Vues 1, 2, 3, 4 + repli auto de l'inspecteur en concordance
    for (const vt of viewTabs.slice(0, 4)) vt.click();
    if (!byId["inspector"].classList.contains("collapsed")) {
      throw new Error("Inspecteur devrait se replier automatiquement en Vue 4 concordance sans cellule sélectionnée");
    }
    if (!byId["mm-stats-pill"].textContent.includes("nœuds")) throw new Error("Vue 1 non rendue");

    const stOpts = collectOptions(byId["st-file-select"]);
    const hasStLim = stOpts.some(o => o.value === "LIM");
    const hasStMemC03 = stOpts.some(o => o.value === "M-C03");
    if (!byId["st-stats-pill"].textContent.includes("titres") || !hasStLim || !hasStMemC03) {
      throw new Error("Vue 2 structure 25 sections (Compendium + Mémoire) non rendue");
    }
    if (!byId["sy-stats-pill"].textContent.includes("thèmes")) throw new Error("Vue 3 non rendue");

    const fTomeOpts = collectOptions(byId["f-tome"]);
    if (byId["f-tome"].getAttribute("data-filter") !== "section" ||
        !fTomeOpts.some(o => o.value === "P07") ||
        !fTomeOpts.some(o => o.value === "M-C03")) {
      throw new Error("#f-tome[data-filter='section'] sans options Compendium + Mémoire");
    }

    // 2. Vue 4 : 6 sous-onglets unifiés (heatmap 12x25, reconciliations PC/SQD, timeline 85, traceability 265, glossary_evidence 414 + filtre ouvrage, schemas_gallery 170)
    c4Tabs[0].click(); // heatmap
    const hmHtml = byId["c4-content"].innerHTML;
    if (!hmHtml.includes("M-LIM") || !hmHtml.includes("M-ANN") || !hmHtml.includes("Compendium") || !hmHtml.includes("Mémoire")) {
      throw new Error("Sous-onglet heatmap 12x25 incomplet");
    }
    c4Tabs[1].click(); // reconciliations
    const recHtml = byId["c4-content"].innerHTML;
    if (!recHtml.includes("DIV-02") || !recHtml.includes("SQD1") || !recHtml.includes("SQD3") || !recHtml.includes("Memoire.pdf#page=")) {
      throw new Error("Sous-onglet reconciliations (DIV-02 + PC/SQD1..3) incomplet");
    }
    c4Tabs[2].click(); // timeline
    if (!byId["c4-content"].innerHTML.includes("85") || !byId["c4-content"].innerHTML.includes("Memoire.pdf#page=")) {
      throw new Error("Sous-onglet timeline unifié (85 jalons) incomplet");
    }
    c4Tabs[3].click(); // traceability
    if (!byId["c4-content"].innerHTML.includes("265") || !byId["c4-content"].innerHTML.includes("MEM-PC")) {
      throw new Error("Sous-onglet traceability unifié (265 entrées) incomplet");
    }
    c4Tabs[4].click(); // glossary_evidence
    const glossHtml = byId["c4-content"].innerHTML;
    if (!glossHtml.includes("Agentivité des systèmes") || !glossHtml.toLowerCase().includes("system agency") ||
        !glossHtml.includes("135") || !glossHtml.includes("Weske") || !glossHtml.includes("Vernadat") || !glossHtml.includes("Huang") ||
        !glossHtml.includes("CA-01") || !glossHtml.includes("CA-12") || !glossHtml.includes("LCIM")) {
      throw new Error("Sous-onglet glossary_evidence unifié incomplet");
    }
    byId["c4-gloss-search"].value = "Agentivité des systèmes";
    byId["c4-gloss-search"].dispatch("input");
    if (!byId["c4-content"].innerHTML.includes("Agentivité des systèmes") ||
        !byId["c4-content"].innerHTML.includes("<strong>1</strong> / 414 vedettes")) {
      throw new Error("Filtre #c4-gloss-search défaillant sur 414 vedettes");
    }
    byId["c4-gloss-search"].value = "";
    byId["c4-gloss-search"].dispatch("input");
    byId["c4-gloss-ouvrage"].value = "memoire";
    byId["c4-gloss-ouvrage"].dispatch("change");
    if (!byId["c4-content"].innerHTML.includes("<strong>335</strong> / 414 vedettes") ||
        !byId["c4-content"].innerHTML.includes("Service-Oriented Architecture") ||
        !byId["c4-content"].innerHTML.includes("Chief Process Officer")) {
      throw new Error("Filtre #c4-gloss-ouvrage='memoire' défaillant");
    }
    byId["c4-gloss-ouvrage"].value = "compendium";
    byId["c4-gloss-ouvrage"].dispatch("change");
    if (!byId["c4-content"].innerHTML.includes("<strong>79</strong> / 414 vedettes") ||
        !byId["c4-content"].innerHTML.includes("Cost Per Compliant Outcome")) {
      throw new Error("Filtre #c4-gloss-ouvrage='compendium' défaillant");
    }
    byId["c4-gloss-ouvrage"].value = "";
    byId["c4-gloss-ouvrage"].dispatch("change");

    c4Tabs[5].click(); // schemas_gallery
    const galHtml = byId["c4-content"].innerHTML;
    if (!galHtml.includes("SCH-00-01") || !galHtml.includes("SCH-00-05") || !galHtml.includes("SCH-AB-01") ||
        !galHtml.includes("SCH-AC-01") || !galHtml.includes("SCH-AD-01") || !galHtml.includes("FIG-MEM-3.3") ||
        !galHtml.includes("170") || !galHtml.includes("Compendium.pdf#page=") || !galHtml.includes("Memoire.pdf#page=62")) {
      throw new Error("Sous-onglet schemas_gallery unifié (170 schémas & figures) incomplet");
    }
    app.openSchemaModal("SCH-00-01");
    if (byId["schema-modal-backdrop"].classList.contains("hidden") || !byId["schema-modal-body"].innerHTML.includes("SCH-00-01")) {
      throw new Error("Modale schéma SCH-00-01 non ouverte");
    }
    app.openSchemaModal("SCH-AB-01");
    if (byId["schema-modal-backdrop"].classList.contains("hidden") || !byId["schema-modal-body"].innerHTML.includes("SCH-AB-01")) {
      throw new Error("Modale schéma SCH-AB-01 non ouverte");
    }
    app.openSchemaModal("FIG-MEM-3.3");
    if (byId["schema-modal-backdrop"].classList.contains("hidden") ||
        !byId["schema-modal-body"].innerHTML.includes("FIG-MEM-3.3") ||
        !byId["schema-modal-body"].innerHTML.includes("Memoire.pdf#page=62") ||
        !byId["schema-modal-body"].innerHTML.includes("Fig-3.3.svg")) {
      throw new Error("Modale figure Mémoire FIG-MEM-3.3 incomplète");
    }

    // 3. Non-régression Vue 3 filtrée -> Vue 1 -> Reset -> Vue 3 + filtre #f-ouvrage
    viewTabs[2].click();
    byId["f-domain"].value = "D07";
    byId["f-domain"].dispatch("change");
    const d07Count = byId["sy-svg"].children[0].children.length;
    if (d07Count >= 300) throw new Error("Filtrage D07 inefficace: " + d07Count);
    viewTabs[0].click();
    byId["reset-filters-btn"].click();
    viewTabs[2].click();
    const fullCount = byId["sy-svg"].children[0].children.length;
    if (fullCount < 800) throw new Error("Vue 3 désynchronisée après reset hors vue: " + fullCount);

    // Filtre #f-ouvrage = "memoire" vs "compendium" en Vue 1 MindMap
    viewTabs[0].click();
    byId["f-ouvrage"].value = "memoire";
    byId["f-ouvrage"].dispatch("change");
    if (app.getState().filters.ouvrage !== "memoire" || byId["filter-summary"].textContent.includes("Tous les nœuds actifs")) {
      throw new Error("Filtre #f-ouvrage='memoire' inactif");
    }
    byId["f-ouvrage"].value = "compendium";
    byId["f-ouvrage"].dispatch("change");
    if (app.getState().filters.ouvrage !== "compendium") {
      throw new Error("Filtre #f-ouvrage='compendium' inactif");
    }
    byId["reset-filters-btn"].click();

    // 4. Vue 4 Concordance : qualité HTML, absence de markdown brut, liens disques vérifiés
    app.applyHashNavigation("#view=concordance&tab=glossary_evidence");
    if (!byId["inspector"].classList.contains("collapsed")) {
      throw new Error("Inspecteur devrait rester replié en Vue 4 glossary_evidence");
    }
    if (!byId["export-svg-btn"].disabled) throw new Error("export-svg-btn devrait être désactivé en concordance");
    const c4Html = byId["c4-content"].innerHTML;
    for (const marker of ["Agentivité des systèmes", "135", "27", "14", "37/37", "12/12 PASS"]) {
      if (!c4Html.includes(marker)) throw new Error("Marqueur absent en Vue 4 glossary_evidence: " + marker);
    }
    const c4NoCode = c4Html.replace(/<code[^>]*>[\s\S]*?<\/code>/gi, "");
    if (c4NoCode.includes("`")) throw new Error("Backtick brut détecté hors <code> dans Vue 4");
    if (/(^|[\s(>])\*\*[^\s*](?:[^*\n]*?[^\s*])?\*\*(?=[\s.,;:!?<)]|$)/.test(c4NoCode)) {
      throw new Error("**gras** brut détecté dans Vue 4");
    }
    if (c4Html.includes("\\$")) throw new Error("Literal backslash-dollar dans Vue 4");
    if (/\bsynthetise\b/i.test(c4Html)) throw new Error("Synthetise sans accent détecté en Vue 4");

    const compMdHrefs = Array.from(c4Html.matchAll(/href="(\.\.\/\.\.\/Compendium\/Compendium\.md[^"]*)"/g), m => m[1]);
    if (compMdHrefs.length < 36) throw new Error("Liens ../../Compendium/Compendium.md insuffisants en Vue 4: " + compMdHrefs.length);
    const memMdHrefs = Array.from(c4Html.matchAll(/href="(\.\.\/\.\.\/Compendium\/Memoire\.md[^"]*)"/g), m => m[1]);
    if (memMdHrefs.length < 10) throw new Error("Liens ../../Compendium/Memoire.md insuffisants en Vue 4: " + memMdHrefs.length);
    for (const rawHref of new Set(compMdHrefs.concat(memMdHrefs).map(u => u.split("#")[0]))) {
      const diskPath = fsPath.resolve(fsPath.dirname(process.argv[1]), decodeURIComponent(rawHref));
      if (!fs.existsSync(diskPath)) throw new Error("Lien Markdown cassé sur disque: " + diskPath);
    }

    // 5. Inspecteur latéral : thème Compendium, thème Mémoire dédié, recherche Soundness & FIG-MEM-3.3
    app.selectThemeNode("THM_loi-de-lusser", true);
    const inspHtml = byId["inspector-body"].innerHTML;
    if (!inspHtml.includes("insp-goto-mm") ||
        !inspHtml.includes("Occurrences vérifiées dans le Compendium")) {
      throw new Error("Inspecteur thème Compendium incomplet");
    }
    app.selectThemeNode("THM_mem-modelisation-formelle-bpmn-petri-soundness", true);
    const memInspHtml = byId["inspector-body"].innerHTML;
    if (!memInspHtml.includes("Occurrences vérifiées dans le Mémoire professionnel") ||
        !memInspHtml.includes("Memoire.pdf#page=")) {
      throw new Error("Inspecteur thème Mémoire incomplet");
    }
    const mmIdx = eng.buildIndexes(JSON.parse(jsonMatch[1]));
    const agHits = eng.searchCorpus(mmIdx, "Agentivité des systèmes", 10);
    if (!agHits.some(h => h.kind === "glossary")) {
      throw new Error("searchCorpus('Agentivité des systèmes') n'a pas retourné glossary");
    }
    if (!eng.searchCorpus(mmIdx, "Soundness", 15).some(h => h.ouvrage === "memoire")) {
      throw new Error("searchCorpus('Soundness') sans résultat Mémoire");
    }
    if (!eng.searchCorpus(mmIdx, "FIG-MEM-3.3", 10).some(h => h.kind === "schema" && h.id === "FIG-MEM-3.3")) {
      throw new Error("searchCorpus('FIG-MEM-3.3') sans figure Mémoire");
    }

    // 6. Vue 1 & Vue 2 : Déplier cibles liées, Replier aux 25 sections (28 nœuds), groupes STRUCT_WORK_*, #st-ouvrage-filter, localStorage ch01 + mem-ch01
    app.switchView("mindmap");
    if (byId["inspector"].classList.contains("collapsed")) {
      throw new Error("Inspecteur devrait se rouvrir au retour en Vue 1 mindmap");
    }
    app.selectThemeNode("DOM_D01", false);
    if (byId["mm-expand-linked-btn"].disabled !== false) {
      throw new Error("mm-expand-linked-btn devrait être activé après sélection de DOM_D01");
    }
    byId["mm-collapse-all-btn"].click();
    const sizeBeforeLinked = app.getState().mmExpanded.size;
    byId["mm-expand-linked-btn"].click();
    if (app.getState().mmExpanded.size <= sizeBeforeLinked) {
      throw new Error("Déplier les cibles liées inactif sur un nœud domaine DOM_D01");
    }

    app.switchView("structure");
    byId["st-collapse-tomes-btn"].click();
    // 1 racine + 2 groupes ouvrages (STRUCT_WORK_COMPENDIUM, STRUCT_WORK_MEMOIRE) + 25 sections = 28 nœuds
    if (!byId["st-stats-pill"].textContent.startsWith("28 nœuds")) {
      throw new Error("Replier aux 25 sections n'affiche pas 28 nœuds: " + byId["st-stats-pill"].textContent);
    }
    if (!byId["st-list-pane"].innerHTML.includes("Compendium Agentique") ||
        !byId["st-list-pane"].innerHTML.includes("Mémoire professionnel")) {
      throw new Error("Groupes STRUCT_WORK_COMPENDIUM / STRUCT_WORK_MEMOIRE absents en Vue 2");
    }
    if (byId["st-read-progress"].textContent !== "0 / 55 lues") {
      throw new Error("Progression initiale attendue '0 / 55 lues', obtenu: " + byId["st-read-progress"].textContent);
    }
    // Bascule #st-ouvrage-filter = "memoire" -> 0 / 13 lues, puis toggleUnitRead("mem-ch01") -> 1 / 13 lues
    stOuvrageBtns[2].click();
    if (byId["st-read-progress"].textContent !== "0 / 13 lues") {
      throw new Error("Progression filtre Mémoire attendue '0 / 13 lues', obtenu: " + byId["st-read-progress"].textContent);
    }
    if (!app.toggleUnitRead("mem-ch01") || !memStorage["agy_compendium_reading_v1"].includes("mem-ch01")) {
      throw new Error("Suivi localStorage toggleUnitRead('mem-ch01') échoué");
    }
    if (byId["st-read-progress"].textContent !== "1 / 13 lues") {
      throw new Error("Progression Mémoire après mem-ch01 attendue '1 / 13 lues', obtenu: " + byId["st-read-progress"].textContent);
    }
    if (app.toggleUnitRead("mem-ch01") !== false) {
      throw new Error("Décochage toggleUnitRead('mem-ch01') échoué");
    }
    stOuvrageBtns[1].click(); // compendium
    if (byId["st-read-progress"].textContent !== "0 / 42 lues") {
      throw new Error("Progression filtre Compendium attendue '0 / 42 lues', obtenu: " + byId["st-read-progress"].textContent);
    }
    stOuvrageBtns[0].click(); // all

    app.applyHashNavigation("#view=concordance&tab=glossary_evidence");
    if (app.getState().activeView !== "concordance" || app.getState().c4Tab !== "glossary_evidence") {
      throw new Error("Hash #view=concordance&tab=glossary_evidence défaillant");
    }

    // 7. Non-régression : 5 niveaux distincts Niv. 1..5 (1, 13, 49, 120, 392 nœuds)
    app.switchView("mindmap");
    const expectedCounts = [1, 13, 49, 120, 392];
    for (let i = 0; i < 5; i++) {
      mmDepthBtns[i].click();
      const expectedPrefix = expectedCounts[i] + " nœud";
      if (!byId["mm-stats-pill"].textContent.startsWith(expectedPrefix)) {
        throw new Error(`Niv. ${i + 1} attendu ${expectedCounts[i]} nœuds, obtenu: ${byId["mm-stats-pill"].textContent}`);
      }
    }

    // 8. Synchro #filter-summary, #st-file-select <-> #f-tome, levée auto de filtre bloquant
    app.switchView("structure");
    byId["f-domain"].value = "D07";
    byId["f-domain"].dispatch("change");
    if (byId["filter-summary"].textContent.includes("Tous les nœuds actifs")) {
      throw new Error("#filter-summary figé en Vue 2 sous filtre D07: " + byId["filter-summary"].textContent);
    }
    byId["st-file-select"].value = "LIM";
    byId["st-file-select"].dispatch("change");
    if (byId["f-tome"].value !== "LIM") {
      throw new Error("Synchronisation #st-file-select -> #f-tome défaillante: " + byId["f-tome"].value);
    }
    app.applyHashNavigation("#view=concordance&tab=glossary_evidence");
    if (byId["filter-summary"].textContent.includes("Tous les nœuds actifs")) {
      throw new Error("#filter-summary figé en Vue 4 glossary_evidence sous filtre actif");
    }
    app.applyHashNavigation("#view=synaptic&node=THM_loi-de-lusser");
    if (app.getState().filters.domain !== "" || app.getState().filters.tome !== "") {
      throw new Error("La navigation explicite vers THM_loi-de-lusser n'a pas levé les filtres bloquants: " + JSON.stringify(app.getState().filters));
    }

    // 9. Nœuds macro (Niv. 2-4), parcours guidés essentiel + memoire-orchestration, localStorage ch01
    app.switchView("mindmap");
    app.selectThemeNode("DOM_D01", false);
    const macroInsp = byId["inspector-body"].innerHTML;
    if (!macroInsp.includes("Accès direct au Compendium") || !macroInsp.includes("Compendium.pdf#page=")) {
      throw new Error("Accès direct Compendium manquant sur nœud macro DOM_D01");
    }
    app.selectThemeNode("THM_loi-de-lusser", false);
    const thmInsp = byId["inspector-body"].innerHTML;
    if (!thmInsp.includes("Section maîtresse à lire") || !thmInsp.includes("insp-goto-st")) {
      throw new Error("Section maîtresse ou pont Vue 2 manquant sur thème THM_loi-de-lusser");
    }

    if (!app.activateReadingPath("essentiel", 1) || app.getState().activeTourId !== "essentiel" || byId["reading-path-banner"].classList.contains("hidden")) {
      throw new Error("Activation du parcours guidé 'essentiel' échouée");
    }
    if (!app.activateReadingPath("memoire-orchestration", 1) ||
        app.getState().activeTourId !== "memoire-orchestration" ||
        byId["reading-path-banner"].classList.contains("hidden") ||
        !byId["reading-path-banner"].innerHTML.includes("Memoire.pdf#page=")) {
      throw new Error("Activation du parcours guidé 'memoire-orchestration' échouée");
    }
    if (!app.toggleUnitRead("ch01") || !memStorage["agy_compendium_reading_v1"].includes("ch01")) {
      throw new Error("Suivi localStorage toggleUnitRead('ch01') échoué");
    }
    if (app.toggleUnitRead("ch01") !== false) {
      throw new Error("Décochage toggleUnitRead('ch01') échoué");
    }
    """

    proc = subprocess.run(
        [node_exe, "-e", node_script, str(HTML_PATH)],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert proc.returncode == 0, f"Échec DOM smoke 4 vues Node.js:\nSTDOUT: {proc.stdout}\nSTDERR: {proc.stderr}"
