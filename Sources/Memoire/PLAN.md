# Plan directeur d'exécution Teamwork (`Sources/Memoire/PLAN.md`)

**Cahier des charges de référence** : [`Sources/Memoire/PRD.md`](./PRD.md) *(lecture seule stricte)*  
**Titre de l'ouvrage cible** : *Orchestration formelle et interopérabilité multidimensionnelle des systèmes multi-agents autonomes : architecture de référence, vérification de sûreté et gouvernance des flux de travaux d'entreprise*  
**Mode d'orchestration cible** : Exécution autonome multi-agents via le skill **Teamwork** (`/teamwork`) sous Windows / PowerShell  
**Livrables finaux publiés** : [`Compendium/Memoire.md`](../../Compendium/Memoire.md) et [`Compendium/Memoire.pdf`](../../Compendium/Memoire.pdf)

> **Note de relocalisation** : la fabrique éditoriale et les sources résident sous `Sources/Memoire/`, et les livrables finaux publiés sous `Compendium/Memoire.{md,pdf}` ; [`Sources/Memoire/PRD.md`](./PRD.md) demeure figé en lecture seule.

---

## 1. Mandat, objectifs et principes directeurs

Ce document constitue le contrat opérationnel unique permettant à une équipe d'agents orchestrée par **Teamwork** de produire, vérifier et publier intégralement le mémoire professionnel spécifié dans [`Sources/Memoire/PRD.md`](./PRD.md), de l'ingestion hors ligne des trois ouvrages fondateurs jusqu'à la compilation PDF Typst, la recollation aveugle et la publication sur `origin main`.

### 1.1 Principes d'ingénierie non négociables

1. **Fidélité intégrale au PRD** : le manuscrit respecte sans omission ni ajout hors périmètre l'architecture de [`Sources/Memoire/PRD.md`](./PRD.md) : pages liminaires (`p. i–xii`), **`7` chapitres** (`p. 1–106`), **`26` sections de niveau 2** (`1.1` à `7.3`), **`73` sous-sections de niveau 3** (`1.1.1` à `7.3.3`), **`29` figures** (`Figure 1.1` à `Figure 7.3`), **bibliographie primaire et index croisé** (`p. 107–109`) et **`4` annexes techniques** (`Annexe A` à `Annexe D`, `p. 110–117`).
2. **Exclusivité stricte du corpus fondateur tripartite** : l'argumentation, les définitions formelles, les normes, les cadres de maturité et les études de cas s'appuient **exclusivement** sur les trois ouvrages du corpus fondateur :
   - **Weske (2024)** — Mathias Weske, *Business Process Management: Concepts, Languages, Architectures*, 4e éd., Springer, 2024 (`ISBN 978-3-662-69517-3` / `978-3-662-69518-0`, `464 p.`).
   - **Vernadat et al. (2025)** — François Vernadat, Arturo Molina, Hervé Panetto et Georg Weichhart, *Interoperability Principles and Standards: Applications to Collaborative and Automated Systems*, Springer, 2025 (`ISBN 978-3-031-81496-9` / `978-3-031-81497-6`, `343 p.`).
   - **Huang (2025)** — Ken Huang (éd.), *Agentic AI: Theories and Practices*, Springer, 2025 (`ISBN 978-3-031-90025-9` / `978-3-031-90026-6`, `438 p.`).
   Aucun appel bibliographique externe hors de ce corpus tripartite n'est autorisé ; toute norme (`ISA-95`, `B2MML`, `BPMN`, `DMN`, `EIF`, `LCIM`, `OWASP Top 10 for AI Agents`, etc.) ou étude de cas (`Norm AI`, `Composabl`, `JP Morgan COiN`, `Klarna`, `AlphaFold 3`, `Unitree`, etc.) mentionnée dans le texte doit être rattachée à la section précise (`§X.Y`) de l'ouvrage du corpus qui l'expose.
3. **Protection absolue du droit d'auteur (`.gitignore` bloquant)** : les trois fichiers PDF complets Springer et leurs extractions texte brutes (`Sources/Memoire/atelier/corpus-pdf/` et `Sources/Memoire/atelier/corpus-texte/`) servent uniquement à l'indexation locale, à la rédaction ancrée et à la recollation aveugle hors ligne. Ils sont **strictement exclus de Git** dès l'initialisation du jalon `M0` et ne doivent jamais être commités ni poussés.
4. **Isolation stricte dans `Sources/Memoire/` et `Compendium/Memoire.{md,pdf}`** : l'intégralité de la fabrique éditoriale réside sous `c:\Github\Agentique\Sources\Memoire\` et les livrables publiés sous [`Compendium/`](../../Compendium/) (`Compendium/Memoire.md` et `Compendium/Memoire.pdf`). Les livrables préexistants (`Compendium/Compendium.*`), [`Tomes/`](../../Tomes/), les autres répertoires de [`Sources/`](../) et le fichier [`Sources/Memoire/PRD.md`](./PRD.md) demeurent en **lecture seule absolue** (`0` octet modifié). Le gabarit [`Sources/gabarit-pdf/gabarit-collection.typ`](../gabarit-pdf/gabarit-collection.typ) et ses modules Python compagnons (`compile_pdf.py`, `postprocess_typst.py`) sont consommés par simple import en lecture seule.
5. **Langue et registre éditorial** : rédaction en **français canadien** soutenu, analytique et concis ; conservation en anglais (entourés de backticks dans le corps ou en italique pour expressions telles que *test-time compute*, *process-based reward functions*, *staking*) des termes techniques normalisés, identifiants et noms de standards conformément aux usages établis dans [`Sources/Memoire/PRD.md`](./PRD.md).

---

## 2. Prérequis d'exécution et ingestion hors ligne du corpus PDF

### 2.1 Chaîne d'outils locale vérifiée (Windows / PowerShell)

Toutes les commandes s'exécutent depuis la racine du dépôt `c:\Github\Agentique` en passant systématiquement `-B` à `python` et `-p no:cacheprovider` à `pytest` :

| Outil | Commande / Module | Usage dans le pipeline |
| :--- | :--- | :--- |
| **Python 3.14+** | `python -B` (`pymupdf`, `yaml`, `PIL`, `pytest`) | Ingestion PDF (`import pymupdf`), outillage SSOT, assemblage, vérification `CA-01..CA-12` |
| **Pandoc 3.14+** | `pandoc` (Markdown → Typst) | Conversion structurée du manuscrit Markdown vers le corps Typst |
| **Typst 0.15+** | `typst compile --root .` | Compilation finale de `Compendium/Memoire.pdf` via `gabarit-collection.typ` |
| **PlantUML** | `plantuml -tsvg -charset UTF-8` | Compilation vectorielle `.puml` → `.svg` |
| **Mermaid CLI** | `mmdc` | Compilation haute résolution `.mmd` → `.png` (`300 DPI`, fond blanc/transparent propre) |
| **Git** | `git` | Contrôle d'isolation, commits atomiques et publication finale sur `origin main` |

### 2.2 Localisation et contrat d'entrée des 3 PDF et des 3 fiches TDM

L'outil `Sources/Memoire/atelier/outils/ingere_corpus.py` résout les sources selon l'ordre de priorité suivant :

1. **Trois PDF intégraux du corpus** (prérequis bloquant de `M0`) :
   - Variable d'environnement `MEMOIRE_CORPUS_PDF_DIR` si définie, sinon dossier local `Sources/Memoire/atelier/corpus-pdf/` (avec recherche de secours en lecture seule dans `C:\Github\Prospection\` si l'utilisateur y a déposé les PDF).
   - Noms canoniques attendus (ou correspondance non ambiguë par préfixe/DOI dans les métadonnées PDF) :
     - `Business_Process_Management_Concepts_Languages_Architectures__4e__Mathias_Weske.pdf` (`~464` pages PDF, code court `WESKE`)
     - `Interoperability_Principles_and_Standards_Applications_to_Collaborative_and_Automated_Systems.pdf` (`~343` pages PDF, code court `VERNADAT`)
     - `Agentic_AI_Theories_and_Practices.pdf` (`~438` pages PDF, code court `HUANG`)
   - **Comportement en cas d'absence** : si l'un des trois PDF est introuvable ou illisible, `ingere_corpus.py` s'arrête immédiatement avec le code de sortie `2` et un message explicite indiquant le chemin exact où déposer les fichiers ; aucun agent rédacteur ne démarre sur un corpus incomplet.
2. **Trois fiches de tables des matières (`.md`)** :
   - Copiées automatiquement lors de `M0` depuis `C:\Github\Prospection\` (si présentes et absentes localement) vers `Sources/Memoire/atelier/sources-fiches/` :
     - `Business_Process_Management_Concepts_Languages_Architectures__4e__Mathias_Weske.md`
     - `Interoperability_Principles_and_Standards_Applications_to_Collaborative_and_Automated_Systems.md`
     - `Agentic_AI_Theories_and_Practices.md`

### 2.3 Artefacts produits par l'ingestion (`M0`)

- **`Sources/Memoire/atelier/corpus-texte/{weske,vernadat,huang}.jsonl`** *(ignoré par Git)* : une ligne JSON par page PDF contenant `{"book_id": "WESKE", "pdf_page": 55, "book_page": "39", "section_ids": ["2.3", "2.3.1"], "text": "..."}`.
- **`Sources/Memoire/atelier/index/corpus-index.json`** *(versionné dans Git — zéro texte intégral protégé)* :
  - Métadonnées bibliographiques exactes, nombre de pages PDF et empreintes `SHA-256` des 3 PDF.
  - Dictionnaire exhaustif de toutes les sections valides (`Preface`, `Preface to Fourth Edition`, `1.1`, `1.1.1`, …, `12.7`) pour chaque ouvrage, avec intitulé exact en anglais, plage `book_page_start..book_page_end` et plage `pdf_page_start..pdf_page_end`.
  - Liste des bibliographies de fin de chapitre / notes bibliographiques des 3 ouvrages (pour alimenter `08-bibliographie.md` sans invention).

---

## 3. Arborescence cible et contrats d'interface

### 3.1 Arborescence sous `Sources/Memoire/` et livrables sous `Compendium/`

```text
Compendium/
├── Memoire.md                              # Livrable Markdown consolidé final (M6)
└── Memoire.pdf                             # Livrable PDF Typst final 6,14 × 9,21 po (M6)

