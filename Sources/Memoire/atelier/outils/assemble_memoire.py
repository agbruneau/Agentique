#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Assembleur des livrables finaux `Compendium/Memoire.md` et `Compendium/Memoire.pdf`.

Concatène les 13 unités de `Sources/Memoire/atelier/manuscrit/` dans l'ordre canonique de
`specs/manifest.json` (sans décalage de niveaux de titres, avec intercalaire
`# Annexes techniques` avant `annexe-a`), génère la Table des matières GFM
cliquable pour `Compendium/Memoire.md`, puis importe en lecture seule `Sources/gabarit-pdf/`
(`compile_pdf.py`, `postprocess_typst.py`, `preprocess_md.py`) pour produire
`Sources/Memoire/atelier/build/Memoire.typ` et `Compendium/Memoire.pdf`.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile
from typing import Any
import unicodedata

TOOLS_DIR = Path(__file__).resolve().parent
DEFAULT_MEMOIRE_ROOT = TOOLS_DIR.parents[1]
DEFAULT_REPO_ROOT = TOOLS_DIR.parents[3]
GABARIT_DIR = DEFAULT_REPO_ROOT / "Sources" / "gabarit-pdf"

if str(GABARIT_DIR) not in sys.path:
    sys.path.insert(0, str(GABARIT_DIR))

from compile_pdf import (  # noqa: E402
    compile_typst_source,
    pandoc_markdown_to_typst,
    render_typst_document,
)
from postprocess_typst import escape_typst_content, postprocess_typst_body  # noqa: E402
from preprocess_md import extract_yaml_frontmatter, normalize_image_paths_for_typst  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

PANDOC_FROM = "markdown+pipe_tables+backtick_code_blocks+tex_math_dollars"
_FENCE_OPEN_RE = re.compile(r"^[ \t]*(`{3,}|~{3,})")
_IMAGE_REF_RE = re.compile(r"!\[([^\]]*)\]\(([^)\n]+)\)")


class MissingPrerequisiteError(RuntimeError):
    """Prérequis manquant (code de sortie 2)."""


def _atomic_write_text(dest: Path, text: str) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{dest.stem}_", suffix=".tmp", dir=str(dest.parent))
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(text.encode("utf-8"))
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, dest)
    except Exception:
        tmp_path.unlink(missing_ok=True)
        raise


def _gfm_slug(heading: str) -> str:
    """Calcule l'ancre GFM standard d'un titre Markdown."""
    s = unicodedata.normalize("NFC", heading).strip()
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    parts = re.split(r"(`[^`\n]+`)", s)
    cleaned_parts: list[str] = []
    for part in parts:
        if len(part) >= 2 and part.startswith("`") and part.endswith("`"):
            cleaned_parts.append(part)
        else:
            seg = part.replace("*", "")
            seg = re.sub(
                r"(?:^|(?<=[\s(\[«'\"—-]))__([^\n]+?)__(?=$|[\s).,;:!?\]»'\"—-])",
                r"\1",
                seg,
            )
            seg = re.sub(
                r"(?:^|(?<=[\s(\[«'\"—-]))_([^\n]+?)_(?=$|[\s).,;:!?\]»'\"—-])",
                r"\1",
                seg,
            )
            cleaned_parts.append(seg)
    s = "".join(cleaned_parts).replace("`", "").strip().lower()
    s = re.sub(r"[^\w -]", "", s, flags=re.UNICODE)
    return s.replace(" ", "-")


def build_gfm_toc(body_only: str, max_depth: int = 3) -> str:
    """Construit une Table des matières GFM cliquable (niveaux 1 à `max_depth`)."""
    toc_lines = ["## Table des matières", ""]
    seen_slugs: dict[str, int] = {}
    fence_char: str | None = None
    fence_len = 0

    for line in body_only.split("\n"):
        if fence_char is None:
            m_open = _FENCE_OPEN_RE.match(line)
            if m_open:
                fence_char = m_open.group(1)[0]
                fence_len = len(m_open.group(1))
                continue
            m_h = re.match(r"^(#{1,6})\s+(.+?)\s*$", line)
            if not m_h:
                continue
            level = len(m_h.group(1))
            if level > max_depth:
                continue
            title = m_h.group(2).strip()
            base_slug = _gfm_slug(title)
            count = seen_slugs.get(base_slug, 0)
            seen_slugs[base_slug] = count + 1
            anchor = base_slug if count == 0 else f"{base_slug}-{count}"
            indent = "  " * (level - 1)
            toc_lines.append(f"{indent}- [{title}](#{anchor})")
        else:
            stripped = line.lstrip()
            if stripped.startswith(fence_char * fence_len) and stripped.strip() == fence_char * len(stripped.strip()):
                fence_char = None
                fence_len = 0

    return "\n".join(toc_lines) + "\n"


