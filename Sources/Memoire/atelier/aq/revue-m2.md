# Revue contradictoire du Jalon M2 (`ch03`, `ch04` et `Fig-3.1` à `Fig-4.6`)

**Verdict** : **`APPROVE`** *(Itération 1 + confirmé à l'Itération 2 après `W-FIG-4-FIX`)*  
**Évaluation globale du risque** : **FAIBLE (`LOW`)** *(vigilance `CA-01` sur la marge de pagination cumulée)*  
**Rédacteur de la revue** : `Reviewer M2` (`teamwork_reviewer`, rôles `reviewer` et `critic`)  
**Date** : 2026-11-30 (Itérations 1 & 2)  

---

## 1. Résumé de la revue et vérification primaire indépendante

L'audit indépendant et adversarial des livrables du jalon `M2` — `Sources/Memoire/atelier/manuscrit/ch03-architecture.md`, `Sources/Memoire/atelier/manuscrit/ch04-modelisation.md`, les onze figures `Fig-3.1` à `Fig-4.6` (sources `.svg`/`.puml`/`.mmd` et rendus sous `Sources/Memoire/atelier/figures/rendus/`), les analyses d'exploration `analysis_ch03.md` / `analysis_ch04.md` ainsi que `sub_orch_m2_integrator/handoff.md` — conclut à une **conformité complète** aux critères `CA-01` à `CA-08`, `CA-10` et `CA-12`, à une **rigoureuse fidélité mathématique et notationnelle** au corpus tripartite (`Weske, 2024` ; `Vernadat et al., 2025` ; `Huang, 2025`), et à **l'absence totale de violation d'intégrité**. Onze constats mineurs (visuels, notationnels, typographiques et éditoriaux) sont consignés ci-après sans rien omettre pour traitement lors du polissage `M5` (ou d'une retouche ciblée optionnelle), accompagnés d'une alerte de trajectoire sur le plafond de `135` pages numérotées (`CA-01`).

### Résultats des commandes officielles (exécutées indépendamment depuis `c:\Github\Agentique`)

1. `python -B Sources/Memoire/atelier/outils/compile_figures.py --units ch03,ch04 --strict --check-only` → **`exit 0`** (`attendues=11, sources=11, ok=11, manquantes=0, échecs=0`, `Sources/Memoire/atelier/aq/rapport-figures.json`).
2. `python -B Sources/Memoire/atelier/outils/lot_integrateur.py --status` → **`exit 0`** (`applied=4/13, missing=9, drifted=0`, `ch03 = 4 847` mots, `ch04 = 5 980` mots, cumul `ch01`–`ch04 = 19 418` mots).
3. `python -B Sources/Memoire/atelier/outils/verifie_memoire.py --partiel --units ch01,ch02,ch03,ch04` → **`exit 0`** (`PASS`, `431` citations valides, `0` source externe, `378/378` ancrages `PRD` couverts, `18` figures valides/appelées/liées, `0` collision verbatim 13-gramme, ratios de puces `0.0`, isolation Git intacte).
4. `python -B -m pytest -p no:cacheprovider Sources/Memoire/atelier/outils/test_outillage.py -q` → **`exit 0`** (`37 passed in 6.54s`).
5. `python -B -m pytest -p no:cacheprovider Sources/gabarit-pdf/test_gabarit_pdf.py -q` → **`exit 0`** (`19 passed in 11.72s`).
6. `git status --porcelain Compendium Tomes Sources Sources/Memoire/PRD.md Sources/Memoire/PLAN.md` et `git ls-files -- Sources/Memoire/atelier/corpus-pdf Sources/Memoire/atelier/corpus-texte Sources/Memoire/atelier/build` → **`exit 0`**, sorties strictement vides (`0` octet modifié hors `Sources/Memoire/`, zéro fichier protégé suivi).

---

## 2. Constats détaillés (exhaustifs — critiques, majeurs et mineurs)

*Aucun constat critique ni majeur bloquant. Tous les constats mineurs relevés sont documentés ci-dessous.*

### [Mineur] Constat 1 — Collisions visuelles de texte sur les bordures internes de `Fig-4.6.svg`
- **Quoi** : Lors du rendu Typst à `4,46 po` (`pdf_p67`), trois éléments frôlent ou touchent les bordures de leurs cadres :
  1. Dans la boîte `2. Journal l dans L` (`x=266..478`, largeur `212`), le `L` final de `2. Journal l dans L` (`font-size=24`, gras) touche la bordure droite du rectangle (`x=478`).
  2. Dans la boîte `3. DFG G = (N, O)` (`x=504..746`, largeur `242`), l'expression `(A,B)∈O ⇔ fₗ ≥ d` (`Consolas 24`) touche presque les deux bordures latérales.
  3. Dans le sous-panneau `Modèle AND (+)` (`x=20..244`), le cercle de l'activité `F` (`cx=229, r=13`) frôle la bordure droite (`x=244`).
  4. Dans le panneau `2. Loops might not be Loops`, l'activité terminale est regroupée en un nœud `CF`, ce qui condense la séquence terminale `C` puis `F` de la trace `ABDBDCF` exposée chez Weske (`§4.8.5, p. 255`).
- **Où** : `Sources/Memoire/atelier/figures/Fig-4.6.svg` (L36–50, L97–98, L151–152, L174–178).
- **Suggestion** : Élargir légèrement les boîtes `2` et `3` (ou réduire de `1`–`2` caractères le libellé `Journal l ∈ L` / espacer autour de `F`), et optionnellement séparer `C` et `F` en `M5`.

### [Mineur] Constat 2 — Traversée de titres de paquets par des flèches Graphviz dans `Fig-4.2` et `Fig-4.3`
- **Quoi** : Dans les rendus PlantUML/Graphviz inspectés sous Typst (`4,46 po`), des arcs traversent directement les libellés d'en-tête des paquets :
  1. Dans `Fig-4.2.svg`, la flèche `DOL -> INP` coupe le mot `Agent` dans le titre `2. DRD DMN & Agent (§5.2-5.4)`, et la flèche `AGT -> CASE` coupe le mot `Case` dans `3. Garde-fous & Case (§4.9, §8.4)`.
  2. Dans `Fig-4.3.svg`, la flèche `COMP -> OPS` traverse la fin du titre `2. Raffinement Public-to-Private (§6.4)`.
- **Où** : `Sources/Memoire/atelier/figures/Fig-4.2.puml` (`rendus/Fig-4.2.svg`) et `Fig-4.3.puml` (`rendus/Fig-4.3.svg`).
- **Suggestion** : Conserver en `M2` (texte lisible), puis ajuster le routage (`lheight`/`nodesep` ou portage `.svg` natif) lors du polissage `M5`.

### [Mineur] Constat 3 — Simplifications iconographiques `BPMN` / `YAWL` dans `Fig-4.1.svg`
- **Quoi** :
  1. Sur le panneau gauche (`1. Processus BPMN`), l'événement frontière `Cancel` (`×`) est accolé à une tâche multi-instances standard (`Tâche MI`), alors que selon la norme `BPMN` exposée par Weske (`§4.7.2, p. 227`), l'événement frontière `Cancel` s'attache spécifiquement à un sous-processus transactionnel.
  2. Sur le panneau droit (`2. Workflow Net / YAWL`), le sous-schéma `États tâche YAWL (Déf. 4.11–4.12)` enchaîne linéairement cinq boîtes (`enable -> active [boucle add] -> exec -> completed -> exit`), omettant la condition `enabled` et mettant visuellement sur le même plan les transitions Petri (`enable`, `exit`) et les conditions d'état (`active`, `exec`, `completed`), alors que Weske (`§4.5.3, Fig. 4.57–4.59, p. 192–194`) place `active` en parallèle de `enabled -> start -> exec -> complete -> completed`. La prose du chapitre (`ch04 §4.1.2`, L19) demeure toutefois strictement exacte.
- **Où** : `Sources/Memoire/atelier/figures/Fig-4.1.svg` (L56–60, L132–162).
- **Suggestion** : Aligner optionnellement en `M5` l'automate `YAWL` (en ajoutant `enabled`) et le marqueur transactionnel `BPMN` (`double bordure` sur `Tâche MI` ou événement `Error`/`Terminate`).

### [Mineur] Constat 4 — Lisibilité des étiquettes d'arêtes et ratio de `Fig-4.5.png`
- **Quoi** : Dans `Sources/Memoire/atelier/figures/rendus/Fig-4.5.png` (compilé depuis `Fig-4.5.mmd`, `3507×2568`, ratio `1.366`), les boîtes de fond clair (`#F8FAFC`) des étiquettes d'implication (`⟹ (P1∧P2)`, `⟹ (P1∧P3⇒P4)`, `⟹ (M(o)≤1)`) recouvrent visuellement la tige des flèches épaisses `==>`, ne laissant dépasser que la pointe, et `⟹ (M(o)≤1)` se trouve très proche de l'étiquette `Incomparables` (`RS <-.-> LS`). Par ailleurs, `Control Flow Follows Data Flow` se coupe sur deux lignes (`Data` / `Flow`).
- **Où** : `Sources/Memoire/atelier/figures/Fig-4.5.mmd` (`rendus/Fig-4.5.png`).
- **Suggestion** : En `M5`, décaler légèrement le nœud `LS` ou raccourcir les libellés d'arêtes (`⟹`, `P1∧P2`) et optimiser l'emprise horizontale pour se rapprocher de `[1.75 ; 2.15]`.

### [Mineur] Constat 5 — Inversion gauche-droite de `Fig-3.5.svg` et ratios `.puml` sous la cible préférentielle `[1.75 ; 2.15]`
- **Quoi** :
  1. Dans `Fig-3.5.svg`, la contrainte `DAO <.left.> L2BC : Preuve` force Graphviz à placer `Boucle d'incitatifs tokenisés` à gauche et `Persistance hybride` à droite (ordre inverse de `P_PERS -[hidden]right-> P_INC` et du titre de la figure).
  2. Quatre figures `.puml` (`Fig-3.2` : `1.696` ; `Fig-3.4` : `1.646` ; `Fig-4.2` : `1.604` ; `Fig-4.3` : `1.658`) et `Fig-4.5.png` (`1.366`) ont un ratio conforme à la borne contractuelle `[0.85 ; 2.20]` mais inférieur à la plage préférentielle `[1.75 ; 2.15]` de `PROJECT.md`. Toutes les polices SVG respectent néanmoins `≥ 7,5 pt` à `4,46 po` (`7,51 pt` min. sur `Fig-3.4`, `7,71–9,08 pt` sur les autres).
- **Où** : `Fig-3.2.puml`, `Fig-3.4.puml`, `Fig-3.5.puml`, `Fig-4.2.puml`, `Fig-4.3.puml`, `Fig-4.5.mmd`.
- **Suggestion** : Corriger `L2BC <.left.> DAO` (ou `DAO <.right.> L2BC`) dans `Fig-3.5.puml` en `M5` ; conserver les ratios actuels qui respectent `[0.85 ; 2.20]` et `≥ 7,5 pt`.

### [Mineur] Constat 6 — Sur-balisage en backticks dans l'encadré `SQD2` et `Annexe B` (`ch04` L119)
- **Quoi** : À la ligne 119 de `ch04-modelisation.md`, l'intitulé complet entre parenthèses de `SQD2` est entouré de backticks (``> **Synthèse et réponse à `SQD2` (`Modélisation formelle, sémantique ontologique et vérification de Soundness`)**``), de même que ``en `Annexe B` ``. Dans le PDF Typst (`pdf_p67`), Pandoc convertit l'expression française entière en police monospace `Consolas-Bold` surlignée en blanc, rompant l'uniformité avec `ch01 §1.3.3` (où seuls `SQD2` et `Soundness` portent des backticks) et `ch03` (où `Annexe A` et `Annexe C` sont sans backticks).
- **Où** : `Sources/Memoire/atelier/manuscrit/ch04-modelisation.md`, L119.
- **Suggestion** : Retirer les backticks autour du titre français (ne conserver que `` `SQD2` `` et `` `Soundness` ``) et autour d'`Annexe B` lors du lissage `M5`.

### [Mineur] Constat 7 — Précision d'échantillonnage des « neuf familles d'*endpoints* » (`ch03` L49)
- **Quoi** : `ch03 §3.2.2` (L49) énonce « neuf familles d'*endpoints* » puis donne neuf chemins d'exemple entre parenthèses, mais en tire deux de la catégorie 3 (`Memory and Internal Tools` : `/agents/{id}/context` et `/tools/{id}/execute`) en omettant un exemple de la catégorie 4 (`Access Control` : `/permissions`), et simplifie `{agent_id}` / `{tool_id}` en `{id}` par rapport à `Huang §3.10.3` (`p. 86–89`).
- **Où** : `Sources/Memoire/atelier/manuscrit/ch03-architecture.md`, L49.
- **Suggestion** : Remplacer l'un des doublons de catégorie 3 par `/permissions` (ou rétablir `{agent_id}`/`{tool_id}`) en `M5`.

### [Mineur] Constat 8 — Citation manquante de `§4.4.7` pour l'agent `Luna` (`ch03` L101)
- **Quoi** : `ch03 §3.4.2` (L101) associe `Virtuals` (`Luna`, `IAO`, `$VIRTUAL`, *buyback-and-burn*) aux sections `[Huang, 2025, §4.4.5, p. 119 ; Huang, 2025, §4.4.6, p. 119–121 ; Huang, 2025, §4.4.8, p. 121]`, alors que l'exemple spécifique `Luna` et les récompenses d'émission `$VIRTUAL` figurent précisément dans `§4.4.7` (`p. 121`).
- **Où** : `Sources/Memoire/atelier/manuscrit/ch03-architecture.md`, L101.
- **Suggestion** : Ajouter `Huang, 2025, §4.4.7, p. 121` dans le bloc de citations en `M5`.

### [Mineur] Constat 9 — Nuances formelles dans `ch04` (`DFG` `N` et notation `U` de Weske)
- **Quoi** :
  1. En `ch04 §4.5.3` (L115), la formalisation de `DFG` $G = (N, O)$ caractérise les arcs $(A, B) \in O \iff f_l(A, B, l) \ge d$, sans rappeler explicitement que dans la Définition 4.16 (`Weske, 2024, p. 251`), l'ensemble des nœuds $N$ inclut `start`, `end` et les activités satisfaisant ce même seuil (et $O$ inclut les arcs depuis `start` et vers `end`). De même, l'erratum typographique interne de `Weske Table 4.1 p. 250` (`956` imprimé au lieu de `965`) n'est pas mentionné (sans incidence puisque `ch04` ne reprend pas ce tableau chiffré).
  2. En `ch04 §4.2.2` (L41), la formule de la politique `U` ($\forall i,\, i \in \text{matches}(R_k) \iff i \notin \text{matches}(R_l)$ pour $k \ne l$) reproduit fidèlement la notation de `Weske §5.4.1, p. 289` (exacte pour $m=2$ et employée comme raccourci d'unicité dans l'ouvrage).
- **Où** : `Sources/Memoire/atelier/manuscrit/ch04-modelisation.md`, L41 et L115.
- **Suggestion** : Préciser en `M5` que `start, end ∈ N` et que $N$ regroupe les activités reliées au seuil $d$ si le texte détaille $N$.

### [Mineur] Constat 10 — Densité de paragraphes, micro-variations graphiques et `glossaire-sigles.json`
- **Quoi** :
  1. Densité (`PROJECT.md` : `170–230` mots/paragraphe, puces `≤ 5 %`) : `ch03` (`23` paragraphes, moy. `179,5` mots, `0 %` puces) présente `9` paragraphes entre `138` et `167` mots ; `ch04` (`29` paragraphes, moy. `182,7` mots, `0 %` puces) présente `9` paragraphes entre `142` et `159` mots et `1` paragraphe à `248` mots (`§4.1.2`, L15).
  2. Micro-variations graphiques héritées de `M1` : `ch03` (L47, L73) emploie `Enterprise Service Bus (ESB)` (cohérent avec `ch02` L19 et `Vernadat §4.4.2`, face à `Enterprise Services Bus` de `Weske §2.6.3` / `PRD.md` / `glossaire-sigles.json`), et `ch03` L77 / `ch04` L61 emploient `CrewAI` (face à `Crew.ai` en `ch01` L47 et `ch02` L70).
  3. Références abrégées en tableaux : `Tableau 3.1` et `Tableau 3.2` utilisent `(Huang §2.1, §9.1.2)` sans année ni page (accepté par `CA-03` car entre parenthèses, non entre crochets).
  4. `glossaire-sigles.json` : plus de `170` nouveaux termes/sigles introduits dans `ch03`–`ch04` (`YAWL`, `WfMC`, `CPPS`, `RM-ODP`, `TSN`, `FEEL`, `SASM`, `OWL`, `RDF`, `OPC UA`, `RAMI4.0`, `IIRA`, `IAO`, `DAO`, etc.) restent à synchroniser en `M5` conformément à `PLAN.md`.
- **Où** : `ch03-architecture.md`, `ch04-modelisation.md`, `Sources/Memoire/atelier/index/glossaire-sigles.json`.
- **Suggestion** : Harmoniser en `M5` (`W-LISSAGE` / `W-INTEGRATEUR`).

### [Mineur — Surveillance `CA-01`] Constat 11 — Marge réduite sur la pagination Typst cumulée (`67` p. pour `ch01`–`ch04`)
- **Quoi** : La compilation temporaire de `ch01`–`ch04` sous `Sources/gabarit-pdf/gabarit-collection.typ` (`rc=0`) totalise **`67` pages numérotées** (`13` p. `ch01` + `16` p. `ch02` + `17` p. `ch03` + `21` p. `ch04`), soit **`+3` pages** au-dessus des `64` pages indicatives du `PRD.md` (`12 + 16 + 16 + 20`), bien que `ch03` (`4 847` mots) et `ch04` (`5 980` mots) soient déjà dans le bas des fourchettes calibrées (`PROJECT.md`).
- **Où** : Empreinte Typst globale de `ch01`–`ch04` (`CA-01` borne `[105 ; 135]` pages numérotées).
- **Pourquoi** : En extrapolant avec `00-liminaire.md` (`~7` p. arabe), `ch05` (`~17` p.), `ch06` (`~17` p.), `ch07` (`~11` p.), `08-bibliographie` (`~4` p.) et les `4` annexes + intercalaire (`~10` p.), la projection totale atteint **`~133` pages numérotées**, ne laissant qu'environ **`2` pages de marge** sous le plafond bloquant `135`.
- **Suggestion** : En `M3`–`M5`, viser impérativement le **strict bas de fourchette** des cibles calibrées (`ch05` `4 800–4 900` mots, `ch06` `4 800–4 900` mots, `ch07` `3 000–3 100` mots, `biblio` `800–850` mots, `annexe-a..d` `550–580` mots chacune, `liminaire` `2 100–2 200` mots) et contrôler la pagination cumulée à chaque jalon.

---

## 3. Audit formel, scientifique et rédactionnel contre le corpus

| Dimension / Assertion vérifiée (`PLAN.md §5 M2`) | Méthode de vérification indépendante (`corpus-texte/*.jsonl`) | Résultat |
| :--- | :--- | :---: |
| **Conformité structurelle & ancrages (`CA-02`, `CA-04`, `CA-06`)** | `verifie_memoire.py --partiel --units ch01,ch02,ch03,ch04` (`rc=0`) : `4` H2 + `11` H3 (`ch03`), `5` H2 + `14` H3 (`ch04`), `378/378` ancrages `PRD` couverts sur `ch01`–`ch04`, réponses explicites à `SQD1` (`ch03` L105) et `SQD2` (`ch04` L119). | **PASS** |
| **Qualité `fr-CA`, `$` monétaires, guillemets, citations (`CA-03`, `CA-07`, `CA-08`)** | Sonde Python sur `ch03`–`ch04` : `0` point-virgule ou deux-points sans espace, `0` guillemet anglais en prose (`« ... »` conformes), `0` point avant `[...]`, `0` `$` non échappé (`100 millions de dollars`, `950 millions de dollars`, `` `$VIRTUAL` ``, `` `$GOAT` `` protégés), `431/431` citations valides, `0` collision 13-gramme, `0 %` puces. | **PASS** |
| **`ch03` : `Federated vs Integrated`, `Build/Runtime`, `Case Handling`, `SE` × `BPM` × `MAS`** | Recollation sur `weske.jsonl` (`§2.3.3`, `§3.5`, `§3.8`, `§8.1.1`, `§8.4`, `§8.4.2`, `§9.1–9.3.5` incl. corridor `QuoteIssueTime` `[84,6 % ; 93,6 %]` p. 430–431), `vernadat.jsonl` (`§2.5.1–2.5.3`, `§3.1.2`, `§3.1.4`, `§3.2`, `§5.2`), `huang.jsonl` (`Preface`, `§2.1`, `§3.5–3.6`, `§5.5`). | **PASS** |
| **`ch03` : `Seven-Layer` × `WfMC` × `SOA`, `ISA-95` × `CPS` × robotique, `4C`, `CDE` vs `L1/L2`, incitatifs** | Recollation sur `weske.jsonl` (`§3.7.4`, `§5.1`, `§6.5`, `§8.1.2–8.3.1`), `vernadat.jsonl` (`§2.2.3–2.2.5`, `§2.3.2`, `§4.1–4.6`, `§6.1`, `§6.4.3`, `§7.5–7.9`, `§8.2.4`), `huang.jsonl` (`§3.2`, `§3.3.2–3.3.3`, `§3.10.1–3.10.6` p. 84–90, `§4.2–4.8` p. 109–130, `§9.1.2`, `§11.1–11.2`). | **PASS** *(hors Constats mineurs 7–8)* |
| **`ch04` : `Control Flow Patterns`, `Petri Nets`, `CPN`, `WF-Nets`, `EPC`, `YAWL`, `DPE`, `BPMN`** | Recollation mot à mot sur `weske.jsonl` (`§4.1–4.7.4`, `p. 130–242`) et `vernadat.jsonl` (`§4.4.1 p. 116` citation exacte 17 mots, `ISO/IEC 19510:2013`) : formules événementielles, $N=(P,T,F)$, nonuplet `CPN` $(\Sigma,P,T,A,N,C,G,E,I)$ (`p. 161`), `EPC` $A=(E,F,V,m,C)$ (`p. 166`), `WF-Net` (`p. 175`), `YAWL` $(C,i,o,T,F,\text{split},\text{join},\text{rem},\text{nofi})$ (`p. 187`, `§4.5.3` `p. 192–197`). | **PASS** |
| **`ch04` : `Data Object Lifecycles`, `DMN` (`DRD`, `Hit Policies`), `Declare`, `Case Handling`** | Recollation sur `weske.jsonl` (`Preface p. IX–X`, `§3.6.1`, `§4.9.1–4.9.2` + `§4 p. 265` `Declare`/`DecSerFlow`, `§5.1.1–5.4.2`, `§8.4.1–8.4.2`) et `huang.jsonl` (`§1.3.2–1.3.3`, `§5.1.1`, `§5.1.6`) : 7 règles déclaratives, `DRD` 4 nœuds / 3 liens, `Single` (`U,A,P,F`) et `Multi-Hit` (`O,R,C+/< / >/#`) réductibles à `U`. | **PASS** |
| **`ch04` : `Process Choreographies`, `Compatibility`, `Public-to-Private`, `Service Interaction`, `Let's Dance`, `MDI`/`SDI` & `Representation Drift`** | Recollation sur `weske.jsonl` (`§6.1–6.7`, `§8.3.2–8.3.4` : `Workflow Module` Martens `p. 308`, `Loop`/`Detour`/`Concur` + *branching bisimulation* `p. 316`, 12 motifs, 4 relations `Let's Dance` `p. 328`, `enforceability` `p. 335`), `vernadat.jsonl` (`§5.1–5.6` dont citation exacte `p. 160` et $SA=\{\mathcal{M}(\mathcal{E},\mathcal{P}(\mathcal{O})),\mathcal{A}\}$ `p. 162`, `§7.6.6`, `§8.1.1–8.1.3`) et `huang.jsonl` (`§3.2.1–3.2.3`, `§3.3.4`, `§11.4.1–11.4.6`, `§12.2.3` `p. 380–381`). | **PASS** |
| **`ch04` : Hiérarchie `Soundness`, conflits `MAS`, `DFGs` et contre-exemples `§4.8.5`** | Recollation sur `weske.jsonl` (`§7.1–7.7` `p. 344–382`, `§4.8.1–4.8.5` `p. 243–255`) et `huang.jsonl` (`§3.4.1–3.4.3`) : `P1`–`P4`, Théorème `7.1` (`PN'`), `Free Choice Nets`, Lemmes `7.1`–`7.3` et treillis complet (`Decision ⟹ Classical ⟹ Weak ⟹ Lazy`, `Classical ⟹ Relaxed`, incomparabilités exactes), `f_d`, `f_l`, `f_{al}`, $G=(N,O)$, `→` vs `>_L`, `Paths might not be Executions` et `Loops might not be Loops`. | **PASS** *(hors Constat mineur 9)* |
| **Figures `Fig-3.1`..`Fig-4.6` (`CA-05`)** | Vérification géométrique (`11/11` ok, `≥ 7,51 pt` à `4,46 po`), `11/11` légendes identiques à `title_prd`, appels strictement antérieurs aux insertions, et inspection visuelle des `11` figures rendues en PDF Typst (`180 DPI`). | **PASS** *(hors Constats mineurs 1–5)* |

---

## 4. Challenge adversarial et surveillance pour `M3`–`M6`

1. **Pression critique sur le plafond `CA-01` (`135` pages numérotées)** — *Attaque* : `ch01`–`ch04` totalisent `19 418` mots et `67` pages Typst (`~290` mots/page avec `18` figures et `5` tableaux), soit `+3` pages au-dessus du PRD (`64` p.) malgré des chapitres `ch03` (`4 847`) et `ch04` (`5 980`) proches de leurs bornes inférieures. Une simple dérive moyenne dans `M3`–`M5` ferait dépasser `135` pages numérotées en `M6`. *Mitigation* : contraindre impérativement `ch05`, `ch06`, `ch07`, `biblio`, `annexe-a..d` et `liminaire` au bas de leurs fourchettes calibrées (`PROJECT.md`) et recompiler l'empreinte cumulée à la fin de `M3`, `M4` et `M5`.
2. **Correction mathématique du treillis `Soundness` et du contre-exemple `DFG`** — *Attaque* : vérifier si l'équivalence de `Weak Soundness` $\implies$ `Lazy Soundness` et l'incomparabilité avec `Relaxed Soundness` tiennent sans exception, et si `Fig-4.5` ou `Fig-4.6` inversent un sens d'implication. *Évaluation* : sous `P1` et `P2`, tout marquage atteignable mène à `[o]` (donc $M'(o)=1$) et aucun marquage atteignable avec $M(o) \ge 1$ ne peut dépasser `[o]` (donc $M(o) \le 1$), validant `Weak ⟹ Lazy` ; à l'inverse, un réseau *relaxed sound* peut contenir un *deadlock* (non `Lazy`) tandis qu'un réseau *lazy sound* peut contenir une transition morte (non `Relaxed`). Les flèches de `Fig-4.5` et les deux contre-exemples de `Fig-4.6` sont mathématiquement exacts (seul le rendu visuel sur bordures/étiquettes appelle un polissage `M5`).
3. **Zones non encore testées** : Interaction avec les chapitres `M3`–`M4` (et concordance future `ch03 ↔ Annexe A`, `ch04 ↔ Annexe B`, `ch03/ch04 ↔ Annexe C`), synchronisation finale de `glossaire-sigles.json`, génération de `00-liminaire.md` et recollation aveugle `CA-09`.

---

## 5. Vérification Itération 2 (contrôle `W-FIG-4-FIX`)

**Verdict Itération 2** : **`APPROVE`**  
**Date** : 2026-11-30  
**Périmètre vérifié** : Contrôle primaire complet des livrables `M2` après les corrections iconographiques `W-FIG-4-FIX` (`Fig-4.2.svg`, `Fig-4.3.svg`, `Fig-4.5.png`, `Fig-4.6.svg`).

### 5.1 Vérification primaire indépendante (Itération 2)

Toutes les commandes officielles ont été réexécutées indépendamment depuis `c:\Github\Agentique` après les modifications de `W-FIG-4-FIX` :

1. `python -B Sources/Memoire/atelier/outils/compile_figures.py --units ch03,ch04 --strict --check-only` → **`exit 0`** (`attendues=11, sources=11, compilées=0, copiées_svg=0, cache=0, ok=11, manquantes=0, échecs=0`).
2. `python -B Sources/Memoire/atelier/outils/lot_integrateur.py --status` → **`exit 0`** (`applied=4/13, missing=9, drifted=0, mots=19418` : `ch03 = 4 847` mots, `ch04 = 5 980` mots).
3. `python -B Sources/Memoire/atelier/outils/verifie_memoire.py --partiel --units ch01,ch02,ch03,ch04` → **`exit 0`** (`PASS`, `unités=4`, `431` citations valides, `0` source externe, `378/378` ancrages `PRD`, `18` figures valides/appelées/liées, `0` collision 13-gramme, ratios puces `<= 0.25`, isolation Git intacte).
4. `python -B -m pytest -p no:cacheprovider Sources/Memoire/atelier/outils/test_outillage.py -q` → **`exit 0`** (`37 passed in 6.34s`).
5. `python -B -m pytest -p no:cacheprovider Sources/gabarit-pdf/test_gabarit_pdf.py -q` → **`exit 0`** (`19 passed in 11.88s`).
6. `git status --porcelain Compendium Tomes Sources Sources/Memoire/PRD.md Sources/Memoire/PLAN.md` et `git ls-files -- Sources/Memoire/atelier/corpus-pdf Sources/Memoire/atelier/corpus-texte Sources/Memoire/atelier/build` → **`exit 0`**, sorties strictement vides.

### 5.2 Contrôle visuel Typst (`width: 4.46in`, `pymupdf 220 DPI`) des figures `W-FIG-4-FIX`

| Figure | Dimensions & ratio (`rapport-figures.json`) | Police min. à `4,46 po` | Critères vérifiés sur rendu Typst `220 DPI` | Statut |
| :--- | :---: | :---: | :--- | :---: |
| `Fig-4.2.svg` | `1376.0 × 892.0` (`1.543`) | `7,93 pt` | Titres `1.` / `2.` / `3.` déplacés en colonne gauche ; zéro traversée de titre (`"Agent"`, `"Case"`) par les flèches inter-paquets. *(Observation mineure : tige très courte sur `DOL -> IOS` due à `nodesep 12`, direction parfaitement lisible.)* | **RÉSOLU** |
| `Fig-4.3.svg` | `1381.0 × 704.0` (`1.962`) | `7,91 pt` | Titres `1.` / `2.` en colonne gauche ; `COMP -> OPS` descend droit au centre sans traverser `"Public-to-Private"`. *(Observation mineure : tiges courtes sur `PUB -> OPS` et `OPS -> PRIV`, direction parfaitement lisible.)* | **RÉSOLU** |
| `Fig-4.5.png` | `4080.0 × 2718.0` (`1.501`) | `~7,56 pt` *(visuellement net)* | `DS ==> CS` direct sans boucle sous `DS` ; lien pointillé `"Incomparables"` nettement visible entre `RS` et `LS` (et entre `WS` et `RS`) ; toutes pointes dégagées ; `"Control Flow Follows Data Flow"` sur une ligne ; treillis `Soundness` rigoureusement lisible et exact. | **RÉSOLU** |
| `Fig-4.6.svg` | `1000.0 × 570.0` (`1.754`) | `7,71 pt` | Source et rendu identiques (`SHA-256 = 775965f9...`) ; marges nettes dans les boîtes `1`–`4` (`2. Journal l dans L` et `(A,B)∈O ⇔ fₗ ≥ d` ne touchent plus les bordures) ; cercle `F` (`cx=219, r=14`) dégagé à `11 px` de la bordure droite dans `Modèle AND (+)`. | **RÉSOLU** |

### 5.3 Bilan consolidé des constats (`Itération 1 → Itération 2`)

- **Constats visuels résolus à l'Itération 2** :
  - **Constat 1 (points 1–3)** : collisions et frôlements de bordures sur `Fig-4.6.svg` — **RÉSOLU**. *(Le point 4, regroupement optionnel `CF` vs `C`/`F` dans `2. Loops might not be Loops`, demeure consigné pour suivi `M5`.)*
  - **Constat 2** : traversées de titres de paquets sur `Fig-4.2.svg` et `Fig-4.3.svg` — **RÉSOLU**.
  - **Constat 4** : lisibilité des étiquettes, lien `Incomparables`, flèche `DS ==> CS` et césure sur `Fig-4.5.png` — **RÉSOLU**.
- **Constats éditoriaux et de polissage mineurs maintenus pour suivi `M5` (non bloquants)** :
  - **Constat 1 (point 4, optionnel)** : séparation éventuelle `C` puis `F` dans `Fig-4.6.svg`.
  - **Constat 3** : simplifications iconographiques `BPMN`/`YAWL` dans `Fig-4.1.svg`.
  - **Constat 5** : inversion gauche-droite `Fig-3.5.svg` (`DAO <.left.> L2BC`) et ratios `.puml` / `Fig-4.5.png` (`1.501`–`1.696`, conformes à `[0.85 ; 2.20]` mais sous la plage préférentielle `[1.75 ; 2.15]`).
  - **Constat 6** : sur-balisage en backticks dans l'encadré `SQD2` et `Annexe B` (`ch04` L119).
  - **Constat 7** : précision d'échantillonnage des « neuf familles d'*endpoints* » (`ch03` L49).
  - **Constat 8** : citation `Huang, 2025, §4.4.7, p. 121` pour `Luna` (`ch03` L101).
  - **Constat 9** : nuances formelles `DFG` (`start, end ∈ N`) et notation `U` (`ch04` L41, L115).
  - **Constat 10** : densité de paragraphes (`170–230` mots), micro-variations graphiques (`ESB`, `CrewAI`) et synchronisation de `glossaire-sigles.json`.
  - **Constat 11 (Surveillance `CA-01`)** : marge réduite sur le plafond de `135` pages numérotées (`67` p. cumulées pour `ch01`–`ch04`).

**Conclusion Itération 2** : Aucun défaut critique ni majeur ; les trois constats visuels ciblés par `W-FIG-4-FIX` (Constats 1, 2 et 4) sont **résolus** et vérifiés sur rendu Typst `4,46 po` (`220 DPI`). Le jalon **`M2` reçoit le verdict final `APPROVE`**.