Sources/Memoire/
├── .gitignore                              # Exclut corpus-pdf/, corpus-texte/, build/, __pycache__/
├── README.md                               # Guide d'exploitation de la fabrique éditoriale
├── PRD.md                                  # Cahier des charges source (LECTURE SEULE)
├── PLAN.md                                 # Présent plan directeur d'exécution Teamwork
└── atelier/
    ├── specs/
    │   └── manifest.json                   # SSOT : 13 unités, 29 figures, budgets mots, ancrages PRD, regex interdits
    ├── sources-fiches/                     # 3 fiches TDM (.md) des ouvrages fondateurs
    ├── corpus-pdf/                         # [GITIGNORED] 3 PDF complets Springer (ou via MEMOIRE_CORPUS_PDF_DIR)
    ├── corpus-texte/                       # [GITIGNORED] Extraction pymupdf page-par-page ({weske,vernadat,huang}.jsonl)
    ├── index/
    │   ├── corpus-index.json               # Sections §X.Y, correspondance pages livre/PDF et SHA-256 des 3 PDF
    │   └── glossaire-sigles.json           # Sigles, acronymes, termes anglais canoniques et notations formelles
    ├── manuscrit/
    │   ├── 00-liminaire.md                 # Fiche signalétique, Résumé FR, Abstract EN, Avant-propos, Figures, Sigles
    │   ├── ch01-introduction.md            # Chapitre 1 (p. 1–12 ; 3 sections ; 8 sous-sections ; 3 figures)
    │   ├── ch02-etat-de-lart.md            # Chapitre 2 (p. 13–28 ; 4 sections ; 12 sous-sections ; 4 figures)
    │   ├── ch03-architecture.md            # Chapitre 3 (p. 29–44 ; 4 sections ; 11 sous-sections ; 5 figures)
    │   ├── ch04-modelisation.md            # Chapitre 4 (p. 45–64 ; 5 sections ; 14 sous-sections ; 6 figures)
    │   ├── ch05-securite-gouvernance.md    # Chapitre 5 (p. 65–80 ; 4 sections ; 12 sous-sections ; 4 figures)
    │   ├── ch06-evaluation-cas.md          # Chapitre 6 (p. 81–96 ; 3 sections ; 9 sous-sections ; 4 figures)
    │   ├── ch07-conclusion.md              # Chapitre 7 (p. 97–106 ; 3 sections ; 7 sous-sections ; 3 figures)
    │   ├── 08-bibliographie.md             # Références du corpus et index croisé (p. 107–109)
    │   ├── annexe-a-correspondance.md      # Annexe A (p. 110–111)
    │   ├── annexe-b-patrons-soundness.md   # Annexe B (p. 112–113)
    │   ├── annexe-c-normes.md              # Annexe C (p. 114–115)
    │   └── annexe-d-grille-audit.md        # Annexe D (p. 116–117)
    ├── figures/
    │   ├── Fig-1.1.<svg|puml|mmd> ...      # 29 sources iconographiques (Fig-1.1 à Fig-7.3)
    │   └── rendus/                         # 29 rendus compilés vérifiés (Fig-1.1.svg/.png à Fig-7.3.svg/.png)
    ├── lots/
    │   ├── registre.json                   # Journal sérialisé des lots intégrés dans manuscrit/
    │   └── <jalon>-<unit_id>.md            # Lots produits par les workers avant intégration
    ├── aq/
    │   ├── rapport-ingestion.json          # Preuve M0 (3/3 PDF lus, pages et SHA-256)
    │   ├── rapport-figures.json            # Preuve de compilation et géométrie des 29/29 figures
    │   ├── revue-m1.md ... revue-m5.md     # Rapports contradictoires des reviewers/challengers par vague
    │   ├── echantillon-ca09.json           # 30 assertions/citations tirées avec seed=20261130
    │   ├── recollation-aveugle.md          # Audit indépendant mot à mot contre corpus-texte/*.jsonl
    │   ├── rapport-visuel-pdf.md           # Inspection visuelle PNG des pages d'ouverture, tableaux et figures
    │   └── rapport-verifie.json            # Résultat final CA-01..CA-12 (code 0)
    ├── outils/
    │   ├── ingere_corpus.py
    │   ├── compile_figures.py
    │   ├── lot_integrateur.py
    │   ├── assemble_memoire.py
    │   ├── verifie_memoire.py
    │   ├── echantillon_aq.py
    │   └── test_outillage.py
    └── build/                              # [GITIGNORED] Fichiers intermédiaires (.typ, aperçus PNG)
