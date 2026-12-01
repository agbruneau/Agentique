#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Compilateur et validateur géométrique des 29 figures du mémoire (`Fig-1.1` à `Fig-7.3`).

Prend en charge les sources `.svg` (natif), `.puml` (PlantUML -> `.svg`) et `.mmd`
(Mermaid CLI -> `.png` haute résolution), valide la structure XML/PNG, la sécurité
des SVG (`<script>`, gestionnaires d'événements, `<image>`, `<use>`, `<a>`, `<style>`, `style=`) et le
ratio largeur/hauteur `[0.85 ; 2.20]`, puis produit `atelier/aq/rapport-figures.json`.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from typing import Any
import xml.etree.ElementTree as ET

from PIL import Image

TOOLS_DIR = Path(__file__).resolve().parent
DEFAULT_MEMOIRE_ROOT = TOOLS_DIR.parents[1]
REPO_ROOT = TOOLS_DIR.parents[3]
GABARIT_DIR = REPO_ROOT / "Sources" / "gabarit-pdf"

if str(GABARIT_DIR) not in sys.path:
    sys.path.insert(0, str(GABARIT_DIR))

from compile_diagrams import (  # noqa: E402
    _find_mmdc_cmd,
    _find_plantuml_cmd,
    _find_puppeteer_executable,
)

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

_SVG_ERROR_MARKERS = (
    "Syntax Error",
    "Some diagram description contains errors",
    "No diagram found",
    "Dot executable",
    "Cannot find Graphviz",
    "PlantUML has crashed",
    "You should send a mail to plantuml@gmail.com",
)

_UNIT_SCALE_PX = {
    "": 1.0,
    "px": 1.0,
    "pt": 96.0 / 72.0,
    "pc": 16.0,
    "in": 96.0,
    "cm": 96.0 / 2.54,
    "mm": 96.0 / 25.4,
}

_DIM_RE = re.compile(r"^\s*([+-]?(?:\d+(?:\.\d+)?|\.\d+)(?:[eE][+-]?\d+)?)\s*([a-zA-Z%]*)\s*$")
_SVG_FORBIDDEN_URI_PREFIXES = (
    "http://",
    "https://",
    "//",
    "/",
    "\\",
    "javascript:",
    "vbscript:",
    "file:",
    "data:text/html",
    "data:text/javascript",
    "data:application/",
    "data:image/svg+xml",
)
_CSS_DANGEROUS_TARGET = (
    r"(?:https?:|//|javascript:|vbscript:|file:|"
    r"data:text/html|data:text/javascript|data:application/|data:image/svg\+xml|"
    r"[a-zA-Z]:[\\/]|/(?!\*)|\\)"
)
_CSS_EXTERNAL_URL_RE = re.compile(
    rf"url\(\s*['\"]?\s*{_CSS_DANGEROUS_TARGET}",
    re.IGNORECASE,
)
_CSS_EXTERNAL_IMPORT_RE = re.compile(
    rf"@import(?:\s+|(?=['\"(]))(?:url\(\s*)?['\"]?\s*{_CSS_DANGEROUS_TARGET}",
    re.IGNORECASE,
)


def _has_dangerous_css(css_raw: str) -> bool:
    """Détecte les URL/imports externes ou schémas dangereux dans du CSS dé-commenté."""
    css_no_comments = re.sub(r"/\*.*?\*/", "", css_raw, flags=re.DOTALL)
    css_nospace = re.sub(r"[\x00-\x1f]+", "", css_no_comments)
    css_compact = re.sub(r"[\s\x00-\x1f]+", "", css_no_comments.lower())
    return bool(
        _CSS_EXTERNAL_URL_RE.search(css_nospace)
        or _CSS_EXTERNAL_URL_RE.search(css_compact)
        or _CSS_EXTERNAL_IMPORT_RE.search(css_nospace)
        or _CSS_EXTERNAL_IMPORT_RE.search(css_compact)
        or "javascript:" in css_compact
        or "vbscript:" in css_compact
        or "data:text/html" in css_compact
        or "data:text/javascript" in css_compact
        or "data:image/svg+xml" in css_compact
    )


class MissingPrerequisiteError(RuntimeError):
    """Erreur levée lorsqu'un prérequis système ou fichier SSOT manque (code 2)."""


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _atomic_write_bytes(dest: Path, data: bytes) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{dest.stem}_", suffix=".tmp", dir=str(dest.parent))
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, dest)
    except Exception:
        tmp_path.unlink(missing_ok=True)
        raise


