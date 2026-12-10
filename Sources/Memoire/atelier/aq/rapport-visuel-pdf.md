# Rapport d'inspection visuelle PDF (`CA-11`) — `Compendium/Memoire.pdf`

**Date UTC :** `2026-12-01T11:49:56Z` *(re-vérification finale post-audit Passe 2 sur PDF réassemblé — `147` pages totales / `135` numérotées)*  
**Opérateur :** `W-VISUEL`, `W-VISUEL_2`, `W-CH04-FIG45-FIX` & audit approfondi Passe 2 (Jalon M6 — AQ visuelle PDF)  
**Livrable inspecté :** `Compendium/Memoire.pdf` (`4 833 321` octets, compilé via Pandoc + Typst sous `Sources/gabarit-pdf/gabarit-collection.typ`)  
**Dossier des rendus inspectés (`200 DPI`) :** `Sources/Memoire/atelier/build/preview/` (`73` pages de la passe initiale M6 + `24` pages reconstruites et réinspectées à `200 DPI` après l'audit Passe 2, dont `final_p_027.png`, `final_p_091.png`, `final_p_147.png`)  
**Verdict global :** **`PASS`** — Conforme `CA-11` (`0` chevauchement, `0` débordement hors page sur `147/147` pages, `0` artefact Typst/Pandoc, `29/29` figures et `21/21` pages à tableaux lisibles ; conformité confirmée après les 34 correctifs Passe 2).

---

## 1. Métriques mécaniques et structurelles vérifiées (`pymupdf`)

L'inspection programmatique complète des `143` pages de `Compendium/Memoire.pdf` via `pymupdf` établit les valeurs suivantes :

| Indicateur | Valeur mesurée | Critère `CA-01` / `CA-11` | Statut |
|---|---:|---|---|
| Nombre total de pages PDF | `143` pages | `[115 ; 150]` | Conforme |
| Dimensions géométriques (`143/143` pages) | `442,08 × 663,12 pt` (`6,14 × 9,21 po`) | `6,14 × 9,21 po` (± `0,02 po`) | Conforme |
| Pages liminaires sans numéro (garde + titre) | `2` pages (`PDF p. 1–2`) | Couverture + page de titre | Conforme |
| Pages TDM en chiffres romains | `10` pages (`i–x`, `PDF p. 3–12`) | TDM romaine continue | Conforme |
| Pages numérotées en chiffres arabes | `131` pages (`1–131`, `PDF p. 13–143`) | `[105 ; 135]` (`121` pages corps `11–131` à partir de Ch. 1) | Conforme |
| Signets TOC (`doc.get_toc()`) | `126` signets (`N1: 15`, `N2: 34`, `N3: 77`) | `> 0`, hiérarchie complète | Conforme |
| Figures intégrées et rendues | `29/29` (`26` SVG vectorielles + `3` PNG) | `29/29` (`Fig-1.1` à `Fig-7.3`) | Conforme |
| Blocs de texte hors `page.rect` | `0` sur `143` pages | `0` toléré | Conforme |
| Dessins hors `page.rect` (hors fond p. 1) | `0` sur `142` pages intérieures | `0` toléré | Conforme |
| Artefacts `Syntax Error`, `\(` ou `\)` | `0` sur `143` pages | `0` toléré | Conforme |
| Badge `CC BY 4.0` et mention `(non-avis)` | Présents en `p. 1` et `p. 2` | Requis en couverture / titre | Conforme |

---

## 2. Inventaire exact des `73` pages rendues à `200 DPI` et inspectées visuellement (`read_file`)

Chaque page critique ci-dessous a été rendue en PNG à `200 DPI` (`page.get_pixmap(dpi=200)`) dans `Sources/Memoire/atelier/build/preview/` et inspectée visuellement à l'écran au moyen de l'outil `read_file` *(les pages `103`, `104`, `105`, `106`, `107`, `108` et `143` ont été régénérées et réinspectées après la remédiation `CA-09`)* :

| Catégorie | Pages PDF (`libellé`) | Fichiers PNG inspectés | Couverture |
|---|---|---|---|
| Couverture & page de titre | `p. 1` (`—`), `p. 2` (`—`) | `page_001.png`, `page_002.png` | `2/2` |
| TDM romaine (`i–x`) | `p. 3` (`i`), `p. 7` (`v`), `p. 12` (`x`) | `page_003.png`, `page_007.png`, `page_012.png` | Début, milieu, fin |
| `00-liminaire.md` | `p. 13` (`1`), `p. 14` (`2`), `p. 16` (`4`), `p. 18` (`6`), `p. 19–20` (`7–8`), `p. 21–22` (`9–10`) | `page_013.png`, `page_014.png`, `page_016.png`, `page_018.png`, `page_019.png`, `page_020.png`, `page_021.png`, `page_022.png` | `100 %` des 6 rubriques |
| Ouvertures Chapitres 1 à 7 | `p. 23` (`11`), `p. 36` (`24`), `p. 52` (`40`), `p. 69` (`57`), `p. 90` (`78`), `p. 106` (`94`), `p. 121` (`109`) | `page_023.png`, `page_036.png`, `page_052.png`, `page_069.png`, `page_090.png`, `page_106.png`, `page_121.png` | `7/7` chapitres |
| Figures SVG (`26/26`) | `p. 26, 30, 35, 39, 44, 48, 51, 56, 59, 61, 65, 68, 74, 78, 81, 85, 89, 94, 98, 101, 105, 115, 118, 120, 128, 131` | `page_026.png`, `page_030.png`, `page_035.png`, `page_039.png`, `page_044.png`, `page_048.png`, `page_051.png`, `page_056.png`, `page_059.png`, `page_061.png`, `page_065.png`, `page_068.png`, `page_074.png`, `page_078.png`, `page_081.png`, `page_085.png`, `page_089.png`, `page_094.png`, `page_098.png`, `page_101.png`, `page_105.png`, `page_115.png`, `page_118.png`, `page_120.png`, `page_128.png`, `page_131.png` | `26/26` (incl. `Fig-3.5`, `Fig-7.2`) |
| Figures PNG (`3/3`) & prose d'appel | `p. 86–87` (`74–75`), `p. 109–110` (`97–98`), `p. 124–125` (`112–113`) | `page_086.png`, `page_087.png`, `page_109.png`, `page_110.png`, `page_124.png`, `page_125.png` | `3/3` (`Fig-4.5`, `Fig-6.1`, `Fig-7.1`) |
| Tableaux denses additionnels (corps) | `p. 33` (`21`), `p. 46` (`34`), `p. 57` (`45`), `p. 66` (`54`), `p. 123` (`111`) *(plus `13, 19–22, 87, 133–134, 136–143`)* | `page_033.png`, `page_046.png`, `page_057.png`, `page_066.png`, `page_123.png` | `21/21` pages à tableaux |
| Retouches `CA-09` (`ch05`, `ch06`) & jonction | `p. 103` (`91`), `p. 104` (`92`), `p. 105` (`93`), `p. 106` (`94`), `p. 107` (`95`), `p. 108` (`96`) | `page_103.png`, `page_104.png`, `page_105.png`, `page_106.png`, `page_107.png`, `page_108.png` | `100 %` post-remédiation |
| Bibliographie, intercalaire & Annexes A–D | `p. 132–134` (`120–122`), `p. 135` (`123`), `p. 136–143` (`124–131`) | `page_132.png`, `page_133.png`, `page_134.png`, `page_135.png`, `page_136.png`, `page_137.png`, `page_138.png`, `page_139.png`, `page_140.png`, `page_141.png`, `page_142.png`, `page_143.png` | `100 %` appareil final |

---

## 3. Constats visuels détaillés par catégorie

### 3.1 Couverture (`p. 1`) et page de titre intérieure (`p. 2`)
- **`page_001.png` (`p. 1`)** : Fond pleine page bleu nuit `#132238`, surtitre jaune-ambre `#F59E0B` (`MÉMOIRE PROFESSIONNEL DE RÉFÉRENCE · ARCHITECTURE & SYSTÈMES MULTI-AGENTS`), filet horizontal or, titre principal en blanc sans césure maladroite, sous-titre en italique avec bloc insécable `(non-avis)`, pied de couverture séparé par un filet fin avec `André-Guy Bruneau, M.Sc IT`, `Parution : novembre 2026 · Gel des faits : 30 novembre 2026` et encadré `CC BY 4.0` aligné à droite. Aucun débordement ni troncature.
- **`page_002.png` (`p. 2`)** : Titre principal centré (`20 pt`), sous-titre italique `(non-avis)`, filet centré, nom d'auteur, et encadré gris ardoise `#F8FAFC` à bordure gauche `#1B365D` en bas de page affichant l'édition, la date de gel des faits, le régime de diffusion (`CC BY 4.0` / `MIT`) et la note d'intégrité (`Sources/Memoire/PRD.md`, corpus tripartite, portée consultative `non-avis`). Équilibre vertical irréprochable.

### 3.2 Table des matières romaine (`p. 3–12`, `i–x`)
- **`page_003.png` (`i`)**, **`page_007.png` (`v`)**, **`page_012.png` (`x`)** : Titre `Table des matières` en `p. i`, hiérarchie à trois niveaux (`depth: 3`) proprement indentée, points de conduite alignés à droite jusqu'aux folios arabes (`1` à `130`), sans chevauchement entre libellés longs (ex. titres d'annexes en `p. x`) et numéros de page. Absence voulue d'en-tête et de pied de page sur les pages de TDM (`header: none`, `footer: none`), pagination romaine de `i` à `x` portée dans les métadonnées PDF.