```

### 3.2 Contrat de balisage Markdown compatible `gabarit-collection.typ`

L'inspection de [`Sources/gabarit-pdf/gabarit-collection.typ`](../gabarit-pdf/gabarit-collection.typ) impose la correspondance hiérarchique exacte suivante afin d'obtenir automatiquement les sauts de page de chapitres, les en-têtes courants pairs/impairs, la page séparatrice d'annexes et une Table des matières complète (`toc-depth: 3`) :

- **Niveau 1 (`#`)** — Unité majeure avec saut de page automatique :
  - Liminaire : `# Avant-propos, résumés et appareils liminaires` (ou sections liminaires `# Résumé`, `# Abstract`, `# Avant-propos et portée du document`, `# Liste des figures`, `# Liste des sigles, acronymes et notations formelles`)
  - Chapitres (`1` à `7`) : `# Chapitre N — <Titre exact du PRD>`
  - Bibliographie : `# Références du corpus et bibliographie primaire`
  - Intercalaire des annexes (injecté par `assemble_memoire.py` avant l'Annexe A ; matche `part-prefixes: ("Partie ", "Livre ", "Annexes")`) : `# Annexes techniques`
- **Niveau 2 (`##`)** — Section numérotée de chapitre ou annexe individuelle :
  - Sections de chapitre : `## X.Y <Titre exact du PRD>` (rendu `11,2 pt` bleu `#1B365D` sans saut de page)
  - Annexes (`A` à `D`, matchent `chapter-prefixes: ("Chapitre ", "Annexe ")`) : `## Annexe A — <Titre exact du PRD>` (déclenche un saut de page propre `14 pt` avec filet `#1B365D`)
- **Niveau 3 (`###`)** — Sous-section numérotée :
  - `### X.Y.Z <Titre exact du PRD>` (rendu `10,2 pt` `#1E293B`)
- **Insertion des figures** :
  - Toute figure est appelée explicitement dans le paragraphe qui la précède (`voir la Figure X.Y` ou `(Figure X.Y)`), puis insérée sous la forme normalisée :
    ```markdown
    ![Figure X.Y — <Titre exact du PRD>](../atelier/figures/rendus/Fig-X.Y.<svg|png>)
    ```
    Lors de l'assemblage de `Compendium/Memoire.md`, `assemble_memoire.py` réécrit le chemin relatif en `../Sources/Memoire/atelier/figures/rendus/Fig-X.Y.<svg|png>` (valide depuis `Compendium/`) et résout le chemin pour `typst compile --root .`.
- **Format normalisé des références au corpus dans la prose** :
  - Forme canonique vérifiable mécaniquement par `CA-03`, `CA-04` et `CA-09` :
    - `[Weske, 2024, §2.4.4, p. 55]` ou `[Weske, 2024, Preface to Fourth Edition, p. IX]`
    - `[Vernadat et al., 2025, §3.1.2, p. 83]`
    - `[Huang, 2025, §2.1, p. 24]`
  - Citations groupées séparées par point-virgule : `[Weske, 2024, §4.7.2, p. 198 ; Vernadat et al., 2025, §4.4.1, p. 115 ; Huang, 2025, §3.2.4, p. 57]`.
  - Chaque section `§X.Y` et chaque page `p. N` citée doit appartenir à la plage enregistrée dans `atelier/index/corpus-index.json`.

### 3.3 Contrat du verrou intégrateur (`lot_integrateur.py`)

Pour éliminer toute collision d'écriture entre agents parallèles dans Teamwork :
1. Les workers rédacteurs écrivent **exclusivement** leur livrable dans `Sources/Memoire/atelier/lots/<jalon>-<unit_id>.md` muni d'un en-tête YAML :
   ```yaml
   ---
   unit_id: ch01
   milestone: M1
   target_file: manuscrit/ch01-introduction.md
   figures: ["Fig-1.1", "Fig-1.2", "Fig-1.3"]
   author_worker: W-CH01
   ---
   ```
2. Seul l'agent intégrateur (ou le sous-orchestrateur du jalon après clôture des workers de rédaction) exécute `python -B Sources/Memoire/atelier/outils/lot_integrateur.py --apply Sources/Memoire/atelier/lots/<jalon>-<unit_id>.md`, qui vérifie l'en-tête, valide la structure de base, copie atomiquement le corps dans `Sources/Memoire/atelier/manuscrit/<target_file>` et journalise l'opération (empreinte `SHA-256`, compteur de mots, horodatage) dans `Sources/Memoire/atelier/lots/registre.json`.

---

## 4. Architecture de l'équipe Teamwork et propriété exclusive des fichiers

Lors de l'exécution par `/teamwork`, le travail est réparti selon une séparation stricte des responsabilités et des chemins d'écriture :

| Rôle Teamwork | Responsabilité | Chemins autorisés en écriture | Chemins strictement interdits en écriture |
| :--- | :--- | :--- | :--- |
| **Orchestrateur / Sous-orchestrateurs (`M0`–`M6`)** | Pilotage par jalons, assignation des briefs autonomes, passage des portes `Gate` | Coordination et lancement via `lot_integrateur.py` | Rédaction directe de prose dans `manuscrit/` ; tout fichier hors `Sources/Memoire/` |
| **Workers d'outillage (`W-M0-1..3`)** | `.gitignore`, ingestion PDF, `manifest.json`, scripts Python `outils/*.py` et tests `pytest` | `Sources/Memoire/.gitignore`, `Sources/Memoire/atelier/specs/`, `Sources/Memoire/atelier/index/`, `Sources/Memoire/atelier/sources-fiches/`, `Sources/Memoire/atelier/outils/` | `manuscrit/`, hors `Sources/Memoire/` |
| **Workers rédacteurs (`W-CH01`..`W-CH07`, `W-BIBLIO`, `W-ANN-*`, `W-LIMINAIRE`)** | Extraction ciblée dans `corpus-texte/*.jsonl` et rédaction d'une unité unique | Uniquement leur lot assigné `Sources/Memoire/atelier/lots/<jalon>-<unit_id>.md` | `manuscrit/` directement, lots des autres workers, `outils/`, `specs/` |
| **Workers diagrammistes (`W-FIG-*`)** | Conception des sources `.svg` / `.puml` / `.mmd` et compilation via `compile_figures.py` | Uniquement les fichiers `Sources/Memoire/atelier/figures/Fig-X.Y.*` de leur tranche et `figures/rendus/` | `manuscrit/`, figures hors de leur tranche |
| **Intégrateur (`W-INTEGRATEUR`)** | Exécution sérialisée de `lot_integrateur.py`, mise à jour de `glossaire-sigles.json` et assemblage `M6` | `Sources/Memoire/atelier/manuscrit/`, `Sources/Memoire/atelier/lots/registre.json`, `Compendium/Memoire.md`, `Compendium/Memoire.pdf` | `outils/`, `aq/recollation-aveugle.md` |
| **Reviewers & Challengers (`reviewer_m1..m5`, `challenger_global`)** | Vérification contradictoire de fond, des formalismes mathématiques (`Petri Nets`, `Soundness`, `DMN`) et de la couverture du PRD | `Sources/Memoire/atelier/aq/revue-*.md` | Tout fichier de `lots/`, `manuscrit/`, `figures/`, `outils/` |
| **Auditeur aveugle (`auditor_aveugle`)** | Recollation indépendante `CA-09` de 30 citations/assertions contre `corpus-texte/*.jsonl` (sans contexte de rédaction) | `Sources/Memoire/atelier/aq/echantillon-ca09.json`, `Sources/Memoire/atelier/aq/recollation-aveugle.md` | Tout fichier hors `Sources/Memoire/atelier/aq/` |
| **Victory Auditor & Publisher (`victory_auditor`, `W-GIT-PUB`)** | Audit final `CA-01..CA-12`, contrôle d'isolation Git et `git push origin main` | `Sources/Memoire/atelier/aq/rapport-verifie.json`, `Sources/Memoire/atelier/aq/rapport-visuel-pdf.md`, opérations Git sur `Sources/Memoire/` et `Compendium/Memoire.{md,pdf}` | Toute altération de `Compendium/Compendium.*`, `Tomes/`, `Sources/Compendium/`, `Sources/Tomes/`, `Sources/Cartographie/`, `Sources/gabarit-pdf/` |

---

## 5. Feuille de route opérationnelle par jalons (`M0` à `M6`)

### Vue synoptique des dépendances

- `M0` *(Infrastructure, Ingestion 3 PDF & Outillage)* → prérequis absolu de tous les jalons suivants.
- `M1` *(Chapitres 1–2 + 7 figures)* → établit la problématique (`PC`, `SQD1`–`SQD3`), la terminologie de base et le diagnostic des angles morts.
- `M2` *(Chapitres 3–4 + 11 figures)* → dépend de `M1` ; formalise l'architecture fédérée (`SQD1`) et la co-modélisation / vérification `Soundness` (`SQD2`).
- `M3` *(Chapitres 5–6 + 8 figures)* → dépend de `M2` ; déploie la sécurité `Zero-Trust`, le `Human Oversight Model`, le protocole d'évaluation `LCIM` et les deux études de cas (`SQD3`).
- `M4` *(Chapitre 7 + Bibliographie + Annexes A–D + 3 figures)* → dépend de `M1..M3` ; consolide la conclusion, les tables normatives de référence et la bibliographie croisée.
- `M5` *(Pages liminaires & Lissage transversal)* → dépend de `M1..M4` ; génère et harmonise les liminaires sur le texte stabilisé et vérifie 100 % des renvois internes.
- `M6` *(Assemblage MD/PDF, Recollation aveugle `CA-09`, Validation `CA-01..CA-12` & Publication Git)* → dépend de `M5`.

---

### Jalon `M0` — Infrastructure, Ingestion des 3 PDF et Outillage SSOT

- **Objectif** : Mettre en place l'usine éditoriale sous `Sources/Memoire/`, sécuriser `.gitignore`, extraire et indexer les 3 PDF complets, figer `specs/manifest.json` et livrer les 6 outils Python couverts par tests `pytest`.
- **Lots parallèles** :
  1. **`W-M0-1` (Sécurité Git, Corpus & Index)** :
     - Créer `Sources/Memoire/.gitignore` excluant `atelier/corpus-pdf/`, `atelier/corpus-texte/`, `atelier/build/`, `__pycache__/`, `*.py[cod]`, `.pytest_cache/`.
     - Copier les 3 fiches TDM `.md` depuis `C:\Github\Prospection\` vers `Sources/Memoire/atelier/sources-fiches/` (si présentes).
     - Implémenter et exécuter `Sources/Memoire/atelier/outils/ingere_corpus.py` pour extraire les 3 PDF vers `atelier/corpus-texte/{weske,vernadat,huang}.jsonl`, produire `atelier/index/corpus-index.json` et `atelier/aq/rapport-ingestion.json`, et initialiser `atelier/index/glossaire-sigles.json` à partir des mots-clés et acronymes du PRD.
  2. **`W-M0-2` (Manifeste SSOT, Intégrateur, Figures & Assembleur)** :
     - Générer `Sources/Memoire/atelier/specs/manifest.json` encodant l'intégralité de la Section 6 (13 unités, 26 sections `H2`, 73 sous-sections `H3`, ancrages obligatoires, budgets de mots) et de la Section 7 (29 figures) du présent plan.
     - Implémenter `lot_integrateur.py`, `compile_figures.py` et `assemble_memoire.py` (important `gabarit-collection.typ`, `compile_pdf.py` et `postprocess_typst.py` depuis `Sources/gabarit-pdf/` en lecture seule).
  3. **`W-M0-3` (Vérificateur `CA-01..CA-12`, Échantillonneur `CA-09` & Suite `pytest`)** :
     - Implémenter `verifie_memoire.py` (modes `--partiel --units ...` et `--strict --check-deliverables`), `echantillon_aq.py` et `test_outillage.py` (minimum `20` tests unitaires couvrant chaque contrôle `CA-01..CA-12` sur cas positifs et négatifs synthétiques).
- **Porte de sortie `Gate M0`** :
  ```powershell
  python -B Sources/Memoire/atelier/outils/ingere_corpus.py --verify
  python -B -m pytest -p no:cacheprovider Sources/Memoire/atelier/outils/test_outillage.py -q
  git status --porcelain Tomes Sources/Compendium Sources/Tomes Sources/Cartographie Sources/gabarit-pdf Sources/Memoire/PRD.md
  ```
  `ingere_corpus.py --verify` retourne `0` (`3/3` PDF indexés), `pytest` passe à `100 %`, et aucun fichier ignoré (`corpus-pdf/`, `corpus-texte/`) n'apparaît dans `git status`.

---

### Jalon `M1` — Vague 1 : Chapitres 1 et 2 + Figures `1.1` à `2.4`

- **Objectif** : Rédiger l'introduction générale (problématique `PC`, `SQD1`–`SQD3`) et l'état de l'art critique sur les trois piliers, accompagnés de leurs 7 figures.
- **Lots parallèles** :
  - **`W-CH01`** → `lots/m1-ch01.md` (`Chapitre 1`, cible `4 200` mots `[3 600 ; 4 800]`, sections `1.1` à `1.3`, sous-sections `1.1.1` à `1.3.3`, appels explicites aux `Figure 1.1`–`Figure 1.3`).
  - **`W-CH02`** → `lots/m1-ch02.md` (`Chapitre 2`, cible `5 600` mots `[4 800 ; 6 400]`, sections `2.1` à `2.4`, sous-sections `2.1.1` à `2.4.3`, appels explicites aux `Figure 2.1`–`Figure 2.4`).
  - **`W-FIG-12`** → `figures/Fig-1.1.*` à `figures/Fig-2.4.*` (`7` figures compilées dans `figures/rendus/`).
- **Intégration et revue** :
  - Intégration sérialisée via `lot_integrateur.py` vers `manuscrit/ch01-introduction.md` et `manuscrit/ch02-etat-de-lart.md`.
  - Revue contradictoire par `reviewer_m1` (`aq/revue-m1.md`) vérifiant l'exactitude des extraits de `corpus-texte/*.jsonl` (notamment la loi d'échelle du *test-time compute* `OpenAI o3` / `DeepSeek R1` dans Huang Preface & §1.4, les topologies `EAI`/`WfMS`/`SOA` dans Weske ch. 2, et `Integration Versus Interoperability` / `EIF` / `FEI` / `ISA-95` / `4C` dans Vernadat et al. ch. 1–3).
- **Porte de sortie `Gate M1`** :
  ```powershell
  python -B Sources/Memoire/atelier/outils/compile_figures.py --units ch01,ch02 --strict
  python -B Sources/Memoire/atelier/outils/verifie_memoire.py --partiel --units ch01,ch02
  ```

---

### Jalon `M2` — Vague 2 : Chapitres 3 et 4 + Figures `3.1` à `4.6`

- **Objectif** : Concevoir l'architecture de référence hybride et fédérée (`SQD1`, Chapitre 3) et formaliser la co-modélisation, les chorégraphies, l'ontologie et la vérification de `Soundness` / `DFGs` (`SQD2`, Chapitre 4), avec leurs 11 figures.
- **Lots parallèles** :
  - **`W-CH03`** → `lots/m2-ch03.md` (`Chapitre 3`, cible `5 500` mots `[4 700 ; 6 300]`, sections `3.1` à `3.4`, sous-sections `3.1.1` à `3.4.2`, appels aux `Figure 3.1`–`Figure 3.5`).
  - **`W-CH04`** → `lots/m2-ch04.md` (`Chapitre 4`, cible `6 900` mots `[5 900 ; 7 900]`, sections `4.1` à `4.5`, sous-sections `4.1.1` à `4.5.3`, appels aux `Figure 4.1`–`Figure 4.6`).
  - **`W-FIG-3`** → `figures/Fig-3.1.*` à `figures/Fig-3.5.*` (`5` figures).
  - **`W-FIG-4`** → `figures/Fig-4.1.*` à `figures/Fig-4.6.*` (`6` figures).
- **Intégration et revue** :
  - Application par `lot_integrateur.py`.
  - Audit formel par `reviewer_m2` / `challenger_m2` (`aq/revue-m2.md`) portant spécifiquement sur la rigueur mathématique et notationnelle des `Petri Nets`, `Coloured Petri Nets`, `Workflow Nets`, `YAWL`, tables `DMN` (`Hit Policies`), critères `Public-to-Private`, hiérarchie de `Soundness` (`Structural`, classique, `Relaxed`, `Weak`, `Lazy`, `Decision Soundness`) et contre-exemples `DFGs` (`Paths might not be Executions`, `Loops might not be Loops`) d'après Weske ch. 4–8.
- **Porte de sortie `Gate M2`** :
  ```powershell
  python -B Sources/Memoire/atelier/outils/compile_figures.py --units ch03,ch04 --strict
  python -B Sources/Memoire/atelier/outils/verifie_memoire.py --partiel --units ch01,ch02,ch03,ch04
  ```

---

### Jalon `M3` — Vague 3 : Chapitres 5 et 6 + Figures `5.1` à `6.4`

- **Objectif** : Spécifier la cybersécurité agentique, l'alignement, la sûreté des `Embodied AI Agents`, le `Human Oversight Model` et la `Legal Interoperability` (Chapitre 5), puis déployer le protocole d'évaluation conjointe et les deux études de cas manufacturière et réglementées (Chapitre 6), avec leurs 8 figures (`SQD3`).
- **Lots parallèles** :
  - **`W-CH05`** → `lots/m3-ch05.md` (`Chapitre 5`, cible `5 600` mots `[4 800 ; 6 400]`, sections `5.1` à `5.4`, sous-sections `5.1.1` à `5.4.3`, appels aux `Figure 5.1`–`Figure 5.4`).
  - **`W-CH06`** → `lots/m3-ch06.md` (`Chapitre 6`, cible `5 600` mots `[4 800 ; 6 400]`, sections `6.1` à `6.3`, sous-sections `6.1.1` à `6.3.3`, appels aux `Figure 6.1`–`Figure 6.4`).
  - **`W-FIG-56`** → `figures/Fig-5.1.*` à `figures/Fig-6.4.*` (`8` figures).
- **Intégration et revue** :
  - Application par `lot_integrateur.py`.
  - Revue contradictoire par `reviewer_m3` (`aq/revue-m3.md`) contrôlant la fidélité stricte des cas nommés dans Huang (`GOAT`, `PyRIT`, `Burpference`, `Big Sleep`, `DeepFuzz`, `Composabl`, `NVIDIA`, `Google DeepMind`, `Unitree`, `Norm AI`, `JP Morgan COiN`, `Klarna`, `Bank of America`, `AlphaFold 3`) et dans Vernadat et al. (scénario fil rouge `PLM`–`ERP`–`MES`, alignement ontologique inter-`ERP`, `B2MML`, normes sectorielles santé/finance/chimie/transport/gouvernement).
- **Porte de sortie `Gate M3`** :
  ```powershell
  python -B Sources/Memoire/atelier/outils/compile_figures.py --units ch05,ch06 --strict
  python -B Sources/Memoire/atelier/outils/verifie_memoire.py --partiel --units ch01,ch02,ch03,ch04,ch05,ch06
  ```

---

### Jalon `M4` — Vague 4 : Chapitre 7, Bibliographie, Annexes `A`–`D` + Figures `7.1` à `7.3`

- **Objectif** : Clore la démonstration (Chapitre 7 + 3 figures), établir la bibliographie primaire et son index croisé par chapitres, et produire les 4 annexes techniques de référence en cohérence totale avec les Chapitres 2 à 6.
- **Lots parallèles** :
  - **`W-CH07`** → `lots/m4-ch07.md` (`Chapitre 7`, cible `3 500` mots `[3 000 ; 4 000]`, sections `7.1` à `7.3`, sous-sections `7.1.1` à `7.3.3`) + `figures/Fig-7.1.*` à `figures/Fig-7.3.*` (`3` figures).
  - **`W-BIBLIO`** → `lots/m4-biblio.md` (`08-bibliographie.md`, cible `1 000` mots `[800 ; 1 400]` : notices complètes des 3 ouvrages du corpus fondateur + index croisé exhaustif des sections/chapitres mobilisés et synthèse des notes bibliographiques internes des 3 ouvrages).
  - **`W-ANN-AB`** → `lots/m4-annexe-a.md` (`Annexe A` : table de correspondance `Seven-Layer AI Agent Architecture` × `WfMC` × `SOA` × `ISA-95` × `4C`, cible `700` mots) et `lots/m4-annexe-b.md` (`Annexe B` : synthèse formelle des `Control Flow Patterns`, `Service Interaction Patterns` et hiérarchie de `Soundness`, cible `700` mots).
  - **`W-ANN-CD`** → `lots/m4-annexe-c.md` (`Annexe C` : référentiel consolidé des normes d'interopérabilité et de cybersécurité citées par domaine, cible `700` mots) et `lots/m4-annexe-d.md` (`Annexe D` : grille d'audit opérationnel `LCIM` × `Human Oversight Model` × contrôles `Zero-Trust`, cible `700` mots).
- **Intégration et revue** :
  - Application par `lot_integrateur.py` et revue par `reviewer_m4` (`aq/revue-m4.md`) vérifiant la concordance exacte `Chapitre 3 ↔ Annexe A`, `Chapitre 4 ↔ Annexe B`, `Chapitres 2/5/6 ↔ Annexe C` et `Chapitres 5/6 ↔ Annexe D`.
- **Porte de sortie `Gate M4`** :
  ```powershell
  python -B Sources/Memoire/atelier/outils/compile_figures.py --strict
  python -B Sources/Memoire/atelier/outils/verifie_memoire.py --partiel --units ch01,ch02,ch03,ch04,ch05,ch06,ch07,biblio,annexe-a,annexe-b,annexe-c,annexe-d
  ```

---

### Jalon `M5` — Pages liminaires, Harmonisation terminologique et Lissage transversal

- **Objectif** : Rédiger les pages liminaires consolidées (`00-liminaire.md`), synchroniser `glossaire-sigles.json` avec l'ensemble des sigles et notations formelles effectivement employés dans le manuscrit, et éliminer toute dissonance terminologique ou référence interne brisée.
- **Travaux** :
  1. **`W-LIMINAIRE`** → `lots/m5-liminaire.md` (`00-liminaire.md`, cible `2 500` mots `[2 100 ; 3 000]`) comprenant dans l'ordre exact :
     - Fiche signalétique complète (conforme au PRD).
     - `# Résumé` en français (reprise fidèle et polie de l'*Abstract global* du PRD, avec mots-clés).
     - `# Abstract` en anglais (traduction académique exacte du résumé français, avec *Keywords*).
     - `# Avant-propos et portée du document` (cadrage méthodologique du croisement exclusif Weske 2024 × Vernadat et al. 2025 × Huang 2025, déclaration transparente de conception sur cahier des charges humain et de rédaction/vérification multi-agents, mention consultative *non-avis*).
     - `# Liste des figures` (`29` entrées `Figure 1.1` à `Figure 7.3` alignées au caractère près sur les légendes du manuscrit).
     - `# Liste des sigles, acronymes et notations formelles` (table triée alphabétiquement des acronymes et table des notations formelles : réseaux de Petri $N = (P, T, F)$, marquages, opérateurs de flux, relations `DFG` $>_L$, niveaux `LCIM`, etc.).
  2. **`W-LISSAGE` + `challenger_global`** (`aq/revue-m5.md`) :
     - Contrôle transversal de la continuité argumentative `PC` / `SQD1`–`SQD3` du Chapitre 1 au Chapitre 7.
     - Harmonisation des graphies anglaises/françaises et résolution de `100 %` des renvois internes (`Chapitre X`, `§X.Y.Z`, `Figure X.Y`, `Annexe A`–`D`).
- **Porte de sortie `Gate M5`** :
  ```powershell
  python -B Sources/Memoire/atelier/outils/verifie_memoire.py --partiel
  ```
  (`13/13` unités présentes et valides, `29/29` figures liées, code de sortie `0`).

---

### Jalon `M6` — Assemblage MD/PDF, Recollation aveugle (`CA-09`), Audit visuel et Publication Git

- **Objectif** : Compiler les livrables finaux `Compendium/Memoire.md` et `Compendium/Memoire.pdf`, exécuter la recollation indépendante à l'aveugle sur les 3 PDF, valider les 12 contrôles bloquants `CA-01..CA-12` et publier proprement sur `origin main`.
- **Séquence d'exécution** :
  1. **Assemblage et compilation PDF (`W-INTEGRATEUR`)** :
     ```powershell
     python -B Sources/Memoire/atelier/outils/compile_figures.py --strict --check-only
     python -B Sources/Memoire/atelier/outils/assemble_memoire.py --all
     ```
  2. **Inspection visuelle du PDF (`W-INTEGRATEUR` / `victory_auditor`)** :
     - Export PNG par `pymupdf` des pages critiques (couverture, page de titre intérieure, TDM, Liste des figures, ouvertures des Chapitres 1–7, pages contenant les 29 figures et les 4 annexes) dans `Sources/Memoire/atelier/build/preview/` et consignation du contrôle visuel (absence de texte tronqué, de débordement de tableau ou de figure illisible) dans `Sources/Memoire/atelier/aq/rapport-visuel-pdf.md`.
  3. **Recollation aveugle indépendante `CA-09` (`auditor_aveugle`)** :
     - Exécution de `python -B Sources/Memoire/atelier/outils/echantillon_aq.py --seed 20261130 --count 30 --output Sources/Memoire/atelier/aq/echantillon-ca09.json`.
     - L'agent `auditor_aveugle` (instancié à neuf sans historique de rédaction) vérifie chacune des `30` assertions/références directement dans `Sources/Memoire/atelier/corpus-texte/{weske,vernadat,huang}.jsonl` et consigne le verdict détaillé (`CONFORME` / `ECART_MINEUR` / `HALLUCINATION`) dans `Sources/Memoire/atelier/aq/recollation-aveugle.md`. Toute erreur factuelle ou de section est corrigée via `lot_integrateur.py`, suivie d'une recompilation complète et d'une re-vérification jusqu'à obtenir **`0` hallucination** et **`≥ 95 %` de conformité stricte**.
  4. **Validation finale `CA-01..CA-12` et non-régression (`victory_auditor`)** :
     ```powershell
     python -B Sources/Memoire/atelier/outils/verifie_memoire.py --strict --check-deliverables
     python -B -m pytest -p no:cacheprovider Sources/Memoire/atelier/outils/test_outillage.py -q
     python -B -m pytest -p no:cacheprovider Sources/gabarit-pdf/test_gabarit_pdf.py -q
     ```
  5. **Publication Git (`W-GIT-PUB`)** :
     - Vérification que `git status --porcelain Tomes Sources/Compendium Sources/Tomes Sources/Cartographie Sources/gabarit-pdf Sources/Memoire/PRD.md` est vide et qu'aucun fichier de `corpus-pdf/`, `corpus-texte/` ou `build/` n'est suivi.
     - Commit structuré des fichiers de `Sources/Memoire/` et `Compendium/Memoire.{md,pdf}`, puis `git push origin main`.

---

## 6. Plan éditorial détaillé et calibration des 13 unités

### 6.1 Budget volumétrique global et par unité (`CA-01`)

- **Corps numéroté (`Chapitres 1–7 + Bibliographie + Annexes A–D`, cible PRD `p. 1–117`)** : cible **`40 700` mots** (plage bloquante `[35 000 ; 44 000]` mots ; pagination PDF attendue `[105 ; 135]` pages numérotées au format `6,14 × 9,21 po`).
- **Document complet incluant `00-liminaire.md`** : cible **`43 200` mots** (plage bloquante `[37 500 ; 47 000]` mots).

| ID Unité | Fichier dans `atelier/manuscrit/` | Jalon | Pages PRD | Mots min | Mots cible | Mots max | Sec. `H2` | Sous-sec. `H3` | Figures |
| :--- | :--- | :---: | :---: | ---: | ---: | ---: | :---: | :---: | :---: |
| `liminaire` | `00-liminaire.md` | `M5` | `p. i–xii` *(12 p.)* | 2 100 | **2 500** | 3 000 | — | — | — |
| `ch01` | `ch01-introduction.md` | `M1` | `p. 1–12` *(12 p.)* | 3 600 | **4 200** | 4 800 | 3 | 8 | `Fig. 1.1`–`1.3` (3) |
| `ch02` | `ch02-etat-de-lart.md` | `M1` | `p. 13–28` *(16 p.)* | 4 800 | **5 600** | 6 400 | 4 | 12 | `Fig. 2.1`–`2.4` (4) |
| `ch03` | `ch03-architecture.md` | `M2` | `p. 29–44` *(16 p.)* | 4 700 | **5 500** | 6 300 | 4 | 11 | `Fig. 3.1`–`3.5` (5) |
| `ch04` | `ch04-modelisation.md` | `M2` | `p. 45–64` *(20 p.)* | 5 900 | **6 900** | 7 900 | 5 | 14 | `Fig. 4.1`–`4.6` (6) |
| `ch05` | `ch05-securite-gouvernance.md` | `M3` | `p. 65–80` *(16 p.)* | 4 800 | **5 600** | 6 400 | 4 | 12 | `Fig. 5.1`–`5.4` (4) |
| `ch06` | `ch06-evaluation-cas.md` | `M3` | `p. 81–96` *(16 p.)* | 4 800 | **5 600** | 6 400 | 3 | 9 | `Fig. 6.1`–`6.4` (4) |
| `ch07` | `ch07-conclusion.md` | `M4` | `p. 97–106` *(10 p.)* | 3 000 | **3 500** | 4 000 | 3 | 7 | `Fig. 7.1`–`7.3` (3) |
| `biblio` | `08-bibliographie.md` | `M4` | `p. 107–109` *(3 p.)* | 800 | **1 000** | 1 400 | 2 | — | — |
| `annexe-a` | `annexe-a-correspondance.md` | `M4` | `p. 110–111` *(2 p.)* | 550 | **700** | 950 | 1 | — | — |
| `annexe-b` | `annexe-b-patrons-soundness.md` | `M4` | `p. 112–113` *(2 p.)* | 550 | **700** | 950 | 1 | — | — |
| `annexe-c` | `annexe-c-normes.md` | `M4` | `p. 114–115` *(2 p.)* | 550 | **700** | 950 | 1 | — | — |
| `annexe-d` | `annexe-d-grille-audit.md` | `M4` | `p. 116–117` *(2 p.)* | 550 | **700** | 950 | 1 | — | — |
| **Total** | **`13` fichiers Markdown** | `M1–M5` | **`xii + 117 p.`** | **36 700** | **43 200** | **50 400** | **26 ch. + 6** | **73** | **29** |

### 6.2 Table de correspondance intégrale des sections et ancrages obligatoires (`CA-02` & `CA-04`)

`specs/manifest.json` doit reprendre **textuellement** les intitulés des `7` chapitres, `26` sections `H2`, `73` sous-sections `H3`, de la bibliographie et des `4` annexes de [`Sources/Memoire/PRD.md`](./PRD.md) (lignes `49`–`170`), avec leurs ancrages sources obligatoires :

- **Chapitre 1 — Introduction générale : genèse agentique, mutation des processus interopérables et problématique d'ingénierie**
  - `1.1` (`1.1.1`, `1.1.2`, `1.1.3`) — Ancrages obligatoires : `Weske §2.1, §2.2.1, §2.2.2, §2.4, §2.6.1` ; `Vernadat et al. §1.1, §1.3` ; `Huang Preface, §1.1, §1.2, §1.4, §4.1.1, §4.1.2, §4.1.3, §4.1.4, §4.2.1, §4.7.1`. Insérer `Figure 1.1` en `§1.1.2`.
  - `1.2` (`1.2.1`, `1.2.2`) — Ancrages obligatoires : `Weske Preface to Fourth Edition, §1.1, §1.3.2, §1.3.3, §2.4.4, §2.5` ; `Vernadat et al. Preface, §1.2, §2.2.6, §2.3.3, §2.3.5` ; `Huang §5.1.1, §5.1.2, §5.1.4, §5.1.5, §5.1.6, §5.1.7`. Insérer `Figure 1.2` en `§1.2.2`.
  - `1.3` (`1.3.1`, `1.3.2`, `1.3.3`) — Ancrages obligatoires : `Weske Preface, §1.4, §2.4.4` ; `Vernadat et al. Preface, §1.4.3, §1.4.4, §1.7, §2.4, §8.1.5` ; `Huang Preface, §2.3.1–§2.3.8, §3.1.2, §8.4.6, §8.4.10, §8.4.12`. Formuler explicitement `PC`, `SQD1`, `SQD2`, `SQD3` et insérer `Figure 1.3` en `§1.3.3`.
- **Chapitre 2 — État de l'art critique sur les trois piliers fondateurs**
  - `2.1` (`2.1.1`, `2.1.2`, `2.1.3`) — Ancrages obligatoires : `Weske §1.1–§1.3.3, §2.1–§2.6.4, §3.1–§3.7.4`. Insérer `Figure 2.1` en `§2.1.2`.
  - `2.2` (`2.2.1`, `2.2.2`, `2.2.3`) — Ancrages obligatoires : `Vernadat et al. §1.3–§1.5, §2.1–§2.3.4, §3.1.1–§3.3.1, §7.1–§7.4.2`. Insérer `Figure 2.2` en `§2.2.3`.
  - `2.3` (`2.3.1`, `2.3.2`, `2.3.3`) — Ancrages obligatoires : `Huang §1.1, §1.3.1–§1.3.8, §1.5, §2.1, §2.2.1–§2.2.3, §3.1.1, §3.2.1–§3.2.4, §3.2.6, §3.3.1–§3.3.3, §3.3.5, §3.9, §8.3, §8.3.1`. Insérer `Figure 2.3` en `§2.3.3`.
  - `2.4` (`2.4.1`, `2.4.2`, `2.4.3`) — Ancrages obligatoires : `Weske §1.3.2, §2.4.4, §2.5, §2.7, §3.5, §6.1, §7.1, §7.4.1` ; `Vernadat et al. §2.4, §3.2, §3.3, §3.4, §5.1, §8.1.5, §8.2.2` ; `Huang §2.3.1, §2.3.2, §3.1.2, §5.1.1, §5.1.8, §8.3.1, §12.1, §12.2, §12.3, §12.6`. Insérer `Figure 2.4` en `§2.4.3`.
- **Chapitre 3 — Cadre conceptuel et architecture de référence hybride et fédérée** *(réponse à `SQD1`)*
  - `3.1` (`3.1.1`, `3.1.2`, `3.1.3`) — Ancrages obligatoires : `Weske §2.3.3, §3.5, §3.8, §8.1.1, §8.4, §8.4.2, §9.1–§9.3.5` ; `Vernadat et al. §2.5.1–§2.5.3, §3.1.2, §3.1.4, §3.2, §5.2` ; `Huang Preface, §2.1, §3.5.1–§3.5.3, §3.6.1–§3.6.4, §5.5.1, §5.5.2, §5.5.4, §5.5.7`. Insérer `Figure 3.1` en `§3.1.3`.
  - `3.2` (`3.2.1`, `3.2.2`, `3.2.3`) — Ancrages obligatoires : `Weske §3.7.4, §3.8, §8.1.2, §8.1.3, §8.2.1, §8.2.2, §8.3.1` ; `Vernadat et al. §2.2.3–§2.2.5, §4.2, §7.5.1, §7.5.3, §7.6.5, §7.7.1, §7.7.2, §8.2.4` ; `Huang §2.1, §3.10.1–§3.10.6, §9.1.2, §11.1.1–§11.1.3, §11.2.1, §11.2.3`. Insérer `Figure 3.2` en `§3.2.2` et `Figure 3.3` en `§3.2.3`.
  - `3.3` (`3.3.1`, `3.3.2`, `3.3.3`) — Ancrages obligatoires : `Weske §2.4.2, §2.6.1, §2.6.4, §6.5, §8.2.2` ; `Vernadat et al. §2.3.2, §4.1, §4.3.1, §4.3.2, §4.4.1, §4.4.2, §4.5.1, §4.5.2, §4.6.1–§4.6.3, §7.6.1–§7.6.4, §7.9` ; `Huang §1.3.6, §3.2.1, §3.2.2, §3.2.4, §3.3.2, §3.3.3, §5.1.7`. Insérer `Figure 3.4` en `§3.3.3`.
  - `3.4` (`3.4.1`, `3.4.2`) — Ancrages obligatoires : `Weske §5.1` ; `Vernadat et al. §6.1, §6.4.3` ; `Huang §4.2.2, §4.2.3, §4.2.5, §4.3.1, §4.3.2, §4.4, §4.4.5, §4.5.1–§4.5.3, §4.6, §4.7.2, §4.8`. Insérer `Figure 3.5` en `§3.4.2`.
- **Chapitre 4 — Modélisation formelle, chorégraphies, interopérabilité sémantique et vérification** *(réponse à `SQD2`)*
  - `4.1` (`4.1.1`, `4.1.2`, `4.1.3`) — Ancrages obligatoires : `Weske §4.1, §4.2.1–§4.2.3, §4.3, §4.4.1–§4.4.4, §4.5.1–§4.5.5, §4.6.1–§4.6.3, §4.7.1–§4.7.4` ; `Vernadat et al. §4.4.1, §7.5.2` ; `Huang §3.2.4, §5.1.1`. Insérer `Figure 4.1` en `§4.1.3`.
  - `4.2` (`4.2.1`, `4.2.2`, `4.2.3`) — Ancrages obligatoires : `Weske Preface to Fourth Edition, §3.6.1, §4.9.1, §4.9.2, §5.1.1–§5.1.4, §5.2.1–§5.2.3, §5.3, §5.4.1, §5.4.2, §8.4.1, §8.4.2` ; `Huang §1.3.2, §1.3.3, §5.1.1, §5.1.6`. Insérer `Figure 4.2` en `§4.2.3`.
  - `4.3` (`4.3.1`, `4.3.2`) — Ancrages obligatoires : `Weske §3.7.3, §6.1, §6.2, §6.3.1–§6.3.3, §6.4, §6.5, §6.6, §6.7` ; `Vernadat et al. §2.3.5, §4.4.2, §5.2` ; `Huang §3.2.1–§3.2.3`. Insérer `Figure 4.3` en `§4.3.2`.
  - `4.4` (`4.4.1`, `4.4.2`, `4.4.3`) — Ancrages obligatoires : `Weske §8.3.2–§8.3.4` ; `Vernadat et al. §1.4.2, §5.1, §5.3–§5.6, §7.6.6, §8.1.1–§8.1.3` ; `Huang §3.3.4, §11.4.1–§11.4.6, §12.2.3`. Insérer `Figure 4.4` en `§4.4.3`.
  - `4.5` (`4.5.1`, `4.5.2`, `4.5.3`) — Ancrages obligatoires : `Weske §4.8.1–§4.8.5, §7.1–§7.3, §7.4.1–§7.4.3, §7.5, §7.6.1–§7.6.3, §7.7` ; `Huang §3.4.1–§3.4.3`. Insérer `Figure 4.5` en `§4.5.2` et `Figure 4.6` en `§4.5.3`.
- **Chapitre 5 — Cybersécurité agentique, alignement, sûreté incarnée, supervision humaine et gouvernance légale** *(réponse à `SQD3`, volet 1)*
  - `5.1` (`5.1.1`, `5.1.2`, `5.1.3`) — Ancrages obligatoires : `Huang §6.1.1–§6.1.5, §6.2.1–§6.2.5, §6.3.1–§6.3.7, §6.4.1, §6.4.2, §6.5.1, §6.5.2, §6.6, §8.4.13, §12.1.1, §12.1.2`. Insérer `Figure 5.1` en `§5.1.3`.
  - `5.2` (`5.2.1`, `5.2.2`, `5.2.3`) — Ancrages obligatoires : `Vernadat et al. §7.5.4` ; `Huang §7.1–§7.4, §7.5.2, §7.7.1, §7.7.2, §12.3.1–§12.3.3, §12.4.1–§12.4.4`. Insérer `Figure 5.2` en `§5.2.3`.
  - `5.3` (`5.3.1`, `5.3.2`, `5.3.3`) — Ancrages obligatoires : `Vernadat et al. §2.2.6` ; `Huang §8.4.5, §8.4.10–§8.4.12, §11.8.1–§11.8.3, §12.2.1, §12.2.2, §12.5.1–§12.5.5`. Insérer `Figure 5.3` en `§5.3.3`.
  - `5.4` (`5.4.1`, `5.4.2`, `5.4.3`) — Ancrages obligatoires : `Weske §2.4.3, §3.6.2` ; `Vernadat et al. §1.4.3, §1.4.4, §2.2.6, §3.3.1, §7.4.1` ; `Huang §2.3.5, §3.11.2, §4.2.4, §5.3.1–§5.3.5, §5.4.1–§5.4.7, §5.5.6, §5.6.4, §8.2.8, §8.4.1–§8.4.4, §9.5.1–§9.5.4, §10.2.6, §11.8, §12.5.5, §12.6.1, §12.6.3, §12.6.5`. Insérer `Figure 5.4` en `§5.4.3`.
- **Chapitre 6 — Méthodologie d'évaluation et études de cas industrielles et sectorielles** *(réponse à `SQD3`, volet 2)*
  - `6.1` (`6.1.1`, `6.1.2`, `6.1.3`) — Ancrages obligatoires : `Weske §1.2, §4.8.6, §9.3.3–§9.3.5` ; `Vernadat et al. §3.3.2, §3.3.3` ; `Huang §3.2.5, §3.7.1–§3.7.4, §3.11.5, §7.6, §8.4.14, §11.3.1, §11.3.8, §12.6.4`. Insérer `Figure 6.1` en `§6.1.3`.
  - `6.2` (`6.2.1`, `6.2.2`, `6.2.3`) — Ancrages obligatoires : `Weske §2.2.1, §2.2.2` ; `Vernadat et al. §1.6, §2.6, §4.7, §6.1, §6.2, §6.3.1–§6.3.3, §6.4.1–§6.4.3, §6.5, §7.8.1, §7.8.2, §7.10.3, §7.10.4` ; `Huang §3.8.2, §5.2.3, §5.2.5, §5.2.6, §5.6.5, §11.6, §11.7.1–§11.7.3`. Insérer `Figure 6.2` en `§6.2.3`.
  - `6.3` (`6.3.1`, `6.3.2`, `6.3.3`) — Ancrages obligatoires : `Weske §4.7, §4.8.6, §5.2–§5.4` ; `Vernadat et al. §7.10.1, §7.10.2, §7.10.5` ; `Huang §3.8.1, §3.8.3, §5.3.5, §5.6.1, §5.6.4, §7.5.1, §7.7.3, §8.1, §8.2.1–§8.2.3, §8.2.5–§8.2.8, §8.3.2, §8.5, §9.1.2, §9.2, §9.3.1–§9.3.3, §9.4, §10.1.1–§10.1.3, §10.1.5, §10.2.1, §10.2.3, §11.5.1, §11.5.2`. Insérer `Figure 6.3` en `§6.3.2` et `Figure 6.4` en `§6.3.3`.
- **Chapitre 7 — Conclusion générale, limites méthodologiques et perspectives d'évolution**
  - `7.1` (`7.1.1`, `7.1.2`) — Ancrages obligatoires : `Weske §2.4.4, §2.7, §9.3.5` ; `Vernadat et al. §3.4, §4.8, §5.6, §7.11, §8.3` ; `Huang §1.6, §2.3.7, §2.4, §3.12, §4.9, §5.2.7, §5.5.3, §5.7, §8.4.7, §11.9.1–§11.9.5, §12.7`. Insérer `Figure 7.1` en `§7.1.2`.
  - `7.2` (`7.2.1`, `7.2.2`) — Ancrages obligatoires : `Weske §4.8.5, §7.6.3` ; `Vernadat et al. §8.1.5` ; `Huang Preface, §2.3.6, §2.3.8, §8.4.6, §8.4.9, §8.4.11, §8.4.14, §12.6.2, §12.6.6`. Insérer `Figure 7.2` en `§7.2.2`.
  - `7.3` (`7.3.1`, `7.3.2`, `7.3.3`) — Ancrages obligatoires : `Vernadat et al. §8.1.4, §8.2.1–§8.2.7` ; `Huang §3.6.3, §3.6.4, §3.11.1, §3.11.3, §3.11.4, §3.11.6, §11.5.4, §11.10.1–§11.10.4, §12.3.4`. Insérer `Figure 7.3` en `§7.3.3`.
- **Bibliographie et Annexes (`08-bibliographie.md` et `annexe-a`..`annexe-d`)**
  - `08-bibliographie.md` : `## Corpus fondateur` (notices complètes de Weske 2024, Vernadat et al. 2025, Huang 2025 avec ISBN imprimé/eBook et DOI) et `## Index croisé des chapitres et notes bibliographiques du corpus` (table de traçabilité `Chapitres 1–7 ↔ Sections mobilisées` + repères des notes bibliographiques des 3 ouvrages).
  - `annexe-a-correspondance.md` : `## Annexe A — Table de correspondance détaillée entre la Seven-Layer AI Agent Architecture, l'architecture de référence WfMC, la composition SOA, la pyramide ISA-95 et le modèle 4C`.
  - `annexe-b-patrons-soundness.md` : `## Annexe B — Synthèse formelle des patrons de contrôle (Control Flow Patterns), des Service Interaction Patterns et de la hiérarchie des critères de Soundness`.
  - `annexe-c-normes.md` : `## Annexe C — Référentiel consolidé des normes d'interopérabilité et de cybersécurité citées par domaine (ISO-OSI, TCP/IP, ISA-95, BPMN, DMN, B2MML, EIF, FEI, LCIM, EIMM, OWASP Top 10 for AI Agents)`.
  - `annexe-d-grille-audit.md` : `## Annexe D — Grille d'audit opérationnel combinant les niveaux LCIM, le Human Oversight Model et les contrôles Zero-Trust pour le déploiement de flux de travaux agentiques`.

---

## 7. Plan iconographique des 29 figures (`Fig. 1.1` à `Fig. 7.3`)

### 7.1 Charte visuelle et contraintes géométriques

- **Palette obligatoire** (alignée sur [`gabarit-collection.typ`](../gabarit-pdf/gabarit-collection.typ)) : marine principal `#132238`, bleu accent `#1B365D`, ambre d'accentuation `#F59E0B` / `#B45309`, texte principal `#0F172A`, gris secondaire `#475569`, surfaces claires `#F8FAFC` / `#F1F5F9`, bordures `#CBD5E1`, alerte sécurité `#991B1B` / `#FEF2F2`, validation sûreté `#065F46` / `#ECFDF5`.
- **Polices** : `Segoe UI`, `Arial`, `sans-serif` pour les étiquettes de schémas ; `Consolas`, `monospace` pour les identifiants techniques et formules courtes.
- **Géométrie** : zone imprimable utile de `4,46 po` de largeur et hauteur plafonnée à `5,40 po` dans Typst (`ratio largeur/hauteur` compris entre `0,85` et `2,20` ; taille minimale de police équivalente `≥ 7,5 pt` après réduction à `4,46 po` ; aucun texte superposé ni coupé aux bordures).

### 7.2 Affectation technique des 29 figures

| ID Fichier | Section d'appel | Jalon | Format source → Rendu | Formalisme visuel exigé par le PRD |
| :--- | :---: | :---: | :---: | :--- |
| `Fig-1.1` | `§1.1.2` (`p. 3`) | `M1` | `.svg` → `.svg` | Frise chronologique synoptique à 3 couloirs (`ERP→SOA`, interopérabilité, `AI Agents`) + courbe d'inflexion *test-time compute* (`OpenAI o3`, `DeepSeek R1`). |
| `Fig-1.2` | `§1.2.2` (`p. 7`) | `M1` | `.svg` → `.svg` | Matrice de positionnement 2D à 4 quadrants (structuration cognitive × échelle collaborative `Industry 4.0/5.0` / `CNO`) avec vecteur de migration. |
| `Fig-1.3` | `§1.3.3` (`p. 11`) | `M1` | `.puml` → `.svg` | Architecture argumentative reliant les 4 verrous d'ingénierie, `PC`, `SQD1`–`SQD3`, les Chapitres 1–7 et les Annexes A–D. |
| `Fig-2.1` | `§2.1.2` (`p. 15`) | `M1` | `.svg` → `.svg` | Schéma composite : anneau du `Business Process Lifecycle` (4 phases + `Administration and Stakeholders`) + 5 vignettes (`Point-to-Point`, `Hub-and-Spoke`, `WfMS`, `RPA`, `SOA`/`ESB`). |
| `Fig-2.2` | `§2.2.3` (`p. 19`) | `M1` | `.svg` → `.svg` | Diptyque : opposition `Integration Versus Interoperability` + cube orthogonal 3D (`EIF`/`FEI` 4 dimensions × `ISA-95` × `4C`). |
| `Fig-2.3` | `§2.3.3` (`p. 23`) | `M1` | `.svg` → `.svg` | Empilement `Seven-Layer AI Agent Architecture` + roue des 8 archétypes d'agents + gradient `Digital Workers → AI Agents → MAS` (`ACLs`). |
| `Fig-2.4` | `§2.4.3` (`p. 27`) | `M1` | `.svg` → `.svg` | Diagramme de Venn analytique à 3 ensembles (`BPM` × Interopérabilité × `MAS`), 3 intersections annotées et noyau central du mémoire. |
| `Fig-3.1` | `§3.1.3` (`p. 31`) | `M2` | `.svg` → `.svg` | Architecture bicéphale `Build Time` / `Runtime` (`Case Handling` ↔ mémoire court/long terme) ceinturée par l'anneau du cycle de vie unifié (`SE` × `BPM` × `MAS`). |
| `Fig-3.2` | `§3.2.2` (`p. 34`) | `M2` | `.puml` → `.svg` | Schéma directeur d'alignement latéral `Seven-Layer AI Agent Architecture` × `WfMC Reference Architecture` × composition `SOA` (`Static/Dynamic Binding`, `API`). |
| `Fig-3.3` | `§3.2.3` (`p. 36`) | `M2` | `.svg` → `.svg` | Coupe verticale de la pyramide `ISA-95` (`PLM`–`ERP`–`MES` ↔ `CPS`/`IIoT`) couplée aux modules robotiques (`Perception`, `Reasoning`, `Interaction`, `Hybrid Control`). |
| `Fig-3.4` | `§3.3.3` (`p. 39`) | `M2` | `.puml` → `.svg` | Pile protocolaire et fonctionnelle stratifiée sur les 4 paliers `4C` (`Communication`, `Coordination`, `Cooperation`, `Collaboration`). |
| `Fig-3.5` | `§3.4.2` (`p. 43`) | `M2` | `.puml` → `.svg` | Architecture hybride de persistance (`CDE` vs `Blockchain` `Layer 1`/`Layer 2`) + boucle d'incitatifs tokenisés (*staking*, `Virtuals`, `AI16z`, `Terminal of Truth`). |
| `Fig-4.1` | `§4.1.3` (`p. 47`) | `M2` | `.svg` → `.svg` | Diagramme en miroir : processus collaboratif `BPMN` (instances multiples dynamiques, `Discriminator`, `N-out-of-M Join`) et traduction formelle en `Workflow Net` / `YAWL` (`Coloured Petri Nets`). |
| `Fig-4.2` | `§4.2.3` (`p. 51`) | `M2` | `.puml` → `.svg` | Architecture tricouche : automate `Data Object Lifecycles` (`Input/Output Sets`) + `DRD`/table `DMN` (`Hit Policies`) + enveloppe `Declarative Process Modelling` / `Case Handling`. |
| `Fig-4.3` | `§4.3.2` (`p. 55`) | `M2` | `.puml` → `.svg` | Chorégraphie `BPMN` / `Let's Dance` de négociation/compétition (`One-To-Many`, `Racing Incoming Messages`, `Contingent Requests`) + projection `Public-to-Private` / `Compatibility`. |
| `Fig-4.4` | `§4.4.3` (`p. 59`) | `M2` | `.svg` → `.svg` | Pyramide d'enrichissement sémantique (`Metadata → Thesauri → Semantic Annotations → Ontologies`, 3D) et pontage orthogonal `Model-Driven` × `Semantic-Driven` anti-`Representation Drift`. |
| `Fig-4.5` | `§4.5.2` (`p. 62`) | `M2` | `.mmd` → `.png` | Treillis orienté d'implication logique des critères de `Soundness` (`Structural`, classique, `Relaxed`, `Weak`, `Lazy`, `Decision Soundness`, `Object Lifecycle Conformance`). |
| `Fig-4.6` | `§4.5.3` (`p. 64`) | `M2` | `.svg` → `.svg` | Pipeline conflits `MAS` → journal d'événements → `DFG`, avec deux contre-exemples juxtaposés `BPMN` vs `DFG` (`Paths might not be Executions`, `Loops might not be Loops`). |
| `Fig-5.1` | `§5.1.3` (`p. 67`) | `M3` | `.svg` → `.svg` | Modèle de menaces stratifié : chaîne offensive (`GOAT`, `PyRIT`, `Burpference`, `Big Sleep`, `DeepFuzz`, `Deepfake`), `Software Supply Chain` et `OWASP Top 10 for AI Agents`. |
| `Fig-5.2` | `§5.2.3` (`p. 71`) | `M3` | `.puml` → `.svg` | Architecture `Zero-Trust` inter-agents (`Sandboxing`, `SMPC`, anti-`MITM`/`Spoofing`/`Sybil`) et moteur d'authentification `MAS` (`Distributed PKI` + `Blockchain` + score comportemental). |
| `Fig-5.3` | `§5.3.3` (`p. 75`) | `M3` | `.svg` → `.svg` | Défense en profondeur à 3 anneaux concentriques : alignement téléologique / anti-hallucinations, constance logicielle, et sûreté physique temps réel des `Embodied AI Agents`. |
| `Fig-5.4` | `§5.4.3` (`p. 79`) | `M3` | `.svg` → `.svg` | Matrice de gouvernance croisant les 4 paliers du `Human Oversight Model` (`Assistant → Autonomous Organization`), `Authorization` / `Separation of Duties`, prérogatives humaines et `Legal Interoperability` (`EIF`/`FEI`, `Regulatory Sandboxes`). |
| `Fig-6.1` | `§6.1.3` (`p. 84`) | `M3` | `.mmd` → `.png` | Pipeline d'évaluation en boucle fermée : table d'équivalence `LCIM`/`LISI`/`OIM`/`EIMM` → simulation haute fidélité → `Benchmarking` `MAS` → audit continu par `DFGs`. |
| `Fig-6.2` | `§6.2.3` (`p. 89`) | `M3` | `.puml` → `.svg` | Architecture manufacturière `PLM`–`ERP`–`MES` : encadré comparatif (`Middleware`, `API-Based`, `CDE`), ontologies inter-`ERP`, passerelle `B2MML`, agents `Composabl` et robotique (`NVIDIA`, `Google DeepMind`, `Unitree`). |
| `Fig-6.3` | `§6.3.2` (`p. 93`) | `M3` | `.puml` → `.svg` | Flux collaboratif banque/assurance `BPMN`/`DMN` : conformité (`Norm AI`, `COiN`), service client (`Klarna`, `Bank of America`), détection antifraude de `Claim Handling`, escalade `Human Oversight` et vue `DFG` filtrée. |
| `Fig-6.4` | `§6.3.3` (`p. 96`) | `M3` | `.puml` → `.svg` | Schéma comparatif à 2 couloirs (santé clinique `IoT` / `AlphaFold 3` / cycle de revenus hospitaliers ; services publics, urgences et `Defensive Security` analystes–agents) sur noyau normatif commun. |
| `Fig-7.1` | `§7.1.2` (`p. 99`) | `M4` | `.mmd` → `.png` | Matrice synoptique de clôture reliant les 4 verrous initiaux (`PC`, `SQD1`–`SQD3`), les apports des Chapitres 3–6 et les leviers d'adaptation des métiers / littératie IA. |
| `Fig-7.2` | `§7.2.2` (`p. 102`) | `M4` | `.svg` → `.svg` | Quadriptyque des frontières de compromis : coût/latence *test-time compute*, rigueur vs flexibilité `Soundness`, biais structurels `DFGs`, asymétrie de cadence IA / `Legacy Systems` / gouvernance. |
| `Fig-7.3` | `§7.3.3` (`p. 105`) | `M4` | `.svg` → `.svg` | Feuille de route multi-horizons selon 3 axes convergents : continuum `Edge–Cloud` & `API Economy`, `Diachronic Interoperability`, et `Quantum-Resistant Cryptography` / sécurité bio-inspirée. |

*(Note d'outillage : si `plantuml` ou `mmdc` rencontre un problème d'environnement local lors de `M0`, un diagramme `.puml` ou `.mmd` peut être livré directement en `.svg` vectoriel natif strictement conforme à la même spécification, `compile_figures.py` acceptant `.svg`, `.puml` et `.mmd`.)*

---

## 8. Spécification des 6 outils Python et de l'intégration Typst

Tous les scripts résident dans `Sources/Memoire/atelier/outils/`, sont typés, déterministes, compatibles UTF-8 sous Windows (`sys.stdout.reconfigure(encoding="utf-8")`) et retournent `0` en cas de succès, `1` en cas d'échec de validation et `2` en cas de prérequis manquant :

1. **`ingere_corpus.py`**
   - Options : `--pdf-dir <path>`, `--verify`, `--force`.
   - Extrait le texte page par page des 3 PDF via `import pymupdf`, détecte la correspondance entre pagination PDF et pagination imprimée, mappe toutes les entrées des 3 tables des matières (`sources-fiches/*.md`), écrit `corpus-texte/{weske,vernadat,huang}.jsonl`, `index/corpus-index.json` et `aq/rapport-ingestion.json`.
2. **`compile_figures.py`**
   - Options : `--units <csv>`, `--strict`, `--check-only`.
   - Compile `.puml` → `.svg` (`plantuml`) et `.mmd` → `.png` (`mmdc -s 3 -w 1800`), copie/valide les `.svg` natifs vers `atelier/figures/rendus/`, vérifie la syntaxe XML des SVG (`xml.etree.ElementTree`, présence de `viewBox`, dimensions non nulles, absence de balises `<script>` ou d'images externes HTTP) et les dimensions PNG (`PIL.Image`), puis produit `aq/rapport-figures.json`.
3. **`lot_integrateur.py`**
   - Options : `--apply <lot.md>`, `--status`.
   - Valide l'en-tête YAML et l'encodage UTF-8 sans BOM du lot, vérifie que `unit_id` et `target_file` correspondent à `specs/manifest.json`, écrit atomiquement `atelier/manuscrit/<target_file>` et met à jour `atelier/lots/registre.json`.
4. **`assemble_memoire.py`**
   - Options : `--md-only`, `--pdf-only`, `--all`.
   - Concatène les 13 unités dans l'ordre canonique, génère `Compendium/Memoire.md` (avec bloc de métadonnées, Table des matières GFM cliquable et chemins d'images relatifs `../Sources/Memoire/atelier/figures/rendus/...`).
   - Convertit le corps Markdown vers Typst via `pandoc --from markdown+pipe_tables+backtick_code_blocks+tex_math_dollars --to typst`, applique `postprocess_typst_body` importé depuis `Sources/gabarit-pdf/postprocess_typst.py`, invoque `render_typst_document` depuis `Sources/gabarit-pdf/compile_pdf.py` avec `#import "/Sources/gabarit-pdf/gabarit-collection.typ": collection-pdf, divider, horizontalRule` (`toc_depth: 3`, `collection: "MÉMOIRE PROFESSIONNEL DE RÉFÉRENCE · ARCHITECTURE & SYSTÈMES MULTI-AGENTS"`, `license_badge: "CC BY 4.0"`), écrit `Sources/Memoire/atelier/build/Memoire.typ` et exécute `typst compile --root . Sources/Memoire/atelier/build/Memoire.typ Compendium/Memoire.pdf`.
5. **`verifie_memoire.py`**
   - Options : `--partiel`, `--units <csv>`, `--strict`, `--check-deliverables`.
   - Exécute les contrôles mécaniques `CA-01` à `CA-12` (Section 9) et écrit le rapport structuré `Sources/Memoire/atelier/aq/rapport-verifie.json`.
6. **`echantillon_aq.py`**
   - Options : `--seed 20261130`, `--count 30`, `--output Sources/Memoire/atelier/aq/echantillon-ca09.json`.
   - Extrait de façon déterministe `30` phrases contenant une citation `[Weske|Vernadat et al.|Huang, ...]` (stratifiées : `10` Weske, `10` Vernadat et al., `10` Huang, couvrant les `7` chapitres) et joint automatiquement l'extrait de texte correspondant issu de `corpus-texte/*.jsonl` (plage de pages de la section citée) pour permettre la vérification à l'aveugle par `auditor_aveugle`.

---

## 9. Matrice des 12 contrôles mécaniques (`CA-01` à `CA-12`)

Le script `verifie_memoire.py --strict --check-deliverables` doit retourner `0` uniquement si **chacun** des douze contrôles ci-dessous est au statut `PASS` :

| ID | Contrôle | Règle mécanique vérifiée |
| :--- | :--- | :--- |
| **`CA-01`** | **Volumétrie et pagination** | Chaque unité respecte sa fourchette `[min_words ; max_words]` de la Section 6.1 ; prose du corps numéroté dans `[35 000 ; 44 000]` mots (total avec liminaire dans `[37 500 ; 47 000]`) ; `Compendium/Memoire.pdf` compte entre `105` et `135` pages numérotées (hors couverture, page de titre et TDM romaine, soit `115` à `150` pages PDF totales). |
| **`CA-02`** | **Conformité structurelle au PRD** | Présence dans l'ordre exact des `7` chapitres, `26` sections `H2` (`1.1`..`7.3`), `73` sous-sections `H3` (`1.1.1`..`7.3.3`), de la bibliographie (`2` sections `H2`), de l'intercalaire `# Annexes techniques` et des `4` annexes (`Annexe A`..`Annexe D`), ainsi que des rubriques liminaires (`Résumé`, `Abstract`, `Avant-propos`, `Liste des figures`, `Liste des sigles`). |
| **`CA-03`** | **Exclusivité et validité du corpus** | `100 %` des appels bibliographiques correspondent à `Weske (2024)`, `Vernadat et al. (2025)` ou `Huang (2025)` ; chaque identifiant de section `§X.Y` et chaque numéro de page `p. N` cité existe dans `atelier/index/corpus-index.json` ; `0` référence à un auteur/ouvrage externe hors corpus tripartite. |
| **`CA-04`** | **Couverture exhaustive des ancrages PRD** | `100 %` des sections `§X.Y` assignées à chaque chapitre dans la Table des matières et les fiches figures de `Sources/Memoire/PRD.md` (Section 6.2) sont effectivement citées au moins une fois dans le chapitre correspondant. |
| **`CA-05`** | **Intégrité des 29 figures** | Les `29` fichiers rendus (`Fig-1.1` à `Fig-7.3`) existent, sont non vides et géométriquement valides ; chaque figure est insérée une seule fois à son emplacement prévu, appelée en prose avant son insertion (`Figure X.Y`), et listée dans la `Liste des figures` liminaire. |
| **`CA-06`** | **Traçabilité `PC`/`SQD1`–`SQD3` & renvois** | `PC`, `SQD1`, `SQD2` et `SQD3` sont définies au Chapitre 1, résolues respectivement aux Chapitres 3, 4 et 5–6 et synthétisées au Chapitre 7 ; `100 %` des renvois internes (`Chapitre N`, `§X.Y`, `Figure X.Y`, `Annexe A–D`) pointent vers une cible existante. |
| **`CA-07`** | **Qualité rédactionnelle `fr-CA` & densité** | Zéro marqueur résiduel (`TODO`, `TBD`, `FIXME`, `XXX`, `[À COMPLÉTER]`, `Lorem`) ; zéro expression cliché de `forbidden_prose_regexes` (*« Dans un monde en constante évolution »*, *« À l'ère du numérique »*, *« Il convient de souligner que »*, *« Force est de constater que »*, *« changement de paradigme révolutionnaire »*, *« synergie holistique »*, *« En conclusion, nous avons vu que »*) ; ratio de lignes à puces `≤ 25 %` dans les Chapitres 1 à 7. |
| **`CA-08`** | **Non-recopie verbatim du corpus** | Hors citations courtes explicites entre guillemets munies de leur page exacte (`≤ 40` mots), aucun $n$-gramme consécutif `> 12` mots du manuscrit ne recopie verbatim le texte anglais des fichiers `corpus-texte/*.jsonl`. |
| **`CA-09`** | **Recollation aveugle sur les 3 PDF** | Présence de `aq/echantillon-ca09.json` (`30` entrées, `seed=20261130`) et de `aq/recollation-aveugle.md` signé par `auditor_aveugle` attestant `30/30` assertions vérifiées, **`0` hallucination** et **`≥ 95 %` (`≥ 29/30`) de conformité directe**. |
| **`CA-10`** | **Transparence et protection droits d'auteur** | Présence de la note méthodologique de transparence et de portée consultative (*non-avis*) dans l'Avant-propos ; vérification mécanique via `git status --porcelain` et `git ls-files` qu'aucun fichier de `corpus-pdf/`, `corpus-texte/` ou `build/` n'est suivi ni indexé par Git. |
| **`CA-11`** | **Intégrité des livrables compilés** | `Compendium/Memoire.md` et `Compendium/Memoire.pdf` existent, sont à jour (plus récents que `manuscrit/*.md` et `figures/rendus/*`), `typst compile` s'exécute sans erreur, `Compendium/Memoire.pdf` s'ouvre via `pymupdf` avec signets TOC présents, et `aq/rapport-visuel-pdf.md` atteste le contrôle visuel. |
| **`CA-12`** | **Isolation stricte du dépôt** | `git diff --name-status HEAD` et `git status --porcelain` en dehors de `Sources/Memoire/` et des chemins explicitement autorisés (`Compendium/Memoire.{md,pdf}`, `README.md`, `Compendium/README.md`, `Sources/README.md`, `Sources/gabarit-pdf/README.md`) sont strictement vides (`Compendium/Compendium.*`, `Tomes/`, `Sources/Compendium/`, `Sources/Tomes/`, `Sources/Cartographie/`, les scripts/gabarits de `Sources/gabarit-pdf/` et `Sources/Memoire/PRD.md` intacts au bit près) ; la suite existante `Sources/gabarit-pdf/test_gabarit_pdf.py` passe à `19/19`. |

---

## 10. Critères de victoire (`Victory Criteria`) et lancement Teamwork

### 10.1 Séquence finale de validation avant clôture (`M6`)

Aucun agent ne peut déclarer la mission terminée tant que la séquence complète suivante n'a pas retourné `0` sur chaque commande :

```powershell
# 1. Intégrité du corpus local et des 29 figures compilées
python -B Sources/Memoire/atelier/outils/ingere_corpus.py --verify
python -B Sources/Memoire/atelier/outils/compile_figures.py --strict --check-only

# 2. Assemblage intégral de Compendium/Memoire.md et Compendium/Memoire.pdf
python -B Sources/Memoire/atelier/outils/assemble_memoire.py --all

# 3. Contrôle mécanique complet CA-01 à CA-12
python -B Sources/Memoire/atelier/outils/verifie_memoire.py --strict --check-deliverables

# 4. Suites de tests unitaires (outillage du Mémoire + non-régression du gabarit partagé)
python -B -m pytest -p no:cacheprovider Sources/Memoire/atelier/outils/test_outillage.py -q
python -B -m pytest -p no:cacheprovider Sources/gabarit-pdf/test_gabarit_pdf.py -q

# 5. Vérification d'isolation et de protection des PDF sous droit d'auteur
git status --porcelain Tomes Sources/Compendium Sources/Tomes Sources/Cartographie Sources/gabarit-pdf Sources/Memoire/PRD.md
git status --short Sources/Memoire/ Compendium/Memoire.md Compendium/Memoire.pdf
```

Une fois ces cinq étapes validées par `victory_auditor`, `W-GIT-PUB` effectue un commit propre des artefacts versionnables de `Sources/Memoire/` et `Compendium/Memoire.{md,pdf}`, puis exécute `git push origin main`.

### 10.2 Invite recommandée pour lancer l'exécution avec Teamwork

Après avoir déposé les trois PDF fondateurs dans `Sources/Memoire/atelier/corpus-pdf/` (ou indiqué leur dossier dans l'invite), lancer `/teamwork` avec la consigne suivante :

> `/teamwork Exécuter intégralement Sources/Memoire/PLAN.md fondé sur Sources/Memoire/PRD.md, depuis l'ingestion hors ligne des 3 PDF (situés dans <chemin_des_3_PDF>) jusqu'à la compilation de Compendium/Memoire.md et Compendium/Memoire.pdf, la recollation aveugle CA-09, la validation stricte CA-01..CA-12 et le git push origin main.`
