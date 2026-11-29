# Sources de l'ouvrage maître (`Sources/Compendium/`)

[Accueil du dépôt](../../README.md) · [Compendium publié (`../../Compendium/`)](../../Compendium/README.md) · [Archive des Tomes (`../../Tomes/`)](../../Tomes/README.md) · [Index des sources (`../`)](../README.md) · [Cartographie (`../Cartographie/`)](../Cartographie/README.md) · [MindMap HTML](../Cartographie/MindMap%20-%20Cartographie%20th%C3%A9matique%20du%20Compendium.html)

Ce répertoire abrite l'usine éditoriale `ouvrage/` qui produit, vérifie et publie le traité unifié **Interopérabilité et Automatisation Agentique au sein des écosystèmes d'entreprise** — *Traité unifié d'architecture hybride, de gouvernance hors modèle et d'homologation vérifiable (non-avis)* — vers les livrables canoniques [`../../Compendium/Compendium.pdf`](../../Compendium/Compendium.pdf) et [`../../Compendium/Compendium.md`](../../Compendium/Compendium.md).

---

## Contenu du répertoire

- **`ouvrage/`** : atelier complet de spécification, de rédaction, d'ancrage probatoire et d'assemblage publiant vers [`../../Compendium/`](../../Compendium/README.md) :
  - `specs/` : manifeste normatif (`manifest.json`, titre directeur de `81` caractères, sous-titre `(non-avis)` de `104` caractères, `12` `part_titles`, `42` unités, budget cible `180 000` mots `± 8 %`) et protocole de collecte ouverte (`protocole-mlr-compendium.json`, gel au `2 décembre 2026`).
  - `manuscrit/` : `00 - Liminaire.md`, `12` parties (`36` chapitres `D01`–`D12`) et `5` annexes déterministes (`13 - Annexes/Annexe A..E.md` générées sans édition manuelle par `outils/genere_annexes.py`).
  - `schemas/` : `139` sources iconographiques (`58` PlantUML `.puml` → `.svg`, `23` Mermaid `.mmd` → `.png` `300 DPI`, `58` infographies `.svg`) et leurs rendus compilés sous `schemas/rendus/`.
  - `sources/` et `recherche/` : `37` bibliographies fermées (`ch00..ch36-sources.md`), corpus primaire ouvert de `135` sources `L+` hachées `SHA-256` et registre de `27` exclusions `Statut F`.
  - `registre/` : `7` registres JSON SSOT (`mindmap-complet.json` à `380` nœuds et `616` relations, `specifications-lplus.json` à `57` entrées incluant les statuts `INFORMATIONAL_RFC`, `IETF_INDIVIDUAL_DRAFT`, `SPEC_DEVELOPMENT` et `RC_OR_ALPHA`, `matrice-exig-prr-c40.json` à `305 EXIG-*` — `287 + 4 = 291` universelles + `14` sectorielles —, `52 CAP` — `42` invariantes / `10` conditionnelles —, `24 PEX v1.2` — `5` enrichies, `12` complétées, `7` créées —, `PRR-75` dont `24` bloquantes, `C01–C40`, `5 SBB`, `43 INI` / `15 POR` / `27 SIG`, `concordance-taxonomies.json` couvrant `DIV-02` et `DISC-01`–`DISC-05` avec unification `L0` + `OO1–OO4`, `ancres-chronologiques.json` à `77` entrées consolidées / `74` jalons distincts `2018–2035`, `faits-empiriques.json` à `16` faits, et `glossaire-termes.json` à `79` vedettes couvrant `37/37` unités narratives incluant **`Automatisation agentique`**, **`Continuum d'automatisation`**, **`Système d'entreprise`** et **`Agentivité des systèmes`**).
  - `ancrage/` et `aq/` : `37` journaux d'audit atomique `G2`, rapport `G0` (`rapports-g0.json` scellant `14/14` extraits `CA-G0-SYNC` préfixés `Sources/Tomes/` sur `Tome 8/trousse/`), doubles recollations `G3` (`148 × 2`), journaux `G4`/`G5` et passe de remédiation transversale `T01`–`T13` consignée dans [`ouvrage/aq/rapport-lissage-et-visuel.md`](ouvrage/aq/rapport-lissage-et-visuel.md) (§ 8).
  - `outils/` : `14` fichiers — `9` scripts Python déterministes (`_communs.py`, `verifie_specs.py`, `collecte_mlr_ouverte.py` requérant `lxml`, `compile_schemas_compendium.py`, `execute_g0.py`, `genere_annexes.py`, `echantillon_aq.py`, `verifie_manuscrit.py`, `assemble_livre.py`) et `5` suites `pytest` totalisant `43` tests (`test_collecte_mlr.py`, `test_compile_schemas.py`, `test_execute_g0.py`, `test_outillage_aq.py`, `test_verifie_specs.py`).

---

## Livrables publiés (`../../Compendium/`)

- [`Compendium.pdf`](../../Compendium/Compendium.pdf) : `869` pages physiques (`Typst 6,14 × 9,21 po`, `25 729 113` octets, `408` signets TOC, `139` schémas).
- [`Compendium.md`](../../Compendium/Compendium.md) : édition Markdown consolidée (`1 948 904` octets, `8 689` lignes, `250 633` mots totaux, `184 892` mots de prose `CA-01` : `170 674` narratifs + `14 218` annexes, `409` titres `H1–H4`, `42` unités éditoriales, `37` bibliographies, `139/139` figures et `115/115` tableaux appelés en prose).

---

## Commandes de validation et de publication

Exécuter depuis la racine du dépôt (`-B` et `-p no:cacheprovider` évitent la génération de caches ; `collecte_mlr_ouverte.py` requiert `lxml` ; ajouter `--output <chemin-temporaire.json>` à `execute_g0.py` pour ne pas modifier l'horodatage de `aq/rapports-g0.json`) :

```powershell
python -B Sources/Compendium/ouvrage/outils/verifie_specs.py
python -B Sources/Compendium/ouvrage/outils/collecte_mlr_ouverte.py --verify
# En cas d'édition de schémas dans ouvrage/schemas/, recompiler les 139 rendus avant --check-only :
python -B Sources/Compendium/ouvrage/outils/compile_schemas_compendium.py --strict
python -B Sources/Compendium/ouvrage/outils/compile_schemas_compendium.py --check-only
python -B Sources/Compendium/ouvrage/outils/execute_g0.py --verify-sync-manifest --output "$env:TEMP\rapports-g0.json"
python -B Sources/Compendium/ouvrage/outils/genere_annexes.py
python -B Sources/Compendium/ouvrage/outils/assemble_livre.py --all
python -B Sources/Compendium/ouvrage/outils/verifie_manuscrit.py --strict --check-deliverables
python -B -m pytest -p no:cacheprovider Sources/Compendium/ouvrage/outils -q
```