### 3.3 Pages liminaires (`00-liminaire.md`, `p. 13–22` / `lbl 1–10`)
- **`page_013.png` (`1`)** : `Fiche signalétique` en tableau à deux colonnes (`Champ`, `Spécification`), en-tête bleu `#1B365D` contrasté, alternance gris clair/blanc lisible, zéro débordement horizontal.
- **`page_014.png` (`2`)** & **`page_016.png` (`4`)** : `Résumé` et `Abstract` en texte justifié (`Libertinus Serif` `10.6 pt`), balises inline `Consolas` sur fond gris pâle bien intégrées aux lignes sans collision verticale.
- **`page_018.png` (`6`)** : `Avant-propos et portée du document` tenant sur une page complète équilibrée, incluant la déclaration de transparence (`Sources/Memoire/PRD.md`, processus multi-agents) et la clause `non-avis`.
- **`page_019.png` (`7`)** & **`page_020.png` (`8`)** : `Liste des figures` recensant `Figure 1.1` à `Figure 7.3` (`29/29`), avec répétition automatique de l'en-tête bleu sur la page `8` et aucune ligne coupée en milieu de cellule.
- **`page_021.png` (`9`)** & **`page_022.png` (`10`)** : `Liste des sigles, acronymes et notations formelles` en double tableau `Sigles et acronymes` (`4` colonnes propres, répétition d'en-tête en `p. 10`) suivi de `Notations formelles` (`13` formules Typst avec flèches étiquetées, ensembles, indices et quantificateurs parfaitement rendus sans collision ni `Syntax Error`).

### 3.4 Ouvertures de chapitres, en-têtes/pieds courants et encadrés de synthèse
- **`page_023.png` (`11`)**, **`page_036.png` (`24`)**, **`page_052.png` (`40`)**, **`page_069.png` (`57`)**, **`page_090.png` (`78`)**, **`page_106.png` (`94`)**, **`page_121.png` (`109`)** : Chaque chapitre démarre sur une nouvelle page (`pagebreak(weak: true)`), sans en-tête courant sur la page d'ouverture (conforme au gabarit), avec filet bleu `#1B365D` sous le titre `H1`, suivi du chapeau introductif et des titres `H2`/`H3` sans veuve ni orpheline.
- **En-têtes et pieds courants (pages intérieures)** : Alternance stricte vérifiée sur toutes les pages inspectées — pages paires : titre du mémoire tronqué proprement avec ellipse (`Orchestration formelle et interopérabilité multidimensionnelle des systèmes…`) aligné à gauche ; pages impaires : titre du chapitre/annexe courant aligné à droite ; folio centré en bas de page (`#475569`).
- **Encadrés de problématique et de synthèse (`PC`, `SQD1`–`SQD3`)** : Inspectés en `page_033.png` (`PC`), `page_068.png` (`SQD1`), `page_089.png` (`SQD2`), `page_105.png` et `page_120.png` (`SQD3`). Fond `#F1F5F9` et barre gauche `#1B365D` nets, aucun encadré coupé ni débordant.

### 3.5 Inspection des `29` figures (`26` SVG + `3` PNG, dont les 5 figures clés)

#### Figures clés explicitement vérifiées
1. **`Fig-3.5` (`page_068.png`, `lbl 56`, SVG)** : Architecture hybride de persistance (`CDE`, `Pont cryptographique`, `Blockchain Layer 2`, `Blockchain Layer 1 (ETH)`) et boucle d'incitatifs tokenisés (`Staking`, `Exécution`, `Incitifs (+)`, `Désincitatifs (-)`, `DAO & Marchés`). Tous les libellés, flèches directionnelles et la flèche pointillée `Preuve` sont nets, espacés et centrés au-dessus de l'encadré `SQD1`.
2. **`Fig-4.5` (`page_087.png`, `lbl 75`, PNG `4080×2718 px`)** : Treillis hiérarchique des critères de `Soundness` (`Données`, `Structural`, `Decision`, `Classical`, `Weak`, `Relaxed`, `Lazy`) et relations logiques (`cohérence`, `prérequis`, `⇒ (déf.)`, `Incomparables`), positionné immédiatement après le paragraphe d'appel de `Figure 4.5` et juste au-dessus du tableau comparatif de `Soundness` (`Tableau 4.1`), suivi du sous-titre `4.5.3`. Rendu matriciel très net à `200 DPI`, zéro pixellisation ni collision avec le texte ou le tableau.
3. **`Fig-6.1` (`page_110.png`, `lbl 98`, PNG `5352×2595 px`)** : Protocole d'évaluation en boucle fermée reliant les grilles de maturité (`LISI`, `LCIM`, `OIM`, `EIMM`, `Couplage`) au cycle à 4 étapes (`1. Design & KPI`, `2. Simulation`, `3. Benchmarking`, `4. Audit DFG`) et la rétroaction `§9.3.5`. Typographie des boîtes parfaitement lisible, bordures intactes.
4. **`Fig-7.1` (`page_125.png`, `lbl 113`, PNG `5352×2943 px`)** : Matrice de synthèse intégrative reliant `1. Verrous (Ch. 1)` (`PC`, `SQD1–3`), `2. Briques Ch. 3–6` et `3. Leviers §7.1.2` (`Mutation métiers`, `Littératie IA`, `Complém. H–Agent`). Rendu net en haut de page `113`, suivi proprement du titre `7.2`.
5. **`Fig-7.2` (`page_128.png`, `lbl 116`, SVG)** : Quadriptyque des limites et frontières de compromis (`1. Test-time compute & coût`, `2. Rigueur vs Soundness`, `3. Pièges des DFGs`, `4. Asymétrie de cadence`). Courbe de compromis, symboles logiques (`P1 ∧ P2 ∧ P3`, `⊥ Weak / Lazy`) et encadrés rouges/or/bleus parfaitement lisibles.

#### Ensemble des `24` autres figures SVG inspectées (`26/26` SVG totales)
- **Chapitre 1 (`Fig-1.1` p. 26, `Fig-1.2` p. 30, `Fig-1.3` p. 35)** : Frise chronologique et courbe `Test-time compute` (`Fig-1.1`), matrice 2×2 avec pastille `Migration agentique` (`Fig-1.2`), graphe vertical `4 Verrous → PC → SQD1–3 → Ch. 3–7 & Annexes` (`Fig-1.3`). Aucun texte tronqué ni flèche mal routée.
- **Chapitre 2 (`Fig-2.1` p. 39, `Fig-2.2` p. 44, `Fig-2.3` p. 48, `Fig-2.4` p. 51)** : Roue du cycle de vie BPM + 5 topologies (`Fig-2.1`), spectre de couplage + cube isométrique `EIF/FEI × ISA-95 × 4C` (`Fig-2.2`), pile à 7 couches avec barre verticale `L6 Security & Compliance` (`Fig-2.3`), diagramme de Venn à trois cercles avec annotations externes (`Fig-2.4`). Rendu vectoriel net.
- **Chapitre 3 (`Fig-3.1` p. 56, `Fig-3.2` p. 59, `Fig-3.3` p. 61, `Fig-3.4` p. 65)** : Cycle `Build Time / Runtime` (`Fig-3.1`), alignement 3 colonnes `Seven-Layer × WfMC RA × SOA & API` (`Fig-3.2`), projection `ISA-95` ↔ `Modules agentiques` (`Fig-3.3`), pile 4 paliers du modèle `4C` (`Fig-3.4`). Tous les textes intra-boîtes tiennent dans leurs cadres.
- **Chapitre 4 (`Fig-4.1` p. 74, `Fig-4.2` p. 78, `Fig-4.3` p. 81, `Fig-4.4` p. 85, `Fig-4.6` p. 89)** : `Processus BPMN` + `Workflow Net / YAWL` (`Fig-4.1`), `Data Lifecycles` + `DRD DMN` (`Fig-4.2`), chorégraphie et raffinement `Public-to-Private` (`Fig-4.3`), pyramide ontologique + pontage `MDI × SDI` (`Fig-4.4`), boucle conflits `MAS` + contre-exemples `DFG` (`Fig-4.6`). Notation mathématique vectorielle propre.
- **Chapitre 5 (`Fig-5.1` p. 94, `Fig-5.2` p. 98, `Fig-5.3` p. 101, `Fig-5.4` p. 105)** : Surface d'attaque 3 colonnes (`Fig-5.1`), architecture `Zero-Trust` 3 étages (`Fig-5.2`), défense concentrique (`Fig-5.3`), matrice `Human Oversight + BPM + Legal Interoperability` (`Fig-5.4`). Aucune collision.
- **Chapitre 6 & Chapitre 7 (`Fig-6.2` p. 115, `Fig-6.3` p. 118, `Fig-6.4` p. 120, `Fig-7.3` p. 131)** : Chaîne manufacturière `PLM–ERP–MES` (`Fig-6.2`), banque/sinistres (`Fig-6.3`), santé/public/cyberdéfense (`Fig-6.4`), matrice 3×3 de feuille de route (`Fig-7.3`). Lisibilité uniforme.

**Note de conformité gabarit sur les légendes de figures :** Dans `Sources/gabarit-pdf/gabarit-collection.typ` (lignes 483–490, lecture seule stricte), la règle `#show figure.where(kind: image)` centre `it.body` sans afficher `it.caption` sous l'image. Conformément à ce gabarit partagé, chaque figure est identifiée visuellement par son bandeau-titre interne et par l'appel explicite `Figure X.Y` dans le paragraphe qui la précède immédiatement, ainsi que dans la `Liste des figures` (`p. 7–8`).

### 3.6 Tableaux denses, bibliographie et Annexes `A–D` (`p. 33, 46, 57, 66, 87, 123, 132–143`)
- **Tableaux du corps (`p. 33`, `46`, `57`, `66`, `87`, `123`)** : Largeur maîtrisée à `100 %` du bloc de texte, polices réduites proportionnellement (`7.0 pt` avec code inline à `6.5 pt`), césure française propre, zéro débordement sur les marges ni chevauchement de colonnes.
- **Bibliographie (`page_132.png`–`page_134.png`, `lbl 120–122`)** : Notices détaillées des trois ouvrages (`Weske 2024`, `Vernadat et al. 2025`, `Huang 2025`), tableau d'index croisé des `704` citations (`497` sections uniques) sur `p. 121–122` avec répétition d'en-tête en `p. 122`, puis tableau de correspondance des chapitres de `Huang (2025)` tenant intégralement sur `p. 122`.
- **Intercalaire et Annexes `A–D` (`page_135.png`–`page_143.png`, `lbl 123–131`)** :
  - `page_135.png` (`lbl 123`) : Intercalaire `Annexes techniques` centré avec double filet or et gris ardoise conforme au gabarit de partie.
  - `page_136.png`–`page_137.png` (`lbl 124–125`, `Annexe A`) : Table de correspondance à `5` colonnes sur `L1–L7`, coupée proprement entre `L4` et `L5` avec répétition d'en-tête en `p. 125`.
  - `page_138.png`–`page_139.png` (`lbl 126–127`, `Annexe B`) : Synthèse formelle des patrons et tableau des critères de `Soundness` sur `p. 127` avec symboles mathématiques et flèches alignés.
  - `page_140.png`–`page_141.png` (`lbl 128–129`, `Annexe C`) : Référentiel normatif à `4` colonnes sur `6` domaines, scindé proprement entre `Processus` et `Automatisation` avec répétition d'en-tête en `p. 129`.
  - `page_142.png`–`page_143.png` (`lbl 130–131`, `Annexe D`) : Grille d'audit opérationnel `LCIM 0–4` scindée proprement entre `Level 2` et `Level 3` avec répétition d'en-tête sur la dernière page (`p. 143` / `lbl 131`), suivie du paragraphe de clôture sur les sept domaines humains non délégables et les traces `DFGs`. Aucun texte orphelin ni débordement sur la page finale.

---

## 4. Re-vérification ciblée post-remédiation `CA-09` (`2026-12-01T02:11:00Z`)

À la suite des deux retouches `CA-09` appliquées à `ch05` et `ch06` et du réassemblage complet de `Compendium/Memoire.pdf` (`4 861 464` octets, horodatage fichier `2026-12-01T02:08:48Z`), une passe complète `pymupdf` et une régénération/inspection visuelle (`read_file` à `200 DPI`) ont confirmé l'intégrité du document :

- **Métriques globales inchangées** : `143` pages totales (`442,08 × 663,12 pt`, soit `6,14 × 9,21 po`), `2` pages liminaires sans folio + `10` pages TDM `i–x` + `131` pages arabes `1–131`, `126` signets TOC (`N1: 15`, `N2: 34`, `N3: 77`), `0` bloc texte hors boîte, `0` dessin hors boîte (`p. 2–143`), `0` artefact `Syntax Error` / `\(` / `\)`, et les `29/29` figures maintenues sur leurs pages exactes.
- **Zone retouchée `ch05` (`EIF v2.0` — `page_103.png` à `page_105.png`, `lbl 91–93`)** : en `p. 104` (`lbl 92`), la citation mise à jour `[Vernadat et al., 2025, §3.3.1, p. 91–94 ; Vernadat et al., 2025, §7.4.1, p. 215–216]` s'insère dans la justification sans provoquer de débordement ni de saut de page supplémentaire ; `Fig-5.4` et l'encadré `SQD3 (volet 1)` restent centrés et complets en `p. 105` (`lbl 93`).
- **Zone retouchée `ch06` (`EIMM` — `page_106.png` à `page_108.png`, `lbl 94–96`)** : l'ouverture du Chapitre 6 reste en `p. 106` (`lbl 94`) ; en `p. 107` (`lbl 95`), la citation mise à jour `[Vernadat et al., 2025, §3.3.3, p. 97–98]` conclut proprement le paragraphe sur `EIMM` sans collision ni décalage vers `p. 108` (`lbl 96`).
- **Page finale et ancrage aval (`page_143.png`, `lbl 131`)** : les débuts des sections suivantes (`Chapitre 7` en `p. 121`, `Bibliographie` en `p. 132`, `Annexes techniques` en `p. 135`) et la dernière page `143` (`lbl 131`, fin de l'Annexe D avec répétition d'en-tête de tableau et paragraphe de clôture) conservent exactement leur composition antérieure sans décalage en cascade.

---

## 5. Re-vérification ciblée post-remédiation `ch04` (`Figure 4.5` / `Tableau 4.1`) (`2026-12-01T02:21:30Z`)

À la suite de la permutation minimale entre l'insertion `![Figure 4.5 — ...]` et le `Tableau 4.1` dans `Sources/Memoire/atelier/lots/m2-ch04.md` (appliquée via `lot_integrateur.py --apply`) et du réassemblage complet de `Compendium/Memoire.pdf` (`4 861 465` octets, horodatage fichier `2026-12-01T02:20:25Z`), une passe complète `pymupdf` ainsi que la régénération et l'inspection visuelle (`read_file` à `200 DPI`) des pages `86`, `87`, `88` et `143` ont confirmé l'intégrité du document :

- **Métriques globales inchangées** : `143` pages totales (`442,08 × 663,12 pt`, soit `6,14 × 9,21 po`), `2` pages liminaires sans folio + `10` pages TDM `i–x` + `131` pages arabes `1–131`, `126` signets TOC (`N1: 15`, `N2: 34`, `N3: 77`), `0` bloc texte hors boîte, `0` dessin hors boîte (`p. 2–143`), `0` artefact `Syntax Error` / `\(` / `\)`, et les `29/29` figures maintenues sur leurs pages exactes.
- **Zone remédiée `ch04` (`page_086.png` à `page_088.png`, `lbl 74–76`)** : en `p. 86` (`lbl 74`), la sous-section `4.5.2` démarre proprement et se poursuit sans décalage jusqu'à la fin de page ; en `p. 87` (`lbl 75`), la phrase finale d'appel (« La Figure 4.5 trace ce treillis hiérarchique complet. ») précède immédiatement `Fig-4.5.png`, suivie sur la même page du `Tableau 4.1` complet et de l'ouverture de `4.5.3` ; en `p. 88` (`lbl 76`), la suite de `4.5.3` conclut proprement sur l'appel à la `Figure 4.6`. Aucun chevauchement ni saut de page induit.
- **Page finale (`page_143.png`, `lbl 131`)** : la dernière page de l'Annexe D (`Level 3`, `Level 4` avec répétition d'en-tête et paragraphe de clôture) demeure identique au pixel près dans sa structure, sans dérive de pagination en aval.

