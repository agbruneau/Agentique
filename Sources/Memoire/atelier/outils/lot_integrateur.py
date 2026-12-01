#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Intégrateur atomique de lots Markdown vers `Sources/Memoire/atelier/manuscrit/`.

Valide l'encodage UTF-8 sans BOM, le bloc YAML (`unit_id`, `milestone`,
`target_file`, `figures`, `author_worker`) contre `specs/manifest.json`, l'absence
de marqueurs de conflit Git, puis écrit atomiquement l'unité dans `manuscrit/` et
met à jour `atelier/lots/registre.json`.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile
from typing import Any

import yaml

TOOLS_DIR = Path(__file__).resolve().parent
DEFAULT_MEMOIRE_ROOT = TOOLS_DIR.parents[1]

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

REQUIRED_YAML_KEYS = ("unit_id", "milestone", "target_file", "figures", "author_worker")

_CONFLICT_MARKER_RE = re.compile(r"^(?:<{7}|={7}|>{7})(?:\s|$)", re.MULTILINE)
_RESIDUAL_BLOCKER_RE = re.compile(r"\[À COMPLÉTER\]")
_FENCE_RE = re.compile(r"^[ \t]*(`{3,}|~{3,})")
_WORD_TOKEN_RE = re.compile(r"\S+")
_ALPHA_NUM_RE = re.compile(r"[0-9A-Za-zÀ-ÖØ-öø-ÿŒœÆæ]")


class MissingPrerequisiteError(RuntimeError):
    """Prérequis manquant (code de sortie 2)."""


class LotValidationError(ValueError):
    """Échec de validation d'un lot (code de sortie 1)."""


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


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


def _atomic_write_text(dest: Path, text: str) -> None:
    _atomic_write_bytes(dest, text.encode("utf-8"))


def _count_prose_words(md_body: str) -> int:
    """Compte les mots de prose hors blocs clôturés, commentaires HTML et URLs Markdown."""
    cleaned_lines: list[str] = []
    fence_char: str | None = None
    fence_len = 0
    for ln in md_body.splitlines():
        if fence_char is None:
            m = _FENCE_RE.match(ln)
            if m:
                fence_char = m.group(1)[0]
                fence_len = len(m.group(1))
                continue
            cleaned_lines.append(ln)
        else:
            st = ln.strip()
            if st.startswith(fence_char * fence_len) and st == fence_char * len(st):
                fence_char = None
                fence_len = 0

    text = "\n".join(cleaned_lines)
    text = re.sub(r"<!--.*?-->", " ", text, flags=re.DOTALL)
    text = re.sub(r"!\[([^\]]*)\]\([^)]+\)", r" \1 ", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r" \1 ", text)
    text = re.sub(r"https?://\S+", " ", text)
    text = text.replace("|", " ")
    return sum(1 for tok in _WORD_TOKEN_RE.findall(text) if _ALPHA_NUM_RE.search(tok))


def _load_manifest(memoire_root: Path) -> dict[str, Any]:
    manifest_path = memoire_root / "atelier" / "specs" / "manifest.json"
    if not manifest_path.is_file():
        raise MissingPrerequisiteError(f"Manifeste introuvable : {manifest_path}")
    return json.loads(manifest_path.read_text(encoding="utf-8"))


def _parse_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].rstrip("\r\n") != "---":
        raise LotValidationError("En-tête YAML obligatoire manquant (ligne 1 doit être `---`).")

    end_idx = -1
    for i in range(1, len(lines)):
        if lines[i].rstrip("\r\n") in ("---", "..."):
            end_idx = i
            break
    if end_idx == -1:
        raise LotValidationError("Délimiteur de fermeture YAML (`---` ou `...`) introuvable.")

    yaml_raw = "".join(lines[1:end_idx])
    try:
        parsed = yaml.safe_load(yaml_raw)
    except yaml.YAMLError as exc:
        raise LotValidationError(f"YAML invalide : {exc}") from exc

    if not isinstance(parsed, dict):
        raise LotValidationError("L'en-tête YAML doit être un dictionnaire de métadonnées.")

    body = "".join(lines[end_idx + 1 :])
    return parsed, body


def _validate_target_path(raw_target: Any, unit: dict[str, Any], manuscrit_dir: Path) -> Path:
    if not isinstance(raw_target, str) or not raw_target.strip():
        raise LotValidationError("Champ `target_file` vide ou invalide.")

    norm = raw_target.strip().replace("\\", "/")
    if norm.startswith("/") or ".." in norm.split("/") or re.match(r"^[a-zA-Z]:", norm):
        raise LotValidationError(f"Chemin `target_file` non sécuritaire : {raw_target!r}")

    expected_file = unit.get("file") or f"manuscrit/{unit['target_file']}"
    expected_name = unit.get("target_file") or Path(expected_file).name
    if norm not in (expected_file, expected_name):
        raise LotValidationError(
            f"`target_file` ({norm!r}) ne correspond pas à l'unité {unit['unit_id']!r} "
            f"(attendu : {expected_file!r} ou {expected_name!r})."
        )

    dest = (manuscrit_dir / expected_name).resolve()
    manuscrit_resolved = manuscrit_dir.resolve()
    try:
        dest.relative_to(manuscrit_resolved)
    except ValueError as exc:
        raise LotValidationError(f"Destination hors de atelier/manuscrit/ : {dest}") from exc
    return dest


