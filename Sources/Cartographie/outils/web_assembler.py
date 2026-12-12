#!/usr/bin/env python3
"""Assembleur déterministe des sources modulaires Web de la MindMap du Compendium.

Assemble :
- ``Sources/Cartographie/outils/template_mindmap.html`` (squelette léger avec marqueurs)
- ``Sources/Cartographie/outils/web/styles/*.css`` (``00-tokens.css``..``05-print.css``)
- ``Sources/Cartographie/outils/web/partials/*.html`` (``01-topbar.html``..``06-overlays.html``)
- ``Sources/Cartographie/outils/web/js/*.js`` (``01-utils.js``..``12-app.js``)

Produit un gabarit HTML complet prêt pour l'injection de ``__PAGE_TITLE__``
et ``__CORPUS_DATA_JSON__`` par ``compiler_mindmap.py``.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import re

CSS_LAYER_DECLARATION = "@layer reset, base, theme, components, views, utilities;"
_CSS_LAYER_DUP_RE = re.compile(
    r"^\s*@layer\s+reset\s*,\s*base\s*,\s*theme\s*,\s*components\s*,\s*views\s*,\s*utilities\s*;\s*\n?",
    re.MULTILINE,
)

REQUIRED_TEMPLATE_MARKERS = ("__APP_CSS__", "__APP_BODY__", "__APP_JS__")
FORBIDDEN_NET_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("URL externe http(s)", re.compile(r"https?://", re.IGNORECASE)),
    ("balise <script src=...>", re.compile(r"<script[^>]+src\s*=", re.IGNORECASE)),
    ("import CSS externe", re.compile(r"@import\s+url\(", re.IGNORECASE)),
    ("appel réseau fetch()", re.compile(r"\bfetch\s*\(")),
)


def _read_utf8_lf(path: Path) -> str:
    """Lit un fichier texte en vérifiant UTF-8 sans BOM et fins de ligne LF strictes."""
    if not path.is_file():
        raise FileNotFoundError(f"Fichier source introuvable : {path}")
    raw = path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        raise ValueError(f"BOM UTF-8 interdit détecté dans {path}")
    if b"\r" in raw:
        raise ValueError(f"Fin de ligne CR/CRLF interdite détectée dans {path}")
    return raw.decode("utf-8")


def _sorted_assets(directory: Path, pattern: str) -> list[Path]:
    """Retourne les fichiers correspondant à ``pattern`` triés de façon déterministe."""
    if not directory.is_dir():
        raise FileNotFoundError(f"Dossier source introuvable : {directory}")
    files = sorted(p for p in directory.glob(pattern) if p.is_file())
    if not files:
        raise ValueError(f"Aucun fichier '{pattern}' trouvé dans {directory}")
    return files


def assemble_css(styles_dir: Path) -> str:
    """Concatène ``styles/*.css`` en préfixant une unique déclaration ``@layer``."""
    chunks: list[str] = []
    for css_path in _sorted_assets(styles_dir, "*.css"):
        text = _read_utf8_lf(css_path)
        # Supprime toute redéclaration de l'ordre des couches pour garantir l'unicité en tête
        cleaned = _CSS_LAYER_DUP_RE.sub("", text).rstrip("\n")
        if cleaned:
            chunks.append(f"/* === {css_path.name} === */\n{cleaned}")
    assembled = CSS_LAYER_DECLARATION + "\n\n" + "\n\n".join(chunks)
    if assembled.count(CSS_LAYER_DECLARATION) != 1:
        raise ValueError("Déclaration @layer dupliquée ou absente après assemblage CSS")
    return assembled


def assemble_partials(partials_dir: Path) -> str:
    """Concatène les partiels HTML dans l'ordre trié."""
    chunks: list[str] = []
    for part_path in _sorted_assets(partials_dir, "*.html"):
        text = _read_utf8_lf(part_path).rstrip("\n")
        if text:
            chunks.append(text)
    return "\n".join(chunks)


def assemble_js(js_dir: Path) -> str:
    """Assemble les modules JS dans un unique IIFE ``\"use strict\"`` sans ré-indenter."""
    chunks: list[str] = []
    for js_path in _sorted_assets(js_dir, "*.js"):
        text = _read_utf8_lf(js_path).rstrip("\n")
        if text:
            chunks.append(f"    /* === {js_path.name} === */\n{text}")
    body = "\n\n".join(chunks)
    return '  (function () {\n    "use strict";\n\n' + body + "\n  })();"


def assemble_template(outils_dir: Path) -> str:
    """Assemble le squelette ``template_mindmap.html`` et les modules ``outils/web/``.

    Préserve ``__PAGE_TITLE__`` et ``__CORPUS_DATA_JSON__`` pour ``compiler_mindmap.py``.
    Garantit UTF-8 sans BOM, LF strict, zéro marqueur ``__APP_*__`` résiduel et
    zéro référence réseau/``http(s)://``.
    """
    outils_root = Path(outils_dir).resolve()
    skeleton_path = outils_root / "template_mindmap.html"
    web_dir = outils_root / "web"

    skeleton = _read_utf8_lf(skeleton_path)
    for marker in REQUIRED_TEMPLATE_MARKERS:
        count = skeleton.count(marker)
        if count != 1:
            raise ValueError(
                f"Marqueur {marker} doit apparaître exactement 1 fois dans {skeleton_path} (trouvé : {count})"
            )

    if skeleton.count("__CORPUS_DATA_JSON__") != 1:
        raise ValueError(
            f"Marqueur __CORPUS_DATA_JSON__ doit apparaître exactement 1 fois dans {skeleton_path}"
        )
    if "__PAGE_TITLE__" not in skeleton:
        raise ValueError(f"Marqueur __PAGE_TITLE__ absent dans {skeleton_path}")

    css_bundle = assemble_css(web_dir / "styles")
    body_bundle = assemble_partials(web_dir / "partials")
    js_bundle = assemble_js(web_dir / "js")

    assembled = (
        skeleton.replace("__APP_CSS__", css_bundle, 1)
        .replace("__APP_BODY__", body_bundle, 1)
        .replace("__APP_JS__", js_bundle, 1)
    )

    if "\r" in assembled:
        raise ValueError("Fin de ligne CR/CRLF détectée après assemblage du gabarit")
    if assembled.startswith("\ufeff"):
        raise ValueError("BOM UTF-8 détecté après assemblage du gabarit")

    for marker in REQUIRED_TEMPLATE_MARKERS:
        if marker in assembled:
            raise ValueError(f"Marqueur non résolu après assemblage : {marker}")

    for label, pattern in FORBIDDEN_NET_PATTERNS:
        m = pattern.search(assembled)
        if m is not None:
            raise ValueError(f"Contenu interdit détecté ({label}) dans le gabarit assemblé : {m.group(0)!r}")

    return assembled


def main() -> int:
    """Point d'entrée CLI de validation d'assemblage."""
    parser = argparse.ArgumentParser(
        description="Vérifie et assemble le gabarit HTML modulaire de la MindMap."
    )
    parser.add_argument(
        "--outils-dir",
        type=Path,
        default=Path(__file__).resolve().parent,
        help="Dossier contenant template_mindmap.html et web/.",
    )
    args = parser.parse_args()
    html = assemble_template(args.outils_dir)
    print(f"Assemblage valide ({len(html)} caractères, {html.count(chr(10)) + 1} lignes).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