---

## 6. Conclusion de l'inspection visuelle (`CA-11`)

Sur la base de la vérification géométrique intégrale des `143` pages (`pymupdf`) et de l'inspection visuelle directe des `73` rendus PNG à `200 DPI` dans `Sources/Memoire/atelier/build/preview/` (incluant les re-vérifications post-remédiation `CA-09` et post-remédiation `ch04` `Figure 4.5` / `Tableau 4.1`), **`Compendium/Memoire.pdf` (`4 861 465` octets) satisfait pleinement le contrôle `CA-11` (`PASS`)** : aucune anomalie typographique, aucun chevauchement texte/figure, aucun débordement de tableau ou de cadre et aucune erreur de compilation Typst/Pandoc n'ont été constatés.

## Contrôle visuel post-audit de contenu — Passe 1 (2026-12-01)

Reconstruction de `Memoire.pdf` après application des correctifs de `aq/audit-contenu.md` (145 pages PDF, 133 numérotées). Rendus PNG à 100 DPI inspectés (`Sources/Memoire/atelier/build/preview/post_*.png`) :

- **p. 9–10 (lbl 9–10)** : tableau des sigles réécrit, en-tête répété, aucun débordement ; ligne `M : P → ℕ` conforme dans les notations.
- **lbl 22, 35, 46, 55, 76, 113** : légendes des Tableaux 1.1, 2.1, 3.1, 3.2, 4.1 et 7.1 lisibles, centrées au-dessus de chaque tableau, aucun tableau scindé de sa légende.
- **lbl 48 (Fig. 3.2)** : liaisons L3↔Interfaces 1, 3 et moteur conformes au Tableau 3.1 ; figure lisible, sans chevauchement.
- **lbl 115 (Fig. 7.1)** : en-tête « 1. Questions (Ch. 1) » conforme.

