# Revue contradictoire du Jalon M1 (`ch01`, `ch02` et `Fig-1.1` à `Fig-2.4`)

**Verdict** : **`APPROVE`**  
**Évaluation globale du risque** : **FAIBLE (`LOW`)**  
**Rédacteur de la revue** : `Reviewer M1` (`teamwork_reviewer`, rôles `reviewer` et `critic`)  
**Date** : 2026-11-30  

---

## 1. Résumé de la revue et vérification primaire indépendante

L'audit indépendant des livrables du jalon `M1` — `Sources/Memoire/atelier/manuscrit/ch01-introduction.md`, `Sources/Memoire/atelier/manuscrit/ch02-etat-de-lart.md`, les sept figures `Fig-1.1` à `Fig-2.4` (sources et rendus) ainsi que les quatre rapports de passation des travailleurs (`W-CH01`, `W-CH02`, `W-FIG-12`, `W-INTEGRATEUR`) — conclut à une **conformité complète** aux critères `CA-01` à `CA-08`, `CA-10` et `CA-12`, sans violation d'intégrité ni défaut critique ou majeur. Quatre constats mineurs de polissage typographique, terminologique et iconographique sont consignés pour traitement lors du lissage `M5` ou d'une retouche ciblée non bloquante.

### Résultats des commandes officielles (exécutées indépendamment)

1. `python -B Sources/Memoire/atelier/outils/compile_figures.py --units ch01,ch02 --strict --check-only` → **`exit 0`** (`attendues=7, sources=7, ok=7, manquantes=0, échecs=0`).
2. `python -B Sources/Memoire/atelier/outils/lot_integrateur.py --status` → **`exit 0`** (`applied=2/13`, `drifted=0`, `ch01 = 3 696 mots`, `ch02 = 4 895 mots`, `total = 8 591 mots`).
3. `python -B Sources/Memoire/atelier/outils/verifie_memoire.py --partiel --units ch01,ch02` → **`exit 0`** (`PASS`, `190` citations valides, `0` source externe, `170/170` ancrages `PRD`, `7` figures valides/appelées/liées, `0` collision verbatim 13-gramme, isolation Git intacte).
4. Isolation Git vérifiée : `git status --porcelain Compendium Tomes Sources Sources/Memoire/PRD.md` et `git ls-files -- Sources/Memoire/atelier/corpus-pdf Sources/Memoire/atelier/corpus-texte Sources/Memoire/atelier/build` retournent une sortie strictement vide.

---

## 2. Constats détaillés (y compris mineurs)

### [Mineur] Constat 1 — Espacement typographique devant le point-virgule (`;`) dans `ch02`
- **Quoi** : Trois occurrences de point-virgule collé sans espace insécable préalable, contrairement aux conventions typographiques du français canadien et au reste des deux chapitres (` ; `).
- **Où** : `Sources/Memoire/atelier/manuscrit/ch02-etat-de-lart.md`, ligne 15 (`base unique; toutefois`), ligne 19 (`*task mining*; Weske`) et ligne 84 (`conception; ils`).
- **Pourquoi** : Incohérence typographique locale à corriger lors du lissage `M5` (`W-LISSAGE`).
- **Suggestion** : Insérer une espace avant `;` aux trois emplacements via un lot de révision `M5`.

### [Mineur] Constat 2 — Micro-variations graphiques et normalisation des titres
- **Quoi** :
  1. `ch02` ligne 19 emploie `Enterprise Service Bus` (singulier, conforme à `Weske, 2024, Fig. 2.27, p. 67`), alors que `PRD.md`, `Weske §2.6.3` et `glossaire-sigles.json` écrivent `Enterprise Services Bus`.
  2. `ch01` ligne 47 et `ch02` ligne 70 écrivent `Crew.ai` (`Huang §2.3.2, p. 43`), tandis que `ch02` ligne 74 écrit `CrewAI` (`Huang §3.2.6, p. 60`), reproduisant la variation présente dans l'ouvrage source.
  3. `ch01` ligne 73 formule `` `Directly Follows Graphs` (`DFGs`) `` dans l'encadré `SQD2` (contre `` `Directly Follows Graphs (DFGs)` `` dans `PRD.md`).
  4. Les titres `H2`/`H3` de `ch01` et `ch02` suivent la forme normalisée sans backticks ni italiques de `manifest.json` (`h2_heading`/`h3_heading`) plutôt que `h2_heading_prd`/`h3_heading_prd`.
- **Où** : `ch01-introduction.md` (L5–77) et `ch02-etat-de-lart.md` (L5–95).
- **Suggestion** : Conserver la normalisation `manifest.json` des titres (requise par `gabarit-collection.typ`) et harmoniser éventuellement `Enterprise Services Bus` / `CrewAI` au jalon `M5`.