def _atomic_write_text(dest: Path, content: str) -> None:
    _atomic_write_bytes(dest, content.encode("utf-8"))


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _localname(tag: str) -> str:
    if "}" in tag:
        return tag.rsplit("}", 1)[-1]
    return tag


def _parse_svg_length(raw: str | None) -> float | None:
    if raw is None:
        return None
    m = _DIM_RE.match(raw)
    if not m:
        return None
    val = float(m.group(1))
    unit = m.group(2).lower()
    if unit == "%" or unit not in _UNIT_SCALE_PX:
        return None
    return val * _UNIT_SCALE_PX[unit]


def validate_svg_file(
    svg_path: Path,
    ratio_bounds: tuple[float, float] = (0.85, 2.20),
) -> tuple[list[str], float | None, float | None]:
    """Valide un fichier SVG (XML, sécurité, viewBox, dimensions, ratio)."""
    errors: list[str] = []
    if not svg_path.is_file():
        return [f"Fichier SVG introuvable : {svg_path}"], None, None
    if svg_path.stat().st_size == 0:
        return [f"Fichier SVG vide (0 octet) : {svg_path}"], None, None

    try:
        content = svg_path.read_bytes().decode("utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        return [f"SVG non valide en UTF-8 ({svg_path.name}) : {exc}"], None, None

    for marker in _SVG_ERROR_MARKERS:
        if marker in content:
            errors.append(f"Marqueur d'erreur PlantUML détecté ({marker}) dans {svg_path.name}")

    try:
        root = ET.fromstring(content)
    except ET.ParseError as exc:
        errors.append(f"SVG XML mal formé ({svg_path.name}) : {exc}")
        return errors, None, None

    if _localname(root.tag).lower() != "svg":
        errors.append(f"Élément racine SVG attendu, trouvé <{_localname(root.tag)}> dans {svg_path.name}")
        return errors, None, None

    for elem in root.iter():
        lname = _localname(elem.tag).lower()
        if lname == "script":
            errors.append(f"Balise <script> interdite détectée dans {svg_path.name}")
        if lname == "style":
            style_text = "".join(elem.itertext())
            if _has_dangerous_css(style_text):
                errors.append(f"Référence externe ou script interdite dans <style> de {svg_path.name}")
        for attr_name, attr_val in elem.attrib.items():
            attr_local = _localname(attr_name).lower()
            val_norm = str(attr_val).strip()
            val_compact = re.sub(r"[\s\x00-\x1f]+", "", val_norm.lower())
            if attr_local.startswith("on"):
                errors.append(f"Attribut événementiel interdit ({attr_local}) dans {svg_path.name}")
            if (
                "javascript:" in val_compact
                or "vbscript:" in val_compact
                or "data:text/html" in val_compact
                or "data:text/javascript" in val_compact
                or "data:image/svg+xml" in val_compact
            ):
                errors.append(f"URI dangereuse interdite ({attr_local}) dans {svg_path.name}")
            if attr_local == "style" and _has_dangerous_css(val_norm):
                errors.append(f"URI ou @import externe interdit dans attribut style de {svg_path.name}")
            if attr_local in ("href", "src", "data") or attr_name.lower().endswith(":href"):
                if val_compact.startswith(_SVG_FORBIDDEN_URI_PREFIXES) or re.match(
                    r"^[a-zA-Z]:[\\/]", val_norm
                ):
                    errors.append(
                        f"Référence <{lname}> externe, absolue ou dangereuse interdite ({val_norm}) dans {svg_path.name}"
                    )

    vb_raw = root.attrib.get("viewBox") or root.attrib.get("viewbox")
    vb_w: float | None = None
    vb_h: float | None = None
    if not vb_raw:
        errors.append(f"Attribut viewBox manquant sur <svg> dans {svg_path.name}")
    else:
        parts = [p for p in re.split(r"[\s,]+", vb_raw.strip()) if p]
        if len(parts) != 4:
            errors.append(f"viewBox invalide ({vb_raw!r}) dans {svg_path.name}")
        else:
            try:
                _, _, vb_w, vb_h = (float(x) for x in parts)
                if vb_w <= 0 or vb_h <= 0:
                    errors.append(f"Dimensions viewBox non positives ({vb_w}x{vb_h}) dans {svg_path.name}")
            except ValueError:
                errors.append(f"Valeurs viewBox non numériques ({vb_raw!r}) dans {svg_path.name}")

    w_attr = _parse_svg_length(root.attrib.get("width"))
    h_attr = _parse_svg_length(root.attrib.get("height"))
    eff_w = w_attr if w_attr is not None else vb_w
    eff_h = h_attr if h_attr is not None else vb_h

    if eff_w is None or eff_h is None or eff_w <= 0 or eff_h <= 0:
        errors.append(f"Dimensions SVG effectives invalides ({eff_w}x{eff_h}) dans {svg_path.name}")
        return errors, eff_w, eff_h

    ratio = eff_w / eff_h
    rmin, rmax = ratio_bounds
    if not (rmin <= ratio <= rmax):
        errors.append(
            f"Ratio SVG hors plage [{rmin:.2f}, {rmax:.2f}] : {ratio:.3f} ({eff_w:.1f}x{eff_h:.1f}) dans {svg_path.name}"
        )

    return errors, round(eff_w, 2), round(eff_h, 2)


def validate_png_file(
    png_path: Path,
    ratio_bounds: tuple[float, float] = (0.85, 2.20),
) -> tuple[list[str], float | None, float | None]:
    """Valide un fichier PNG (en-tête, intégrité PIL, dimensions >= 300x150, ratio)."""
    errors: list[str] = []
    if not png_path.is_file():
        return [f"Fichier PNG introuvable : {png_path}"], None, None
    if png_path.stat().st_size == 0:
        return [f"Fichier PNG vide (0 octet) : {png_path}"], None, None

    try:
        header = png_path.read_bytes()[:8]
    except OSError as exc:
        return [f"Lecture PNG impossible ({png_path.name}) : {exc}"], None, None

    if header != b"\x89PNG\r\n\x1a\n":
        return [f"Signature PNG invalide dans {png_path.name}"], None, None

    try:
        with Image.open(png_path) as img:
            img.verify()
        with Image.open(png_path) as img2:
            img2.load()
            width, height = img2.size
    except Exception as exc:
        return [f"PNG corrompu ou tronqué ({png_path.name}) : {exc}"], None, None

    if width < 300 or height < 150:
        errors.append(f"Résolution PNG insuffisante ({width}x{height}, minimum 300x150) dans {png_path.name}")

    ratio = width / height if height > 0 else 0.0
    rmin, rmax = ratio_bounds
    if not (rmin <= ratio <= rmax):
        errors.append(
            f"Ratio PNG hors plage [{rmin:.2f}, {rmax:.2f}] : {ratio:.3f} ({width}x{height}) dans {png_path.name}"
        )

    return errors, float(width), float(height)


def _discover_figure_sources(figures_dir: Path, fig_id: str) -> list[tuple[Path, str]]:
    found: list[tuple[Path, str]] = []
    for ext, fmt in ((".puml", "puml"), (".mmd", "mmd"), (".svg", "svg")):
        cand = figures_dir / f"{fig_id}{ext}"
        if cand.is_file():
            found.append((cand, fmt))
    return found


def _compile_puml(src: Path, dst: Path, puml_cmd: list[str]) -> list[str]:
    with tempfile.TemporaryDirectory(prefix="puml_fig_") as stage_str:
        stage_dir = Path(stage_str)
        cmd = [*puml_cmd, "-tsvg", "-charset", "UTF-8", "-o", str(stage_dir.resolve()), str(src.resolve())]
        try:
            proc = subprocess.run(
                cmd,
                shell=False,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=120,
            )
        except subprocess.TimeoutExpired:
            return [f"Dépassement de délai PlantUML pour {src.name}"]

        staged_svg = stage_dir / f"{src.stem}.svg"
        if proc.returncode != 0 and not staged_svg.is_file():
            detail = (proc.stderr or proc.stdout or "").strip()
            return [f"Échec PlantUML ({proc.returncode}) pour {src.name}" + (f" : {detail}" if detail else "")]

        if not staged_svg.is_file():
            return [f"Sortie SVG PlantUML introuvable pour {src.name}"]

        raw_bytes = staged_svg.read_bytes()
        _atomic_write_bytes(dst, raw_bytes)
    return []


def _compile_mmd(src: Path, dst: Path, mmdc_cmd: list[str]) -> list[str]:
    env = os.environ.copy()
    pupp_exe = _find_puppeteer_executable()
    if pupp_exe:
        env["PUPPETEER_EXECUTABLE_PATH"] = pupp_exe

    dst.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="mmd_fig_", dir=str(dst.parent)) as stage_str:
        staged_png = Path(stage_str) / f"{src.stem}.png"
        cmd = [
            *mmdc_cmd,
            "-i",
            str(src.resolve()),
            "-o",
            str(staged_png.resolve()),
            "-s",
            "3",
            "-w",
            "1800",
            "-b",
            "white",
        ]
        try:
            proc = subprocess.run(
                cmd,
                shell=False,
                env=env,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=120,
            )
        except subprocess.TimeoutExpired:
            return [f"Dépassement de délai Mermaid CLI pour {src.name}"]

        if proc.returncode != 0 or not staged_png.is_file():
            detail = (proc.stderr or proc.stdout or "").strip()
            return [f"Échec Mermaid CLI ({proc.returncode}) pour {src.name}" + (f" : {detail}" if detail else "")]

        _atomic_write_bytes(dst, staged_png.read_bytes())
    return []


