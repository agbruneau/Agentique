# Cartographie thématique et structurelle du Compendium et du Mémoire professionnel (`Sources/Cartographie`)

[Compendium (`Compendium/`)](../../Compendium/README.md) · [Compendium PDF](../../Compendium/Compendium.pdf) · [Compendium MD](../../Compendium/Compendium.md) · [Mémoire PDF](../../Compendium/Memoire.pdf) · [Mémoire MD](../../Compendium/Memoire.md) · [Retour à l'index principal](../../README.md) · [Sources (`Sources/`)](../README.md) · [Sources Compendium (`Sources/Compendium/`)](../Compendium/README.md) · [Sources Mémoire (`Sources/Memoire/`)](../Memoire/README.md) · [Tomes (`Tomes/`)](../../Tomes/README.md) · [Ouvrir la MindMap interactive](MindMap%20-%20Cartographie%20th%C3%A9matique%20du%20Compendium.html)

Application HTML autonome hors ligne (`file://`, sans CDN ni requête réseau externe) cartographiant de manière unifiée les deux ouvrages de référence du dépôt :

1. le traité [**Interopérabilité et Automatisation Agentique au sein des écosystèmes d'entreprise**](../../Compendium/README.md) ([`Compendium.md`](../../Compendium/Compendium.md) et [`Compendium.pdf`](../../Compendium/Compendium.pdf)), avec concordance historique figée vers les `319` figures des Tomes `1` à `8` ([`Tomes/README.md`](../../Tomes/README.md)) ;
2. le mémoire professionnel [**Orchestration formelle et interopérabilité multidimensionnelle des systèmes multi-agents autonomes**](../Memoire/README.md) ([`Memoire.md`](../../Compendium/Memoire.md) et [`Memoire.pdf`](../../Compendium/Memoire.pdf)), adossé au corpus fondateur tripartite (`Weske 2024`, `Vernadat et al. 2025`, `Huang 2025`).

Le nom du livrable [`MindMap - Cartographie thématique du Compendium.html`](MindMap%20-%20Cartographie%20th%C3%A9matique%20du%20Compendium.html) et la clé `localStorage` `agy_compendium_reading_v1` sont maintenus stables pour préserver les liens croisés du dépôt et le suivi de lecture existant.

## Métriques vérifiées du graphe unifié (Compendium + Mémoire)

- **Périmètre source combiné (`1 026` pages PDF · `25` sections · `55` unités éditoriales)** :
  - **Compendium** : [`Compendium/Compendium.pdf`](../../Compendium/Compendium.pdf) (`879` pages physiques, `26 086 721` octets, `408` signets TOC) et [`Compendium/Compendium.md`](../../Compendium/Compendium.md) (`8 755` lignes, `253 609` mots totaux dont `187 769` mots de prose `CA-01`, `1 971 430` octets, `409` titres `H1–H4`) organisés en `15` sections (`R`, `LIM`, `P01`–`P12`, `ANN`) et `42` unités (`00-liminaire`, `ch01`–`ch36`, `annexe-a`–`annexe-e`).
  - **Mémoire professionnel** : [`Compendium/Memoire.pdf`](../../Compendium/Memoire.pdf) (`147` pages physiques dont `135` pages numérotées `1–135`, `4 953 016` octets, `126` signets TOC) et [`Compendium/Memoire.md`](../../Compendium/Memoire.md) (`1 066` lignes, `42 989` mots bruts Markdown dont `36 278` mots de corps `CA-01`, `341 146` octets, `127` titres `H1–H4` dont `126` hors TDM) organisés en `10` sections contiguës (`M-LIM`, `M-C01`–`M-C07`, `M-BIB`, `M-ANN`) et `13` unités préfixées (`mem-00-liminaire`, `mem-ch01`–`mem-ch07`, `mem-08-bibliographie`, `mem-annexe-a`–`mem-annexe-d`).
- **Structure extraite (`CommonMark` strict)** : `541` titres `H1–H6` sur les `25` sections (`9 885` lignes, `297 987` mots, hors `14` blocs de code clôturés filtrés), `993` identifiants normatifs et techniques uniques (`EXIG-*`, `CAP-*`, `PEX-*`, `SCH-*`, `FIG-MEM-*`, `SRC-*`, `POR-*`, `SIG-*`, `INI-*`, `OO1–OO4`, `PRR-75`, `C01–C40`, `L0–L4`, `DIV-02`, `SBB-*`, `G0–G5`, `PC`, `SQD1–SQD3`, `CA-01–CA-12`).
- **Arbre thématique (5 niveaux : `1 / 13 / 49 / 120 / 392`)** : `392` nœuds (`1` racine, `12` domaines `D01–D12`, `36` sous-domaines, `71` familles thématiques, `272` thèmes détaillés = `260` Compendium + `12` thèmes dédiés Mémoire `THM_mem-*`, un par domaine `D01`–`D12`), `100 %` ancrés aux lignes exactes de `Compendium/Compendium.md` et `Compendium/Memoire.md` ainsi qu'aux pages physiques des deux PDF.
- **Couverture & interrelations** : `640` interrelations typées (`616` Compendium + `24` passerelles Mémoire `REL_MEM_001`..`REL_MEM_024` réparties sur les `8` types canoniques, `0` arête cassée, `0` auto-boucle), `55 / 55` unités éditoriales mappées (`0` orphelin), `1 549` occurrences vérifiées (`114` thèmes Compendium enrichis d'occurrences Mémoire + `12` thèmes dédiés Mémoire, soit `248` ancrages Mémoire au total) et `300` cellules `12 × 25` (`180` Compendium + `120` Mémoire) dans la matrice de concordance.
- **Schémas, figures, glossaire & socle probatoire** :
  - `170` schémas & figures compilés et vérifiés sur disque : `140` schémas Compendium (`58` PlantUML `.svg`, `23` Mermaid `.png` `300 DPI`, `59` SVG infographies) + `30` figures Mémoire (`FIG-MEM-1.1`..`FIG-MEM-7.3` : `17` SVG natives, `10` PlantUML `.svg`, `3` Mermaid `.png` `300 DPI`) ;
  - `414` vedettes du glossaire unifié (`79` vedettes Compendium couvrant `37/37` unités narratives, dont **`Agentivité des systèmes`** / *system agency*, + `335` entrées Mémoire : `294` acronymes, `27` entités, `14` notations formelles ; homonymes `SOA`/`SoA`, `CPO`/`CPO` et `NHI` conservés distincts) ;
  - `265` entrées uniques de traçabilité (`237` Compendium dont `40` `C01–C40` + `28` Mémoire : `MEM-PC`, `MEM-SQD1..3`, `MEM-CA-01..12`, `MEM-ANN-A-L1..L7`, `MEM-ANN-D-LCIM0..4`) ;
  - `85` jalons chronologiques consolidés `2018–2035` (`77` Compendium + `8` jalons/horizons Mémoire), `5` discordances résolues (`DISC-01`..`DISC-05`), fermeture `DIV-02`, `PC` & `SQD1–SQD3` ;
  - Socles probatoires : Compendium (`135` sources `L+` hachées `SHA-256`, `57` spécifications `L+`, `16` faits empiriques, `27` exclusions `Statut F`, `14` extraits `CA-G0-SYNC`, `37/37` journaux Wyvern `G2`) et Mémoire (`3` ouvrages fondateurs `Weske 2024`, `Vernadat et al. 2025`, `Huang 2025`, `1 245` p., `683` sections indexées, `901` citations valides, `12/12 PASS` sur `CA-01`–`CA-12`).
- **Six parcours de lecture guidés** :
  1. `essentiel` (*Parcours Essentiel — Interopérabilité, 80/20 & Écosystèmes d'entreprise*, Compendium, `7` unités) ;
  2. `ae-strategie` (*Architecte d'Entreprise (AE) — Écosystèmes d'entreprise, Anti-verrouillage & Portefeuille*, Compendium, `9` unités) ;
  3. `as-ingenierie` (*Architecte de Solutions (AS) — Interopérabilité MCP/A2A, Patrimoine & Automatisation Saga*, Compendium, `11` unités) ;
  4. `rssi-securite` (*RSSI & Sécurité — Identité NHI, Passerelles PEP & Sûreté des écosystèmes d'entreprise*, Compendium, `9` unités) ;
  5. `juridique-2035` (*Juridique, Conformité & Homologation vérifiable des écosystèmes d'entreprise*, Compendium, `9` unités) ;
  6. `memoire-orchestration` (*Mémoire — Orchestration formelle, BPMN/EIF & Sûreté multi-agents*, Mémoire professionnel, `10` étapes : `mem-00-liminaire`, `mem-ch01`..`mem-ch07`, `mem-annexe-a`, `mem-annexe-d`).

## Les 4 vues dynamiques

1. **MindMap Thématique & Interrelations** *(vue par défaut, ouverte à `Niv. 2`)* : disposition **Horizontale (`G→D`)** ou **Radiale (`360°`)**, contrôle de profondeur (`Niv. 1` à `Niv. 5` : `392` nœuds / `272` thèmes), filtrage global par **Ouvrage** (`Tous / Compendium / Mémoire`) et par section (`25` sections groupées en 2 `<optgroup>`), pastille cerise `[M]` sur les `12` thèmes dédiés Mémoire (`THM_mem-*`), projection intelligente des `640` liens sur l'ancêtre visible, bouton **Déplier les cibles liées** et inspecteur à blocs distincts Compendium / Mémoire (`PDF p. N`, `#Lxxx`, `Manuscrit ↗`, schémas & figures associés).
2. **Structure Intégrale (`25 sections` / `55 unités` : Compendium & Mémoire)** : exploration hiérarchique regroupée sous `STRUCT_WORK_COMPENDIUM` (`15` sections / `42` unités) et `STRUCT_WORK_MEMOIRE` (`10` sections / `13` unités), sélecteur d'ouvrage (`Tous / Compendium / Mémoire`), plages de pages PDF (`p. X–Y`), durée estimée (`~min`), plages de lignes, liens directs vers `Compendium.pdf` / `Memoire.pdf` et `Compendium.md` / `Memoire.md`, suivi de lecture persistant (`0 / 55 lues`, rétrocompatible `agy_compendium_reading_v1`) et pastilles cliquables vers les thèmes associés.
3. **Graphe Synaptique & Explorateur de Chemins (`A → B`)** : vue réseau **Circulaire par domaine** ou **Force-directed** couvrant les `272` thèmes et `640` relations (repère cerise `[M]` sur `THM_mem-*`), filtrage par ouvrage et d'ego-réseau (`1 saut`, `2 sauts`, `Complet`) et **calculateur de plus court chemin sémantique** traversant librement Compendium et Mémoire.
4. **Concordance, Glossaire & Socle probatoire** : `6` sous-onglets interactifs incluant :
   - la **Carte thermique `12 domaines × 25 sections`** (`300` cellules avec super-en-tête `Compendium (15)` | `Mémoire (10)`, filtre par ouvrage et pont *Filtrer dans la MindMap*) ;
   - les **Réconciliations & Problématique** (`DIV-02`, `DISC-01..05` et fiches `PC` / `SQD1`–`SQD3` du Mémoire) ;
   - la **Chronologie unifiée `2018–2035`** (`85` entrées filtrables par ouvrage et recherche) ;
   - la **Matrice de traçabilité unifiée** (`265` entrées `237 + 28` ancrées PDF/MD/Plan) ;
   - le **Glossaire unifié (`414` vedettes) & Socles probatoires** (filtre par ouvrage, homonymes `SOA`/`SoA` et `CPO`/`CPO` distincts, socle `L+` / `Wyvern G2` / `Statut F` du Compendium + socle tripartite `Weske`/`Vernadat`/`Huang`, porte AQ `CA-01`–`CA-12`, Annexe A `L1`–`L7` et Annexe D `LCIM 0–4` du Mémoire) ;
   - la **Galerie des `170` schémas & figures** (`140` Compendium + `30` Mémoire `FIG-MEM-*`, filtrable par ouvrage, domaine et public, avec visionneuse modale `<dialog>`).

## Arborescence & outillage

| Fichier | Rôle |
|---|---|
| [`MindMap - Cartographie thématique du Compendium.html`](MindMap%20-%20Cartographie%20th%C3%A9matique%20du%20Compendium.html) | Application interactive autonome hors ligne (`file://`, `4` vues, Compendium + Mémoire, thème Black Dark Rouge cerise foncé / mode clair optionnel, `6 254 747` octets) |
| [`outils/index_pdf_compendium.py`](outils/index_pdf_compendium.py) | Indexeur PDF `pymupdf` alignant les titres hors TDM et schémas/figures sur `Compendium/Compendium.pdf` (`879` p., `140` schémas) et `Compendium/Memoire.pdf` (`147` p., `126/126` TOC, `30/30` figures) |
| [`outils/extraire_structure.py`](outils/extraire_structure.py) | Parseur CommonMark strict de `Compendium/README.md`, `Compendium/Compendium.md` (`15` sections, `42` unités) et `Compendium/Memoire.md` (`10` sections, `13` unités) → `structure-integrale.json` |
| [`outils/inventorier_schemas_compendium.py`](outils/inventorier_schemas_compendium.py) | Inventorie et vérifie sur disque les `140` schémas du Compendium (`58` PlantUML, `23` Mermaid, `59` SVG) → `inventaire-139-schemas-compendium.json` |
| [`outils/inventorier_figures_memoire.py`](outils/inventorier_figures_memoire.py) | Inventorie et vérifie sur disque les `30` figures du Mémoire (`FIG-MEM-1.1`..`FIG-MEM-7.3` : `17` SVG, `10` PlantUML, `3` Mermaid) et leurs pages `Memoire.pdf` → `inventaire-30-figures-memoire.json` |
| [`outils/extraire_pivots_compendium.py`](outils/extraire_pivots_compendium.py) | Extrait glossaire unifié (`79 + 335 = 414`), `135` `L+`, `57` specs `L+`, `27` `Statut F`, `14` `CA-G0-SYNC`, `37/37` `G2`, `memoire_evidence` (tripartite, `PC`/`SQD`, `CA-01`–`CA-12`, Annexes A & D), `85` jalons et `265` traçabilité → `pivots-concordance.json` |
| [`outils/consolider_catalogue_schemas.py`](outils/consolider_catalogue_schemas.py) | Valide les `7` shards PRD de schémas et produit `catalogue-schemas-prd.json` (`140` schémas + concordance `319` figures pour l'Annexe E du Compendium) |
| [`outils/synthetiser_graphe.py`](outils/synthetiser_graphe.py) | Assemble le graphe transversal unifié (`392` nœuds / `272` thèmes, `640` relations, `55/55` unités, `300` cellules `12×25`) → `synthese-transversale.json` |
| [`outils/compiler_mindmap.py`](outils/compiler_mindmap.py) | Assemble `corpus-mindmap-data.json` (`170` schémas & figures, `6` parcours guidés, pivots unifiés) et compile le gabarit assemblé par `web_assembler.py` → MindMap HTML |
| [`outils/web_assembler.py`](outils/web_assembler.py) | Assembleur déterministe des sources modulaires `outils/web/` (`@layer` CSS, partiels HTML, unique IIFE JS) dans `template_mindmap.html` (UTF-8 sans BOM, LF, zéro `http(s)://`) |
| [`outils/inventorier_diagrammes_tomes.py`](outils/inventorier_diagrammes_tomes.py) | Utilitaire d'inventaire historique des `319` diagrammes des Tomes `1` à `8` (`inventaire-319-diagrammes.json`, gelé en lecture seule) |
| [`outils/template_mindmap.html`](outils/template_mindmap.html) | Squelette HTML léger (`data-theme="dark"`, `color-scheme`) portant les marqueurs d'assemblage `__APP_CSS__`, `__APP_BODY__`, `__APP_JS__` et `__CORPUS_DATA_JSON__` |
| [`outils/web/`](outils/web/) | Sources Web modulaires : [`styles/`](outils/web/styles/) (`6` feuilles CSS `@layer` Black Dark Rouge cerise foncé), [`partials/`](outils/web/partials/) (`6` partiels HTML), [`js/`](outils/web/js/) (`12` modules JS du moteur pur et des `4` vues) |
| [`donnees/schema-cartographie.json`](donnees/schema-cartographie.json) | Schéma formel des `12` domaines, `25` sections (`15` Compendium + `10` Mémoire), `8` types de relations et invariants JSON |
| [`donnees/schema-prd-vulgarisation.json`](donnees/schema-prd-vulgarisation.json) | Schéma JSON Schema 2020-12 des `7` shards de schémas (`prd_schemas_shards/`) |
| [`donnees/prd_schemas_shards/`](donnees/prd_schemas_shards/) | `7` shards JSON des `140` schémas Compendium (`schemas-global-et-annexe-e.json`, `schemas-d01-d02.json`..`schemas-d11-d12.json`) |
| [`donnees/inventaire-139-schemas-compendium.json`](donnees/inventaire-139-schemas-compendium.json) | Inventaire vérifié des `140` schémas compilés du Compendium (`58` puml, `23` mmd, `59` svg) |
| [`donnees/inventaire-30-figures-memoire.json`](donnees/inventaire-30-figures-memoire.json) | Inventaire vérifié des `30` figures compilées du Mémoire professionnel (`17` svg, `10` puml, `3` mmd, pages `Memoire.pdf` `30/30`) |
| [`donnees/inventaire-319-diagrammes.json`](donnees/inventaire-319-diagrammes.json) | Inventaire historique scellé des `319` diagrammes des Tomes `1` à `8` (concordance Annexe E, ne pas régénérer) |
| [`donnees/catalogue-schemas-prd.json`](donnees/catalogue-schemas-prd.json) | Catalogue consolidé des `140` schémas Compendium (`5` `SCH-00` + `132` `SCH-01..36` + `3` Annexes) et de la couverture Tomes |
| [`donnees/pivots-concordance.json`](donnees/pivots-concordance.json) | Tables pivots unifiées (glossaire `414`, `135` `L+`, `57` specs `L+`, `27` `Statut F`, `14` `CA-G0-SYNC`, `37/37` `G2`, `memoire_evidence`, chronologie `85`, traçabilité `265`) |
| [`donnees/structure-integrale.json`](donnees/structure-integrale.json) | Arbre intégral `H1–H6` des `25` sections / `55` unités (`42` Compendium + `13` Mémoire) |
| [`donnees/synthese-transversale.json`](donnees/synthese-transversale.json) | Graphe thématique unifié (`392` nœuds / `272` thèmes, `640` relations, `1 549` occurrences vérifiées, `300` cellules `12×25`, `4 538 657` octets) |
| [`donnees/corpus-mindmap-data.json`](donnees/corpus-mindmap-data.json) | Bundle unifié (`7 948 734` octets : graphe + structure + pivots + `170` schémas & figures + `6` parcours) injecté dans la MindMap HTML |
| [`tests/test_cartographie.py`](tests/test_cartographie.py) | Suite `pytest` + validation syntaxique et smoke-tests DOM `4` vues sous `Node.js` |

## Commandes de régénération et de vérification

Exécuter dans l'ordre topologique exact depuis la racine du dépôt :

```powershell
# 1. Extraire la structure unifiée (25 sections / 55 unités), inventorier les 140 schémas Compendium et les 30 figures Mémoire, et extraire les pivots
python -B Sources/Cartographie/outils/extraire_structure.py
python -B Sources/Cartographie/outils/inventorier_schemas_compendium.py
python -B Sources/Cartographie/outils/inventorier_figures_memoire.py
python -B Sources/Cartographie/outils/extraire_pivots_compendium.py

# 2. Consolider le catalogue des 140 schémas Compendium (Annexe E) et synthétiser le graphe transversal unifié (392 nœuds / 640 relations)
python -B Sources/Cartographie/outils/consolider_catalogue_schemas.py
python -B Sources/Cartographie/outils/synthetiser_graphe.py

# 3. Compiler le bundle (7 948 734 o) et la MindMap HTML autonome 4 vues (6 254 747 o)
python -B Sources/Cartographie/outils/compiler_mindmap.py

# 4. Exécuter la suite complète de tests (pytest + smoke-tests DOM Node.js)
python -B -m pytest -p no:cacheprovider Sources/Cartographie/tests -q
```
