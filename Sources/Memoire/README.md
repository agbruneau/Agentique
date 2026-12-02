# Sources du mémoire professionnel (`Sources/Memoire/`)

[Accueil du dépôt](../../README.md) · [Livrables publiés (`../../Compendium/`)](../../Compendium/README.md) · [PDF (`Memoire.pdf`)](../../Compendium/Memoire.pdf) · [Markdown (`Memoire.md`)](../../Compendium/Memoire.md) · [Index des sources (`../`)](../README.md) · [Gabarit PDF (`../gabarit-pdf/`)](../gabarit-pdf/README.md)

Ce répertoire abrite la fabrique éditoriale (`atelier/`, [`PRD.md`](PRD.md) et [`PLAN.md`](PLAN.md)) qui produit, vérifie et publie le mémoire professionnel de référence **Orchestration formelle et interopérabilité multidimensionnelle des systèmes multi-agents autonomes** — *Architecture de référence, vérification de sûreté et gouvernance des flux de travaux d'entreprise (non-avis)* — vers les livrables canoniques [`../../Compendium/Memoire.pdf`](../../Compendium/Memoire.pdf) et [`../../Compendium/Memoire.md`](../../Compendium/Memoire.md).

Le mémoire s'appuie exclusivement sur le corpus fondateur tripartite : **Weske (2024)** (*Business Process Management: Concepts, Languages, Architectures*, 4e éd., Springer), **Vernadat et al. (2025)** (*Interoperability Principles and Standards: Applications to Collaborative and Automated Systems*, Springer) et **Huang (2025)** (*Agentic AI: Theories and Practices*, Springer), avec réutilisation en lecture seule du gabarit Typst partagé [`../gabarit-pdf/gabarit-collection.typ`](../gabarit-pdf/gabarit-collection.typ).

---

## Contenu du répertoire

- **[`PRD.md`](PRD.md)** *(lecture seule)* : cahier des charges de référence spécifiant la problématique centrale (`PC`), les trois sous-questions directrices (`SQD1`–`SQD3`), l'architecture exacte des `7` chapitres (`26` sections `1.1`–`7.3`, `73` sous-sections `1.1.1`–`7.3.3`), les `29` figures (`Fig-1.1` à `Fig-7.3`), les `611` ancrages obligatoires du corpus et les `4` annexes techniques (`Annexe A` à `Annexe D`).
- **[`PLAN.md`](PLAN.md)** : plan directeur d'exécution, contrats d'interface de l'atelier et matrice des `12` contrôles mécaniques (`CA-01` à `CA-12`).
- **[`.gitignore`](.gitignore)** : règles d'exclusion bloquant le suivi Git des fichiers sous droit d'auteur (`atelier/corpus-pdf/`, `atelier/corpus-texte/`), des artefacts de compilation (`atelier/build/`) et des caches Python (`__pycache__/`, `*.py[cod]`, `.pytest_cache/`).
- **`atelier/`** : atelier complet de spécification, de rédaction, de compilation iconographique et de validation :
  - `specs/` : manifeste normatif SSOT ([`manifest.json`](atelier/specs/manifest.json) : métadonnées, `13` unités, `29` figures, budgets de mots et de pagination, ancrages PRD et expressions interdites).
  - `manuscrit/` : `13` unités Markdown (`00-liminaire.md`, `ch01-introduction.md` à `ch07-conclusion.md`, `08-bibliographie.md` et `annexe-a-correspondance.md` à `annexe-d-grille-audit.md`).
  - `figures/` : `29` sources iconographiques (`16` infographies `SVG` natives, `10` diagrammes `PlantUML` `.puml` → `.svg`, `3` diagrammes `Mermaid` `.mmd` → `.png` `300 DPI`) et leurs `29` rendus compilés vérifiés sous `figures/rendus/`.
  - `sources-fiches/` et `index/` : `3` fiches de tables des matières (`.md`), index structurel [`corpus-index.json`](atelier/index/corpus-index.json) (sections `§X.Y`, correspondance pages livre/PDF et empreintes `SHA-256`, sans texte intégral protégé) et [`glossaire-sigles.json`](atelier/index/glossaire-sigles.json).
  - `lots/` : journal sérialisé [`registre.json`](atelier/lots/registre.json) et lots produits par jalon avant intégration dans `manuscrit/`.
  - `aq/` : rapports de preuve et d'audit (`rapport-ingestion.json`, `rapport-figures.json`, revues `revue-m1.md` à `revue-m5.md`, `audit-contenu.md`, `echantillon-ca09.json`, `recollation-aveugle.md`, `rapport-visuel-pdf.md` et `rapport-verifie.json` attestant `12/12 PASS` sur `CA-01`–`CA-12`).
  - `outils/` : `7` scripts Python déterministes (`ingere_corpus.py`, `compile_figures.py`, `lot_integrateur.py`, `assemble_memoire.py`, `verifie_memoire.py`, `echantillon_aq.py` et la suite `pytest` `test_outillage.py` totalisant `37` tests).
  - **Dossiers locaux exclus de Git (protection du droit d'auteur et compilation)** :
    - `atelier/corpus-pdf/` *(ignoré par `.gitignore`)* : `3` PDF intégraux Springer sous droit d'auteur (ou résolus via la variable d'environnement `MEMOIRE_CORPUS_PDF_DIR`). Ne jamais suivre ni pousser.
    - `atelier/corpus-texte/` *(ignoré par `.gitignore`)* : extractions JSONL page par page (`weske.jsonl`, `vernadat.jsonl`, `huang.jsonl`) produites localement par `ingere_corpus.py` pour l'audit `CA-08`/`CA-09`. Ne jamais suivre ni pousser.
    - `atelier/build/` *(ignoré par `.gitignore`)* : fichier intermédiaire `Memoire.typ` et aperçus PNG de contrôle visuel.