def _resolve_repo_and_deliverables(
    memoire_root: Path,
    repo_root: Path | None = None,
    deliverables_dir: Path | None = None,
) -> tuple[Path, Path]:
    resolved_mroot = memoire_root.resolve()
    if repo_root is not None:
        resolved_repo = repo_root.resolve()
    elif resolved_mroot.parent.name == "Sources":
        resolved_repo = resolved_mroot.parents[1]
    elif resolved_mroot == DEFAULT_MEMOIRE_ROOT.resolve():
        resolved_repo = DEFAULT_REPO_ROOT.resolve()
    else:
        resolved_repo = resolved_mroot.parent
    resolved_deliv = (
        deliverables_dir.resolve()
        if deliverables_dir is not None
        else (resolved_repo / "Compendium")
    )
    return resolved_repo, resolved_deliv


def _rewrite_image_links_for_memoire_md(
    body: str,
    memoire_root: Path,
    deliverables_dir: Path | None = None,
) -> str:
    """Réécrit `../atelier/figures/rendus/...` relativement au dossier livrable (`Compendium/`) et vérifie l'existence."""
    _, resolved_deliv = _resolve_repo_and_deliverables(memoire_root, deliverables_dir=deliverables_dir)

    def _repl(match: re.Match[str]) -> str:
        alt = match.group(1)
        raw_target = match.group(2).strip()
        if raw_target.startswith(("http://", "https://", "data:")):
            return match.group(0)

        m_fig = re.search(r"(?:^|/)(?:atelier/)?figures/rendus/(Fig-\d+\.\d+\.(?:svg|png))$", raw_target)
        if m_fig:
            target_file = (memoire_root / "atelier" / "figures" / "rendus" / m_fig.group(1)).resolve()
            if not target_file.is_file():
                raise MissingPrerequisiteError(f"Figure rendue introuvable : {target_file}")
            rel_from_deliv = Path(os.path.relpath(target_file, start=resolved_deliv)).as_posix()
            return f"![{alt}]({rel_from_deliv})"

        if raw_target.startswith("../"):
            cand = (memoire_root / "atelier" / raw_target[3:]).resolve()
        else:
            cand = (memoire_root / raw_target).resolve()
        if not cand.is_file():
            raise MissingPrerequisiteError(f"Image référencée introuvable : {raw_target} ({cand})")
        rel_from_deliv = Path(os.path.relpath(cand, start=resolved_deliv)).as_posix()
        return f"![{alt}]({rel_from_deliv})"

    out_lines: list[str] = []
    fence_char: str | None = None
    fence_len = 0
    for ln in body.splitlines(keepends=True):
        raw_ln = ln.rstrip("\r\n")
        if fence_char is None:
            m_open = _FENCE_OPEN_RE.match(raw_ln)
            if m_open:
                fence_char = m_open.group(1)[0]
                fence_len = len(m_open.group(1))
                out_lines.append(ln)
            else:
                out_lines.append(_IMAGE_REF_RE.sub(_repl, ln))
        else:
            out_lines.append(ln)
            st = raw_ln.strip()
            if st.startswith(fence_char * fence_len) and st == fence_char * len(st):
                fence_char = None
                fence_len = 0
    return "".join(out_lines)


def build_assembled_body(
    memoire_root: Path = DEFAULT_MEMOIRE_ROOT,
    *,
    deliverables_dir: Path | None = None,
) -> tuple[str, dict[str, Any]]:
    """Assemble les 13 unités dans l'ordre canonique avec intercalaire `# Annexes techniques`."""
    atelier_root = memoire_root / "atelier"
    manifest_path = atelier_root / "specs" / "manifest.json"
    if not manifest_path.is_file():
        raise MissingPrerequisiteError(f"Manifeste introuvable : {manifest_path}")

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    units = manifest.get("units", [])
    if not units:
        raise MissingPrerequisiteError("Aucune unité déclarée dans specs/manifest.json.")

    chunks: list[str] = []
    annex_divider_inserted = False

    for u in units:
        uid = u["unit_id"]
        target_name = u.get("target_file") or Path(u["file"]).name
        upath = atelier_root / "manuscrit" / target_name
        if not upath.is_file():
            raise MissingPrerequisiteError(f"Unité manquante dans manuscrit/ : {upath}")

        raw = upath.read_text(encoding="utf-8")
        body, _ = extract_yaml_frontmatter(raw)
        body = _rewrite_image_links_for_memoire_md(
            body.strip(),
            memoire_root,
            deliverables_dir=deliverables_dir,
        )

        if (uid == "annexe-a" or u.get("inject_part_divider_before")) and not annex_divider_inserted:
            annex_divider_inserted = True
            divider_heading = u.get("inject_part_divider_before") or "# Annexes techniques"
            chunks.append(divider_heading)

        chunks.append(body)

    body_only = "\n\n".join(chunks).strip() + "\n"
    return body_only, manifest


