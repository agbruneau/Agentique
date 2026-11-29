"""Suite de tests automatisés pour la cartographie interactive du Compendium
« Interopérabilité et Automatisation Agentique au sein des écosystèmes d'entreprise ».

Couvre :
- l'extraction structurelle CommonMark stricte des 15 sections du Compendium (`R`, `LIM`, `P01`–`P12`, `ANN`, 42 unités, titres et lignes lus dynamiquement sur `Compendium/Compendium.md`) ;
- l'absence de faux positifs dans les blocs de code clôturés et la couverture des identifiants `SCH-*`, `SRC-*`, `POR-*`, `SIG-*`, `INI-*` ;
- la complétude des 139 schémas compilés du Compendium (`58` PlantUML, `23` Mermaid, `58` SVG) ;
- l'intégrité du graphe transversal (`380` nœuds dont `260` thèmes, `616` relations, `180` cellules de matrice, `79` vedettes glossaire, `135` `L+`, `27` `Statut F`, `14` `CA-G0-SYNC`, `37/37` `G2`, pages PDF mesurées dynamiquement sur `Compendium/Compendium.pdf`) ;
- la suppression définitive de l'ancienne carte `MindMap - Cartographie thématique du Corpus.html` et de `donnees/shards/` ;
- l'échappement sûr du JSON embarqué dans `<script>` et l'autonomie `file://` stricte (`0` CDN / requête réseau) ;
- la validation syntaxique et fonctionnelle DOM complète des `4` vues sous `Node.js`.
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

sys.path.insert(0, str(OUTILS_DIR))
import compiler_mindmap as cm  # noqa: E402
import extraire_structure as es  # noqa: E402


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
# 2. Suppression des artefacts obsolètes & extraction structurelle Compendium
# ---------------------------------------------------------------------------
def test_legacy_corpus_mindmap_and_tome_shards_removed() -> None:
    assert not OLD_HTML_PATH.exists(), f"Ancien fichier HTML encore présent : {OLD_HTML_PATH}"
    assert not OLD_SHARDS_DIR.exists(), f"Ancien dossier shards/ encore présent : {OLD_SHARDS_DIR}"


def test_structure_covers_compendium_15_sections_and_42_units() -> None:
    struct_path = DONNEES_DIR / "structure-integrale.json"
    assert struct_path.is_file()
    data = json.loads(struct_path.read_text(encoding="utf-8"))

    expected_sections = [
        "R", "LIM", "P01", "P02", "P03", "P04", "P05", "P06",
        "P07", "P08", "P09", "P10", "P11", "P12", "ANN",
    ]
    comp_md_path = REPO_ROOT / "Compendium" / "Compendium.md"
    comp_lines = comp_md_path.read_text(encoding="utf-8").splitlines()
    actual_md_lines = len(comp_lines)
    actual_pdf_pages = _actual_compendium_pdf_pages()
    raw_comp_headings, _, comp_code_lines = es.parse_markdown_lines(comp_lines)
    actual_comp_headings = len(raw_comp_headings)

    assert actual_md_lines >= 7000
    assert actual_pdf_pages >= 700
    assert actual_comp_headings >= 350

    assert data["totals"]["files"] == 15
    assert data["totals"]["sections"] == 15
    assert data["totals"]["compendium_units_mapped"] == 42
    assert data["totals"]["compendium_lines"] == actual_md_lines
    assert data["totals"]["compendium_headings"] == actual_comp_headings
    assert len(data["files"]) == 15
    assert [f["tome_id"] for f in data["files"]] == expected_sections

    mapped_units: set[str] = set()
    all_identifiers: set[str] = set()
    total_lines = 0
    total_words = 0
    total_headings = 0
    compendium_headings = 0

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

        if fmeta["tome_id"] != "R":
            compendium_headings += len(flat)
        mapped_units.update(fmeta.get("compendium_units", []))
        all_identifiers.update(fmeta.get("identifiers", []))
        total_lines += fmeta["line_count"]
        total_words += fmeta["word_count"]
        total_headings += len(flat)

    assert len(mapped_units) == 42
    assert compendium_headings == actual_comp_headings
    assert data["totals"]["lines"] == total_lines
    assert data["totals"]["words"] == total_words
    assert data["totals"]["headings"] == total_headings

    # Identifiants pivots extraits (SCH-*, SRC-*, POR-*, SIG-*, INI-*)
    for prefix in ("SCH-", "SRC-", "POR-", "SIG-", "INI-"):
        assert any(ident.startswith(prefix) for ident in all_identifiers), (
            f"Préfixe d'identifiant manquant dans structure-integrale.json : {prefix}"
        )


def test_inventaire_139_schemas_compendium_complete() -> None:
    inv_path = DONNEES_DIR / "inventaire-139-schemas-compendium.json"
    assert inv_path.is_file()
    inv = json.loads(inv_path.read_text(encoding="utf-8"))
    totals = inv["totals"]
    assert totals["figures_count"] == 139
    assert totals["verified_sources_on_disk"] == 139
    assert totals["verified_renders_on_disk"] == 139
    assert totals["verified_compendium_lines"] == 139
    assert totals["verified_source_file_lines"] == 139
    assert totals["verified_pdf_pages"] == 139
    assert totals["by_engine"] == {"mmd": 23, "puml": 58, "svg": 58}

    figs = inv["figures"]
    assert len(figs) == 139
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


# ---------------------------------------------------------------------------
# 3. Tests d'intégrité du graphe transversal et du bundle compilé
# ---------------------------------------------------------------------------
def test_bundle_graph_referential_and_coverage_integrity() -> None:
    bundle_path = DONNEES_DIR / "corpus-mindmap-data.json"
    assert bundle_path.is_file()
    bundle = json.loads(bundle_path.read_text(encoding="utf-8"))

    comp_lines_disk = (REPO_ROOT / "Compendium" / "Compendium.md").read_text(encoding="utf-8").splitlines()
    actual_md_lines = len(comp_lines_disk)
    actual_pdf_pages = _actual_compendium_pdf_pages()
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
    assert scope["compendium_schemas"] == 139
    assert scope["total_pdf_pages"] == actual_pdf_pages
    assert scope["total_diagrams"] == 139
    nodes = bundle["nodes"]
    relations = bundle["relations"]
    chapters = bundle["chapters"]

    assert len(nodes) == 380
    theme_nodes = [n for n in nodes if n["node_kind"] == "theme"]
    assert len(theme_nodes) == 260
    assert len(relations) == 616
    assert len(chapters) == 42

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

    for n in nodes:
        if n["node_kind"] in ("domain", "subdomain", "family"):
            assert len(n.get("parts_present") or []) >= 1, f"parts_present vide sur {n['node_id']}"
            assert len(n.get("units_present") or []) >= 1, f"units_present vide sur {n['node_id']}"
            assert int(n.get("occurrence_count") or 0) >= 1, f"occurrence_count nul sur {n['node_id']}"
            assert n.get("owner_chapter"), f"owner_chapter absent sur {n['node_id']}"

    for rel in relations:
        assert rel["source"] in node_by_id
        assert rel["target"] in node_by_id
        assert rel["source"] != rel["target"]
        assert rel["type"] in valid_rel_types
        assert str(rel.get("justification", "")).strip() != ""

    expected_chap_sections = {
        "LIM", "P01", "P02", "P03", "P04", "P05", "P06",
        "P07", "P08", "P09", "P10", "P11", "P12", "ANN",
    }
    assert {c["tome_id"] for c in chapters} == expected_chap_sections
    for ch in chapters:
        themes_addr = ch.get("themes_addressed", [])
        assert len(themes_addr) >= 1
        assert any(slug in node_by_slug for slug in themes_addr)

    # 100 % des 260 thèmes ont des occurrences vérifiées dans Compendium/Compendium.md et au moins une occurrence maîtresse
    for n in theme_nodes:
        occs = n.get("occurrences") or []
        assert len(occs) >= 1, f"Thème sans occurrence Compendium : {n['node_id']}"
        assert any(o.get("is_primary") for o in occs), f"Thème sans occurrence maîtresse is_primary : {n['node_id']}"
        for occ in occs:
            assert occ["file"] == "Compendium/Compendium.md", f"Occurrence hors Compendium.md : {occ}"
            assert 1 <= occ["line_start"] <= occ["line_end"] <= actual_md_lines
            assert 1 <= int(occ.get("pdf_page_start") or 0) <= actual_pdf_pages
            assert (REPO_ROOT / occ["source_file"]).is_file(), f"source_file absent : {occ['source_file']}"

    # 100 % des 120 nœuds macro (root/domain/subdomain/family) ont un ancrage structurel et PDF direct
    for n in nodes:
        if n["node_kind"] != "theme":
            assert n.get("primary_struct_unit_id"), f"primary_struct_unit_id manquant sur {n['node_id']}"
            assert 1 <= int(n.get("pdf_page_start") or 0) <= actual_pdf_pages

    # 139 schémas intégrés + 5 parcours de lecture guidés
    schemas_cat = bundle.get("schemas") or []
    assert len(schemas_cat) == 139
    for sc in schemas_cat:
        assert 1 <= int(sc.get("pdf_page") or 0) <= actual_pdf_pages
        assert (REPO_ROOT / sc["rendered_path"]).is_file()

    reading_paths = bundle.get("reading_paths") or []
    assert len(reading_paths) == 5
    assert [rp["path_id"] for rp in reading_paths] == [
        "essentiel",
        "ae-strategie",
        "as-ingenierie",
        "rssi-securite",
        "juridique-2035",
    ]
    for rp in reading_paths:
        assert rp["steps_count"] >= 5 and rp["total_minutes"] > 0
        for stp in rp["steps"]:
            assert 1 <= int(stp.get("pdf_page_start") or 0) <= actual_pdf_pages
            assert stp.get("representative_node_id") in node_by_id

    # Matrice de concordance 12 x 15 = 180 cellules
    cmat = bundle.get("concordance_matrix") or []
    assert len(cmat) == 180

    # Pivots Compendium (glossaire 56, 135 L+, 27 Statut F, 14 CA-G0-SYNC, 37/37 G2, pages PDF réelles)
    pivots = bundle["pivots"]
    assert pivots["div_02"] is not None
    assert 1 <= int(pivots["div_02"].get("pdf_page") or 0) <= actual_pdf_pages
    assert len(pivots["reconciliations"]) == 5
    for rec in pivots["reconciliations"]:
        assert 1 <= int(rec.get("pdf_page") or 0) <= actual_pdf_pages
    assert len(pivots["timeline"]) == 77
    for ev in pivots["timeline"]:
        assert 1 <= int(ev.get("pdf_page") or 0) <= actual_pdf_pages
    assert len(pivots["traceability_matrix"]) == 237
    for tr in pivots["traceability_matrix"]:
        assert tr.get("compendium_unit_id")
        assert lim_heading_line <= int(tr.get("compendium_line_start") or 0) <= actual_md_lines
        assert 1 <= int(tr.get("pdf_page") or 0) <= actual_pdf_pages
    assert len({x["id"] for x in pivots["traceability_matrix"]}) == 237
    assert pivots.get("matrix_totals") == {
        "unique_entries": 237,
        "tome8_executable_tests": 95,
        "shared_ids_merged": 30,
    }

    gloss = (pivots.get("glossaire_pivot") or {}).get("glossaire_compendium_56") or []
    assert len(gloss) == 79
    assert any(
        str(g.get("fr", "")).lower() == "agentivité des systèmes"
        and str(g.get("en", "")).lower() == "system agency"
        and g.get("chapitre_proprietaire") == "ch01"
        for g in gloss
    )

    comp_g0 = (pivots.get("bilans_aq") or {}).get("compendium_g0_g5") or {}
    assert comp_g0.get("sources_l_plus") == 135
    assert comp_g0.get("statut_f_exclus") == 27
    assert comp_g0.get("ca_g0_sync_count") == 14
    assert comp_g0.get("wyvern_g2_unites_count") == 37
    assert len(pivots.get("faits_empiriques_16") or []) == 16
    assert len(pivots.get("specifications_lplus_57") or []) == 57
    assert len(pivots.get("statut_f_exclus_27") or []) == 27
    assert (pivots.get("collection_metrics") or {}).get("compendium_pdf_pages") == actual_pdf_pages

    bundle_raw = bundle_path.read_text(encoding="utf-8")
    assert r"\$" not in bundle_raw
    assert "AE <-> AS" not in bundle_raw
    for jf in sorted(DONNEES_DIR.rglob("*.json")):
        assert b"\r\n" not in jf.read_bytes(), f"CRLF résiduel dans {jf}"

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
    assert parsed["totals"]["files"] == 15
    assert parsed["schema"]["corpus_scope"]["compendium_schemas"] == 139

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
    expected_total_headings = len(readme_headings) + len(comp_headings)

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
      encodeURIComponent, globalThis: {}
    };
    sandbox.globalThis = sandbox;
    new vm.Script(jsMatch[1], { filename: "mindmap_runtime.js" }).runInNewContext(sandbox);

    const eng = sandbox.CartographieEngine;
    if (!eng) throw new Error("CartographieEngine non exposé");
    const idx = eng.buildIndexes(data);
    idx.schema = data.schema || {};

    if (idx.nodes.length !== 380) throw new Error("Nombre de nœuds != 380: " + idx.nodes.length);
    if (idx.relations.length !== 616) throw new Error("Nombre de relations != 616: " + idx.relations.length);
    if (idx.structFlat.length !== expectedHeadings || expectedHeadings < 350) {
      throw new Error("Titres H1-H6 != " + expectedHeadings + ": " + idx.structFlat.length);
    }
    if (!idx.glossaryTerms || idx.glossaryTerms.length !== 79) throw new Error("Glossaire != 79");

    const s1 = eng.searchCorpus(idx, "Lusser", 10);
    if (s1.length === 0) throw new Error("Recherche 'Lusser' vide");
    const s2 = eng.searchCorpus(idx, "EXIG-MCP-15", 10);
    if (s2.length === 0) throw new Error("Recherche 'EXIG-MCP-15' vide");
    const sGloss = eng.searchCorpus(idx, "Agentivité des systèmes", 10);
    if (!sGloss.some(d => d.kind === "glossary")) {
      throw new Error("Ctrl+K 'Agentivité des systèmes' ne remonte aucune vedette glossary");
    }

    const filtered = eng.filterNodesAndRelations(idx, { domain: "D07", section: "P07" });
    if (filtered.matchingNodeIds.size === 0) throw new Error("Filtrage D07+P07 vide");
    const mismatchSec = eng.filterNodesAndRelations(idx, { domain: "D07", section: "LIM" });
    if (mismatchSec.matchingNodeIds.size === filtered.matchingNodeIds.size) {
      throw new Error("filters.section ignoré par filterNodesAndRelations");
    }
    for (const secId of ["R", "LIM", "P01", "P02", "P03", "P04", "P05", "P06", "P07", "P08", "P09", "P10", "P11", "P12", "ANN"]) {
      const fSec = eng.filterNodesAndRelations(idx, { section: secId });
      if (!fSec.active || fSec.matchingNodeIds.size === 0) {
        throw new Error("Filtrage section vide ou inactif pour: " + secId);
      }
    }
    if (idx.childrenByParent["NODE_ROOT"].length !== 12 || idx.descendantCount["NODE_ROOT"] !== 379) {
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

    const nA = idx.nodes.find(n => n.canonical_slug === "loi-de-lusser");
    const nB = idx.nodes.find(n => n.canonical_slug === "trousse-executable-tome-8");
    const pathRes = eng.findShortestPath(idx, nA.node_id, nB.node_id, idx.relations, false);
    if (!pathRes.found || pathRes.hops.length === 0) throw new Error("Plus court chemin A->B introuvable");

    const visDepth1 = new Set(idx.nodes.filter(n => n.depth <= 1).map(n => n.node_id));
    const bundles = eng.projectRelationsToVisible(idx.relations, visDepth1, idx.nodeById);
    if (bundles.length === 0) throw new Error("Projection sur ancêtre visible vide");

    const matDom = eng.computeConcordanceMatrix(idx, "domain");
    const matSub = eng.computeConcordanceMatrix(idx, "subdomain");
    if (matDom.rows.length !== 12) throw new Error("Matrice domaines != 12");
    if (matDom.tomeIds.length !== 15) throw new Error("Matrice sections != 15");
    if (matSub.rows.length !== 36) throw new Error("Matrice sous-domaines != 36");

    const hrefComp = eng.corpusHref("Compendium/Compendium.md", 215);
    if (hrefComp !== "../../Compendium/Compendium.md#L215") throw new Error("Encodage corpusHref invalide: " + hrefComp);
    const pdfHref = eng.compendiumPdfHref(24);
    if (pdfHref !== "../../Compendium/Compendium.pdf#page=24") throw new Error("Encodage compendiumPdfHref invalide: " + pdfHref);
    const builtHash = eng.buildLocationHash({ activeView: "mindmap", selectedKind: "theme", selectedId: "DOM_D01", activeTourId: "essentiel", activeTourStep: 1 });
    if (builtHash !== "#view=mindmap&node=DOM_D01&tour=essentiel&step=1") throw new Error("buildLocationHash invalide: " + builtHash);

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
    const pHash = eng.parseLocationHash("#view=concordance&tab=glossary_evidence&q=MCP");
    if (pHash.view !== "concordance" || pHash.tab !== "glossary_evidence" || pHash.q !== "MCP") {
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

    const allIds = [
      "corpus-mindmap-data", "mm-svg", "mm-stage", "mm-zoom-label", "st-svg", "st-stage", "st-zoom-label",
      "sy-svg", "sy-stage", "sy-zoom-label", "canvas-tooltip", "kpi-strip", "f-tome", "st-file-select",
      "f-domain", "f-autonomy", "f-role", "f-horizon", "f-rel", "mm-legend-grid", "path-start", "path-end",
      "filter-summary", "inspector", "inspector-body", "mm-stats-pill", "st-list-pane", "st-stats-pill",
      "sy-stats-pill", "path-results", "c4-content", "global-search", "search-dropdown", "export-svg-btn",
      "export-json-btn", "theme-toggle-btn", "reset-filters-btn", "mm-expand-all-btn", "mm-collapse-all-btn",
      "mm-toggle-edges-btn", "mm-expand-linked-btn", "st-toggle-list-btn",
      "st-expand-chapters-btn", "st-collapse-tomes-btn", "sy-reheat-btn", "path-find-btn", "path-swap-btn",
      "path-clear-btn", "path-directed", "inspector-toggle-btn", "mm-legend-toggle",
      "top-compendium-md-link", "top-compendium-pdf-link", "c4-gloss-search", "c4-gloss-body", "c4-gloss-count",
      "reading-path-select", "reading-path-banner", "st-read-progress", "schema-modal-backdrop",
      "schema-modal-title", "schema-modal-body", "schema-modal-close-btn"
    ];
    const byId = {};
    for (const id of allIds) byId[id] = makeEl(id.endsWith("-svg") ? "svg" : "div", id);
    byId["corpus-mindmap-data"].textContent = jsonMatch[1];
    byId["f-tome"].setAttribute("data-filter", "section");
    byId["top-compendium-md-link"].setAttribute("href", "../../Compendium/Compendium.md");
    byId["top-compendium-pdf-link"].setAttribute("href", "../../Compendium/Compendium.pdf");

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
      querySelectorAll: sel => sel === ".view-tab" ? viewTabs : (sel === "[data-c4-tab]" ? c4Tabs : (sel === "[data-mm-depth]" ? mmDepthBtns : []))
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

    // 1. Vues 1, 2, 3, 4 + repli auto de l'inspecteur en concordance
    for (const vt of viewTabs.slice(0, 4)) vt.click();
    if (!byId["inspector"].classList.contains("collapsed")) {
      throw new Error("Inspecteur devrait se replier automatiquement en Vue 4 concordance sans cellule sélectionnée");
    }
    if (!byId["mm-stats-pill"].textContent.includes("nœuds")) throw new Error("Vue 1 non rendue");
    const hasStLim = byId["st-file-select"].children.some(o => o.value === "LIM" || String(o.textContent).includes("LIM")) || byId["st-file-select"].innerHTML.includes("LIM");
    if (!byId["st-stats-pill"].textContent.includes("titres") || !hasStLim) {
      throw new Error("Vue 2 structure 15 sections/42 unités non rendue");
    }
    if (!byId["sy-stats-pill"].textContent.includes("thèmes")) throw new Error("Vue 3 non rendue");
    const hasFTomeP07 = byId["f-tome"].children.some(o => o.value === "P07" || String(o.textContent).includes("P07")) || byId["f-tome"].innerHTML.includes("P07");
    if (byId["f-tome"].getAttribute("data-filter") !== "section" || !hasFTomeP07) {
      throw new Error("#f-tome[data-filter='section'] sans option Compendium");
    }

    // 6 sous-onglets Vue 4 dont glossary_evidence + filtre #c4-gloss-search + schemas_gallery
    for (const ct of c4Tabs.slice(0, 5)) ct.click();
    const glossHtml = byId["c4-content"].innerHTML;
    if (!glossHtml.includes("Agentivité des systèmes") || !glossHtml.toLowerCase().includes("system agency") || !glossHtml.includes("135")) {
      throw new Error("Sous-onglet glossary_evidence incomplet");
    }
    byId["c4-gloss-search"].value = "Agentivité des systèmes";
    byId["c4-gloss-search"].dispatch("input");
    if (!byId["c4-content"].innerHTML.includes("Agentivité des systèmes") ||
        !byId["c4-content"].innerHTML.includes("<strong>1</strong> / 79 vedettes")) {
      throw new Error("Filtre #c4-gloss-search défaillant");
    }
    byId["c4-gloss-search"].value = "";
    byId["c4-gloss-search"].dispatch("input");
    c4Tabs[5].click();
    if (!byId["c4-content"].innerHTML.includes("SCH-00-01")) {
      throw new Error("Sous-onglet schemas_gallery incomplet");
    }

    // Liens en-tête Compendium
    if (!byId["top-compendium-md-link"].getAttribute("href").includes("Compendium/Compendium.md") ||
        !byId["top-compendium-pdf-link"].getAttribute("href").includes("Compendium/Compendium.pdf")) {
      throw new Error("Liens en-tête Compendium invalides");
    }

    // Non-régression Vue 3 filtrée -> Vue 1 -> Reset -> Vue 3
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

    // 2. Vue 4 Concordance, Glossaire & Socle probatoire + liens Compendium + inspecteur latéral
    app.applyHashNavigation("#view=concordance&tab=glossary_evidence");
    if (!byId["inspector"].classList.contains("collapsed")) {
      throw new Error("Inspecteur devrait rester replié en Vue 4 glossary_evidence");
    }
    if (!byId["export-svg-btn"].disabled) throw new Error("export-svg-btn devrait être désactivé en concordance");
    const c4Html = byId["c4-content"].innerHTML;
    for (const marker of ["Agentivité des systèmes", "135", "27", "14", "37/37"]) {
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
    for (const rawHref of new Set(compMdHrefs.map(u => u.split("#")[0]))) {
      const diskPath = fsPath.resolve(fsPath.dirname(process.argv[1]), decodeURIComponent(rawHref));
      if (!fs.existsSync(diskPath)) throw new Error("Lien Compendium cassé sur disque: " + diskPath);
    }

    // Inspecteur latéral + recherche Ctrl+K Agentivité des systèmes
    app.selectThemeNode("THM_loi-de-lusser", true);
    const inspHtml = byId["inspector-body"].innerHTML;
    if (!inspHtml.includes("insp-goto-mm") ||
        !inspHtml.includes("Occurrences vérifiées dans le Compendium")) {
      throw new Error("Inspecteur thème incomplet");
    }
    const mmIdx = eng.buildIndexes(JSON.parse(jsonMatch[1]));
    const agHits = eng.searchCorpus(mmIdx, "Agentivité des systèmes", 10);
    if (!agHits.some(h => h.kind === "glossary")) {
      throw new Error("searchCorpus('Agentivité des systèmes') n'a pas retourné glossary");
    }

    // Non-régression : Replier aux 15 sections, Déplier cibles liées sur DOM_D01, hash concordance tab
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
    if (!byId["st-stats-pill"].textContent.startsWith("16 nœuds")) {
      throw new Error("Replier aux 15 sections n'affiche pas 16 nœuds: " + byId["st-stats-pill"].textContent);
    }
    app.applyHashNavigation("#view=concordance&tab=glossary_evidence");
    if (app.getState().activeView !== "concordance" || app.getState().c4Tab !== "glossary_evidence") {
      throw new Error("Hash #view=concordance&tab=glossary_evidence défaillant");
    }

    // Non-régression : 5 niveaux distincts Niv. 1..5 (1, 13, 49, 120, 380 nœuds)
    app.switchView("mindmap");
    const expectedCounts = [1, 13, 49, 120, 380];
    for (let i = 0; i < 5; i++) {
      mmDepthBtns[i].click();
      const expectedPrefix = expectedCounts[i] + " nœud";
      if (!byId["mm-stats-pill"].textContent.startsWith(expectedPrefix)) {
        throw new Error(`Niv. ${i + 1} attendu ${expectedCounts[i]} nœuds, obtenu: ${byId["mm-stats-pill"].textContent}`);
      }
    }

    // Non-régression : mise à jour de #filter-summary en Vue 2 et Vue 4 (glossary_evidence), synchro bidirectionnelle #st-file-select <-> #f-tome, et levée auto de filtre bloquant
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

    // Nouvelles capacités P1-P5 : nœuds macro (Niv. 2-4), galerie 139 schémas, modale, parcours guidé et suivi localStorage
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

    app.applyHashNavigation("#view=concordance&tab=schemas_gallery");
    const galHtml = byId["c4-content"].innerHTML;
    if (!galHtml.includes("SCH-00-01") || !galHtml.includes("SCH-00-05") || !galHtml.includes("SCH-AB-01") || !galHtml.includes("SCH-AC-01") || !galHtml.includes("SCH-AD-01") || !galHtml.includes("Compendium.pdf#page=")) {
      throw new Error("Onglet Vue 4 schemas_gallery incomplet");
    }
    app.openSchemaModal("SCH-00-01");
    if (byId["schema-modal-backdrop"].classList.contains("hidden") || !byId["schema-modal-body"].innerHTML.includes("SCH-00-01")) {
      throw new Error("Modale schéma SCH-00-01 non ouverte");
    }
    app.openSchemaModal("SCH-AB-01");
    if (byId["schema-modal-backdrop"].classList.contains("hidden") || !byId["schema-modal-body"].innerHTML.includes("SCH-AB-01")) {
      throw new Error("Modale schéma SCH-AB-01 non ouverte");
    }

    if (!app.activateReadingPath("essentiel", 1) || app.getState().activeTourId !== "essentiel" || byId["reading-path-banner"].classList.contains("hidden")) {
      throw new Error("Activation du parcours guidé 'essentiel' échouée");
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