---

## Livrables publiés (`../../Compendium/`)

- [`Memoire.pdf`](../../Compendium/Memoire.pdf) : `147` pages physiques (`135` pages numérotées, `Typst 6,14 × 9,21 po`, `4 921 915` octets, `126` signets TOC, `29` figures intégrées, `0` bloc hors cadre).
- [`Memoire.md`](../../Compendium/Memoire.md) : édition Markdown consolidée (`340 148` octets, `1 061` lignes, `38 635` mots totaux dont `36 186` mots de corps `CA-01`, `13` unités, `893` citations valides `CA-03`, `611/611` ancrages PRD `CA-04`, `29/29` figures liées en relatif vers `../Sources/Memoire/atelier/figures/rendus/`).

---

## Commandes de validation et de publication

Exécuter depuis la racine du dépôt (`Agentique/`, sous Windows PowerShell `5.1` ; `-B` et `-p no:cacheprovider` évitent la génération de caches) :

```powershell
# 1. Vérifier l'ingestion locale du corpus tripartite (sans fuite Git)
python -B Sources/Memoire/atelier/outils/ingere_corpus.py --verify

# 2. Recompiler (si édition des sources) puis vérifier les 29 figures
python -B Sources/Memoire/atelier/outils/compile_figures.py --strict
python -B Sources/Memoire/atelier/outils/compile_figures.py --strict --check-only

# 3. Assembler ../../Compendium/Memoire.md et compiler ../../Compendium/Memoire.pdf
python -B Sources/Memoire/atelier/outils/assemble_memoire.py --all

# 4. Exécuter la porte mécanique complète CA-01 à CA-12 (12/12 PASS requis)
python -B Sources/Memoire/atelier/outils/verifie_memoire.py --strict --check-deliverables

# 5. Exécuter les suites pytest (37 tests outillage Mémoire + 19 tests gabarit PDF partagé)
python -B -m pytest -p no:cacheprovider Sources/Memoire/atelier/outils/test_outillage.py -q
python -B -m pytest -p no:cacheprovider Sources/gabarit-pdf/test_gabarit_pdf.py -q
```