def build_yaml_header(manifest: dict[str, Any]) -> str:
    meta = manifest.get("metadata", {})
    title = meta.get("short_title") or meta.get("title", "Mémoire professionnel")
    subtitle = meta.get("subtitle", "")
    author = meta.get("author", "André-Guy Bruneau, M.Sc IT")
    pub_date = meta.get("pub_date", "novembre 2026")
    freeze_date = meta.get("freeze_date", "30 novembre 2026")
    rights = meta.get("license_badge", "CC BY 4.0")
    return (
        "---\n"
        f'title: "{title}"\n'
        f'subtitle: "{subtitle}"\n'
        f'author: "{author}"\n'
        f'date: "Parution : {pub_date} (gel des faits : {freeze_date})"\n'
        'lang: "fr-CA"\n'
        f'rights: "{rights}"\n'
        "---\n\n"
    )


def assemble_markdown(
    *,
    memoire_root: Path = DEFAULT_MEMOIRE_ROOT,
    repo_root: Path | None = None,
    deliverables_dir: Path | None = None,
) -> tuple[Path, str, dict[str, Any]]:
    """Génère `Compendium/Memoire.md` et retourne `(md_path, body_only, manifest)`."""
    _, resolved_deliv = _resolve_repo_and_deliverables(memoire_root, repo_root, deliverables_dir)
    body_only, manifest = build_assembled_body(memoire_root, deliverables_dir=resolved_deliv)
    toc_depth = int(manifest.get("metadata", {}).get("typst_config", {}).get("toc_depth", 3))
    toc_md = build_gfm_toc(body_only, max_depth=toc_depth)
    full_md = build_yaml_header(manifest) + toc_md + "\n" + body_only
    md_out = resolved_deliv / "Memoire.md"
    _atomic_write_text(md_out, full_md)
    return md_out, body_only, manifest


def assemble_pdf(
    *,
    memoire_root: Path = DEFAULT_MEMOIRE_ROOT,
    repo_root: Path = DEFAULT_REPO_ROOT,
    deliverables_dir: Path | None = None,
    body_only: str | None = None,
    manifest: dict[str, Any] | None = None,
) -> tuple[Path, Path]:
    """Génère `Sources/Memoire/atelier/build/Memoire.typ` et compile `Compendium/Memoire.pdf`."""
    if not shutil.which("pandoc"):
        raise MissingPrerequisiteError("Outil `pandoc` introuvable dans le PATH.")
    if not shutil.which("typst"):
        raise MissingPrerequisiteError("Outil `typst` introuvable dans le PATH.")

    resolved_repo, resolved_deliv = _resolve_repo_and_deliverables(memoire_root, repo_root, deliverables_dir)
    if body_only is None or manifest is None:
        body_only, manifest = build_assembled_body(memoire_root, deliverables_dir=resolved_deliv)

    body_for_pdf = normalize_image_paths_for_typst(
        body_only,
        repo_root=resolved_repo,
        md_source_path=resolved_deliv / "Memoire.md",
    )

    meta = manifest.get("metadata", {})
    typst_cfg = meta.get("typst_config", {})
    pandoc_from = typst_cfg.get("pandoc_from", PANDOC_FROM)
    raw_typst = pandoc_markdown_to_typst(body_for_pdf, pandoc_from=pandoc_from)
    body_typst = postprocess_typst_body(raw_typst)

    lic_esc = escape_typst_content(str(meta.get("license_badge", "CC BY 4.0")))
    config = {
        "title": meta.get(
            "short_title",
            "Orchestration formelle et interopérabilité multidimensionnelle des systèmes multi-agents autonomes",
        ),
        "subtitle": meta.get(
            "subtitle",
            "Architecture de référence, vérification de sûreté et gouvernance des flux de travaux d'entreprise (non-avis)",
        ),
        "author": meta.get("author", "André-Guy Bruneau, M.Sc IT"),
        "collection": meta.get(
            "collection",
            "MÉMOIRE PROFESSIONNEL DE RÉFÉRENCE · ARCHITECTURE & SYSTÈMES MULTI-AGENTS",
        ),
        "pub_date": meta.get("pub_date", "novembre 2026"),
        "freeze_date": meta.get("freeze_date", "30 novembre 2026"),
        "license_badge": meta.get("license_badge", "CC BY 4.0"),
        "diffusion_note": (
            f"*Régime de diffusion* : {lic_esc} (manuscrit et figures) ; "
            "outillage éditorial sous licence MIT."
        ),
        "integrity_note": (
            "*Note d'intégrité* : mémoire conçu sur cahier des charges humain (`Sources/Memoire/PRD.md`), "
            "fondé exclusivement sur le corpus tripartite Weske (2024) × Vernadat et al. (2025) × Huang (2025) ; "
            "document analytique à portée consultative (non-avis)."
        ),
        "show_cover": True,
        "show_title_page": True,
        "show_toc": True,
        "toc_title": "Table des matières",
        "toc_depth": int(typst_cfg.get("toc_depth", 3)),
        "lang": meta.get("lang", "fr"),
        "region": meta.get("region", "CA"),
        "part_prefixes": typst_cfg.get("part_prefixes", ["Partie ", "Livre ", "Annexes"]),
        "chapter_prefixes": typst_cfg.get("chapter_prefixes", ["Chapitre ", "Annexe "]),
        "numbered_h2_chapters": bool(typst_cfg.get("numbered_h2_chapters", False)),
        "strip_manual_toc": True,
    }

    full_typst = render_typst_document(body_typst, config, typst_root=resolved_repo)
    typ_out = memoire_root / "atelier" / "build" / "Memoire.typ"
    _atomic_write_text(typ_out, full_typst)

    pdf_out = resolved_deliv / "Memoire.pdf"
    compile_typst_source(full_typst, pdf_out, typst_root=resolved_repo)
    return typ_out, pdf_out