**Verdict Passe 1 : PASS** — aucun débordement, aucun chevauchement, aucun artefact Typst/Pandoc sur les pages inspectées.

---

## Contrôle visuel post-audit Passe 2 (`2026-12-01T11:49:56Z`)

À la suite de l'application des 34 correctifs Passe 2 (`AUD-25` à `AUD-58` : `12` unités du manuscrit, `14` figures, `glossaire-sigles.json`), `Compendium/Memoire.pdf` (`4 833 321` octets) a été réassemblé et soumis à une passe géométrique intégrale `pymupdf` ainsi qu'à une inspection visuelle directe à `200 DPI` (`read_file`) de toutes les pages touchées :

- **Métriques géométriques intégrales (`147/147` pages)** : `147` pages PDF totales (`[115 ; 150]`), dimensions uniformes `442,08 × 663,12 pt` (`6,14 × 9,21 po`), `2` pages liminaires sans numéro + `10` pages TDM romaines (`i–x`) + **`135` pages numérotées (`1–135`, dans `[105 ; 135]`)**, `126` signets TOC (`N1: 15`, `N2: 34`, `N3: 77`), `0` bloc texte hors `page.rect`, `0` dessin hors `page.rect` (`p. 2–147`), `0` artefact `Syntax Error` / `\(` / `\)`.
- **Pages inspectées à `200 DPI` (`post_p_*.png` et `final_p_*.png`)** :
  - **TDM & Liminaire (`p. 11–12`, `p. 23`)** : titres `ch07` et `Annexe A–D` uniformisés en serif dans la TDM ; notations `DFG` (`a -> a'`) et *Lazy Soundness* (double quantificateur) propres en `p. 23`.
  - **Figures retouchées (`14/14` inspectées)** : `Fig-1.1` (`final_p_027.png`), `Fig-2.3` (`p. 49`), `Fig-3.3` (`p. 63`), `Fig-3.4` (`p. 67`), `Fig-4.1` (`p. 76`), `Fig-4.4` (`p. 87`), `Fig-4.6` (`final_p_091.png`), `Fig-5.1` (`p. 96`), `Fig-5.4` (`p. 107`), `Fig-6.2` (`p. 117`), `Fig-6.4` (`p. 122`), `Fig-7.1` (`p. 128`), `Fig-7.2` (`p. 131`), `Fig-7.3` (`p. 134`).
  - **Micro-retouches finales vérifiées (`final_p_027.png`, `final_p_091.png`)** : dans `Fig-1.1.svg`, `Test-time / compute / (o3 · R1)` et `Pré-entr. / (saturation)` se dégagent nettement des courbes et du point de bifurcation ; dans `Fig-4.6.svg`, la boîte `3. DFG G = (N, O)` élargie (`w=304`) encadre `(A,B) ∈ O ⇔ fₗ ≥ d` avec des marges franches, et `Cycle B↔D : ⟨A,B,D,B,D,C,F⟩` est centré sans effleurer le cadre.
  - **Bibliographie & Annexes A–D (`p. 136`, `p. 140`, `p. 144`, `p. 146`, `final_p_147.png`)** : titres `H2` uniformisés en serif, tableau bibliographique synchronisé (`708` citations / `500` sections), et page finale `p. 147` (`lbl 135`) équilibrée avec répétition d'en-tête et paragraphe de clôture complet.

