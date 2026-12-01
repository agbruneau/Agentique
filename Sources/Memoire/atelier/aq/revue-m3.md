# Revue contradictoire du Jalon M3 (`ch05`, `ch06` et `Fig-5.1` à `Fig-6.4`)

**Verdict (Itération 4 — clôture M3)** : **`APPROVE`** *(correctif `Fig-6.1.mmd` → `Fig-6.1.png` validé : les 5 flèches et leurs 5 pointes sont intégralement visibles sans masquage ni chevauchement, `Rétroaction §9.3.5` sur 1 ligne, en-tête `Grilles de maturité (§3.3.2–3.3.3)` et `padding: 8` propres, `7,72 pt` sans-serif à `308,28 pt`, `ratio = 2,062`, `numbered = 98` préservé, `0` régression ; Itération 3 antérieure : `REQUEST_CHANGES`)*  
**Évaluation globale du risque** : **FAIBLE (`LOW`)** *(tous les constats bloquants d'Itération 3 sont résolus ; reliquats mineurs déjà planifiés pour le lissage `M5`/`M6`)*  
**Rédacteur de la revue** : `Reviewer M3` (`teamwork_reviewer`, rôles `reviewer` et `critic` — Itérations 1, 2, 3 et 4)  
**Date** : 2026-12-01

---

## 1. Résumé de la revue et vérification primaire indépendante

L'audit contradictoire et indépendant des livrables du jalon `M3` — `Sources/Memoire/atelier/manuscrit/ch05-securite-gouvernance.md`, `Sources/Memoire/atelier/manuscrit/ch06-evaluation-cas.md`, les huit figures `Fig-5.1` à `Fig-6.4` (sources `.svg`/`.puml`/`.mmd` et rendus sous `Sources/Memoire/atelier/figures/rendus/`) ainsi que `sub_orch_m3_worker_integrateur2/handoff.md` — conclut à une **conformité complète** aux critères `CA-01` à `CA-08`, `CA-10` et `CA-12`, à la couverture intégrale des deux volets de `SQD3`, à une **très haute fidélité factuelle, métrique et normative** envers le corpus tripartite (`Weske, 2024` ; `Vernadat et al., 2025` ; `Huang, 2025`), et à **l'absence totale de violation d'intégrité**. Tous les constats mineurs (terminologie, précision de plages de citation, typographie iconographique, densité et harmonisation `M5`) sont consignés exhaustivement ci-dessous sans omission.

### Résultats des commandes officielles (exécutées indépendamment depuis `c:\Github\Agentique`)

1. `python -B Sources/Memoire/atelier/outils/compile_figures.py --units ch05,ch06 --strict --check-only` → **`exit 0`** (`attendues=8, sources=8, compilées=0, copiées_svg=0, cache=0, ok=8, manquantes=0, échecs=0`, `Sources/Memoire/atelier/aq/rapport-figures.json`).
2. `python -B Sources/Memoire/atelier/outils/lot_integrateur.py --status` → **`exit 0`** (`applied=6/13, missing=7, drifted=0, mots=29038` : `ch05 = 4 813` mots, `ch06 = 4 807` mots).
3. `python -B Sources/Memoire/atelier/outils/verifie_memoire.py --partiel --units ch01,ch02,ch03,ch04,ch05,ch06` → **`exit 0`** (`PASS`, `unités=6`, `642` citations valides, `0` source externe, `556/556` ancrages `PRD` couverts, `26` figures valides/appelées/liées, `0` collision 13-gramme verbatim, ratios puces `<= 0.25`, isolation Git intacte).
4. `python -B -m pytest -p no:cacheprovider Sources/Memoire/atelier/outils/test_outillage.py -q` → **`exit 0`** (`37 passed in 5.99s`).
5. `python -B -m pytest -p no:cacheprovider Sources/gabarit-pdf/test_gabarit_pdf.py -q` → **`exit 0`** (`19 passed in 11.27s`).
6. Contrôle Git (`git status --porcelain Compendium Tomes Sources Sources/Memoire/PRD.md Sources/Memoire/PLAN.md` et `git ls-files -- Sources/Memoire/atelier/corpus-pdf Sources/Memoire/atelier/corpus-texte Sources/Memoire/atelier/build`) → **`exit 0`**, sorties strictement vides.
7. Compilation Typst indépendante en répertoire temporaire (`ch01`–`ch06` combinés et pages de figures `ch05`–`ch06` à `220 DPI`) → **`total=108` p., `numbered=98` p.** (`ch05 = 16` p. `[68–83]`, `ch06 = 15` p. `[84–98]`), conforme aux mesures du handoff d'intégration.

---

## 2. Constats détaillés (exhaustifs — critiques, majeurs et mineurs)

*Aucun constat critique ni majeur bloquant. Dix constats mineurs et un point de vigilance `CA-01` sont rapportés ci-après pour polissage en `M5` (ou retouche ciblée optionnelle).*

### [Mineur] Constat 1 — Dénomination inexacte du rôle `*Process Responsible*` au lieu de `Process Owner` (`ch06` L13)
- **Quoi** : `ch06 §6.1.1` (L13) énumère les huit rôles de `Weske, 2024, §1.2, p. 16` en écrivant `*Process Responsible*`. Or, dans `weske.jsonl` (`p. 16`), le sixième rôle est explicitement intitulé **`Process Owner`** (et le terme `Process Responsible` n'apparaît nulle part dans les trois ouvrages du corpus).
- **Où** : `Sources/Memoire/atelier/manuscrit/ch06-evaluation-cas.md`, L13.
- **Suggestion** : Remplacer `*Process Responsible*` par `*Process Owner*` lors du lissage `M5` (avant le tirage `CA-09`).

### [Mineur] Constat 2 — Attribution imprécise de la « couche dédiée de médiation sémantique » à `Vernadat §6.2` (`ch06` L39)
- **Quoi** : `ch06 §6.2.1` (L39) indique que le couplage `SAP`–`Oracle ERP Cloud` via `MuleSoft` (`Vernadat et al., 2025, §6.2, p. 177–180`) s'accompagne « d'une couche dédiée de médiation sémantique [Vernadat et al., 2025, §6.2, p. 177–180] ». En réalité, `§6.2` couvre le médiateur `MuleSoft`, les `RESTful APIs`, les connecteurs sur mesure, le *Data Mapping and Transformation* (`ETL` hybride temps réel / *batch*) et la réingénierie `BPR` (`order-to-cash`, `procure-to-pay`), alors que la médiation sémantique par ontologies `RDF`/`OWL` et médiateur dédié est exposée aux sections `§6.3` (`p. 180–190`) et `§6.5` (`p. 198–202`).
- **Où** : `Sources/Memoire/atelier/manuscrit/ch06-evaluation-cas.md`, L39.
- **Suggestion** : Qualifier `§6.2` de « cartographie et transformation de données (`ETL` hybride temps réel et *batch*) » (ou renvoyer à `§6.3`/`§6.5` pour la médiation sémantique) en `M5`.

### [Mineur] Constat 3 — Regroupement d'attributs entre modèles `Unitree` `B2`/`B2-W` et `H1`/`G1` (`ch06` L55)
- **Quoi** : `ch06 §6.2.3` (L55) écrit « `B2` et `B2-W` atteignant `6 m/s` et `40 kg` de charge utile » ainsi que « ses humanoïdes `H1` et `G1` (`23` à `43` degrés de liberté pilotés sous le modèle unifié `UnifoLM`) ». Dans `Huang, 2025, §11.7.3, p. 354–355`, `6 m/s` caractérise `B2` tandis que la variante roues-jambes `B2-W` (`B2W`) atteint jusqu'à `30 mph` et `40 kg` de charge utile ; de même, les `23–43` actionneurs (`joint motors`) et `UnifoLM` sont explicitement décrits pour `G1` (`p. 355`), non pour `H1`.
- **Où** : `Sources/Memoire/atelier/manuscrit/ch06-evaluation-cas.md`, L55.
- **Suggestion** : Dissocier explicitement `B2` (`6 m/s`) / `B2-W` (`30 mph`, `40 kg`) et rattacher `(23–43 degrés de liberté, UnifoLM)` à `G1` en `M5`.

### [Mineur] Constat 4 — Nuance sur les « douze référentiels nationaux (`GIFs`) » (`ch06` L81)
- **Quoi** : `ch06 §6.3.3` (L81) juxtapose « le cadre `EIF`, douze référentiels nationaux (`GIFs`) » en citant `Vernadat et al., 2025, §7.10.5, p. 290–293`. La `Table 7.10` (`p. 292–293`) recense effectivement `12` entrées au total, mais l'une d'elles est l'`Union européenne` (`New EIF`) aux côtés de `11` États/territoires nationaux (`Australie`, `Brésil`, `Danemark`, `Allemagne`, `Hong Kong`, `Inde`, `Malaisie`, `Nouvelle-Zélande`, `Tanzanie`, `Royaume-Uni`, `Zambie`).
- **Où** : `Sources/Memoire/atelier/manuscrit/ch06-evaluation-cas.md`, L81.
- **Suggestion** : Écrire « onze référentiels nationaux (`GIFs`) recensés avec l'`EIF` » (ou « douze `GIFs` publics ») en `M5`.

### [Mineur] Constat 5 — Précisions terminologiques dans `ch05` (`concolique`, `EN ISO 11354`, états `work items`)
- **Quoi** :
  1. `ch05 §5.1.1` (L11) décrit `DeepFuzz` (`angr` + `z3`) par « exécution symbolique et concolique », alors que `Huang, 2025, §6.5.2, p. 189–191` (`SymbolicExecutor`) ne parle que d'exécution symbolique (`Symbolic Execution Integration`).
  2. `ch05 §5.4.3` (L83) rattache le couple `FEI` + modèle de maturité à cinq niveaux sur six domaines à `FEI (EN ISO 11354-1)`, alors que `Vernadat et al., 2025, §7.4.1, p. 215` attribue cet ensemble à la série `EN ISO 11354` (`11354-1` désignant spécifiquement `FEI` en `§3.3.1, p. 94`).
  3. `ch05 §5.4.1` (L71) liste cinq états des *work items* (`created`, `offered`, `selected`, `suspended`, `completed`), en omettant `withdrawn` (et l'état terminal `done` de `Weske, 2024, §3.6.2, Fig. 3.27, p. 108`).
- **Où** : `Sources/Memoire/atelier/manuscrit/ch05-securite-gouvernance.md`, L11, L71, L83.
- **Suggestion** : Ajustements lexicaux mineurs lors du lissage `M5`.

### [Mineur] Constat 6 — Numérotation `EIMM (0–4)` et césure de titre dans `Fig-6.1.png`
- **Quoi** : Dans `Sources/Memoire/atelier/figures/rendus/Fig-6.1.png` (`Fig-6.1.mmd` L5, L9), le nœud `EIMM` affiche `EIMM (0–4) : Entreprise` sous l'en-tête `Maturité 0–4`. Si `LISI`, `LCIM` et `OIM` sont bien numérotés `0` à `4` dans `Vernadat et al., 2025, §3.3.2–3.3.3, p. 95–97`, l'ouvrage présente les cinq paliers d'`EIMM` (`performed, modeled, integrated, interoperable, optimizing`) sans numérotation `0–4` (`p. 97`, et la prose de `ch06` L11 s'abstient justement de les numéroter `0–4`). Par ailleurs, `Maturité 0–4 (Vernadat §3.3.2–3.3.3)` se coupe après le tiret demi-cadratin (`3.3.2–` / `3.3.3)`).
- **Où** : `Sources/Memoire/atelier/figures/Fig-6.1.mmd` (`rendus/Fig-6.1.png`).
- **Suggestion** : Remplacer `EIMM (0–4)` par `EIMM (5 niv.)` et forcer un saut de ligne propre avant `(Vernadat §3.3.2–3.3.3)` en `M5`.

### [Mineur] Constat 7 — Abréviation XML et accord français dans `Fig-6.2.svg` et `Fig-6.4.svg`
- **Quoi** :
  1. Dans `Fig-6.2.svg` (`Fig-6.2.puml` L33), la balise `B2MML` `<SyncProductionSchedule>` (`Vernadat et al. §6.5, p. 198`) est contractée en `SyncProdSchedule`.
  2. Dans `Fig-6.4.svg` (`Fig-6.4.puml` L34), le titre de boîte `Normes Publics` présente une faute d'accord grammatical en français (`Normes publiques` ou `Normes sect. public`).
- **Où** : `Sources/Memoire/atelier/figures/Fig-6.2.puml` (`rendus/Fig-6.2.svg`) et `Fig-6.4.puml` (`rendus/Fig-6.4.svg`).
- **Suggestion** : Corriger `Normes publiques` et, si l'emprise le permet, `SyncProductionSchedule` en `M5`.

### [Mineur] Constat 8 — Ratio de `Fig-6.3.svg` (`1.736`) légèrement sous la cible préférentielle `[1.75 ; 2.15]`
- **Quoi** : Les 8 figures respectent les bornes bloquantes `[0.85 ; 2.20]` et la cible M3 `[1.65 ; 2.15]`, ainsi que la lisibilité minimale `>= 7,5 pt` à `4,46 po` (`7,57 pt` sur `Fig-5.1` à `8,36 pt` sur `Fig-6.3`, plus `Fig-6.1.png` `5352×2748`), sans aucun chevauchement de texte ni traversée de titre au rendu Typst `220 DPI`. Seule `Fig-6.3.svg` (`1536×885`, ratio `1.736`) reste à `-0,014` sous le plancher préférentiel `1.75` de `PROJECT.md`.
- **Où** : `Sources/Memoire/atelier/figures/Fig-6.3.puml` (`rendus/Fig-6.3.svg`).
- **Suggestion** : Accepter tel quel (déjà très propre et lisible) ou élargir marginalement `nodesep` en `M5`.

### [Mineur] Constat 9 — Densité des paragraphes (`PROJECT.md` `170–230` mots), harmonisation lexicale et `glossaire-sigles.json`
- **Quoi** :
  1. Densité : `ch05` (`23` paragraphes, moy. `189,7` mots, `0 %` puces) ne compte que `4` paragraphes hors `[170 ; 230]` (`125`, `151`, `157`, `169` mots) ; `ch06` (`24` paragraphes, moy. `183,5` mots, `0 %` puces) en compte `16` hors bande (`12` entre `123` et `169` mots, et `4` entre `242` et `278` mots aux lignes `39`, `45`, `69`, `77`).
  2. Graphies à unifier en `M5` : `MITM` (`ch05` L31, L35, L63) contre `MitM` (`ch05` L17) ; `JPMorgan COiN` (`ch06` L63) face à `JP Morgan COiN` (`PRD.md`, `Fig-6.3.svg`) ; `CrewAI` (`ch06` L65, aligné sur `ch03`/`ch04`) face à `Crew.ai` (`ch01`/`ch02`).
  3. `glossaire-sigles.json` (`70` entrées initiales) devra intégrer en `M5` les sigles et acronymes introduits dans `ch05`–`ch06` (`GOAT`, `PyRIT`, `AART`, `SAIF`, `RBRs`, `SCA`, `C2`, `TEE`, `VLM`, `NHI`, `SMPC`, `DIDs`, `ISMS`, `MELT`, `SIEM`, `XDR`, `SOAR`, `MARL`, `HITL`, `GDPR`, `CCPA`, `DORA`, `KYC`, `KYB`, `AML`, `FCA`, `AISI`, `HIPAA`, `LISI`, `OIM`, `EIMM`, `LCIM`, `B2MML`, `PLIB`, `MTConnect`, `GTFS`, `DSRC`, `SWIFT`, `FIX`, `FIXML`, `FHIR`, `DICOM`, `NIEM`, `OGC`, `FNOL`, etc.).
- **Où** : `ch05-securite-gouvernance.md`, `ch06-evaluation-cas.md`, `Sources/Memoire/atelier/index/glossaire-sigles.json`.
- **Suggestion** : Traiter lors de `W-LISSAGE` / `W-INTEGRATEUR` en `M5`.

### [Mineur] Constat 10 — Absence de légendes visibles sous les images dans le rendu Typst actuel (`gabarit` / `assemble_memoire.py`)
- **Quoi** : Sur l'ensemble des pages Typst inspectées à `220 DPI` (`Fig-5.1` à `Fig-6.4`), les images s'affichent nettement à `4,46 po`, mais la légende Markdown `![Figure X.Y — ...](...)` n'est pas rendue sous l'image par la chaîne `Pandoc` (`+pipe_tables+backtick_code_blocks+tex_math_dollars` sans `implicit_figures`) / `postprocess_typst.py`. Ce comportement est transversal à `ch01`–`ch06` et non spécifique à `M3`.
- **Où** : Chaîne d'assemblage `assemble_memoire.py` / `gabarit-collection.typ` (hors périmètre modifiable de `M3`).
- **Suggestion** : Vérifier en `M6` (`rapport-visuel-pdf.md`) ou ajuster `assemble_memoire.py` en amont si des légendes visibles sous figure sont attendues au PDF final.

### [Mineur — Surveillance `CA-01`] Constat 11 — Suivi de la trajectoire de pagination (`98` p. numérotées pour `ch01`–`ch06`)
- **Quoi** : Le resserrage de `ch05` (`4 813` mots, `16` p.) et `ch06` (`4 807` mots, `15` p.) ramène le cumul `ch01`–`ch06` à **`98` pages numérotées** (`108` p. totales), dans la cible `<= 98–99` p., redressant la marge sous le plafond `135` (`CA-01`) à environ **`6` pages** (projection `~129` p. avec `ch07` ~10 p., `biblio` ~4 p., `annexe-a..d` + intercalaire ~10 p., `liminaire` ~7 p.).
- **Où** : Budget global `CA-01` (`[105 ; 135]` pages numérotées).
- **Suggestion** : Maintenir impérativement `M4` et `M5` au strict bas de leurs fourchettes calibrées (`PROJECT.md`).

---

## 3. Audit de fidélité stricte contre `corpus-texte/*.jsonl`

| Domaine / Cas ou norme vérifié (`PLAN.md §5 M3`) | Vérification directe dans `corpus-texte/*.jsonl` | Verdict |
| :--- | :--- | :---: |
| **Conformité `CA-02..CA-08`, `SQD3` (volets 1 & 2) & `fr-CA`** | `verifie_memoire.py --partiel` (`PASS`), `4` H2 + `12` H3 (`ch05`), `3` H2 + `9` H3 (`ch06`), `556/556` ancrages `PRD`, `0` guillemet anglais, `0` `$` non échappé, `0` point avant `[...]`, `0 %` puces, réponses explicites à `SQD3` volet 1 (`ch05` L89) et volet 2 (`ch06` L83). | **PASS** |
| **Huang — Offensif, Social Eng., Supply Chain & OWASP (`ch05 §5.1`)** | `huang.jsonl` `§6.1–§6.6` (`p. 168–202`) & `§12.1` (`p. 370–378`) : `GOAT` (`97 %` `Llama 3.1`, `88 %` `GPT-4-Turbo` à 10 requêtes, `JailbreakBench`), `AART`/`SAIF`, OpenAI (`RBRs`, $\gamma=0$), `PyRIT` (5 modules), `Burpference`, `BountyAgent` (`ScopeElement`, `_is_within_scope`), `Big Sleep` (`Project Naptime`, oct. 2024, `SQLite` *stack buffer underflow*), `DeepFuzz` (`VAE`/`torch`, `CoverageTracker`, `angr`, `z3`, `Ray`, tampon `10 000`), `Arup` (`200 M HKD` / `25,6 M USD`, 15 virements), `Abnormal Security` (`Netflix`), `35 M USD` (Brewster, 3 s audio), `MGM Resorts` (`~100 M USD`), `BlankBot` (juil. 2024, `WebSocket`, `Android 13`, `CompactCreditInput`, `Pattern Locker View`), `VLM` *pop-ups* (`OSWorld`/`VisualWebArena`, `86 %` clics, `-47 %` succès), `OWASP Top 10 for AI Agents` (Huang + 40 co-contributeurs, `LLM Top 10`, `NHI Top 10`), `NIST AI TEVV` (`CISA`). | **PASS** *(hors Constat 5.1)* |
| **Huang & Vernadat — Zero-Trust, Auth MAS, Cyberdéfense, Alignement, Embodied, Oversight & Légal (`ch05 §5.2–5.4`)** | `huang.jsonl` `§7.1–7.7` (`p. 207–231`), `§12.2–12.6` (`p. 379–402`), `§5.3–5.4` (`p. 147–155`), `§8.4` (`p. 264–268`), `§9.5` (`p. 296–298`) ; `vernadat.jsonl` `§7.5.4` (`p. 230`), `§2.2.6` (`p. 28–34`), `§3.3.1` (`p. 90–94`), `§7.4.1` (`p. 215–216`) ; `weske.jsonl` `§2.4.3` (`p. 53–55`), `§3.6.2` (`p. 106–111`) : `NIST SP 800-207`, `SMPC`, `Distributed PKI`, `Blockchain`/`DIDs`, `IsolationForest`/`BehaviorAnalyzer`, `IdentityManager` (`RSA-2048`)/`Interoperability` (`SHA-256`)/`MFAOrchestrator`/`SecurityPolicyManager`, `ISO/IEC 27000/27001:2022/27002:2022`, `MELT`/`SIEM`/`XDR`/`SOAR`, `MARL`, `Darktrace`, `Security Copilot`, `Seven AI`, `Motivation Drift`, `Taming Hallucinations`, `Embodied AI Agents` (`RAMI4.0`, `AAS`, `IIRA`), `Human Oversight Model` (4 paliers), `DORA` (`17 janvier 2025`), `GDPR`/`CCPA`/`EU AI Act`/`HIPAA`, `Norm AI`, `UK FCA` (`2016`), `Safety-by-Design`, `kill switches`. | **PASS** *(hors Constat 5.2–5.3)* |
| **Vernadat & Weske — Maturité, KPI, DFG, Scénario `A-Corp`/`B-Corp` & Normes (`ch06 §6.1–6.3`)** | `vernadat.jsonl` `§3.3.2–3.3.3` (`p. 94–98`), `§1.6` (`p. 14–16`), `§2.6` (`p. 68–74`), `§4.7` (`p. 147–149`), `§6.1–6.5` (`p. 175–204`), `§7.8` (`p. 271–278`), `§7.10.1–7.10.5` (`p. 283–293`) ; `weske.jsonl` `§1.2`, `§4.7`, `§4.8.6` (`p. 255–259`), `§5.2–5.4` (`p. 277–292`), `§9.3.3–9.3.5` (`p. 428–435`) : **`LCIM` strictement 5 niveaux `0–4` (`§3.3.3, p. 96`)**, `LISI`/`OIM`/`EIMM`, `QuoteIssueTime` (`90 %` en `2` j, corridor `84,6 %–93,6 %`), `DFGs` (`3 000` dossiers `Disco`, seuil `200`, `4 331`, `2 919`, `1 528`, `1 391`, `891`, `2 109`, `145`, `20`), `Alpha-Corp`/`Beta-Corp` (`SAP`/`Oracle ERP Cloud`, `4` postes, `4` ans, `100 000` u/an), `Middleware`/`API-Based`/`CDE`, `RDF`/`OWL`, `B2MML` (`v6.0`/`v7.0` 2020, `CRBN0001–0003`), `STEP`/`AutomationML`/`MTConnect`/`Chem eStandards`/`GTFS` (`>10 000`, `>100` pays)/`SAE J2735`, `ISO 20022` (`70` pays, nov. `2025`)/`SWIFT` (`1977`)/`FIX`, `HL7 FHIR`/`DICOM` (`22` parties), `NIEM Open v6.0` (`OASIS` `2022`)/`OGC`/`ISO 19115`, `DMN`/`DRD`/`Decide on Claim Coverage`/10 `Hit Policies`. | **PASS** *(hors Constats 1, 2, 4, 6, 7)* |
| **Huang — Simulateurs, Industrie, Robotique, Finance, Assurance, Santé, Public & Cyber (`ch06 §6.1.3–6.3.3`)** | `huang.jsonl` `§3.8`, `§5.2–5.6`, `§7.5–7.7`, `§8.1–8.5`, `§9.1–9.4`, `§10.1–10.2`, `§11.3–11.7` : `CybORG`/`CAGE`/`CyGIL`, `Isaac Sim`, `Composabl` (mai `2024`, `Rockwell Automation`, `RoviSys`), `NVIDIA` (`DGX`/`OVX`/`AGX Orin` `275 TOPS`/`Project DIGITS` `GB10` `128 Go` `200 B`), `Google DeepMind` (`Open X-Embodiment` `33` labos `22` morph., `RT-2-X`, `AutoRT`, `Apptronik` déc. `2024`), `Unitree` (`2016`, `155 M$`, `>1 G$`, `Go1` `17 km/h`, `Go2`, `B1` `IP68` `30°`, `B2`, `B2-W`, `H1`, `G1`), `JP Morgan COiN` (`12 000` contrats / `360 000` h), `Danske Bank` (`-60 %` / `+50 %`), `Feedzai` (`+70 %`), `Klarna` (`2,3 M`, `700` ETP, `-25 %`, `11`→`<2` min, `35+` langues, `23` marchés, `40 M$` / `2–3 M$`), `BofA Erica` (`2018`, `>2 G`), `Stripe Agent Toolkit`, `HSBC AML AI` (`2x–4x`, `-60 %`, `8` j), `Norm AI`, `Lemonade Jim`, `Tractable`, `Shift FORCE`, `CCC`, `TrialGPT` (`-42,6 %`), `COMPOSER` (`-17 %`, `UC San Diego`), `AlphaFold 3`, `Vennaro` (`60 %`), `Olive` (`>675` hôpitaux, `42` États, `100 M$`), `Empatica`/`Dexcom G7`, `da Vinci`, `LORELEI`, `Spot`, `Dropzone AI` (`5–40`→`3` min), `Darktrace`, `Security Copilot`, `Morpheus`. | **PASS** *(hors Constat 3)* |

---

## 4. Challenge adversarial et surveillance pour `M4`–`M6`

1. **Risque d'hallucination résiduelle en recollation `CA-09` sur les cas nommés** — *Attaque* : Si le tirage aléatoire `CA-09` (`seed=20261130`) sélectionne la phrase de `ch06` L13 contenant `*Process Responsible*` ou L39 attribuant une « couche dédiée de médiation sémantique » à `Vernadat §6.2`, un auditeur aveugle strict pourrait classer l'item en `ECART_MINEUR` (voire `HALLUCINATION` sur le terme inexistant `Process Responsible`). *Mitigation* : Corriger les Constats 1 à 5 dès l'ouverture de `M5` (ou avant assemblage final `M6`).
2. **Cohérence transversale `M4` (`Annexes C` et `D` ↔ `ch05`–`ch06`)** — *Attaque* : `ch05` et `ch06` renvoient explicitement à `Annexe C` (normes sécurité/interopérabilité) et `Annexe D` (grille `LCIM` × `Human Oversight Model` × `Zero-Trust`). Toute divergence future sur `LCIM 0–4`, `EIMM`, `ISO/IEC 27001/27002` ou les 4 paliers du `Human Oversight Model` dans `M4` casserait l'alignement interne. *Mitigation* : Vérifier strictement la concordance `ch05/ch06 ↔ Annexes C/D` lors de la revue `M4`.
3. **Zones non encore testées** : Rédaction de `ch07`, `08-bibliographie.md`, `annexe-a..d`, `00-liminaire.md`, synchronisation complète de `glossaire-sigles.json` et recollation aveugle `CA-09`.

**Verdict final M3 (Itération 1)** : **`APPROVE`**. Le jalon `M3` satisfait l'ensemble des exigences structurelles, scientifiques, iconographiques et volumétriques pour passer à `M4`.

---

## 5. Bilan de vérification d'Itération 2 (clôture M3)

**Verdict Itération 2** : **`APPROVE`** (`0` constat critique, `0` constat majeur, `0` régression, `0` violation d'intégrité).

### 5.1 Vérification mécanique et pagination indépendantes (Itération 2)

Toutes les commandes officielles ont été exécutées indépendamment depuis `c:\Github\Agentique` après l'intégration d'Itération 2 (`sub_orch_m3_worker_integrateur_it2/handoff.md`) :

1. `python -B Sources/Memoire/atelier/outils/compile_figures.py --units ch05,ch06 --strict --check-only` → **`exit 0`** (`attendues=8, sources=8, compilées=0, copiées_svg=0, cache=0, ok=8, manquantes=0, échecs=0`, `rapport-figures.json` généré à `2026-11-30T23:56:18Z`).
2. `python -B Sources/Memoire/atelier/outils/lot_integrateur.py --status` → **`exit 0`** (`applied=6/13, missing=7, drifted=0, mots=29047` : `ch05 = 4 825` mots, `ch06 = 4 804` mots).
3. `python -B Sources/Memoire/atelier/outils/verifie_memoire.py --partiel --units ch01,ch02,ch03,ch04,ch05,ch06` → **`exit 0`** (`PASS`, `unités=6`, **`646` citations valides**, `0` source externe, **`556/556` ancrages `PRD`**, `26` figures valides/appelées/liées, `0` collision 13-gramme verbatim, ratios puces `<= 0.25`, isolation Git intacte).
4. `python -B -m pytest -p no:cacheprovider Sources/Memoire/atelier/outils/test_outillage.py -q` → **`exit 0`** (`37 passed in 5.92s`).
5. `python -B -m pytest -p no:cacheprovider Sources/gabarit-pdf/test_gabarit_pdf.py -q` → **`exit 0`** (`19 passed in 11.09s`).
6. Isolation Git (`git status --porcelain Compendium Tomes Sources Sources/Memoire/PRD.md Sources/Memoire/PLAN.md` et `git ls-files -- Sources/Memoire/atelier/corpus-pdf Sources/Memoire/atelier/corpus-texte Sources/Memoire/atelier/build`) → **`exit 0`**, sorties strictement vides ; `Sources/Memoire/atelier/build/` absent.
7. Compilation Typst temporaire (`ch01`–`ch06` combinés en répertoire probe supprimé ensuite) et inspection visuelle PNG `220 DPI` des 8 figures (`p. 82, 86, 89, 93, 98, 103, 106, 108`) → **`total=108` p., `numbered=98` p.** (`ch05 = 16` p. `[68–83]`, `ch06 = 15` p. `[84–98]`), `0` fuite Markdown/`$`/LaTeX brut, `0` chevauchement visuel, `0` texte coupé.

### 5.2 Audit contradictoire de résolution des 3 défis `Challenger` et des constats `1–8` + `9.2`

| Cible Itération 1 | Correction vérifiée dans `ch05` / `ch06` / `Fig-5.1..6.4` | Vérification directe `.jsonl` / géométrie `308,28 pt` | Statut |
|---|---|---|---|
| **Défi 1 (`Challenger`)** — Axe horizontal `Alpha-Corp`/`Beta-Corp` (`ch06` L37, `Fig-6.2`) | `ch06` L37 : axe horizontal `(SAP ERP d'A-Corp vers Oracle ERP Cloud et le MES de B-Corp)` vs axe vertical `PLM–ERP–MES` ; `Fig-6.2.svg` : `SAP ↔ Oracle + MES` et `MuleSoft (inter-ERP)`. | `vernadat.jsonl` `§1.6, p. 15–16` : axe horizontal entre `A-Corp` et `B-Corp` (micro-usine/`MES`), `PLM` strictement intra-`B-Corp`. | **RÉSOLU** |
| **Défi 2 (`Challenger`)** — `Table 7.2` `p. 226` (`ch05` L41) | `ch05` L41 cite `[Vernadat et al., 2025, §7.5.1, p. 226 ; Vernadat et al., 2025, §7.5.4, p. 230]`. | `vernadat.jsonl` `p. 226` contient `Table 7.2` (`ISO/IEC JTC 1 SC 27`, `ISO/IEC 27000/27001:2022/27002:2022`). | **RÉSOLU** |
| **Défi 3 (`Challenger`)** — Polices `>= 7,5 pt` à `308,28 pt` (`4,2816 po`) | `Fig-5.1` (`1060×540`, min `26` px → `7,56 pt`), `Fig-5.2` (`1790×1002`, `44` px → `7,58 pt`), `Fig-5.3` (`1080×550`, `27` px → `7,71 pt`), `Fig-5.4` (`1080×550`, `27` px → `7,71 pt`), `Fig-6.1` (`5352×2748`, `~7,60 pt`), `Fig-6.2` (`1875×1022`, `46` px → `7,56 pt`), `Fig-6.3` (`1624×912`, `42` px → `7,97 pt`), `Fig-6.4` (`1783×1001`, `44` px → `7,61 pt`). | Tous les ratios (`1.781`–`1.964`) sont dans `[1.75 ; 2.15]` et toutes les polices rendues dépassent `7,5 pt` à `308,28 pt`. | **RÉSOLU** |
| **Constat 1** — `Process Owner` (`ch06` L13) | `*Process Owner*` remplace `*Process Responsible*`. | `weske.jsonl` `§1.2, p. 16` (`Process Owner`). | **RÉSOLU** |
| **Constat 2** — `§6.2` vs `§6.3`/`§6.5` (`ch06` L39) | `§6.2` limité à `MuleSoft`, `RESTful APIs`, `ETL` et `BPR` ; médiation ontologique `RDF`/`OWL` rattachée à `§6.3` et `§6.5`. | `vernadat.jsonl` `p. 177–180` (`MuleSoft`, `RESTful`, `ETL`, `order-to-cash`, `procure-to-pay`). | **RÉSOLU** |
| **Constat 3** — `Unitree` `B2`/`B2-W`/`G1` (`ch06` L55) | `B2` (`6 m/s`), `B2-W` (`30 mph`, `40 kg`), `G1` (`23–43` DoF `joint motors` sous `UnifoLM`) dissociés de `H1`. | `huang.jsonl` `§11.7.3, p. 354–355`. | **RÉSOLU** |
| **Constat 4** — `11 GIFs` (`ch06` L81) | « l'`EIF` et onze référentiels nationaux (`GIFs`) ». | `vernadat.jsonl` `Table 7.10, p. 292–293` (`1` `EU EIF` + `11` États). | **RÉSOLU** |
| **Constat 5** — `DeepFuzz`, `EN ISO 11354`, états *work items* (`ch05` L11, L71, L83) | `ch05` L11 : « exécution symbolique via `angr` et le solveur `z3` » ; L71 : `7` états (`created`, `offered`, `selected`, `suspended`, `withdrawn`, `completed`, `done`) ; L83 : « série `EN ISO 11354` associe le `FEI` (`EN ISO 11354-1`...) ». | `huang.jsonl` `§6.5.2, p. 189` ; `weske.jsonl` `§3.6.2, Fig. 3.27, p. 108` ; `vernadat.jsonl` `§7.4.1, p. 215–216`. | **RÉSOLU** |
| **Constat 6** — `Fig-6.1.png` (`EIMM` & césure) | `EIMM (5 niv.) : Entreprise` et saut de ligne propre avant `(Vernadat §3.3.2–3.3.3)`. | `vernadat.jsonl` `§3.3.3, p. 97` ; inspection directe `Fig-6.1.png`. | **RÉSOLU** |
| **Constat 7** — `SyncProductionSchedule` (`Fig-6.2`) & `Normes publiques` (`Fig-6.4`) | `Fig-6.2.svg` affiche `SyncProductionSchedule` complet ; `Fig-6.4.svg` affiche `Normes publiques`. | `vernadat.jsonl` `§6.5, p. 198` ; inspection directe `Fig-6.2.svg` / `Fig-6.4.svg`. | **RÉSOLU** |
| **Constat 8** — Ratio `Fig-6.3.svg` | Ratio porté de `1.736` à **`1.781`** (`1624×912`), désormais dans `[1.75 ; 2.15]`. | `rapport-figures.json` et rendu Typst `p. 106`. | **RÉSOLU** |
| **Constat 9.2** — `MITM` (`ch05`) & `JP Morgan COiN` (`ch06`) | `ch05` : `5/5` occurrences en `MITM` (`0` `MitM`) ; `ch06` : `JP Morgan COiN` (L59, L63, `Fig-6.3.svg`), `CrewAI` (L65). *(Note : `JPMorgan (DocLLM)` en L63 reflète fidèlement `huang.jsonl` p. 245 ; l'alignement `Crew.ai` dans `ch01`/`ch02`, la densité hors-bande et l'extension de `glossaire-sigles.json` relèvent de `M5`.)* | Regex directe `ch05`/`ch06` + `huang.jsonl` `p. 242, 245`. | **RÉSOLU** |

**Reliquat reporté en `M5` / `M6` (sans impact sur la clôture `M3`)** : Constats 9.1 (ajustement fin des longueurs de paragraphes), 9.3 (ajout des sigles `ch05`–`ch06` dans `glossaire-sigles.json` et harmonisation `Crew.ai` dans `ch01`/`ch02`), Constat 10 (comportement du gabarit en lecture seule sans `it.caption`) et Constat 11 (surveillance de la marge `CA-01` à `98` p. numérotées en entrant en `M4`).

**Verdict final M3 (Itération 2 — archivé)** : **`APPROVE`** *(supplanté par l'Itération 3 suite au défi typographique `Challenger_it2` sur `Fig-6.1`)*.

---

## 6. Bilan de vérification d'Itération 3 (correctif `Fig-6.1.mmd` et non-régression M3)

**Verdict Itération 3** : **`REQUEST_CHANGES`** *(1 constat majeur sur le masquage visuel des flèches dans `Fig-6.1.png` à `220 DPI` ; 1 constat mineur d'espacement interne ; 0 régression sur `ch05`, `ch06` et `Fig-5.1`–`Fig-6.4` ; 0 violation d'intégrité).*

### 6.1 Vérification primaire indépendante (Itération 3)

Toutes les commandes officielles et mesures géométriques/Typst ont été exécutées indépendamment depuis `c:\Github\Agentique` après le correctif `W-FIG-6-IT3` (`sub_orch_m3_worker_fig6_it3/handoff.md`) :

1. `python -B Sources/Memoire/atelier/outils/compile_figures.py --units ch05,ch06 --strict --check-only` → **`exit 0`** (`attendues=8, sources=8, ok=8, échecs=0` ; `Fig-6.1.png` `5352×2709`, `ratio=1.976`, `sha256=2f752c12d6482830517c9b929d46ae15ac339f0def6451fd41f6ea2cd88ab5b9`).
2. `python -B Sources/Memoire/atelier/outils/lot_integrateur.py --status` → **`exit 0`** (`applied=6/13, missing=7, drifted=0, mots=29047` : `ch05 = 4 825` mots, `ch06 = 4 804` mots).
3. `python -B Sources/Memoire/atelier/outils/verifie_memoire.py --partiel --units ch01,ch02,ch03,ch04,ch05,ch06` → **`exit 0`** (`PASS`, `unités=6`, `646` citations valides, `0` source externe, `556/556` ancrages `PRD`, `26` figures valides/appelées/liées, `0` collision 13-gramme verbatim, ratios puces `<= 0.25`, `CA-10`/`CA-12` conformes).
4. `python -B -m pytest -p no:cacheprovider Sources/Memoire/atelier/outils/test_outillage.py -q` → **`exit 0`** (`37 passed in 6.02s`).
5. `python -B -m pytest -p no:cacheprovider Sources/gabarit-pdf/test_gabarit_pdf.py -q` → **`exit 0`** (`19 passed in 10.86s`).
6. Isolation Git (`git status --porcelain Compendium Tomes Sources Sources/Memoire/PRD.md Sources/Memoire/PLAN.md` et `git ls-files -- Sources/Memoire/atelier/corpus-pdf Sources/Memoire/atelier/corpus-texte Sources/Memoire/atelier/build`) → **`exit 0`**, sorties strictement vides.
7. Compilation SVG intermédiaire (`mmdc` sur `Fig-6.1.mmd`), mesure PNG et compilation Typst `ch01`–`ch06` (en répertoire probe temporaire supprimé après inspection `220 DPI`) :
   - SVG intermédiaire : `viewBox="0 0 2977.75 1507"` (`ratio = 1.976`), `#my-svg{font-family:Liberation Sans,Arial,sans-serif;font-size:74px;fill:#0F172A;}`, soit **`7,66 pt`** à `308,28 pt` (`>= 7,50 pt`), sans-serif vérifié.
   - PNG `Fig-6.1.png` : `5352×2709` (`ratio = 1.976` ∈ `[1.75 ; 2.15]`), hauteur de capitale `'L'` dans `LCIM` = `95 px` (`cap_pt = 5,47 pt`, `95 / 5352 = 0,0178`).
   - Pagination Typst `ch01`–`ch06` : **`total = 108` p., `numbered = 98` p.** (`ch05 = 16` p. `[68–83]`, `ch06 = 15` p. `[84–98]`, `Fig-6.1` en `PDF p. 98` / `lbl 88`), **0 texte tronqué**.
   - Fidélité corpus (`vernadat.jsonl` `§3.3.2–3.3.3, p. 95–98`, `weske.jsonl`, `huang.jsonl`) : `LCIM (0–4)`, `EIMM (5 niv.)`, `LISI (0–4)`, `OIM (0–4)`, `Couplage (§3.3.3, p. 98)` et phases `1–4` conformes.
   - Non-régression visuelle `220 DPI` des 7 autres figures (`p. 82, 86, 89, 93, 103, 106, 108`) : `Fig-5.1`–`Fig-5.4` et `Fig-6.2`–`Fig-6.4` intactes, nettes et sans chevauchement.

### 6.2 Constats d'Itération 3 sur `Fig-6.1.mmd` → `Fig-6.1.png`

#### [Majeur] Constat 3.1 — Flèches masquées par leurs propres étiquettes (`edgeLabel`) dans `Fig-6.1.png` à `220 DPI` sous Typst
- **Quoi** : La combinaison de `fontSize: "74px"` avec un espacement très serré (`nodeSpacing: 4`, `rankSpacing: 12`) et le retour à la ligne de `Rétroaction §9.3.5` fait que les rectangles opaques `edgeLabelBackground: "#F8FAFC"` recouvrent la quasi-totalité des tracés de flèches entre les nœuds et sous-graphes.
- **Où** : `Sources/Memoire/atelier/figures/Fig-6.1.mmd` (L14, L16–25, L45, L51, L53, L54, L57) et `Sources/Memoire/atelier/figures/rendus/Fig-6.1.png` (rendu Typst `PDF p. 98` / `lbl 88` à `220 DPI`).
- **Preuve géométrique (SVG `2977,75×1507`) et visuelle (`220 DPI`)** :
  1. `L_P4_P1_0` (`4. Audit DFG -. "Rétroaction §9.3.5" .-> 1. Design & KPI`) : portée verticale `255,65` unités (`y = 502,5` → `758,15`), mais l'étiquette s'enveloppe sur 2 lignes (`h = 222` u., `y ≈ 521` → `743`), ne laissant que `18,5` u. en haut (`~1,9 pt`) et `15,1` u. en bas (`~1,56 pt`, soit la pointe seule). À `220 DPI`, le trait pointillé de rétroaction est masqué à `87 %` et visuellement indiscernable (réduit à un point noir contre la bordure de `1. Design & KPI`).
  2. `L_MAT_LOOP_0` (`MAT -- "Calibre" --> LOOP`) : portée horizontale `242,44` u. (`x = 1039,34` → `1281,78`), alors que l'étiquette `Calibre` mesure `234,44` u. de large, ne laissant que `4,0` u. (`~0,4 pt`) de chaque côté (`97 %` de la flèche masquée). À `220 DPI`, aucune hampe n'est visible entre `Maturité 0–4` et `LOOP`.
  3. `L_P1_P2_0` (`Paramètre`, `403,5` u. vs `w = 345,5` u.) et `L_P3_P4_0` (`Déploie`, `309,0` u. vs `w = 251,0` u.) ne laissent que `29` u. (`~3,0 pt`) de part et d'autre, donnant des segments de flèche très courts.
- **Correction demandée** :
  1. Empêcher le retour à la ligne dans `#my-svg .edgeLabel p { white-space: nowrap !important; margin: 0 !important; }` (ou formuler `Rétroaction (§9.3.5)` sur une ligne) et réduire le rembourrage des boîtes `.edgeLabel`.
  2. Augmenter `rankSpacing` / `nodeSpacing` (p. ex. `rankSpacing: 45–60`, `nodeSpacing: 16–24` — en ajustant `fontSize` proportionnellement si `viewBox_width` augmente afin de garder `>= 7,60 pt` à `308,28 pt` et `ratio ∈ [1.75 ; 2.15]`, et en gardant les nœuds compacts pour préserver `numbered = 98` sur `ch01..ch06`), de sorte que chaque flèche (`Calibre`, `Paramètre`, `Qualifie`, `Déploie` et les pointillés `Rétroaction §9.3.5`) laisse clairement voir sa hampe et sa pointe de flèche des deux côtés de son étiquette à `220 DPI`.

#### [Mineur] Constat 3.2 — Marges internes très serrées (`padding: 4`) et libellé de groupe `Maturité 0–4`
- **Quoi** : Avec `padding: 4` pour une police `74px`, les lignes les plus larges (`OIM (0–4) : Organisationnel`, `LISI 3–4 seul non discriminant`, `coordination MAS`) effleurent les bordures des boîtes (`~2–3 px` à l'échelle d'impression). De plus, le titre de groupe `Maturité 0–4 (§3.3.2–3.3.3)` chapeaute également `EIMM (5 niv.)` qui ne porte pas de numérotation `0–4`.
- **Où** : `Sources/Memoire/atelier/figures/Fig-6.1.mmd` L25, L30–35 (`rendus/Fig-6.1.png`).
- **Suggestion** : Porter `padding` à `8–12` (si compatible avec `>= 7,50 pt` et `numbered=98`) et, optionnellement, renommer l'en-tête en `Grilles de maturité (§3.3.2–3.3.3)` (ou `Maturité (§3.3.2–3.3.3)`).

### 6.3 Verdict final d'Itération 3

**Verdict** : **`REQUEST_CHANGES`** — Requis : rendre pleinement visibles les flèches (en particulier `Rétroaction §9.3.5` en pointillés et `Calibre`) dans `Fig-6.1.mmd` → `Fig-6.1.png` à `220 DPI` sous Typst, tout en conservant `>= 7,50 pt` sans-serif à `308,28 pt`, `ratio ∈ [1.75 ; 2.15]`, fidélité `LCIM 0–4` / `EIMM 5 niv.` et `numbered = 98` sur `ch01..ch06`.

---

## 7. Bilan de vérification d'Itération 4 (clôture M3)

**Verdict Itération 4** : **`APPROVE`** (`0` constat critique, `0` constat majeur, `1` micro-constat esthétique mineur non bloquant sur le coude Dagre de `Qualifie`/`Rétroaction §9.3.5`, `0` régression sur `ch05`, `ch06` et `Fig-5.1`–`Fig-6.4`, `0` violation d'intégrité).

### 7.1 Vérification primaire indépendante (Itération 4)

Toutes les commandes officielles, mesures SVG/PNG et compilation Typst `ch01`–`ch06` ont été exécutées indépendamment depuis `c:\Github\Agentique` après le correctif `W-FIG-6-IT4` (`sub_orch_m3_worker_fig6_it4/handoff.md`) :

1. `python -B Sources/Memoire/atelier/outils/compile_figures.py --units ch05,ch06 --strict --check-only` → **`exit 0`** (`attendues=8, sources=8, compilées=0, copiées_svg=0, cache=0, ok=8, manquantes=0, échecs=0` ; `Fig-6.1.png` `5352×2595`, `aspect_ratio=2.062`, `sha256=40461db6378e41e7f8f1ee739fc73220ffc258a36c279c14e7a9495a541b1eb6`, `rapport-figures.json` horodaté `2026-12-01T00:35:32Z`).
2. `python -B Sources/Memoire/atelier/outils/lot_integrateur.py --status` → **`exit 0`** (`applied=6/13, missing=7, drifted=0, mots=29047` : `ch05 = 4 825` mots, `ch06 = 4 804` mots).
3. `python -B Sources/Memoire/atelier/outils/verifie_memoire.py --partiel --units ch01,ch02,ch03,ch04,ch05,ch06` → **`exit 0`** (`PASS`, `unités=6`, `646` citations valides, `0` source externe, `556/556` ancrages `PRD`, `26` figures valides/appelées/liées, `0` collision 13-gramme verbatim, ratios puces `<= 0.25`, `CA-01`–`CA-08`, `CA-10`, `CA-12` `PASS`).
4. `python -B -m pytest -p no:cacheprovider Sources/Memoire/atelier/outils/test_outillage.py` → **`exit 0`** (`37 passed in 5.85s`).
5. `python -B -m pytest -p no:cacheprovider Sources/gabarit-pdf/test_gabarit_pdf.py` → **`exit 0`** (`19 passed in 10.93s`).
6. Contrôle d'isolation Git (`git status --porcelain Compendium Tomes Sources Sources/Memoire/PRD.md Sources/Memoire/PLAN.md` et `git ls-files -- Sources/Memoire/atelier/corpus-pdf Sources/Memoire/atelier/corpus-texte Sources/Memoire/atelier/build`) → **`exit 0`**, sorties strictement vides (`?? Sources/Memoire/.gitignore`, `?? Sources/Memoire/atelier/` uniquement).
7. Compilation SVG indépendante (`mmdc` sur `Fig-6.1.mmd` en répertoire `%TEMP%` dédié supprimé ensuite) et mesures directes sur `Fig-6.1.png` :
   - SVG compilé : `viewBox="0 0 4314.046875 2090.6875"` (`ratio = 2,0635`), `#my-svg` `font-family: Liberation Sans, Arial, sans-serif`, `font-size: 108px` → **`7,7175 pt`** à `308,2752 pt` (`>= 7,50 pt`, sans-serif vérifié), **`0` double sélecteur `#my-svg #my-svg`**.
   - PNG `Fig-6.1.png` : `5352×2595` (`aspect_ratio = 2,062` ∈ `[1,75 ; 2,15]`), hauteur de capitale `'L'` dans la boîte `LCIM (0–4)` mesurée à `95 px` (`cap_ratio = 0,01775`, `cap_pt@308.28 = 5,472 pt` — écart de `1 px` d'anticrénelage par rapport aux `96 px` rapportés par `W-FIG-6-IT4`, sans impact sur la lisibilité).
8. Compilation Typst indépendante `ch01`–`ch06` (en répertoire `%TEMP%` dédié supprimé après inspection `220 DPI`) :
   - Pagination : **`total = 108` p., `numbered = 98` p.** (`ch05 = 16` p. `[68–83]`, `ch06 = 15` p. `[84–98]`, `Fig-6.1` sur `PDF p. 98` / `lbl 88`), strictement inchangée.
   - Non-régression visuelle `220 DPI` des 7 autres figures (`Fig-5.1`–`Fig-5.4` aux `lbl 72, 76, 79, 83` ; `Fig-6.2`–`Fig-6.4` aux `lbl 93, 96, 98`) : toutes nettes, sans chevauchement ni troncature.

### 7.2 Résolution des constats d'Itération 3 sur `Fig-6.1.mmd` → `Fig-6.1.png`

| Constat Itération 3 | Vérification visuelle (`Fig-6.1.png`, crop `1:1` et Typst `220 DPI` `lbl 88`) | Statut |
|---|---|---|
| **Constat Majeur 3.1** — Flèches masquées par `edgeLabel` (`Rétroaction §9.3.5` sur 2 lignes, `Calibre`, `Paramètre`, `Qualifie`, `Déploie`) | La suppression du double préfixe `#my-svg` dans `themeCSS`, l'arrière-plan transparent et les translations ciblées par `data-id` dégagent intégralement les **5 hampes** et les **5 pointes de flèches**. `Calibre`, `Paramètre` et `Déploie` ont des hampes horizontales continues avec étiquettes au-dessus ; `Rétroaction §9.3.5` s'affiche sur **1 seule ligne** en pointillés nets avec pointe vers `1. Design & KPI` ; `Qualifie` est nette à droite avec pointe vers `3. Benchmarking MAS`, sans chevauchement de boîte. | **RÉSOLU** |
| **Constat Mineur 3.2** — `padding: 4` serré et libellé `Maturité 0–4` | En-tête `Grilles de maturité` / `(§3.3.2–3.3.3)` propre sur 2 lignes, `padding: 8` offrant des marges internes confortables autour de chaque bloc (`LISI`, `LCIM`, `OIM`, `EIMM (5 niv.)`, `Couplage`), zéro texte tronqué. | **RÉSOLU** |

- **[Mineur — esthétique non bloquant] Observation 4.1 (`Fig-6.1.png`)** : En raison du routage Dagre autour des boîtes logiques d'étiquettes avant translation CSS, les deux arêtes verticales `Qualifie` (`P2 ----> P3`) et `Rétroaction §9.3.5` (`P4 -...-> P1`) présentent un léger coude en parenthèse/crochet (`(` et `]`). Aucune des deux arêtes ne touche le texte ni ne gêne la lecture à `220 DPI` (`Rétroaction §9.3.5` reste nettement détachée des deux tracés) ; ce détail purement cosmétique n'exige aucune retouche bloquante.

### 7.3 Verdict final d'Itération 4 (Clôture M3)

**Verdict** : **`APPROVE`** — Le jalon **M3** (`ch05`, `ch06`, `Fig-5.1` à `Fig-6.4`) est validé sans réserve bloquante et prêt pour la suite vers **M4** (`ch07`, `08-bibliographie.md`, `annexe-a..d`, `Fig-7.1`–`Fig-7.3`) ; seuls les constats mineurs déjà consignés pour le lissage transversal (`M5`/`M6`, Section 2/Constat 9–11) restent à traiter au moment prévu.