def run_compile_figures(
    *,
    memoire_root: Path = DEFAULT_MEMOIRE_ROOT,
    units: list[str] | None = None,
    strict: bool = False,
    check_only: bool = False,
    puml_cmd: list[str] | None = None,
    mmdc_cmd: list[str] | None = None,
) -> tuple[int, dict[str, Any]]:
    """Compile et/ou vérifie les figures déclarées dans `specs/manifest.json`."""
    atelier_root = memoire_root / "atelier"
    manifest_path = atelier_root / "specs" / "manifest.json"
    if not manifest_path.is_file():
        raise MissingPrerequisiteError(f"Manifeste introuvable : {manifest_path}")

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    all_figures: list[dict[str, Any]] = manifest.get("figures", [])
    units_filter = [u.strip() for u in units if u.strip()] if units else []
    if units_filter:
        selected = [f for f in all_figures if f["unit_id"] in units_filter]
    else:
        selected = list(all_figures)

    figures_dir = atelier_root / "figures"
    rendered_dir = figures_dir / "rendus"
    report_path = atelier_root / "aq" / "rapport-figures.json"

    figure_entries: list[dict[str, Any]] = []
    global_errors: list[dict[str, Any]] = []

    counts = {
        "expected": len(selected),
        "found_sources": 0,
        "compiled": 0,
        "copied_svg": 0,
        "cached": 0,
        "ok": 0,
        "missing_source": 0,
        "failed": 0,
    }

    cached_puml_cmd = puml_cmd
    cached_mmdc_cmd = mmdc_cmd

    for fig in selected:
        fid = fig["id"]
        uid = fig["unit_id"]
        bounds_raw = fig.get("ratio_bounds", [0.85, 2.20])
        ratio_bounds = (float(bounds_raw[0]), float(bounds_raw[1]))
        sources = _discover_figure_sources(figures_dir, fid)

        if len(sources) > 1:
            msg = f"Ambiguïté de sources pour {fid} : {[p.name for p, _ in sources]}"
            entry = {
                "id": fid,
                "unit_id": uid,
                "source": None,
                "source_format": None,
                "output": None,
                "render_format": None,
                "status": "failed",
                "width": None,
                "height": None,
                "aspect_ratio": None,
                "sha256": None,
                "errors": [msg],
            }
            figure_entries.append(entry)
            global_errors.append({"id": fid, "errors": [msg]})
            counts["failed"] += 1
            continue

        if len(sources) == 1:
            counts["found_sources"] += 1
            src_path, src_fmt = sources[0]
            rnd_ext = ".png" if src_fmt == "mmd" else ".svg"
            rnd_fmt = "png" if src_fmt == "mmd" else "svg"
            dst_path = rendered_dir / f"{fid}{rnd_ext}"
            src_rel = f"atelier/figures/{src_path.name}"
            dst_rel = f"atelier/figures/rendus/{dst_path.name}"
        else:
            src_path = None
            src_fmt = None
            src_rel = None
            # En mode check-only, chercher le rendu attendu (ou repli .svg)
            expected_ext = fig.get("render_ext", ".svg")
            cand_primary = rendered_dir / f"{fid}{expected_ext}"
            cand_fallback = rendered_dir / f"{fid}.svg"
            if cand_primary.is_file():
                dst_path = cand_primary
                rnd_fmt = expected_ext.lstrip(".")
            elif expected_ext != ".svg" and cand_fallback.is_file():
                dst_path = cand_fallback
                rnd_fmt = "svg"
            else:
                dst_path = cand_primary
                rnd_fmt = expected_ext.lstrip(".")
            dst_rel = f"atelier/figures/rendus/{dst_path.name}"

        errs: list[str] = []
        width: float | None = None
        height: float | None = None
        status = "failed"

        if check_only:
            if strict and src_path is None:
                errs.append(f"Source manquante en mode --strict pour {fid}")
            elif src_path is not None:
                if not dst_path.is_file():
                    errs.append(f"Rendu manquant : {dst_rel}")
                elif src_path.stat().st_mtime > dst_path.stat().st_mtime + 1e-3:
                    errs.append(f"Rendu obsolète ({src_path.name} plus récent que {dst_path.name})")

            if dst_path.is_file():
                v_errs, width, height = (
                    validate_png_file(dst_path, ratio_bounds)
                    if rnd_fmt == "png"
                    else validate_svg_file(dst_path, ratio_bounds)
                )
                errs.extend(v_errs)
            elif not errs:
                errs.append(f"Rendu manquant : {dst_rel}")

            status = "ok" if not errs else "failed"
            if status == "ok":
                counts["ok"] += 1
            else:
                counts["failed"] += 1
        else:
            if src_path is None:
                if strict or bool(units_filter):
                    errs.append(f"Source manquante pour {fid} dans {figures_dir}")
                    status = "failed"
                    counts["failed"] += 1
                else:
                    status = "missing_source"
                    counts["missing_source"] += 1
            else:
                # Vérifier si déjà en cache et à jour
                is_fresh = dst_path.is_file() and (src_path.stat().st_mtime <= dst_path.stat().st_mtime + 1e-3)
                if src_fmt == "svg":
                    s_errs, width, height = validate_svg_file(src_path, ratio_bounds)
                    if s_errs:
                        errs.extend(s_errs)
                        status = "failed"
                        counts["failed"] += 1
                    elif is_fresh:
                        d_errs, width, height = validate_svg_file(dst_path, ratio_bounds)
                        if not d_errs and _sha256_file(src_path) == _sha256_file(dst_path):
                            status = "cached"
                            counts["cached"] += 1
                        else:
                            _atomic_write_bytes(dst_path, src_path.read_bytes())
                            status = "copied"
                            counts["copied_svg"] += 1
                    else:
                        _atomic_write_bytes(dst_path, src_path.read_bytes())
                        status = "copied"
                        counts["copied_svg"] += 1
                elif src_fmt == "puml":
                    if is_fresh:
                        d_errs, width, height = validate_svg_file(dst_path, ratio_bounds)
                        if not d_errs:
                            status = "cached"
                            counts["cached"] += 1
                        else:
                            is_fresh = False
                    if not is_fresh:
                        if cached_puml_cmd is None:
                            cached_puml_cmd = _find_plantuml_cmd()
                        if not cached_puml_cmd:
                            raise MissingPrerequisiteError("Outil `plantuml` introuvable pour compiler les fichiers .puml.")
                        c_errs = _compile_puml(src_path, dst_path, cached_puml_cmd)
                        errs.extend(c_errs)
                        if not c_errs:
                            d_errs, width, height = validate_svg_file(dst_path, ratio_bounds)
                            errs.extend(d_errs)
                        if errs:
                            dst_path.unlink(missing_ok=True)
                            status = "failed"
                            counts["failed"] += 1
                        else:
                            status = "compiled"
                            counts["compiled"] += 1
                elif src_fmt == "mmd":
                    if is_fresh:
                        d_errs, width, height = validate_png_file(dst_path, ratio_bounds)
                        if not d_errs:
                            status = "cached"
                            counts["cached"] += 1
                        else:
                            is_fresh = False
                    if not is_fresh:
                        if cached_mmdc_cmd is None:
                            cached_mmdc_cmd = _find_mmdc_cmd()
                        if not cached_mmdc_cmd:
                            raise MissingPrerequisiteError("Outil `mmdc` (Mermaid CLI) introuvable pour compiler les fichiers .mmd.")
                        c_errs = _compile_mmd(src_path, dst_path, cached_mmdc_cmd)
                        errs.extend(c_errs)
                        if not c_errs:
                            d_errs, width, height = validate_png_file(dst_path, ratio_bounds)
                            errs.extend(d_errs)
                        if errs:
                            dst_path.unlink(missing_ok=True)
                            status = "failed"
                            counts["failed"] += 1
                        else:
                            status = "compiled"
                            counts["compiled"] += 1

        aspect = round(width / height, 3) if (width and height and height > 0) else None
        sha_val = _sha256_file(dst_path) if dst_path.is_file() and status != "failed" else None
        entry = {
            "id": fid,
            "unit_id": uid,
            "source": src_rel,
            "source_format": src_fmt,
            "output": dst_rel if dst_path.is_file() or src_path is not None else None,
            "render_format": rnd_fmt if dst_path.is_file() or src_path is not None else None,
            "status": status,
            "width": width,
            "height": height,
            "aspect_ratio": aspect,
            "sha256": sha_val,
            "errors": errs,
        }
        figure_entries.append(entry)
        if errs:
            global_errors.append({"id": fid, "errors": errs})

    report = {
        "schema_version": "1.0.0",
        "generated_at": _utc_now_iso(),
        "mode": "check-only" if check_only else "compile",
        "strict": strict,
        "units_filter": units_filter,
        "summary": counts,
        "figures": figure_entries,
        "errors": global_errors,
    }
    _atomic_write_text(report_path, json.dumps(report, ensure_ascii=False, indent=2) + "\n")

    exit_code = 1 if counts["failed"] > 0 else 0
    return exit_code, report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Compile et valide géométriquement les 29 figures du mémoire (SVG, PlantUML, Mermaid)."
    )
    parser.add_argument(
        "--units",
        help="Liste CSV des identifiants d'unités à filtrer (ex. ch01,ch02).",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Échoue (code 1) si une figure attendue manque de source ou échoue à la validation.",
    )
    parser.add_argument(
        "--check-only",
        action="store_true",
        help="Vérifie les rendus existants sans invoquer plantuml ni mmdc.",
    )
    parser.add_argument(
        "--memoire-root",
        type=Path,
        default=DEFAULT_MEMOIRE_ROOT,
        help="Racine du dossier Sources/Memoire/ (utile pour les tests isolés).",
    )
    args = parser.parse_args(argv)

    units_list = [u.strip() for u in args.units.split(",") if u.strip()] if args.units else None

    try:
        exit_code, report = run_compile_figures(
            memoire_root=args.memoire_root.resolve(),
            units=units_list,
            strict=args.strict,
            check_only=args.check_only,
        )
    except MissingPrerequisiteError as exc:
        print(f"PRÉREQUIS MANQUANT : {exc}", file=sys.stderr)
        return 2

    s = report["summary"]
    print(
        f"Figures ({report['mode']}, strict={report['strict']}) : "
        f"attendues={s['expected']}, sources={s['found_sources']}, "
        f"compilées={s['compiled']}, copiées_svg={s['copied_svg']}, "
        f"cache={s['cached']}, ok={s['ok']}, manquantes={s['missing_source']}, échecs={s['failed']}"
    )
    for err in report["errors"]:
        for msg in err["errors"]:
            print(f"  - [{err['id']}] {msg}", file=sys.stderr)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