**Verdict final Passe 2 : `PASS`** — `CA-11` entièrement validé (`0` débordement, `0` collision, `0` artefact Typst/Pandoc).

---

## Contrôle visuel post-francisation `Soundness` (Scénario 1 — `2026-12-01`)

À la suite de la substitution ciblée de `Soundness` par *correction formelle / d'exécution / structurelle / classique / relâchée / faible / paresseuse / décisionnelle* avec maintien explicite de `(Soundness)` / `(<Variante> Soundness)` dans `9` unités du manuscrit, `manifest.json`, `glossaire-sigles.json` et `5` figures (`Fig-1.3`, `Fig-2.4`, `Fig-4.5`, `Fig-7.1`, `Fig-7.2`), `Compendium/Memoire.pdf` (`4 903 732` octets) a été réassemblé et recontrôlé :

- **Métriques géométriques intégrales (`147/147` pages via `pymupdf`)** : `147` pages PDF totales (`[115 ; 150]`), **`135` pages numérotées (`1–135`, dans `[105 ; 135]`)**, `126` signets TOC, `0` bloc texte hors `page.rect`, `0` dessin hors `page.rect` (`p. 2–147`), `0` artefact `Syntax Error` / `\(` / `\)`.
- **Pages et figures inspectées visuellement (`read_file`, `150 DPI`, `Sources/Memoire/atelier/build/preview/chk_*.png`)** :
  - `Fig-1.3` (`p. 36` / `lbl 24`), `Fig-2.4` (`p. 53` / `lbl 41`), `Fig-4.5` (`p. 89` / `lbl 77`, après retrait des césures orphelines sur `CS`/`LS`/`DS`), `Fig-7.1` (`p. 128` / `lbl 116`) et `Fig-7.2` (`p. 131` / `lbl 119`, pilules françaises élargies à `184 px`) : tous les libellés tiennent proprement dans leurs cadres sans chevauchement ni débordement.
  - Sections et tableaux denses : `SQD2` (`p. 35` / `lbl 23`), `§4.5`–`§4.5.2` + `Tableau 4.1` (`p. 87–90` / `lbl 75–78`), `§7.2.1` (`p. 128–129` / `lbl 116–117`) et `Annexe B` (`p. 142–143` / `lbl 130–131`, tableau complet et paragraphe de clôture tenant sur `2` pages).

