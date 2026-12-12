#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Inventorie les 30 figures compilées du Mémoire professionnel (``FIG-MEM-1.1`` à ``FIG-MEM-7.3``).

Consomme exclusivement les artefacts suivis dans Git :
- ``Sources/Memoire/atelier/specs/manifest.json`` (catalogue des 30 figures)
- ``Sources/Memoire/atelier/figures/*`` et ``Sources/Memoire/atelier/figures/rendus/*``
- ``Sources/Memoire/atelier/manuscrit/*``
- ``Compendium/Memoire.md`` et ``Compendium/Memoire.pdf`` (via ``index_pdf_compendium.py``)

N'accède jamais aux dossiers ignorés par Git (sources tierces locales).
Produit ``Sources/Cartographie/donnees/inventaire-30-figures-memoire.json``.
"""

from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys
from typing import Any

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

# Mapping canonique vérifié des 30 figures vers les 12 domaines D01–D12 et sous-domaines SUB_DXX_YY
FIGURE_DOMAIN_MAPPING: dict[str, tuple[str, str, tuple[str, ...]]] = {
    "Fig-1.1": ("D01", "SUB_D01_01", ()),
    "Fig-1.2": ("D01", "SUB_D01_01", ("D05",)),
    "Fig-1.3": ("D01", "SUB_D01_01", ("D02",)),
    "Fig-2.1": ("D05", "SUB_D05_01", ("D02",)),
    "Fig-2.2": ("D03", "SUB_D03_03", ("D04",)),
    "Fig-2.3": ("D02", "SUB_D02_03", ("D05",)),
    "Fig-2.4": ("D02", "SUB_D02_01", ("D01",)),
    "Fig-3.1": ("D02", "SUB_D02_03", ("D04",)),
    "Fig-3.2": ("D02", "SUB_D02_03", ("D03",)),
    "Fig-3.3": ("D02", "SUB_D02_03", ("D03",)),
    "Fig-3.4": ("D04", "SUB_D04_03", ("D10",)),
    "Fig-3.5": ("D03", "SUB_D03_02", ("D05",)),
    "Fig-3.6": ("D04", "SUB_D04_03", ("D01",)),
    "Fig-4.1": ("D05", "SUB_D05_01", ()),
    "Fig-4.2": ("D05", "SUB_D05_01", ("D04",)),
    "Fig-4.3": ("D05", "SUB_D05_02", ("D03",)),
    "Fig-4.4": ("D04", "SUB_D04_01", ()),
    "Fig-4.5": ("D05", "SUB_D05_03", ("D12",)),
    "Fig-4.6": ("D08", "SUB_D08_01", ("D05",)),
    "Fig-5.1": ("D07", "SUB_D07_01", ()),
    "Fig-5.2": ("D06", "SUB_D06_01", ("D07",)),
    "Fig-5.3": ("D07", "SUB_D07_03", ("D04",)),
    "Fig-5.4": ("D09", "SUB_D09_02", ("D02",)),
    "Fig-6.1": ("D08", "SUB_D08_02", ("D12",)),
    "Fig-6.2": ("D10", "SUB_D10_02", ("D04",)),
    "Fig-6.3": ("D10", "SUB_D10_01", ("D05",)),
    "Fig-6.4": ("D10", "SUB_D10_01", ("D07",)),
    "Fig-7.1": ("D11", "SUB_D11_03", ("D02",)),
    "Fig-7.2": ("D11", "SUB_D11_01", ("D01",)),
    "Fig-7.3": ("D11", "SUB_D11_01", ("D06",)),
}

DOMAIN_DEFAULT_AUDIENCES: dict[str, list[str]] = {
    "D01": ["Direction", "AE", "AS"],
    "D02": ["AE", "AS"],
    "D03": ["AE", "AS"],
    "D04": ["AS", "AE"],
    "D05": ["AS", "AE", "SRE"],
    "D06": ["RSSI", "AS"],
    "D07": ["RSSI", "SRE", "AS"],
    "D08": ["SRE", "AS", "AE"],
    "D09": ["Juridique", "Direction", "AE"],
    "D10": ["AE", "AS", "Direction"],
    "D11": ["Direction", "AE"],
    "D12": ["Juridique", "RSSI", "AE"],
}

SOURCE_EXT_META: dict[str, tuple[str, str, str]] = {
    ".svg": ("svg", "svg", "SVG natif"),
    ".puml": ("puml", "plantuml", "PlantUML (SVG)"),
    ".mmd": ("mmd", "mermaid", "Mermaid (PNG 300 DPI)"),
}


def _sha256_file(path: Path) -> str:
    """Calcule l'empreinte SHA-256 hexadécimale d'un fichier."""
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _clean_title(text: str) -> str:
    """Normalise la typographie d'un titre de figure selon la charte fr-CA."""
    s = str(text or "").replace(r"\$", "$").strip()
    s = s.replace("<->", "↔").replace("->", "→")
    return s


def _compute_memoire_chapter_line_spans(md_lines: list[str]) -> dict[str, tuple[int, int]]:
    """Détermine les plages de lignes ``(line_start, line_end)`` des chapitres ``ch01``..``ch07`` dans ``Memoire.md``."""
    anchors: list[tuple[str, int]] = []
    for idx, line in enumerate(md_lines, start=1):
        m_ch = re.match(r"^#\s+Chapitre\s+(\d+)\b", line)
        if m_ch:
            anchors.append((f"ch{int(m_ch.group(1)):02d}", idx))
        elif line.startswith("# Références du corpus"):
            anchors.append(("biblio", idx))
        elif line.startswith("# Annexes techniques"):
            anchors.append(("annexes", idx))

    spans: dict[str, tuple[int, int]] = {}
    total = len(md_lines)
    for pos, (uid, start_ln) in enumerate(anchors):
        end_ln = anchors[pos + 1][1] - 1 if pos + 1 < len(anchors) else total
        spans[uid] = (start_ln, end_ln)
    return spans


def _locate_figure_image_line(
    lines: list[str],
    original_id: str,
    start_line: int = 1,
    end_line: int | None = None,
) -> int | None:
    """Repère la ligne exacte d'inclusion Markdown ``![...](.../Fig-X.Y.*)`` dans une plage."""
    hi = min(len(lines), end_line or len(lines))
    lo = max(1, start_line)
    target_token = f"/{original_id}."
    for ln in range(lo, hi + 1):
        st = lines[ln - 1].lstrip()
        if st.startswith("![") and target_token in st:
            return ln
    for ln in range(lo, hi + 1):
        st = lines[ln - 1].lstrip()
        if st.startswith("![") and original_id in st:
            return ln
    return None


def build_memoire_figures_inventory(repo_root: Path) -> dict[str, Any]:
    """Construit l'inventaire vérifié des ``30`` figures du Mémoire professionnel."""
    from index_pdf_compendium import index_memoire_figures_pdf, index_memoire_pdf  # noqa: E402

    atelier_dir = repo_root / "Sources" / "Memoire" / "atelier"
    manifest_path = atelier_dir / "specs" / "manifest.json"
    figures_dir = atelier_dir / "figures"
    rendus_dir = figures_dir / "rendus"
    mem_md_path = repo_root / "Compendium" / "Memoire.md"

    if not manifest_path.is_file():
        raise FileNotFoundError(f"Manifeste du Mémoire introuvable : {manifest_path}")
    if not mem_md_path.is_file():
        raise FileNotFoundError(f"Mémoire Markdown introuvable : {mem_md_path}")

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    mem_lines = mem_md_path.read_text(encoding="utf-8").splitlines()
    ch_line_spans = _compute_memoire_chapter_line_spans(mem_lines)

    mem_pdf_index = index_memoire_pdf(repo_root)
    fig_pdf_pages = index_memoire_figures_pdf(repo_root, mem_index=mem_pdf_index)

    units_by_id: dict[str, dict[str, Any]] = {str(u["unit_id"]): u for u in manifest.get("units", [])}
    figures_raw: list[dict[str, Any]] = list(manifest.get("figures") or [])
    if len(figures_raw) != 30:
        raise ValueError(f"30 figures attendues dans le manifeste Mémoire, trouvées {len(figures_raw)}")

    render_files_on_disk = {
        p.resolve()
        for p in rendus_dir.iterdir()
        if p.is_file() and p.name.startswith("Fig-") and p.suffix in {".svg", ".png"}
    }
    source_files_on_disk = {
        p.resolve()
        for p in figures_dir.iterdir()
        if p.is_file() and p.name.startswith("Fig-") and p.suffix in {".svg", ".puml", ".mmd"}
    }

    matched_renders: set[Path] = set()
    matched_sources: set[Path] = set()
    unit_lines_cache: dict[str, list[str]] = {}
    items: list[dict[str, Any]] = []
    by_engine: Counter[str] = Counter()
    by_kind: Counter[str] = Counter()
    by_section: Counter[str] = Counter()
    by_domain: Counter[str] = Counter()

    for fig in figures_raw:
        orig_id = str(fig["id"])
        raw_uid = str(fig["unit_id"])
        if not re.match(r"^Fig-[1-7]\.[1-6]$", orig_id):
            raise ValueError(f"Identifiant de figure Mémoire inattendu : {orig_id!r}")
        if orig_id not in FIGURE_DOMAIN_MAPPING:
            raise ValueError(f"Mapping domaine manquant pour {orig_id!r}")

        schema_id = f"FIG-MEM-{orig_id.removeprefix('Fig-')}"
        chapter_num = int(raw_uid.removeprefix("ch"))
        chapter_unit_id = f"mem-{raw_uid}"
        section_id = f"M-C{chapter_num:02d}"

        src_ext = str(fig["source_ext"])
        if src_ext not in SOURCE_EXT_META:
            raise ValueError(f"Extension source inconnue pour {orig_id} : {src_ext!r}")
        engine, kind, notation = SOURCE_EXT_META[src_ext]

        src_file = (repo_root / "Sources" / str(fig["source_path"])).resolve()
        ren_file = (repo_root / "Sources" / str(fig["render_path"])).resolve()
        if not src_file.is_file():
            raise FileNotFoundError(f"Source de figure manquante pour {orig_id} : {src_file}")
        if not ren_file.is_file():
            raise FileNotFoundError(f"Rendu de figure manquant pour {orig_id} : {ren_file}")
        matched_sources.add(src_file)
        matched_renders.add(ren_file)

        unit_meta = units_by_id[raw_uid]
        rel_man_path = f"Sources/Memoire/atelier/{unit_meta['file']}"
        man_abs = repo_root / rel_man_path
        if not man_abs.is_file():
            raise FileNotFoundError(f"Unité manuscrit introuvable pour {orig_id} : {man_abs}")
        if rel_man_path not in unit_lines_cache:
            unit_lines_cache[rel_man_path] = man_abs.read_text(encoding="utf-8").splitlines()
        man_lines = unit_lines_cache[rel_man_path]

        c_lo, c_hi = ch_line_spans.get(raw_uid, (1, len(mem_lines)))
        md_line = _locate_figure_image_line(mem_lines, orig_id, c_lo, c_hi)
        if md_line is None:
            raise ValueError(f"Ligne d'image introuvable pour {orig_id} dans Compendium/Memoire.md [{c_lo}..{c_hi}]")

        src_line = _locate_figure_image_line(man_lines, orig_id, 1, len(man_lines))
        if src_line is None:
            raise ValueError(f"Ligne d'image introuvable pour {orig_id} dans {rel_man_path}")

        pdf_page = int(fig_pdf_pages[orig_id])
        domain_id, sub_domain_id, sec_domains = FIGURE_DOMAIN_MAPPING[orig_id]
        ren_bytes = ren_file.stat().st_size
        ren_sha256 = _sha256_file(ren_file)
        src_bytes = src_file.stat().st_size
        src_sha256 = _sha256_file(src_file)

        by_engine[engine] += 1
        by_kind[kind] += 1
        by_section[section_id] += 1
        by_domain[domain_id] += 1

        items.append(
            {
                "schema_id": schema_id,
                "id": schema_id,
                "original_id": orig_id,
                "label": str(fig["label"]),
                "ouvrage": "memoire",
                "title": _clean_title(str(fig["title"])),
                "unit": chapter_unit_id,
                "chapter_unit_id": chapter_unit_id,
                "section_id": section_id,
                "part_id": section_id,
                "chapter_number": chapter_num,
                "call_section": str(fig.get("call_section", "")),
                "domain_id": domain_id,
                "sub_domain_id": sub_domain_id,
                "secondary_domains": list(sec_domains),
                "kind": kind,
                "engine": engine,
                "render_format": ren_file.suffix.lstrip("."),
                "notation": notation,
                "target_audiences": list(DOMAIN_DEFAULT_AUDIENCES.get(domain_id, ["AE", "AS"])),
                "source_path": src_file.relative_to(repo_root).as_posix(),
                "rendered_path": ren_file.relative_to(repo_root).as_posix(),
                "md_file": "Compendium/Memoire.md",
                "compendium_md_file": "Compendium/Memoire.md",
                "md_line": md_line,
                "compendium_md_line": md_line,
                "source_file": rel_man_path,
                "source_file_line": src_line,
                "pdf_file": "Compendium/Memoire.pdf",
                "pdf_page": pdf_page,
                "bytes": ren_bytes,
                "rendered_bytes": ren_bytes,
                "source_bytes": src_bytes,
                "sha256": ren_sha256,
                "sha256_rendered": ren_sha256,
                "sha256_source": src_sha256,
                "exists_on_disk": True,
            }
        )

    if matched_renders != render_files_on_disk:
        raise ValueError(f"Écart rendus Fig-* sur disque : {render_files_on_disk ^ matched_renders}")
    if matched_sources != source_files_on_disk:
        raise ValueError(f"Écart sources Fig-* sur disque : {source_files_on_disk ^ matched_sources}")

    return {
        "schema_version": "1.0.0",
        "lang": "fr-CA",
        "ouvrage": "memoire",
        "generated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "generator": "Sources/Cartographie/outils/inventorier_figures_memoire.py",
        "manifest_source": "Sources/Memoire/atelier/specs/manifest.json",
        "md_source": "Compendium/Memoire.md",
        "pdf_source": "Compendium/Memoire.pdf",
        "totals": {
            "figures_count": len(items),
            "verified_sources_on_disk": len(matched_sources),
            "verified_renders_on_disk": len(matched_renders),
            "verified_md_lines": sum(1 for it in items if int(it["md_line"]) >= 1),
            "verified_source_file_lines": sum(1 for it in items if int(it["source_file_line"]) >= 1),
            "verified_pdf_pages": sum(
                1 for it in items if isinstance(it.get("pdf_page"), int) and 1 <= it["pdf_page"] <= mem_pdf_index.page_count
            ),
            "memoire_pdf_pages": mem_pdf_index.page_count,
            "by_engine": dict(sorted(by_engine.items())),
            "by_kind": dict(sorted(by_kind.items())),
            "by_section": {k: by_section[k] for k in sorted(by_section)},
            "by_domain": {k: by_domain[k] for k in sorted(by_domain)},
        },
        "figures": items,
    }


def main() -> int:
    """Point d'entrée CLI générant ``Sources/Cartographie/donnees/inventaire-30-figures-memoire.json``."""
    parser = argparse.ArgumentParser(description="Inventorie les 30 figures compilées du Mémoire professionnel.")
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
        help="Chemin de sortie JSON (défaut : Sources/Cartographie/donnees/inventaire-30-figures-memoire.json).",
    )
    args = parser.parse_args()

    repo_root = args.repo_root.resolve()
    out_path = args.output or (
        repo_root / "Sources" / "Cartographie" / "donnees" / "inventaire-30-figures-memoire.json"
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    payload = build_memoire_figures_inventory(repo_root)
    serialized = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    out_path.write_text(serialized, encoding="utf-8", newline="\n")
    raw_bytes = out_path.read_bytes()
    if b"\r\n" in raw_bytes or raw_bytes.startswith(b"\xef\xbb\xbf"):
        raise ValueError(f"BOM ou CRLF détecté dans {out_path}")

    t = payload["totals"]
    print(
        f"Inventaire Mémoire -> {out_path} : {t['figures_count']}/30 figures, "
        f"{t['verified_sources_on_disk']}/30 sources, {t['verified_renders_on_disk']}/30 rendus, "
        f"{t['verified_pdf_pages']}/30 pages PDF ({t['memoire_pdf_pages']} p.), moteurs={t['by_engine']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
