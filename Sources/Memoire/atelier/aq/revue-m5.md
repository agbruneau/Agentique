# Revue contradictoire du Jalon M5 (`00-liminaire.md`, lissage transversal et intégration `13/13`)

**Verdict** : **`APPROVE`** *(0 constat critique, 0 constat majeur, 0 violation d'intégrité ; 3 constats mineurs consignés exhaustivement ci-dessous)*  
**Évaluation globale du risque** : **FAIBLE (`LOW`)**  
**Rédacteur de la revue** : `Reviewer M5` (`sub_orch_m5_reviewer`, rôles `reviewer` et `critic`)  
**Date** : 2026-12-01  

---

## 1. Résumé de la revue et vérification primaire indépendante

L'audit indépendant et contradictoire des livrables du jalon **M5** — `Sources/Memoire/atelier/manuscrit/00-liminaire.md` (issu de `Sources/Memoire/atelier/lots/m5-liminaire.md`), les unités lissées (`ch01`–`ch04`, `ch07`, `08-bibliographie.md`), `Sources/Memoire/atelier/index/glossaire-sigles.json`, `Sources/Memoire/atelier/lots/registre.json` ainsi que les rapports des travailleurs `W-LISSAGE`, `W-LIMINAIRE` et `W-INTEGRATEUR` — conclut à une **conformité complète** aux exigences de `Sources/Memoire/PRD.md`, `Sources/Memoire/PLAN.md` et `CA-01` à `CA-08`, `CA-10` et `CA-12`, à l'**absence totale de régression ou de violation d'intégrité**, et à une **marge de pagination Typst valide** (`131` pages numérotées sur `[105 ; 135]`, `143` pages PDF totales sur `[115 ; 150]`).

### Résultats des commandes officielles (exécutées indépendamment depuis `c:\Github\Agentique`)

1. `python -B Sources/Memoire/atelier/outils/compile_figures.py --strict --check-only` → **`exit 0`** : `attendues=29, sources=29, compilées=0, copiées_svg=0, cache=0, ok=29, manquantes=0, échecs=0`.
2. `python -B Sources/Memoire/atelier/outils/lot_integrateur.py --status` → **`exit 0`** : `TOTAL : applied=13/13, missing=0, drifted=0, mots=37685` (`liminaire=2 211`, corps `ch01`–`annexe-d=35 474`, dont `ch06=4 804 >= 4 800`, `biblio=882 >= 800`).
3. `python -B Sources/Memoire/atelier/outils/verifie_memoire.py --partiel` → **`exit 0`** : `Vérification (partiel, deliverables=False) : PASS (unités=13, citations=830)` (`CA-01`, `CA-02`, `CA-03` [`830` citations, `0` source externe], `CA-04` [`611/611` ancrages `PRD`], `CA-05` [`29/29` figures], `CA-06`, `CA-07`, `CA-08` [`0` collision 13-gramme], `CA-10`, `CA-12` tous `PASS` ; `CA-09` et `CA-11` `SKIPPED` hors `--check-deliverables`).
4. `python -B Sources/Memoire/atelier/outils/ingere_corpus.py --verify` → **`exit 0`** : `Vérification OK : 3/3 PDF indexés, JSONL valides, glossaire conforme, 0 fuite de texte protégé.`
5. `python -B -m pytest -p no:cacheprovider Sources/Memoire/atelier/outils/test_outillage.py -q` → **`exit 0`** : `37 passed in 7.97s`.
6. `python -B -m pytest -p no:cacheprovider Sources/gabarit-pdf/test_gabarit_pdf.py -q` → **`exit 0`** : `19 passed in 19.54s`.
7. **Sonde Typst complète en `%TEMP%`** (`assemble_memoire.run_assemble(..., md_only=False)` dans un répertoire temporaire unique supprimé après inspection PNG `160 DPI`) → **`exit 0`** :
   - **`total_pdf_pages = 143`** (`∈ [115 ; 150]`, marge `7` p.)
   - **`numbered_pdf_pages = 131`** (`∈ [105 ; 135]`, marge `4` p.)
   - `roman = 10` (`p. 3–12`, `i..x`), `unlabeled = 2` (`p. 1–2`), `00-liminaire.md = 10` pages arabes (`p. 13–22`, `lbl 1–10`) ; `08-bibliographie.md` tient intégralement sur `3` pages (`p. 132–134`, `lbl 120–122`) avec `Ch. 12` sur `lbl 122` avant `Annexes techniques` (`lbl 123`), sans aucune ligne orpheline.
8. **Isolation Git et absence de livrables `M6` prématurés** : `git status --porcelain Compendium Tomes Sources Sources/Memoire/PRD.md Sources/Memoire/PLAN.md` et `git ls-files -- Sources/Memoire/atelier/corpus-pdf Sources/Memoire/atelier/corpus-texte Sources/Memoire/atelier/build` retournent une sortie strictement vide (`exit 0`) ; `Compendium/Memoire.md`, `Compendium/Memoire.pdf` et `Sources/Memoire/atelier/build/` sont absents (`exists=False`).

---

## 2. Constats détaillés (exhaustifs — y compris mineurs)

*Aucun constat critique, aucun constat majeur et aucune violation d'intégrité (contrôles authentiques vérifiés directement sur les sources Markdown, JSON, SVG, le PDF compilé en `%TEMP%` et les scripts Python). Trois constats mineurs sont documentés ci-dessous.*

### [Mineur] Constat 1 — Présence résiduelle de `$VIRTUAL` et `$GOAT` dans le texte vectoriel de `Fig-3.5.svg`
- **Quoi** : Si le lissage `W-LISSAGE` a bien éliminé toute occurrence de `$VIRTUAL` et `$GOAT` dans les fichiers Markdown (`0` occurrence dans `manuscrit/*.md`), les chaînes littérales `$VIRTUAL` et `$GOAT` subsistent dans le rendu vectoriel `Sources/Memoire/atelier/figures/rendus/Fig-3.5.svg` (issu de `Fig-3.5.puml`, qui était hors périmètre d'édition en `M5`).
- **Où** : `Sources/Memoire/atelier/figures/rendus/Fig-3.5.svg` (et source `Fig-3.5.puml`).
- **Pourquoi** : Sans impact sur la compilation Typst ni sur `CA-07` Markdown, cette présence dans le SVG embarqué pourrait toutefois déclencher une alerte si une sonde textuelle `pymupdf` en `M6` recherchait `$V`/`$G` sur le PDF final.
- **Suggestion** : Acceptable en l'état pour `M5` (ou retirer le préfixe `$` dans `Fig-3.5.puml` avant `M6` si une politique zéro-`$` PDF est imposée).

### [Mineur] Constat 2 — Micro-imprécisions d'abréviation et écart `13` vs `14` notations dans `00-liminaire.md`
- **Quoi** : Dans `# Liste des sigles, acronymes et notations formelles` de `Sources/Memoire/atelier/manuscrit/00-liminaire.md` (inspecté en Markdown et en rendu PNG `160 DPI` aux pages `lbl 9–10`) :
  1. `PKI` (L104) est défini par « Clés publiques distribuées », alors que `PKI` signifie *Public Key Infrastructure* (« Infrastructure à clés publiques » dans `glossaire-sigles.json`), l'épithète « distribuées » qualifiant spécifiquement `Distributed PKI`.
  2. `iPaaS` (L121) est abrégé en « Intégration en service » (omettant « Plateforme d' », à la différence d'`IaaS` « Interopérabilité en service » en L119), et `OIM` (L99) en « Interopérabilité organisationnelle » (omettant « Modèle d' », alors qu'`EIMM` indique « Maturité interopérabilité entreprise »).
  3. Le tableau `## Notations formelles` recense `13` notations clés et emploie des renvois sans `§` (`Weske 2024, ch. 4`), tandis que `formal_notations` dans `glossaire-sigles.json` comporte `14` entrées (incluant séparément $f_l(a, a', l)$ et $f_{al}(A, l)$).
- **Où** : `Sources/Memoire/atelier/manuscrit/00-liminaire.md`, L99, L104, L119, L121, L130–146.
- **Pourquoi** : Ces choix télégraphiques visent à faire tenir la rubrique sur `2` pages Typst sans césure ni dépassement, mais l'abréviation de `PKI` en « Clés publiques distribuées » mêle le sigle général et sa variante distribuée.
- **Suggestion** : En `M6` (ou lors d'une retouche cosmétique si souhaitée), corriger `PKI` en « Infrastructure à clés publiques » (ou `PKI` → « Infrastructure clés publiques » qui tient sur 1 ligne sans changer la pagination).

### [Mineur] Constat 3 — Micro-césure `Ann. C–` / `D` (`Tableau 7.1`), variantes `RAMI 4.0`/`RAMI4.0` et garde-fou `ingere_corpus.py --force`
- **Quoi** :
  1. À la page `lbl 111` (`PDF p. 123`) du rendu Typst, `Tableau 7.1` (`ch07-conclusion.md` L20) résout les césures antérieures (`Ch. 1 à Ch. 7`, `Ch. 3, Ann. A`, `Ch. 4, Ann. B`), mais `Ch. 5–6, Ann. C–D` coupe encore sur `D` en fin de ligne (`Ch. 5–6, Ann. C–` / `D`).
  2. `ch06-evaluation-cas.md` L49 emploie `RAMI 4.0` avec espace alors que `glossaire-sigles.json` l'indexe sous `RAMI4.0` (`chapters: [1, 3, 5, 6]`), et quelques sigles ou étiquettes secondaires en backticks (`5C`, `CI/CD` absent uniquement si non recherché hors regex — vérifié présent dans `glossaire-sigles.json` pour `CI/CD`, absent pour `5C`) restent hors `acronyms`.
  3. Comme consigné par `W-LISSAGE`, relancer `ingere_corpus.py --force` réinjecterait les `11` entités de socle M0 et `LCIM_0..LCIM_6` dans `"acronyms"` via `_merge_glossaire()`.
- **Où** : `ch07-conclusion.md` L20, `ch06-evaluation-cas.md` L49, `Sources/Memoire/atelier/index/glossaire-sigles.json`, `Sources/Memoire/atelier/outils/ingere_corpus.py`.
- **Suggestion** : Ne pas exécuter `ingere_corpus.py --force` (utiliser exclusivement `--verify`) ; les micro-détails `Ann. C–D` et `RAMI 4.0` n'appellent pas d'action bloquante.

---

## 3. Audit détaillé de `00-liminaire.md` et du lissage transversal

### 3.1 Contrôle des 6 rubriques et budgets de `00-liminaire.md`

| Rubrique / Exigence | Mesure / Vérification directe | Verdict |
| :--- | :--- | :---: |
| **Volumétrie `CA-01`** | `2 211` mots (`∈ [2 140 ; 2 280]`) : Fiche `145`, Résumé `448`, Abstract `424`, Avant-propos `228`, Figures `518`, Sigles & notations `448`. Cumul `37 685` mots (`∈ [37 500 ; 47 000]`). Pagination Typst : `10` p. arabes (`lbl 1–10`), total `131` p. numérotées (`<= 135`), `143` p. PDF (`<= 150`). | **PASS** |
| **# Fiche signalétique** | Conforme à `PRD.md` et `manifest.json` (`Titre complet`, `non-avis`, `André-Guy Bruneau, M.Sc IT`, `collection`, `novembre 2026` / `30 novembre 2026`, `CC BY 4.0` + `MIT`, champs disciplinaires, `7/26/73/29/4`, corpus Weske/Vernadat et al./Huang). | **PASS** |
| **# Résumé & # Abstract** | Couverture fidèle de l'Abstract global `PRD.md`, terminologie alignée (*test-time compute*, `OpenAI o3`, `DeepSeek R1`, `4C`, `Seven-Layer`, `Soundness`, `DFGs`, `Zero-Trust`, `Human Oversight Model`, `LCIM`/`EIMM`, cas et horizons), `0` collision verbatim 13-gramme (`CA-08`). | **PASS** |
| **# Avant-propos et portée du document** | Expose le parti pris méthodologique tripartite exclusif sans source externe, la transparence éditoriale (`cahier des charges` `Sources/Memoire/PRD.md`, rédaction/audit `multi-agents`) et la clause consultative `non-avis` (`CA-10 PASS`). | **PASS** |
| **# Liste des figures (`29/29`)** | Comparaison scriptée caractère par caractère avec les `29` appels `![Figure X.Y — ...]` dans `ch01`–`ch07` et avec `PRD.md` (légende exacte + section `§X.Y.Z`) : **`0` différence** (`29/29` exacts). | **PASS** |
| **# Liste des sigles, acronymes et notations formelles** | `76` sigles majeurs (`38` gauche `4C..MAS` + `38` droite `MDA..YAWL`, tri alphabétique strict vérifié sans inversion) renvoyant aux `294` entrées de `glossaire-sigles.json`, suivis de `13` notations formelles incluant `LCIM_0–LCIM_4`, $N=(P,T,F)$, $G=(N,O)$, $>_L$, $a \to a'$ et `PC`, `SQD_1–SQD_3`. *(Voir Constat mineur 2.)* | **PASS** |

### 3.2 Vérification de résolution des reliquats M1–M4 et non-régression

| Cible M1–M4 | Vérification directe sur `manuscrit/` et `index/` | Statut |
| :--- | :--- | :---: |
| **`ch01` & `ch02`** (`Crew.ai`, `;` collé, `$GOAT`, `Enterprise Service Bus`) | `0` `Crew.ai` (`CrewAI` partout) ; `0` `;` collé en prose dans `ch02` (`L15, L19, L84` corrigés) ; `` `$GOAT` `` → `` `GOAT` `` (`ch01` L25) ; `Enterprise Service Bus` unifié. `ch01=3 696`, `ch02=4 895`. | **RÉSOLU** |
| **`ch03`** (`/permissions`, `{agent_id}`, `Huang §4.4.7`, `$VIRTUAL`/`$GOAT`) | L49 contient `/agents/{agent_id}/message`, `/agents/{agent_id}/context`, `/permissions` (`0` doublon cat. 3) ; L101 ajoute `Huang, 2025, §4.4.7, p. 121` et remplace `$VIRTUAL`/`$GOAT` par `VIRTUAL`/`GOAT`. `ch03=4 854`. | **RÉSOLU** |
| **`ch04`** (`Lazy Soundness`, `DFG` `start, end`, backticks L119) | L99 et L106 rétablissent $\forall M([i] \xrightarrow{*} M)$ ; L115 précise $\text{start}, \text{end} \in N$ et `(complété des arcs depuis $\text{start}$ et vers $\text{end}$)` ; L119 retire les backticks sur l'intitulé `SQD2` et `Annexe B`. `ch04=5 998`. | **RÉSOLU** |
| **`ch07`** (`Tableau 7.1`) | L17–L20 abrégés en `Ch. 1 à Ch. 7`, `Ch. 3, Ann. A`, `Ch. 4, Ann. B`, `Ch. 5–6, Ann. C–D` (`0` mot perdu, `ch07=3 087`). *(Micro-césure `C–/D` relevée au Constat 3.)* | **RÉSOLU** |
| **`08-bibliographie.md`** (`704 (497)`, `830`, orpheline `Ch. 12`) | Recomptage scripté sur `ch01`–`ch07` : `ch01=62(53)`, `ch02=128(110)`, `ch03=117(107)`, `ch04=125(102)`, `ch05=112(93)`, `ch06=103(85)`, `ch07=57(55)` → **`704` (`497` uniques)** (`202/125` Weske, `162/106` Vernadat et al., `340/266` Huang), `830` total avec annexes ; `Ch. 12` tient sur `lbl 122` (`PDF p. 134`), `0` orpheline. `biblio=882`. | **RÉSOLU** |
| **`glossaire-sigles.json`** (`LCIM_0..4`, sigles `ch01..07`, entités) | `294` sigles uniques (`0` doublon, `ESB`=`Enterprise Service Bus`, `DFG / DFGs` fusionné, `DOI`/`ISBN`/`ISSN`/`PDF` `chapters=[]`, `EIS` supprimé), `27` `named_entities`, `14` `formal_notations` (`LCIM_0..LCIM_4`, `0` `LCIM_6`). | **RÉSOLU** |
| **Non-régression bornes & renvois** | `13/13` unités dans `[min_words ; max_words]` (`ch06=4 804 >= 4 800`, `body_words=35 474 >= 35 200`), `Tableau 1.1/3.1/3.2/4.1/7.1` et `Annexe A–D` cohérents, `0` renvoi interne brisé (`99` sections `§X.Y(.Z)` valides), continuité `PC`/`SQD1`–`SQD3` intacte. | **PASS** |

---

## 4. Challenge adversarial

1. **Pression `CA-01` à l'approche de `M6` (`131` / `135` pages numérotées)** — *Attaque* : Avec `131` pages numérotées, le document dispose de `4` pages de marge sous le plafond `135` (`7` pages sous `150` totales). Toute expansion de prose ou tout saut de page intempestif lors d'éventuelles retouches `CA-09` en `M6` pourrait consommer une partie de cette marge. *Évaluation* : `4` pages de marge est suffisant si `M6` se limite à l'assemblage et aux éventuelles micro-corrections factuelles `CA-09` à volume quasi constant. *Risque résiduel* : **FAIBLE**.
2. **Exposition `CA-09` et sonde SVG `$VIRTUAL`/`$GOAT`** — *Attaque* : La recollation aveugle `CA-09` (`seed=20261130`) pourrait tirer les lignes éditées en `M5` (`ch03` L49 `/permissions`, L101 `§4.4.7`, `ch04` L99/L106 `Lazy Soundness`, L115 `DFG`) ou inspecter le rendu de `Fig-3.5.svg`. *Évaluation* : Toutes les éditions `M5` dans `ch03` et `ch04` améliorent directement l'exactitude par rapport au corpus (`huang.jsonl §3.10.3, §4.4.7` ; `weske.jsonl §4.8.4, §7.6.2`). Seul le texte SVG `$VIRTUAL`/`$GOAT` de `Fig-3.5.svg` subsiste (Constat mineur 1).
3. **Zones non encore testées (périmètre `M6`)** : Génération définitive de `Compendium/Memoire.md` et `Compendium/Memoire.pdf`, inspection visuelle complète `CA-11` (`rapport-visuel-pdf.md`), tirage et recollation aveugle `CA-09` (`echantillon-ca09.json`, `recollation-aveugle.md`), `verifie_memoire.py --strict --check-deliverables` et `git push origin main`.

---

## 5. Verdict final M5 (Itération 1)

**Verdict** : **`APPROVE`** — Le jalon **M5** (`00-liminaire.md`, lissage transversal `ch01`–`ch04`, `ch07`, `08-bibliographie.md`, `glossaire-sigles.json`, intégration atomique `13/13` et `29/29` figures) satisfait l'ensemble des exigences structurelles, scientifiques, volumétriques et de pagination Typst pour engager le jalon final **M6**.

---

## 6. Clôture d'Itération 2 (`W-M5-FIX`)

**Verdict d'Itération 2** : **`APPROVE`** *(0 constat critique, 0 constat majeur, 0 violation d'intégrité ; 2 micro-observations factuelles non bloquantes consignées)*  
**Évaluation globale du risque** : **FAIBLE (`LOW`)**  
**Rédacteur de la clôture** : `Reviewer M5 — Itération 2` (`sub_orch_m5_reviewer_it2`, rôles `reviewer` et `critic`)  
**Date UTC** : `2026-12-01T01:58:00Z`

### 6.1 Vérification directe des correctifs `W-M5-FIX`

Inspection directe de `Sources/Memoire/atelier/lots/m5-liminaire.md`, `Sources/Memoire/atelier/manuscrit/00-liminaire.md` (parité exacte `lot == manuscrit` vérifiée), `Sources/Memoire/atelier/index/glossaire-sigles.json`, `Sources/Memoire/atelier/manuscrit/ch04-modelisation.md`, `Sources/Memoire/atelier/manuscrit/annexe-b-patrons-soundness.md` et `Sources/Memoire/atelier/corpus-texte/weske.jsonl` (`book_page=374`, Définition 7.8) :

| Élément `W-M5-FIX` | Emplacement (`m5-liminaire` / `00-liminaire`) | Valeur vérifiée | Concordance & statut |
| :--- | :--- | :--- | :--- |
| **`OIM`** | `L107` / `L99` | `Modèle d'interopérabilité organisationnelle` | Exactement conforme à `glossaire-sigles.json` (`expansion_fr`). **PASS** |
| **`PKI`** | `L112` / `L104` | `Infrastructure à clés publiques` | Exactement conforme à `glossaire-sigles.json` (`expansion_fr`). **PASS** |
| **`ESB`** | `L120` / `L112` | `Bus de services d'entreprise` | Exactement conforme à `glossaire-sigles.json` (`expansion_fr`) et au français du tableau. **PASS** |
| **`iPaaS`** | `L129` / `L121` | `Plateforme d'intégration en service` | Conforme au libellé demandé (`W-M5-FIX`) et cohérent avec `IaaS` (`L119` : `Interopérabilité en service`). **PASS** |
| **`Lazy Soundness`** | `L151` / `L143` | `$\text{P1..P4},\;\forall M([i]\xrightarrow{*}M)\,\exists M':M\xrightarrow{*}M'\land M'(o)=1,\,M(o)\le 1$` | Concordant avec `ch04-modelisation.md:L99,L106`, `annexe-b-patrons-soundness.md:L21` et `weske.jsonl` p. 374 (Déf. 7.8). **PASS** |
| **Volumétrie & tri** | `00-liminaire.md` | `2 218` mots (`∈ [2 140 ; 2 280]`), cumul `37 692` (`>= 37 600`), `76` sigles (`38 + 38`) en tri alphabétique strict (`sorted=True`). | Conforme `CA-01`. **PASS** |

### 6.2 Ré-exécution indépendante de la suite officielle (6/6 commandes `exit 0`)

1. `python -B Sources/Memoire/atelier/outils/compile_figures.py --strict --check-only` → **`exit 0`** : `attendues=29, sources=29, compilées=0, copiées_svg=0, cache=0, ok=29, manquantes=0, échecs=0`.
2. `python -B Sources/Memoire/atelier/outils/lot_integrateur.py --status` → **`exit 0`** : `[APPLIED] liminaire | 2218 mots` ; `TOTAL : applied=13/13, missing=0, drifted=0, mots=37692`.
3. `python -B Sources/Memoire/atelier/outils/verifie_memoire.py --partiel` → **`exit 0`** : `Vérification (partiel, deliverables=False) : PASS (unités=13, citations=830)` (`CA-01`, `CA-02`, `CA-03`, `CA-04` [`611/611`], `CA-05` [`29`], `CA-06`, `CA-07`, `CA-08`, `CA-10`, `CA-12` tous `PASS`).
4. `python -B Sources/Memoire/atelier/outils/ingere_corpus.py --verify` → **`exit 0`** : `Vérification OK : 3/3 PDF indexés, JSONL valides, glossaire conforme, 0 fuite de texte protégé.`
5. `python -B -m pytest -p no:cacheprovider Sources/Memoire/atelier/outils/test_outillage.py -q` → **`exit 0`** : `37 passed in 8.47s`.
6. `python -B -m pytest -p no:cacheprovider Sources/gabarit-pdf/test_gabarit_pdf.py -q` → **`exit 0`** : `19 passed in 13.20s`.

### 6.3 Sonde Typst isolée en `%TEMP%`, inspection PNG et isolation Git

- **Sonde Typst `%TEMP%`** (`assemble_memoire.run_assemble(..., md_only=False)`, répertoire temporaire `m5_rev_it2_probe_*` supprimé après vérification avec `PROBE_EXISTS=False`) :
  - **`total_pdf_pages = 143`** (`<= 150`), **`numbered_pdf_pages = 131`** (`<= 135`), `roman_pages = 10`, `unlabeled_pages = 2`.
  - **`00-liminaire.md = 10` pages arabes** (`lbl 1`–`lbl 10`) ; `Chapitre 1` débute exactement en haut de `lbl 11` (`pdf_p=23`).
  - **Inspection visuelle PNG (`200 DPI`)** :
    - `lbl 9` (`pdf_p021`) : `OIM`, `PKI` et `ESB` rendus proprement sans débordement ni collision de colonne.
    - `lbl 10` (`pdf_p022`) : `iPaaS` (`Plateforme d'intégration en service`) rendu sur 2 lignes nettes ; la formule `P1..P4, ∀M([i] ->* M) ∃M' : M ->* M' ∧ M'(o) = 1, M(o) ≤ 1` passe à la ligne proprement après `∧` sans aucune troncature ; le tableau `Notations formelles` s'achève entièrement sur `lbl 10`.
- **Isolation Git & livrables `M6`** : `Compendium/Memoire.md`, `Compendium/Memoire.pdf` et `Sources/Memoire/atelier/build/` absents (`exists=False`) ; `git status --porcelain Compendium Tomes Sources Sources/Memoire/PRD.md Sources/Memoire/PLAN.md` et `git ls-files -- Sources/Memoire/atelier/corpus-pdf Sources/Memoire/atelier/corpus-texte Sources/Memoire/atelier/build` strictement vides (`exit 0`), exclusions `.gitignore` confirmées par `git check-ignore -v`.

### 6.4 Micro-observations factuelles résiduelles (non bloquantes)

1. **[Mineur]** Dans `Sources/Memoire/atelier/index/glossaire-sigles.json`, l'entrée `formal_notations` pour `P1..P4` omet `, M(o) \le 1` dans son champ `latex` (alors que `00-liminaire.md:L143`, `ch04` et `annexe-b` portent bien la formule complète conforme à Weske p. 374), et l'entrée `iPaaS` porte `"Plateforme d'intégration en tant que service"` tandis que `00-liminaire.md:L121` adopte la forme concise `"Plateforme d'intégration en service"` (cohérente avec `IaaS` en `L119`).
2. **[Mineur — héritage Itération 1]** Les constats mineurs résiduels de la Section 2 (chaînes `$VIRTUAL`/`$GOAT` dans `Fig-3.5.svg`, micro-césure `C–/D` au `Tableau 7.1`, `RAMI 4.0` vs `RAMI4.0`, `13` vs `14` notations, et proscription d'`ingere_corpus.py --force`) demeurent inchangés et sans incidence sur la clôture de `M5`.

### 6.5 Verdict final d'Itération 2

**Verdict** : **`APPROVE`** — Tous les écarts de l'Itération 1 (`PKI`, formule `Lazy Soundness`, `ESB`, `iPaaS`, `OIM`) sont corrigés sans régression volumétrique (`2 218` mots liminaire, `37 692` mots cumulés) ni dérive de pagination (`131` p. numérotées / `143` p. totales). Le jalon **M5** est **clos et approuvé** pour l'engagement du jalon **M6**.