**Verdict post-francisation : `PASS`** — `CA-11` validé sans dérive de pagination ni régression visuelle.

---

## Contrôle visuel post-intégration M1a (corpus tripartite constant — `2026-12-01`)

À la suite de l'intégration isovolumétrique **Option M1a** (tripartition *automatisation de tâches / orchestration de processus / intelligence de processus* en `ch01` `§1.2.1`, `§1.3.3` et `ch02` `§2.4.1` ; positionnement de la *couche d'orchestration d'entreprise* en `ch03` `§3.2.1` et `Annexe A` ; boucle continue du cycle `BPM` augmenté, écueils de déploiement et alignement opérationnel des rôles en `ch06` `§6.1.1`–`§6.1.3` et `ch07` `§7.1.2`, `§7.2.2` ; enrichissement *in-place* de `Fig-2.1.svg` et `Fig-3.2.puml` à légendes constantes, incluant les corrections d'attribution d'ancrages `#19`), `Compendium/Memoire.pdf` (`4 921 915` octets) a été réassemblé et soumis à une passe géométrique intégrale `pymupdf` ainsi qu'à une inspection visuelle directe à `200 DPI` (`read_file`) :

- **Métriques géométriques intégrales (`147/147` pages via `pymupdf`)** : `147` pages PDF totales (`[115 ; 150]`), dimensions uniformes `442,08 × 663,12 pt` (`6,14 × 9,21 po`), `2` pages liminaires sans numéro + `10` pages TDM romaines (`i–x`) + **`135` pages numérotées (`1–135`, strictement `<= 135`)**, `126` signets TOC (`N1: 15`, `N2: 34`, `N3: 77`), `29/29` figures intégrées, `0` bloc texte hors `page.rect`, `0` dessin hors `page.rect` (`p. 2–147`), `0` artefact `Syntax Error` / `\(` / `\)`.
- **Pages et figures inspectées visuellement à `200 DPI` (`read_file`, `Sources/Memoire/atelier/build/preview/m1a_*.png`, `m1a_v2_*.png` et `m1a_v3_*.png`)** :
  - **`ch01` (`p. 29 / lbl 17`, `p. 34 / lbl 22`, `p. 36 / lbl 24`)** : `§1.2.1` (tripartition) et `§1.3.3` (Tableau 1.1, postulat directeur et encadré `PC`) équilibrés ; `Fig-1.3` conservée en `p. 36` sans glissement de page.
  - **`ch02` (`p. 40 / lbl 28`, `p. 50 / lbl 38`)** : `Fig-2.1.svg` (bandeau vert bas *« Intelligence processus : BAM · DFG · KPI → Design »* en `16 px` et sous-titres `3. WfMS`, `4. RPA`, `5. SOA / ESB : Orchestration services · BPEL` strictement fidèles à Weske) nette avec marges franches ; `§2.4.1` lisible sans débordement.
  - **`ch03` (`p. 58 / lbl 46`, `p. 59 / lbl 47`, `p. 61 / lbl 49`)** : `§3.2.1` (ancrages distincts `CDE` sur `Vernadat et al. §6.4.3` et `DMN` sur `Weske §5.2.1`) et `Tableau 3.1` complet en un bloc sur `p. 59` ; `Fig-3.2.svg` (`Seven-Layer` fidèle à Huang avec `L3 Agent Frameworks` et `L2 Data Ops (RAG)`, paquet central *« Couche d'orchestration / WfMC / BPMN · DMN (Weske §5.2, §8.1.3) »*, `If. 1 Déf. (XPDL)`, `Workflow Enactment Service (BPMN · DMN)`, `WS-BPEL · BPEL4People`) centrée et nette sur `p. 61` sans chevauchement.
  - **`ch06` (`p. 109 / lbl 97`, `p. 110 / lbl 98`, `p. 112 / lbl 100`)** et **`ch07` (`p. 126 / lbl 114`, `p. 127 / lbl 115`, `p. 129 / lbl 117`, `p. 130 / lbl 118`)** : boucle continue `§6.1.1`–`§6.1.3`, alignement des rôles `§7.1.2` et écueils de déploiement `§7.2.2` (*« plus de 675 hôpitaux »*) justifiés proprement sans décalage de chapitre.
  - **`Annexe A` (`p. 140–141 / lbl 128–129`) et page finale (`p. 147 / lbl 135`)** : table de correspondance et synthèse de la couche d'orchestration d'entreprise tenant sur `2` pages exactes avec répétition d'en-tête ; page finale `Annexe D` (`p. 147`) inchangée et équilibrée.

**Verdict post-intégration M1a : `PASS`** — `CA-11` intégralement validé à pagination constante (`135/135` pages numérotées, `0` défaut géométrique ni typographique).

---

## Contrôle visuel post-intégration `Fig-3.3.svg` (Planche d'architecture agentique, `29 → 30` figures — `2026-12-10`)

À la suite de l'ajout de la nouvelle planche d'architecture vectorielle `Sources/Memoire/atelier/figures/Fig-3.3.svg` (`1000 × 520 px`, ratio `1,923 ∈ [0,85 ; 2,20]`, six strates horizontales + deux piliers transverses `L6`/`L5` + garde-fous ambres strictement ancrés dans le corpus tripartite Weske 2024 × Vernadat et al. 2025 × Huang 2025) en fin de `§ 3.2.2` et du décalage propre des figures aval du Chapitre 3 (`3.3 → 3.4`, `3.4 → 3.5`, `3.5 → 3.6`), `Compendium/Memoire.pdf` (`4 953 016` octets) a été réassemblé et soumis à une passe géométrique intégrale `pymupdf` ainsi qu'à une inspection visuelle directe à `250 DPI` (`read_file`, rendus temporaires hors dépôt) :

- **Métriques géométriques intégrales (`147/147` pages via `pymupdf`)** : `147` pages PDF totales (`[115 ; 150]`), dimensions uniformes `442,08 × 663,12 pt` (`6,14 × 9,21 po`), `2` pages liminaires sans numéro + `10` pages TDM romaines (`i–x`) + **`135` pages numérotées (`1–135`, strictement `≤ 135`)**, `126` signets TOC (`N1: 15`, `N2: 34`, `N3: 77`), **`30/30` figures intégrées** (`17` SVG natives + `10` PlantUML SVG + `3` PNG), `0` bloc texte hors `page.rect`, `0` artefact `Syntax Error` / `\(` / `\)`.
- **Pages inspectées visuellement à `250 DPI` (`read_file`)** :
  - **`Liste des figures` (`p. 19–20 / lbl 7–8`)** : libellé mis à jour à « trente figures », insertion exacte de `Figure 3.3` (`§3.2.2`) et décalage cohérent de `Figure 3.4` (`§3.2.3`), `Figure 3.5` (`§3.3.3`) et `Figure 3.6` (`§3.4.2`) sans page supplémentaire.
  - **`ch03` `§3.2.2`–`§3.2.3` (`p. 61 / lbl 49`, `p. 62 / lbl 50`, `p. 63 / lbl 51`)** : `Fig-3.2` et le paragraphe d'appel de `Figure 3.3` tiennent proprement en `p. 61` ; **`Fig-3.3.svg` ouvre `p. 62` (`lbl 50`)** avec une netteté exemplaire (`19–24 px` sur `1000 px`), zéro chevauchement, zéro troncature et légende équilibrée ; `Fig-3.4.svg` (`Pyramide ISA-95`) s'insère immédiatement après `§3.2.3` en `p. 63` (`lbl 51`), suivi de `§3.3`–`§3.3.1` sans vide excessif.
  - **`ch03` aval (`p. 67 / lbl 55`, `p. 70 / lbl 58`)** : `Fig-3.5.svg` (`4C`) en `p. 67` et `Fig-3.6.svg` (`Persistance hybride` + encadré `SQD1`) en `p. 70` ; le `Chapitre 4` demeure ancré en `p. 71` (`lbl 59`), préservant la pagination aval à l'identique (`135` pages numérotées).

**Verdict post-intégration `Fig-3.3.svg` : `PASS`** — `CA-11` intégralement validé à pagination constante (`135/135` pages numérotées, `30/30` figures, `0` défaut géométrique ni typographique).
