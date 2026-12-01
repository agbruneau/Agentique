# Revue contradictoire du Jalon M4 (`ch07`, `08-bibliographie.md`, `annexe-a..d` et `Fig-7.1`–`Fig-7.3`)

**Verdict** : **`APPROVE`** *(0 constat critique, 0 constat majeur, 0 violation d'intégrité ; 10 constats mineurs consignés pour polissage `M5`)*  
**Évaluation globale du risque** : **FAIBLE (`LOW`)**  
**Rédacteur de la revue** : `Reviewer-M4` (`sub_orch_m4_reviewer`, rôles `reviewer` et `critic`)  
**Date** : 2026-12-01  

---

## 1. Résumé de la revue et vérification primaire indépendante

L'audit indépendant et adversarial des six unités intégrées du jalon `M4` — `Sources/Memoire/atelier/manuscrit/ch07-conclusion.md`, `08-bibliographie.md`, `annexe-a-correspondance.md`, `annexe-b-patrons-soundness.md`, `annexe-c-normes.md`, `annexe-d-grille-audit.md` — ainsi que des trois figures `Fig-7.1` à `Fig-7.3` (`.mmd`/`.svg` et rendus) conclut à une **conformité complète** aux critères `CA-01` à `CA-08`, `CA-10` et `CA-12`, à la couverture exacte des `55/55` ancrages `PRD` de `ch07` jusque dans chacune des `7` sous-sections `H3`, à une concordance rigoureuse avec `ch01`–`ch06` et le corpus tripartite (`Weske, 2024` ; `Vernadat et al., 2025` ; `Huang, 2025`), et à **l'absence totale de violation d'intégrité**. Tous les constats mineurs relevés (précisions bibliographiques et notationnelles, typographie de tableaux, reliquats à traiter en `M5`) sont rapportés sans omission en Section 2.

### Résultats des commandes officielles (exécutées indépendamment depuis `c:\Github\Agentique`)

1. `python -B Sources/Memoire/atelier/outils/compile_figures.py --strict --check-only` → **`exit 0`** (`attendues=29, sources=29, ok=29, manquantes=0, échecs=0`, `Sources/Memoire/atelier/aq/rapport-figures.json`).
2. `python -B Sources/Memoire/atelier/outils/lot_integrateur.py --status` → **`exit 0`** (`applied=12/13, missing=1 [liminaire], drifted=0, mots=35438` : `ch07=3087`, `biblio=897`, `annexe-a=593`, `annexe-b=594`, `annexe-c=611`, `annexe-d=609`).
3. `python -B Sources/Memoire/atelier/outils/verifie_memoire.py --partiel --units ch01,ch02,ch03,ch04,ch05,ch06,ch07,biblio,annexe-a,annexe-b,annexe-c,annexe-d` → **`exit 0`** (`PASS`, `unités=12, citations=825` ; `CA-01` à `CA-08`, `CA-10`, `CA-12` `PASS`, `611/611` ancrages `PRD`, `29/29` figures valides/appelées/liées, `0` source externe, `0` collision 13-gramme verbatim).
4. `python -B -m pytest -p no:cacheprovider Sources/Memoire/atelier/outils/test_outillage.py -q` → **`exit 0`** (`37 passed in 8.95s`).
5. `python -B -m pytest -p no:cacheprovider Sources/gabarit-pdf/test_gabarit_pdf.py -q` → **`exit 0`** (`19 passed in 18.18s`).
6. Isolation Git (`git status --porcelain Compendium Tomes Sources Sources/Memoire/PRD.md Sources/Memoire/PLAN.md` et `git ls-files -- Sources/Memoire/atelier/corpus-pdf Sources/Memoire/atelier/corpus-texte Sources/Memoire/atelier/build`) → **`exit 0`**, sorties strictement vides.
7. Compilation Typst temporaire (`ch01`–`ch07` + `biblio` + `# Annexes techniques` + `annexe-a..d`, répertoire probe nettoyé après inspection `220 DPI`) → **`total = 133` p., `numbered = 122` p.** (`ch07 = 11` p. `[99–109]`, `biblio = 4` p. `[110–113]`, intercalaire `1` p. `[114]`, `annexe-a..d = 2` p. chacune `[115–122]`), zéro artefact Typst/`$`/`\(`.

---

## 2. Constats détaillés (exhaustifs — critiques, majeurs et mineurs)

*Aucun constat critique, aucun constat majeur et aucune violation d'intégrité (`verifie_memoire.py`, `lot_integrateur.py` et `compile_figures.py` vérifiés par lecture de source : contrôles authentiques sans raccourci ni résultat codé en dur). Dix constats mineurs sont documentés ci-après.*

### [Mineur] Constat 1 — Formulation prospective résiduelle (`55 prévus`) dans `08-bibliographie.md`
- **Quoi** : `08-bibliographie.md` (L21 et L31) indique « Le Chapitre 7 ajoute `55` ancrages prévus dans `manifest.json` » et `55 prévus` dans la colonne `Cites (sec.)` du tableau, alors que `ch07-conclusion.md` est désormais intégré et totalise **`57` occurrences de citations couvrant `55` sections uniques** (`7` Weske, `14` Vernadat et al., `36` Huang ; cumul `Ch. 1–7 = 703` citations sur `496` sections uniques).
- **Où** : `Sources/Memoire/atelier/manuscrit/08-bibliographie.md`, L21 et L31.
- **Suggestion** : Actualiser en `M5` vers `57 (55)` et reformuler la phrase introductive au passé composé (`ajoute 57 citations couvrant les 55 ancrages uniques prévus`).

### [Mineur] Constat 2 — Plages abrégées et omission de `§8.3` dans le tableau croisé de `08-bibliographie.md`
- **Quoi** :
  1. En `Chapitre 2`, la colonne `Huang (2025)` (L26) indique `§8.3.1`, omettant la section parente `§8.3` effectivement citée en `ch02-etat-de-lart.md` L70 (`[Huang, 2025, §8.3, p. 260–264]`).
  2. Plusieurs intervalles abrégés `§a–§b` du tableau (L25–L31) englobent des sous-sections intermédiaires non citées dans le chapitre correspondant (ex. : `ch03` `§5.1.7–§5.5.7` alors que `§5.2–§5.4` ne sont pas citées ; `ch05` `§8.2.8–§8.4.13` alors que `§8.3` n'est pas citée ; `ch07` `§3.6.3–§3.12` et `§11.5.4–§11.10.4` couvrant respectivement `§3.7–§3.10` et `§11.6–§11.8` non citées).
- **Où** : `Sources/Memoire/atelier/manuscrit/08-bibliographie.md`, L25–L31.
- **Suggestion** : Ajouter `§8.3` en ligne `Chapitre 2` et, si la place le permet en `M5`, éclater les plages discontinues (ex. `§5.1.7`, `§5.5.1–§5.5.7`).

### [Mineur] Constat 3 — Bornes de fin des *References* de `Huang (2025)` incluant les pages biographiques
- **Quoi** : Dans le tableau des *References* par chapitre de `Huang (2025)` (`08-bibliographie.md` L41–L52), dix entrées sur douze donnent la page de fin du chapitre (incluant les notices *Notable publications* / biographies des auteurs) plutôt que la dernière page bibliographique proprement dite (`huang.jsonl`) : Ch. 1 (`p. 21`, `p. 22` = bio), Ch. 2 (`p. 49`, `p. 50` = bio), Ch. 3 (`p. 96`, `p. 97` = bio), Ch. 4 (`p. 132–133`, `p. 134` = bio), Ch. 6 (`p. 203–204`, `p. 205` = bio), Ch. 7 (`p. 234`, `p. 235–236` = bio), Ch. 8 (`p. 274–276`, `p. 277` = bio), Ch. 9 (`p. 301`, `p. 302` = bio), Ch. 11 (`p. 364–367`, `p. 368` = bio) et Ch. 12 (`p. 405–406`, `p. 407` = bio). Seuls Ch. 5 (`p. 165–166`) et Ch. 10 (`p. 319–321`) contiennent des références jusque sur leur dernière page.
- **Où** : `Sources/Memoire/atelier/manuscrit/08-bibliographie.md`, L41–L52.
- **Suggestion** : Resserrer les plages sur les seules pages de *References* (ou ajouter `+ bio`) lors du lissage `M5`.

### [Mineur] Constat 4 — Garde d'accessibilité omise dans `Lazy Soundness` et fusion des lemmes `§7.6.3` avec `Decision Soundness` (`Annexe B`)
- **Quoi** :
  1. À la ligne 21 de `annexe-b-patrons-soundness.md`, la caractérisation $\forall M,\,\exists M': M\xrightarrow{*}M' \land M'(o)=1$, $M(o)\le 1$ omet la précondition d'accessibilité $([i] \xrightarrow{*} M)$ (présente dans `Weske, 2024, §7.6.2, Déf. 7.8, p. 375` et bien écrite pour `P1` et `P2` à la ligne 18 ; omission également présente en `ch04` L99/L106). Sans cette garde, un marquage arbitraire non accessible avec $M(o)=2$ violerait $M(o)\le 1$.
  2. À la ligne 24, « Les trois lemmes d'implication établissent le treillis complet [Weske, 2024, §7.6.3, p. 376–378] : `Decision Soundness` implique `Classical Soundness`... » regroupe sous l'étiquette des trois lemmes de `§7.6.3` (qui, chez Weske `p. 377`, sont les trois équivalences `Lemmas 7.1–7.3` en termes de `P1`–`P4`) la `Decision Soundness` définie séparément en `§7.7` (`p. 378–382`).
- **Où** : `Sources/Memoire/atelier/manuscrit/annexe-b-patrons-soundness.md`, L21 et L24 (ainsi que `ch04-modelisation.md` L99, L106).
- **Suggestion** : Rétablir $\forall M([i]\xrightarrow{*}M)$ en `Lazy Soundness` et distinguer `§7.6.3` (treillis `Classical`/`Weak`/`Lazy`/`Relaxed`) de `§7.7` (`Decision Soundness`) en `M5`.

### [Mineur] Constat 5 — Couverture des paliers `5C` et localisation de `Static and Dynamic Service Binding` (`Annexe A`)
- **Quoi** : Dans le tableau d'`Annexe A` (L8, L11), les mentions du modèle `5C` des `CPS` citent `Data-to-Information`, `Cognition` et `Configuration`, laissant `Smart Connection` et `Cyber` implicites (alors que les 5 paliers figurent en `ch03` L55). De plus, le *Static and Dynamic Service Binding* est explicité dans le paragraphe de synthèse sous le tableau (L15) plutôt que dans la colonne `SOA et API agentiques` (L9).
- **Où** : `Sources/Memoire/atelier/manuscrit/annexe-a-correspondance.md`, L8, L9, L11, L15.
- **Suggestion** : Conserver tel quel (l'ensemble est fidèle et exact dans le budget de `593` mots) ou ajouter une brève mention en `M5`.

### [Mineur] Constat 6 — Citation complémentaire `§7.5.1, p. 226` et normes `ch03`/`ch04` non reprises (`Annexe C`)
- **Quoi** : En `Annexe C` L12, la ligne `Cybersécurité et régulation IA` renvoie à `[Vernadat et al., 2025, §7.5.4, p. 230]` pour `ISO/IEC 27000, 27001:2022, 27002:2022` sans rappeler `§7.5.1, p. 226` (`Table 7.2`, déjà ajouté en `ch05` L41 lors de `M3`). Par ailleurs, certaines normes ponctuelles des Chapitres 3 et 4 (`ISO/IEC/IEEE 15288:2023`, `ISO/IEC 24707:2007` `Common Logic`, `PSL ISO 18629`, `ebXML`, `Open-EDI`, `AMQP`) ne sont pas dupliquées dans la table consolidée (conformément à la note de cadrage L3).
- **Où** : `Sources/Memoire/atelier/manuscrit/annexe-c-normes.md`, L3, L12.
- **Suggestion** : Ajouter `Vernadat et al., 2025, §7.5.1, p. 226` en L12 lors du lissage `M5`.

### [Mineur] Constat 7 — Module `Interoperability` implicite en `Annexe D`
- **Quoi** : `Annexe D` détaille explicitement trois des quatre classes de l'*Integrated Multi-agent Authentication Framework* (`IdentityManager` en L7, `MFAOrchestrator` en L9, `SecurityPolicyManager` en L11), mais évoque le condensat `SHA-256` en L8 (`traçabilité SHA-256 continue`) sans nommer la classe `Interoperability` de `Huang, 2025, §12.4.4, p. 392–396` (pourtant citée en `ch05` L37).
- **Où** : `Sources/Memoire/atelier/manuscrit/annexe-d-grille-audit.md`, L8.
- **Suggestion** : Mentionner optionnellement `Interoperability (SHA-256)` en L8 lors de `M5`.

### [Mineur] Constat 8 — Simplification du contre-exemple `DFG` (`B‖D`) et empilement visuel `Relaxed`/`Lazy` dans `Fig-7.2.svg`
- **Quoi** : Dans `Fig-7.2.svg`, le panneau `3. Pièges des DFGs (§4.8.5)` condense l'exemple `A → (B→C ‖ D→E) → F` / `ABDBDCF` de `Weske, 2024, §4.8.5, p. 254–255` en `AND (B‖D) : A→B→F omet D` et `B‖D crée cycle → ABDBDF illégal` (dans la continuité de `Fig-4.6.svg`). Dans le panneau `2. Rigueur vs Soundness (§7.6)`, `Relaxed` est empilé visuellement entre `Weak` et `Lazy`, mais porte explicitement l'annotation `(⊥ Weak / Lazy)` levant toute ambiguïté d'ordre.
- **Où** : `Sources/Memoire/atelier/figures/Fig-7.2.svg` (L50–L80).
- **Suggestion** : Acceptable en l'état (`⊥ Weak / Lazy` explicite et rendu très net à `7,71 pt`).

### [Mineur] Constat 9 — Typographie de tableaux en PDF (`Tableau 7.1`, césures et ligne orpheline)
- **Quoi** : Au rendu Typst (`220 DPI`), la table de `ch07` (`p. 101`, appelée `Tableau 7.1` en L13 sans légende dédiée, à l'instar des tableaux de `ch01`–`ch04`) coupe `Chapitre 1 à Cha-pitre 7` et `An-nexe A/B` dans sa colonne étroite `Lieu de résolution` ; dans `08-bibliographie.md`, `55 pré-vus` se césure en `p. 112` et la dernière ligne du tableau `Huang` (`Ch. 12`) forme une ligne isolée en haut de `p. 113`.
- **Où** : `ch07-conclusion.md` L15–L20, `08-bibliographie.md` L31 et L52.
- **Suggestion** : Abréger `Ch. 1 à Ch. 7` / `Ann. A` si souhaité lors du polissage `M5` (le passage de `55 prévus` à `57 (55)` résoudra également la césure `pré-vus`).

### [Mineur] Constat 10 — Suivi `CA-01`, densité `ch07` et synchronisation `glossaire-sigles.json` (`M5`)
- **Quoi** :
  1. `ch07-conclusion.md` compte `14` paragraphes d'une moyenne de `201,1` mots (`11/14` dans `[170 ; 230]`, `2` intro/transition à `133` et `166` mots, `2` à `233` et `237` mots), `0 %` puces, `0` cliché, `0` erreur typographique `fr-CA`.
  2. La compilation Typst `ch01`–`annexe-d` atteint **`122` pages numérotées** (`133` totales), offrant une marge d'environ **`5–6` pages** sous le plafond `135` (`CA-01`) avant l'insertion de `00-liminaire.md` (`~7–8` p.) en `M5`.
  3. `Sources/Memoire/atelier/index/glossaire-sigles.json` (`4` catégories) devra intégrer en `M5` les sigles et notations formelles de `ch01`–`ch07` (dont `AMRs`, `QKD`, `DLT`, `SDN`, `NFV`, `iPaaS`, `V2X`, `TSDFs`, `SASM`, `DPE`).
- **Où** : `ch07-conclusion.md`, `Sources/Memoire/atelier/index/glossaire-sigles.json`, budget `CA-01`.
- **Suggestion** : Veiller en `M5` à maintenir `00-liminaire.md` au strict bas de fourchette (`2 100–2 250` mots, `<= 8` pages Typst) pour conserver une marge confortable sous `135` pages numérotées.

---

## 3. Audit de concordance et de rigueur contre le corpus (`corpus-texte/*.jsonl`)

| Périmètre vérifié (`Mandat M4`) | Vérification directe (`corpus-texte/*.jsonl`, `manifest.json`, `ch01`–`ch06`) | Statut |
| :--- | :--- | :---: |
| **`ch07` : `PC`, `SQD1`–`SQD3`, `55/55` ancrages H3, style `fr-CA`, renvois** | `PC` et `SQD1`–`SQD3` fidèles à `ch01`–`ch06` (`Tableau 7.1` et §7.1.1) ; **`55/55` ancrages uniques (`57` occ.) vérifiés au niveau exact de chaque sous-section H3 (`7.1.1`–`7.3.3`)**, `missing=[]`, `extra=[]` ; `0 %` puces, `1` tableau, `0` cliché, `0` défaut ponctuation/guillemets ; `Fig-7.1..7.3` lisibles à `220 DPI` (`7,71 pt` sur `Fig-7.2`/`7.3`). | **PASS** *(hors Constats 8–10)* |
| **`08-bibliographie.md` : notices, `ISBN`/`ISSN`/`DOI`, index croisé & notes** | `Weske` (`978-3-662-69517-3` / `978-3-662-69518-0`, `464` p., `Bibliographical Notes` Ch. 2–9 et `References` `p. 437–449` vérifiés), `Vernadat et al.` (`ACES` vol. 16, `ISSN 2193-472X`/`2193-4738`, `978-3-031-81496-9`/`978-3-031-81497-6`, `343` p., `References` Ch. 2–5, 7–8 vérifiés), `Huang` (`Progress in IS`, `ISSN 2196-8705`/`2196-8713`, `978-3-031-90025-9`/`978-3-031-90026-6`, `438` p., 8 co-auteurs, 2 avants-propos vérifiés) ; totaux `Ch. 1–6 = 646 (460)` exacts. | **PASS** *(hors Constats 1–3, 9)* |
| **`Chapitre 3 ↔ Annexe A` : 7 couches, 5 int. `WfMC`, `SOA`/`API`, `ISA-95` `0–4`, `4C`** | `L1`–`L7` exactes (avec note `Development Tools` p. 24), `Workflow Enactment Service` + `Interfaces 1–5` (comblement `4` et `5`), `ISO/IEC 18384`, `RM-ODP`, `WS-BPEL`, `WS-*`, `BPEL4People`, `Static/Dynamic Service Binding`, `9/9` familles d'*endpoints* `API`, `ISA-95` `0–4` + `CPS`/`IIRA`/`RAMI4.0` + 5 modules robotiques, 4 paliers `4C`. | **PASS** *(hors Constat 5)* |
| **`Chapitre 4 ↔ Annexe B` : patrons, 12 `SIP`, `Compatibility`/`P2P`, `Soundness`** | `Control Flow Patterns`, `CE`/`PT`/`CPN`/`EPC`/`WF-Nets`/`YAWL`/`DPE`/`BPMN`, `12/12` `Service Interaction Patterns`, `Workflow Module` $P=P^N\sqcup P^I\sqcup P^O$, `Loop`/`Detour`/`Concur`, `Let's Dance`, `BPMN` *enforceability*, `Data Dependencies`, `Object Lifecycle Conformance`, `Structural`/`Classical` (`P1–P3`)/`Relaxed` (`P4`)/`Weak`/`Lazy`/`Decision Soundness`. | **PASS** *(hors Constat 4)* |
| **`Chapitres 2/5/6 (+3/4) ↔ Annexe C` : référentiel normatif par domaine** | 6 domaines complets couvrant `ISO-OSI`, `TCP/IP`, `TSN`, `EIF`/`FEI`, `LISI`/`LCIM`/`OIM`/`EIMM`, `BPMN`/`DMN`/`RDF`/`OWL`, `ISA-95`/`B2MML`/`STEP`/`AutomationML`, chimie/transport/finance/santé/public, `OWASP` (`Agent`/`LLM`/`NHI`), `NIST SP 800-207`, `ISO/IEC 27000–27002`, `EU AI Act`/`DORA`/`GDPR`/`CCPA`/`HIPAA`. | **PASS** *(hors Constat 6)* |
| **`Chapitres 5/6 ↔ Annexe D` : `LCIM` `0–4`, `Human Oversight`, `Zero-Trust` / `MAS`** | `LCIM` strictement à `5` niveaux `0`–`4` (`Vernadat §3.3.3, p. 96`), `4` paliers `Human Oversight Model` (`Assistant` → `Advisor` → `Autonomous Worker` → `Autonomous Organization`), `Authorization` / `Separation of Duties`, `6` gardes multicouches, `7` domaines non délégables, `NIST SP 800-207`, `Distributed PKI`, `Blockchain`/`DIDs`, `IsolationForest`, `SMPC`, `MELT`/`SIEM`/`XDR`/`SOAR`/`HITL`, `MARL`, `kill switches`. | **PASS** *(hors Constat 7)* |

---

## 4. Challenge adversarial

1. **Pression sur la pagination finale (`CA-01` `[105 ; 135]` p. numérotées)** — *Attaque* : À `122` pages numérotées en fin de `M4`, l'ajout de `00-liminaire.md` en `M5` (fiche signalétique, `Résumé`, `Abstract`, `Avant-propos`, `Liste des figures`, `Liste des sigles` sur `~7–8` p.) portera l'ouvrage à `~129–130` pages numérotées (`~5–6` p. sous `135`). *Mitigation* : Maintenir `00-liminaire.md` entre `2 100` et `2 250` mots avec tables compactes des figures et des sigles lors de `M5`.
2. **Exposition `CA-09` des formulations `Lazy Soundness` et `08-bibliographie.md`** — *Attaque* : Si la recollation aveugle `CA-09` tire une phrase contenant la formule abrégée de `Lazy Soundness` sans garde $[i] \xrightarrow{*} M$ (`ch04` L99) ou un intitulé de `08-bibliographie.md` (`55 prévus`), un auditeur strict pourrait relever un `ECART_MINEUR`. *Mitigation* : Appliquer les Constats mineurs 1–4 et 6 lors de la passe `W-LISSAGE` en `M5` avant le tirage `CA-09` de `M6`.

---

## 5. Verdict final M4

**Verdict** : **`APPROVE`** — Le jalon **M4** (`ch07-conclusion.md`, `08-bibliographie.md`, `annexe-a..d`, `Fig-7.1`–`Fig-7.3`) satisfait l'ensemble des exigences structurelles, scientifiques, formelles, iconographiques et volumétriques pour engager le jalon **M5** (`00-liminaire.md`, synchronisation `glossaire-sigles.json` et lissage transversal intégrant les constats mineurs ci-dessus).

---

## 6. Clôture d'Itération 2 (`Reviewer-M4_it2`)

**Verdict d'Itération 2** : **`APPROVE`** *(0 constat critique, 0 constat majeur, 0 violation d'intégrité ; Constats 1, 2, 3, 4 [volet Annexe B], 6, 7 et 8 résolus et vérifiés contre le corpus `.jsonl`)*  
**Évaluation globale du risque** : **FAIBLE (`LOW`)**  
**Vérificateur** : `Reviewer-M4_it2` (`sub_orch_m4_reviewer_it2`, rôles `reviewer` et `critic`)  
**Date** : 2026-12-01  

### 6.1 Vérification indépendante des 5 commandes officielles (`c:\Github\Agentique`)

1. `python -B Sources/Memoire/atelier/outils/compile_figures.py --strict --check-only` → **`exit 0`** (`attendues=29, sources=29, ok=29, manquantes=0, échecs=0`).
2. `python -B Sources/Memoire/atelier/outils/lot_integrateur.py --status` → **`exit 0`** (`applied=12/13, missing=1 [liminaire], drifted=0, mots=35466` : `biblio=899`, `annexe-b=607`, `annexe-c=618`, `annexe-d=615`).
3. `python -B Sources/Memoire/atelier/outils/verifie_memoire.py --partiel --units ch01,ch02,ch03,ch04,ch05,ch06,ch07,biblio,annexe-a,annexe-b,annexe-c,annexe-d` → **`exit 0`** (`PASS`, `unités=12, citations=829` ; `CA-01` à `CA-08`, `CA-10`, `CA-12` `PASS`, `611/611` ancrages `PRD`, `29/29` figures valides/appelées/liées, `0` source externe, `0` collision 13-gramme verbatim).
4. `python -B -m pytest -p no:cacheprovider Sources/Memoire/atelier/outils/test_outillage.py -q` → **`exit 0`** (`37 passed in 5.95s`).
5. `python -B -m pytest -p no:cacheprovider Sources/gabarit-pdf/test_gabarit_pdf.py -q` → **`exit 0`** (`19 passed in 15.71s`).
6. Isolation Git (`git status --porcelain Compendium Tomes Sources Sources/Memoire/PRD.md Sources/Memoire/PLAN.md` et `git ls-files -- Sources/Memoire/atelier/corpus-pdf Sources/Memoire/atelier/corpus-texte Sources/Memoire/atelier/build`) → **`exit 0`**, sorties strictement vides (`git status --porcelain` limité à `?? Sources/Memoire/.gitignore` et `?? Sources/Memoire/atelier/`).

### 6.2 Attestation des correctifs d'Itération 2 (vérification directe sur fichiers et corpus `.jsonl`)

| Constat It. 1 | Fichier vérifié | Vérification directe et contre-vérification corpus `.jsonl` | Statut |
| :--- | :--- | :--- | :---: |
| **Constat 8** | `Sources/Memoire/atelier/figures/Fig-7.2.svg` et `rendus/Fig-7.2.svg` | SHA-256 identique (`8bfd7882be0f...`) ; panneau `Q3` L76–L80 corrigé en `B→C ‖ D→E : A→B→C→F omet D,E` et `B‖D crée cycle → ABDBDCF illégal`, conforme à `weske.jsonl` `§4.8.5` (`p. 246–247` Fig. 4.114 ; `p. 254–255` Fig. 4.119 et trace `ABDBDCF`). | **RÉSOLU** |
| **Constats 1 & 9 (`55 pré-vus`)** | `Sources/Memoire/atelier/manuscrit/08-bibliographie.md` | L21 et L31 actualisées à **`703` citations** sur **`496` sections uniques** (`202/125` Weske, `162/106` Vernadat et al., `339/265` Huang ; `646 (460)` ch. `1–6` ; **`57 (55)`** ch. `7` : `7/5` Weske, `14` Vernadat dont `9` nouvelles, `36` Huang dont `27` nouvelles). Décompte recompté par script sur `ch01`–`ch07` : exact à l'unité près. | **RÉSOLU** |
| **Constat 2** | `Sources/Memoire/atelier/manuscrit/08-bibliographie.md` | `§8.3` ajouté en `Chapitre 2` (L26) ; plages discontinues explicitement éclatées : `ch03` `§5.1.7`, `§5.5.1–§5.5.7` (L27), `ch05` `§8.2.8`, `§8.4.1–§8.4.13` (L29), `ch07` `§3.6.3–§3.6.4`, `§3.11–§3.12`, `§11.5.4`, `§11.9–§11.10` (L31). | **RÉSOLU** |
| **Constat 3** | `Sources/Memoire/atelier/manuscrit/08-bibliographie.md` | L41–L52 resserrées sur les pages strictes de *References* (`Ch. 1` `p. 21`, `Ch. 2` `p. 49`, `Ch. 3` `p. 96`, `Ch. 4` `p. 132–133`, `Ch. 5` `p. 165–166`, `Ch. 6` `p. 203–204`, `Ch. 7` `p. 234`, `Ch. 8` `p. 274–276`, `Ch. 9` `p. 301`, `Ch. 10` `p. 319–321`, `Ch. 11` `p. 364–367`, `Ch. 12` `p. 405–406`), vérifié page par page dans `huang.jsonl` (pages biographiques exclues). | **RÉSOLU** |
| **Constat 4 (Annexe B)** | `Sources/Memoire/atelier/manuscrit/annexe-b-patrons-soundness.md` | L9 ajoute `[Weske, 2024, §4.2.3, p. 160–161]` après le tuple `CPN` $(\Sigma,P,T,A,N,C,G,E,I)$ (`weske.jsonl` `p. 161` Déf. 4.6 vérifiée) ; L21 rétablit la garde $\forall M([i]\xrightarrow{*}M)$ en `Lazy Soundness` (`weske.jsonl` `p. 375–376`) ; L24 sépare le treillis `§7.6.3, p. 376–378` de `Decision Soundness` (`§7.7, p. 378–382`). | **RÉSOLU** |
| **Constat 6** | `Sources/Memoire/atelier/manuscrit/annexe-c-normes.md` | L12 ajoute `Vernadat et al., 2025, §7.5.1, p. 226` (`vernadat.jsonl` `p. 226`, `Table 7.2`, *Standards on information security and cybersecurity* : `ISO/IEC 27000 Series`). | **RÉSOLU** |
| **Constat 7** | `Sources/Memoire/atelier/manuscrit/annexe-d-grille-audit.md` | L8 ajoute `Interoperability` (`SHA-256`) + `[Huang, 2025, §12.4.4, p. 392–396]` (`huang.jsonl` `p. 395–396`, `class Interoperability` avec `sha256`). | **RÉSOLU** |

### 6.3 Reliquats résiduels transmis à M5 (`W-LISSAGE` / `00-liminaire.md`)

1. **Garde d'accessibilité `Lazy Soundness` en `ch04-modelisation.md` (Constat 4, reliquat hors lot M4)** : L99 et L106 de `ch04-modelisation.md` omettent encore $([i] \xrightarrow{*} M)$ devant $\forall M$ / $M \xrightarrow{*} M'$ ; à harmoniser avec `annexe-b-patrons-soundness.md` L21 lors de la passe `W-LISSAGE` en `M5` avant le tirage `CA-09`.
2. **Typographie et indexation (`ch07`, `08-bibliographie.md`, `annexe-a`, Constats 5 & 9)** : ajuster en `M5` la colonne étroite `Lieu de résolution` de `Tableau 7.1` (`ch07` L15–L20) et vérifier le saut de page de la dernière ligne `Ch. 12` en `08-bibliographie.md` L52 ; les abréviations restantes de plages agrégées en `08-bibliographie.md` (ex. `ch01` `§4.1–§4.7.1`, `ch06` `§8.1–§8.5`, `ch07` `§5.2.7–§5.7`) relèvent d'une convention de synthèse compatible avec le plafond `900` mots (`899/900`) et ne comportent aucune omission de section citée. L'`Annexe A` (`593` mots) demeure conforme en l'état.
3. **Budget `CA-01` et `glossaire-sigles.json` (Constat 10)** : synchroniser `Sources/Memoire/atelier/index/glossaire-sigles.json` avec l'ensemble des sigles `ch01`–`ch07` et maintenir `00-liminaire.md` dans `2 100–2 250` mots (`<= 8` pages Typst) pour conserver une marge sous le plafond de `135` pages numérotées.