### [Mineur] Constat 3 — Synchronisation différée de `glossaire-sigles.json`
- **Quoi** : Plusieurs sigles et termes techniques balisés en code inline dans `ch01` et `ch02` (`AAS`, `ACID`, `BPEL`, `BPMS`, `CRM`, `DBMS`, `GDPR`, `GPU`, `HIPAA`, `IaaS`, `KPIs`, `MDA`, `MOF`, `MOM`, `OCR`, `OPC UA`, `RAG`, `RAMI4.0`, `SCADA`, `SCM`, `SLAs`, `TFP`, `TPU`, `XML`, etc.) ne figurent pas encore dans `Sources/Memoire/atelier/index/glossaire-sigles.json`.
- **Où** : `Sources/Memoire/atelier/index/glossaire-sigles.json` par rapport à `ch01-introduction.md` et `ch02-etat-de-lart.md`.
- **Pourquoi** : `PLAN.md §5 M5` confie explicitement à `W-INTEGRATEUR` / `W-LIMINAIRE` la synchronisation du glossaire sur le manuscrit stabilisé ; il convient néanmoins de consigner l'écart dès `M1` pour éviter tout oubli.
- **Suggestion** : Intégrer ces entrées et mettre à jour le champ `chapters` de `glossaire-sigles.json` au jalon `M5`.

### [Mineur] Constat 4 — Polissage visuel mineur de `Fig-1.3` et `Fig-2.1`
- **Quoi** :
  1. Dans `Sources/Memoire/atelier/figures/rendus/Fig-1.3.svg` (compilé depuis `Fig-1.3.puml`), le moteur Graphviz place les quatre verrous dans l'ordre gauche-droite `V4 | V3 | V2 | V1` alors que la prose énumère `V1 → V4`. De plus, le ratio `1.416` (`991×700`) respecte la borne contractuelle `[0.85 ; 2.20]` et préserve une police de `9,07 pt`, tout en se situant sous la plage préférentielle `[1.75 ; 2.15]` de `PROJECT.md`.
  2. Dans `Sources/Memoire/atelier/figures/Fig-2.1.svg`, la vignette `1. Point-to-Point` écrit `½N(N-1) liants` (préférer `liaisons` ou `interfaces`), et les boîtes `Configuration` et `Evaluation` sont coupées par trait d'union (`Configu-ration`, `Evalua-tion`).
- **Où** : `Fig-1.3.puml` / `rendus/Fig-1.3.svg` et `Fig-2.1.svg`.
- **Suggestion** : Laisser tel quel pour ne pas retarder `M2` (la lisibilité et la conformité géométrique sont acquises) ; polir optionnellement avant `M6`.

---

## 3. Vérification des critères et assertions contre le corpus