def apply_lot(
    lot_path: Path,
    *,
    memoire_root: Path = DEFAULT_MEMOIRE_ROOT,
) -> dict[str, Any]:
    """Valide et intègre atomiquement un lot Markdown dans `atelier/manuscrit/`."""
    manifest = _load_manifest(memoire_root)
    if not lot_path.is_file():
        raise MissingPrerequisiteError(f"Fichier lot introuvable : {lot_path}")

    raw_bytes = lot_path.read_bytes()
    if raw_bytes.startswith(b"\xef\xbb\xbf"):
        raise LotValidationError(f"BOM UTF-8 interdit dans {lot_path}")

    try:
        raw_text = raw_bytes.decode("utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        raise LotValidationError(f"Encodage UTF-8 invalide dans {lot_path} : {exc}") from exc

    meta, raw_body = _parse_frontmatter(raw_text)

    missing_keys = [k for k in REQUIRED_YAML_KEYS if k not in meta]
    if missing_keys:
        raise LotValidationError(f"Clés YAML obligatoires manquantes : {missing_keys}")

    unit_id = meta["unit_id"]
    units_map = {u["unit_id"]: u for u in manifest.get("units", [])}
    if not isinstance(unit_id, str) or unit_id not in units_map:
        raise LotValidationError(f"`unit_id` inconnu dans manifest.json : {unit_id!r}")
    unit = units_map[unit_id]

    if meta["milestone"] != unit["milestone"]:
        raise LotValidationError(
            f"`milestone` ({meta['milestone']!r}) incompatible avec {unit_id!r} (attendu : {unit['milestone']!r})."
        )

    expected_figs = unit.get("figures", [])
    if not isinstance(meta["figures"], list) or not all(isinstance(x, str) for x in meta["figures"]):
        raise LotValidationError("Champ `figures` doit être une liste de chaînes.")
    if meta["figures"] != expected_figs:
        raise LotValidationError(
            f"`figures` ({meta['figures']!r}) ne correspond pas au manifeste pour {unit_id!r} (attendu : {expected_figs!r})."
        )

    author_worker = meta["author_worker"]
    if not isinstance(author_worker, str) or not author_worker.strip():
        raise LotValidationError("Champ `author_worker` doit être une chaîne non vide.")

    atelier_root = memoire_root / "atelier"
    manuscrit_dir = atelier_root / "manuscrit"
    dest_path = _validate_target_path(meta["target_file"], unit, manuscrit_dir)

    normalized_body = raw_body.replace("\r\n", "\n").replace("\r", "\n").lstrip("\n")
    if not normalized_body.strip():
        raise LotValidationError("Corps du lot vide après l'en-tête YAML.")

    if _CONFLICT_MARKER_RE.search(normalized_body):
        raise LotValidationError("Marqueur de conflit Git détecté dans le corps du lot.")
    if _RESIDUAL_BLOCKER_RE.search(normalized_body):
        raise LotValidationError("Marqueur résiduel `[À COMPLÉTER]` détecté dans le corps du lot.")

    if not normalized_body.endswith("\n"):
        normalized_body += "\n"

    body_bytes = normalized_body.encode("utf-8")
    _atomic_write_bytes(dest_path, body_bytes)

    sha_lot = _sha256_bytes(raw_bytes)
    sha_manuscrit = _sha256_bytes(body_bytes)
    word_count = _count_prose_words(normalized_body)
    now_iso = _utc_now_iso()

    try:
        lot_rel = lot_path.resolve().relative_to(memoire_root.resolve()).as_posix()
    except ValueError:
        lot_rel = lot_path.as_posix()
    target_rel = f"atelier/manuscrit/{dest_path.name}"

    registre_path = atelier_root / "lots" / "registre.json"
    if registre_path.is_file():
        registre = json.loads(registre_path.read_text(encoding="utf-8"))
    else:
        registre = {
            "schema_version": "1.0.0",
            "updated_at": now_iso,
            "units": {},
            "history": [],
        }

    registre["updated_at"] = now_iso
    registre.setdefault("units", {})[unit_id] = {
        "unit_id": unit_id,
        "milestone": unit["milestone"],
        "lot_file": lot_rel,
        "target_file": target_rel,
        "author_worker": author_worker.strip(),
        "figures": expected_figs,
        "sha256_lot": sha_lot,
        "sha256_manuscrit": sha_manuscrit,
        "word_count": word_count,
        "applied_at": now_iso,
    }
    registre.setdefault("history", []).append(
        {
            "unit_id": unit_id,
            "milestone": unit["milestone"],
            "lot_file": lot_rel,
            "author_worker": author_worker.strip(),
            "sha256_manuscrit": sha_manuscrit,
            "word_count": word_count,
            "applied_at": now_iso,
        }
    )

    _atomic_write_text(registre_path, json.dumps(registre, ensure_ascii=False, indent=2) + "\n")
    return registre["units"][unit_id]


def check_status(*, memoire_root: Path = DEFAULT_MEMOIRE_ROOT) -> tuple[int, dict[str, Any]]:
    """Contrôle l'état d'intégration des 13 unités par rapport à `lots/registre.json`."""
    manifest = _load_manifest(memoire_root)
    atelier_root = memoire_root / "atelier"
    registre_path = atelier_root / "lots" / "registre.json"
    registre = json.loads(registre_path.read_text(encoding="utf-8")) if registre_path.is_file() else {"units": {}}
    reg_units = registre.get("units", {})

    rows: list[dict[str, Any]] = []
    drifted = 0
    total_words = 0
    applied_count = 0

    for u in manifest.get("units", []):
        uid = u["unit_id"]
        target_name = u.get("target_file") or Path(u["file"]).name
        manuscrit_path = atelier_root / "manuscrit" / target_name
        reg_entry = reg_units.get(uid)

        if reg_entry is None and not manuscrit_path.is_file():
            rows.append({"unit_id": uid, "status": "MISSING", "words": 0, "file": f"atelier/manuscrit/{target_name}"})
            continue

        if reg_entry is None and manuscrit_path.is_file():
            drifted += 1
            wc = _count_prose_words(manuscrit_path.read_text(encoding="utf-8"))
            rows.append(
                {
                    "unit_id": uid,
                    "status": "DRIFTED",
                    "words": wc,
                    "file": f"atelier/manuscrit/{target_name}",
                    "reason": "Présent sur disque sans entrée dans registre.json",
                }
            )
            continue

        if not manuscrit_path.is_file():
            drifted += 1
            rows.append(
                {
                    "unit_id": uid,
                    "status": "DRIFTED",
                    "words": 0,
                    "file": f"atelier/manuscrit/{target_name}",
                    "reason": "Enregistré dans registre.json mais absent sur disque",
                }
            )
            continue

        disk_bytes = manuscrit_path.read_bytes()
        disk_sha = _sha256_bytes(disk_bytes)
        wc = _count_prose_words(disk_bytes.decode("utf-8", errors="replace"))
        if disk_sha != reg_entry.get("sha256_manuscrit"):
            drifted += 1
            rows.append(
                {
                    "unit_id": uid,
                    "status": "DRIFTED",
                    "words": wc,
                    "file": f"atelier/manuscrit/{target_name}",
                    "reason": "SHA-256 sur disque divergent de registre.json",
                }
            )
        else:
            applied_count += 1
            total_words += wc
            rows.append({"unit_id": uid, "status": "APPLIED", "words": wc, "file": f"atelier/manuscrit/{target_name}"})

    summary = {
        "applied": applied_count,
        "missing": sum(1 for r in rows if r["status"] == "MISSING"),
        "drifted": drifted,
        "total_words": total_words,
        "units": rows,
    }
    return (1 if drifted > 0 else 0), summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Intègre atomiquement un lot Markdown validé vers Sources/Memoire/atelier/manuscrit/."
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--apply", type=Path, metavar="LOT_MD", help="Valide et applique un lot Markdown.")
    group.add_argument("--status", action="store_true", help="Affiche l'état des 13 unités et vérifie les SHA-256.")
    parser.add_argument(
        "--memoire-root",
        type=Path,
        default=DEFAULT_MEMOIRE_ROOT,
        help="Racine du dossier Sources/Memoire/ (utile pour les tests isolés).",
    )
    args = parser.parse_args(argv)
    mroot = args.memoire_root.resolve()

    try:
        if args.apply is not None:
            entry = apply_lot(args.apply.resolve(), memoire_root=mroot)
            print(
                f"OK APPLIED [{entry['unit_id']}] -> {entry['target_file']} "
                f"({entry['word_count']} mots, sha256={entry['sha256_manuscrit'][:12]}...)"
            )
            return 0

        code, summary = check_status(memoire_root=mroot)
        for row in summary["units"]:
            extra = f" — {row['reason']}" if "reason" in row else ""
            print(f"[{row['status']:7s}] {row['unit_id']:10s} | {row['words']:5d} mots | {row['file']}{extra}")
        print(
            f"TOTAL : applied={summary['applied']}/13, missing={summary['missing']}, "
            f"drifted={summary['drifted']}, mots={summary['total_words']}"
        )
        return code
    except MissingPrerequisiteError as exc:
        print(f"PRÉREQUIS MANQUANT : {exc}", file=sys.stderr)
        return 2
    except LotValidationError as exc:
        print(f"ÉCHEC VALIDATION LOT : {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