def run_assemble(
    *,
    memoire_root: Path = DEFAULT_MEMOIRE_ROOT,
    repo_root: Path = DEFAULT_REPO_ROOT,
    deliverables_dir: Path | None = None,
    md_only: bool = False,
    pdf_only: bool = False,
) -> dict[str, Path]:
    """Exécute l'assemblage selon le mode demandé (`--md-only`, `--pdf-only`, `--all`)."""
    outputs: dict[str, Path] = {}
    body_only: str | None = None
    manifest: dict[str, Any] | None = None

    if not pdf_only:
        md_path, body_only, manifest = assemble_markdown(
            memoire_root=memoire_root,
            repo_root=repo_root,
            deliverables_dir=deliverables_dir,
        )
        outputs["md"] = md_path

    if not md_only:
        typ_path, pdf_path = assemble_pdf(
            memoire_root=memoire_root,
            repo_root=repo_root,
            deliverables_dir=deliverables_dir,
            body_only=body_only,
            manifest=manifest,
        )
        outputs["typ"] = typ_path
        outputs["pdf"] = pdf_path

    return outputs


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Assemble `Compendium/Memoire.md` et compile `Compendium/Memoire.pdf` via Pandoc + Typst."
    )
    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument("--md-only", action="store_true", help="Génère uniquement Compendium/Memoire.md.")
    mode_group.add_argument("--pdf-only", action="store_true", help="Compile uniquement Memoire.typ et Compendium/Memoire.pdf.")
    mode_group.add_argument("--all", action="store_true", help="Génère Compendium/Memoire.md et compile Compendium/Memoire.pdf (défaut).")
    parser.add_argument(
        "--memoire-root",
        type=Path,
        default=DEFAULT_MEMOIRE_ROOT,
        help="Racine du dossier Sources/Memoire/ (utile pour les tests isolés).",
    )
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=DEFAULT_REPO_ROOT,
        help="Racine Typst du dépôt (utile pour les tests isolés).",
    )
    parser.add_argument(
        "--deliverables-dir",
        type=Path,
        default=None,
        help="Dossier de sortie pour Memoire.md et Memoire.pdf (défaut : <repo-root>/Compendium).",
    )
    args = parser.parse_args(argv)

    try:
        outputs = run_assemble(
            memoire_root=args.memoire_root.resolve(),
            repo_root=args.repo_root.resolve(),
            deliverables_dir=args.deliverables_dir.resolve() if args.deliverables_dir else None,
            md_only=args.md_only,
            pdf_only=args.pdf_only,
        )
    except MissingPrerequisiteError as exc:
        print(f"PRÉREQUIS MANQUANT : {exc}", file=sys.stderr)
        return 2
    except Exception as exc:
        print(f"ÉCHEC ASSEMBLAGE : {exc}", file=sys.stderr)
        return 1

    for fmt, path in outputs.items():
        print(f"OK ({fmt.upper()}) : {path} ({path.stat().st_size:,} octets)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