| Critère / Assertion | Méthode de vérification indépendante | Résultat |
| :--- | :--- | :---: |
| **Calibration `CA-01` (mots & pagination Typst)** | `count_prose_words()` = `3 696` (`ch01` ∈ `[3 650 ; 3 850]`) et `4 895` (`ch02` ∈ `[4 850 ; 5 100]`). Compilation Typst temporaire de `ch01+ch02` sous `gabarit-collection.typ` (`rc=0`) : **`11` p. (`ch01`) + `18` p. (`ch02`) = `29` p.** (cible indicative `PRD` : `12 + 16 = 28` p.). | **PASS** |
| **Complétude `H1`/`H2`/`H3` & ancrages `H2` + `H3` (`CA-02`, `CA-04`)** | Sonde Python sur toutes les sous-sections : `100 %` des `3+4` H2 (`170/170`) et `100 %` des `8+12` H3 (`56/56` en `ch01`, `114/114` en `ch02`) couvrent intégralement leurs ancrages `PRD`. | **PASS** |
| **Présence `PC`, `SQD1`–`SQD3` (`CA-06`)** | Lecture directe de `ch01 §1.3.3` (L69–75) comparée à `PRD.md` (L40–43) : formulation fidèle et renvois exacts vers Ch. 2–7 et Annexes A–D. | **PASS** |
| **Densité académique, puces, anglicismes, `$` et ponctuation** | `ch01` : `18` paragraphes (`124–208` mots, moy. `175,3`) ; `ch02` : `26` paragraphes (`81–219` mots, moy. `173,9`) ; puces `0,0 %` ; `0` anglicisme syntaxique détecté ; `0` point avant `[...]` ; `$GOAT` en code inline rendu littéralement (`$GOAT`) en PDF Typst. | **PASS** |
| **Figures `Fig-1.1`..`Fig-2.4` (`CA-05`)** | Conversion Typst (`width: 4.46in`) + `pymupdf` (`200 DPI`) et inspection visuelle des `7` PNG : zéro chevauchement, zéro texte coupé, appels strictement antérieurs aux insertions, légendes alignées sur `PRD.md`. | **PASS** |
| **Loi d'échelle *test-time compute* (`OpenAI o3`, `DeepSeek R1`)** | Recollation sur `huang.jsonl` (`Preface p. xi`, `§1.4 p. 14–15`, `§4.1.3 p. 106–107`) : rendement décroissant pré-entraînement, levier *process-based reward*, données synthétiques, `MoE` + attention latente multi-têtes + auto-renforcement sans critique externe. | **PASS** |
| **Topologies `EAI`, `WfMS`, `RPA`, `SOA`/`ESB`** | Recollation sur `weske.jsonl` (`§2.1–§2.6`, `p. 26–68`) : $\frac{1}{2}N(N-1)$ vs $N$ interfaces (`p. 34, 36`), logique enfouie (`p. 38`), *robotic task automation* (`p. 57–60`), Burbeck (`p. 61`), `8` rôles (`p. 16`), `8` patrons d'allocation (`p. 109–111`). | **PASS** |
| **`Integration vs Interoperability`, `EIF`/`FEI`, `ISA-95`, `4C`, `IaaS`** | Recollation sur `vernadat.jsonl` (`§1.4`, `§1.5 p. 13`, `§2.2.3–2.2.5 p. 22–28`, `§2.3.2 p. 35–36`, `§3.1.1–3.1.4 p. 83–88`, `§3.3.1 p. 91–94`, `§7.2–7.4 p. 206–217`, `§8.2.2 p. 308–311`) : `n(n-1)/2` vs `(n-1)`, `EN ISO 11354`, `7` familles / `18` sous-catégories, erratum `BSI`/`BIS` corrigé, `IaaS` = *Interoperability-as-a-Service* clarifié. | **PASS** |
| **`Seven-Layer` (`§2.1`), `Digital Workers` (`§8.3.1`), `Weske §7.4.1`** | Recollation sur `huang.jsonl` (`p. 24–33`, `§9.1.2 p. 281–283`, `§8.3.1 p. 260–263`) et `weske.jsonl` (`p. 350–352`) : nomenclature exacte des 7 couches avec mention du glissement p. 24, distinction fidèle `Digital Workers` bancaires bout-en-bout vs `AI Agents` étroits (sans contradiction avec `Fig-2.3`), *deadlock*/*livelock*/jetons résiduels en `Weske §7.4.1` sans anticipation de `§7.4.2`. | **PASS** |
| **Citations guillemetées courtes (`CA-08`)** | Vérification mot à mot sur `weske.jsonl` (`p. 6`, `24` mots) et `vernadat.jsonl` (`p. 83`, `24` mots, élision `[...]` exacte) : `100 %` conformes, `0` collision verbatim. | **PASS** |

---

## 4. Challenge adversarial et surveillance pour `M2`–`M6`

1. **Hypothèse de pagination globale (`CA-01`)** — *Attaque* : `Ch01 + Ch02` occupe `29` pages (`~296` mots/page avec `7` figures et `2` tableaux). Extrapolée à la cible calibrée de `~36 000` mots de corps (`PROJECT.md`) + `~7` pages pour `00-liminaire.md` (numéroté en arabe par `gabarit-collection.typ`), l'empreinte projetée atteint **`~129` pages numérotées** (dans `[105 ; 135]`, mais à seulement `~6` pages du plafond `135`). *Mitigation* : maintenir strictement les chapitres `M2`–`M4` dans le bas/milieu de leurs fourchettes calibrées (`PROJECT.md`) et mesurer l'empreinte Typst cumulée à chaque jalon.
2. **Cohérence de `Fig-2.3` (`Digital Workers → AI Agents → MAS`) face à `Huang §8.3.1`** — *Attaque* : `Huang §8.3.1` (`p. 260`) présente les `Digital Workers` bancaires comme une évolution *plus sophistiquée* que les `AI Agents` traditionnels, alors que le `PRD` (`p. 23`) ordonne `Digital Workers → AI Agents → MAS`. *Évaluation* : `ch02 §2.3.2` et `§2.4.1` résolvent explicitement cette tension avec nuance, et `Fig-2.3.svg` étiquette `Digital Workers` par `"Bout-en-bout"` plutôt que `"déterministes"`, évitant toute erreur factuelle. *Risque résiduel* : **FAIBLE**.
3. **Zones non testées** : Interaction avec les chapitres `M2`–`M4` (non encore rédigés) et rendu final de la TDM (`10` pages romaines) sous `Compendium/Memoire.pdf`.
