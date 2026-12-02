# Journal d'ancrage atomique Wyvern G2 — Chapitre 31 (`ch31`)

- **Unité auditée :** `Sources/Compendium/ouvrage/manuscrit/11 - Partie XI/Chapitre 31.md` (`5 578` mots de prose selon `verifie_manuscrit.py`, plage `[4 775, 5 605]`)
- **Base documentaire fermée :** `Compendium/ouvrage/sources/ch31-sources.md` (`[1]`–`[10]` en statut `L+`, `2` exclusions `statut F`) ; textes intégraux `Compendium/ouvrage/recherche/corpus_l_plus/SRC-*.txt` ; registres `Compendium/ouvrage/registre/*.json` ; protocole `Compendium/ouvrage/specs/protocole-mlr-compendium.json` (`MLR-PRISMA-SCR-COMPENDIUM-2027-V1.0`) ; barrière `G0` (`Compendium/ouvrage/aq/rapports-g0.json`) ; index heuristique interne `Corpus/Tome 1..8*.md` (`AO-02`)
- **Date de référence et de gel :** `2026-12-02` (`2 décembre 2026`)
- **Auditeur indépendant (`AO-07`) :** `wyvern-b5-2` (enrichissement Option C1a `comp-lot3`)
- **Passe G2 initiale (supportés)** : 11
- **Rectifications et enrichissements appliqués lors de la passe G2, de la Vague 2 et de l'Option C1a :** 23
- **Verdict final — supportés :** 34 / 34 (100,0 %)

---

## 1. Synthèse des rectifications appliquées dans `Chapitre 31.md`

Toutes les formulations divergentes, sur-attribuées ou mélangeant le corpus `L+` fermé avec les séries complémentaires du Corpus interne relevées lors de la passe initiale ont été réancrées ou reformulées prudemment directement dans [Chapitre 31.md](file:///c:/Github/Agentique/Compendium/ouvrage/manuscrit/11%20-%20Partie%20XI/Chapitre%2031.md), sans altérer les invariants `CA-01`..`CA-22`, en préservant les `owned_concepts` (`trajectoires-adaptatives-dapp`, `vingt-sept-signaux-veille-sig`, `quinze-portes-homologation-por`, `trajectoire-90j-18m-p1-p3`, `feuille-de-route-phases-90-jours-indicateurs`, `trajectoire-consolidation-standards-2027-2028`, `priorites-90-jours-gouvernance`, `tri-prospectif-peremption-feuilles-route`, `frontiere-capacites-metr-veille`, `modele-maturite-5-niveaux-dimensions`, `horizon-2027-2032-tri-prospectif`), l'ensemble des renvois `[1]`–`[10]` et le calibrage (`5 256` / `5 541` mots dans `[4 775, 5 605]`) :

1. **Séparation stricte entre `SRC-025.txt` (`[8]`) et la série `METR Time Horizons v1.1` du Corpus (`L94`, `L96`, `L108`, `L125`) :** dissociation entre l'étude `arXiv:2503.14499v4` (`10 juillet 2026` `[8]`, `170` tâches `2019–2025`, temps de doublement de `207 jours` à `50 %` / `204 jours` à `80 %` et recul d'un facteur `4` à `6` entre `50 %` et `80 %`) et la mise à jour ultérieure `Time Horizons v1.1` consignée uniquement au Corpus (`8 septembre 2026`, `Tome 3 § 49.2` et `Tome 4 § 6.1`, hors `L+` fermé : `Claude Mythos Preview` à `17,4 h` vs `3,1 h`, saturation `> 16 h`, arrêt en septembre `2026`, doublement `~129 j` / `~188 j`) ; rattachement des `219` failles et `2 385` traces à deux prépublications lues par résumé au Corpus (`Tome 3 § 49.2`).
2. **Exclusions `statut F`, normes payantes et périmètre des citations (`L7`, `L23`, `L25`, `L31`, `L33`, `L65`, `L71`, `L78`–`L80`, `L90`, `L98`, `L100`) :** dissociation de l'exclusion `AMF` (`lautorite.qc.ca` `HTTP 403`) et des remplacements `publications.europa.eu` (`[6, 7]`) ; attribution exacte de `[10]` (`MCP`) et de `[6, 7]` (`EU AI Act`) dans le `Tableau 31.1` ; mention explicite du `statut F` pour `IEC 61508`, `EN 18286:2026`, `ISO/IEC 42001` et les textes `AMF`/`CRE-IA-QC`, ainsi que du recours à des sources secondaires pour `GB/Z 185-2026` (`Tome 3 § 11.7`) et de la portée limitée aux administrations publiques d'`EO 14412` (`[3]`) et d'`AMOPS` ; précision du passage à `10 jours` de réutilisation domaine/IP au `15 mars 2029` (`[2]`).
3. **Qualification des synthèses SSOT, calibrations `FEDS`/`EMA` et légende `Figure 97` (`L17`, `L42`, `L46`, `L50`, `L54`, `L60`, `L67`, `L71`, `L73`, `L100`, `L104`, `L125`, `L134`) :** qualification explicite de l'horizon `6–24 mois` (`Tome 4 § 25.1`, `Tome 7 § 12.4`), de l'évaluation artificielle `FEDS`/`EMA` (`Borealis-Bench`, `seed=20261119`, `DC-P12`, hors `L+`), de la cible `POR-003 < 10 s` (`FEDS`), des seuils `SIG-013`/`SIG-016` et de l'absence de validation empirique du modèle `5×5` (`Tome 2, chapitre 14`, `Tome 4 § 2.5.1`) ; rectification de la légende `Figure 97` (`14` initiatives sans regret dès `P1` sur `29` au total `P1–P3`), de `SIG-109` (`plans de transition climatique TBD` de `B-15` et télématique) et du décompte des `40` entrées de lacunes (`Tome 1 § 49.12`).
4. **Adaptation éditoriale au titre directeur *Interopérabilité et Automatisation Agentique au sein des écosystèmes d'entreprise* (`L1`, `L3`, `L5`, `L17`, `L21`, `L54`, `L102`–`L106`, `L123`) :** synchronisation exacte de `L1` sur `specs/manifest.json` (`ch31`), recadrage sur le pilotage pluriannuel de l'interopérabilité et de l'automatisation des systèmes d'entreprise (`ERP`, `CRM`, `ITSM`, `SoR`, `IT/OT` sous `Simplex`), élargissement multisectoriel « entreprise ou administration » (`L21`), arrimage explicite de la dimension `interopérabilité` du modèle `5×5` aux échelles `LCIM` et `ISO 11354` (`registre/concordance-taxonomies.json`), maintien de la vedette `CA-07` `trajectoire adaptative sous seuils` (`L5`, `L15`) et d'`INI-015` (extinction `CUA` sous `12 mois`).
5. **Enrichissement Option C1a (`§ 31.2.1` `L82` & `§ 31.2.2` `L113`) :** intégration dès le jalon `J1` (`90` jours) de la découverte empirique des processus critiques candidats par fouille de traces en lecture seule hors requête directe `SoR` (`← Chapitre 14`), et alignement de la dimension `orchestration` de la grille analytique de maturité `5×5` sur la montée de la couche d'orchestration d'entreprise (des flux cloisonnés en `Niveau 1` à l'articulation gouvernée *Process Mining* / `DMN` / `BPMN` / agents bornés en `Niveaux 3–5`) (`5 578` mots dans `[4 775, 5 605]`).

---

## 2. Inventaire atomique et confrontation aux sources `L+` (`C31-01` à `C31-34`)

### Section 31.0 — Titre, question directrice et résumé (`L1–L7`)

- **C31-01 (`L1`, `L3`)** — *Affirmation :* Titre et question directrice encadrant l'évolution pluriannuelle (`90` jours à `2028–2035`) de l'interopérabilité et de l'automatisation agentique au sein des écosystèmes d'entreprise face aux standards ouverts et aux suites captives (`A`/`B`/`C`), via `DAPP`, `15` portes `POR` et `27` signaux `SIG`.
  - **Appui vérifié :** `specs/manifest.json` (`ch31`, `D11`, `SUB_D11_01`), `registre/matrice-exig-prr-c40.json` (`dapp_por_15`, `dapp_sig_27`, `dapp_ini_43`).
  - **Passe initiale :** conforme · **Action :** aligné sur `manifest.json` (Vague 2) · **Verdict : supporté**

- **C31-02 (`L5`)** — *Affirmation :* Le stock mondial de calcul effectif progresse d'environ `10×` par an (`1,5×` par dollar × `3×` algorithmique × `2,5×` en capital = `11,25×` prudemment arrondi à `10×` `[9]`), tandis que la méthode `DAPP` (`[1]`) couplée à `STPA` remplace les prévisions figées.
  - **Appui vérifié :** `SRC-001.txt` (`L160` note 2 : `1.5 * 2.5 * 3 = 11.25, which we round down to 10× per year`), `SRC-112.txt` (`L23–L31`, `L78–L86`), `registre/faits-empiriques.json` (`FACT-COMPUTE-10X`).
  - **Passe initiale :** conforme · **Action :** aucune · **Verdict : supporté**

- **C31-03 (`L7`)** — *Affirmation :* Clause de non-avis juridique et réglementaire (`AO-05`) au gel du `2 décembre 2026` ; textes primaires archivés en `L+`, tandis que `eur-lex.europa.eu` (compensé par `publications.europa.eu` `[6, 7]`) et `lautorite.qc.ca` (`HTTP 403`) sont consignés en Statut F sans contournement (exclusions consignées dans les fiches bibliographiques et le registre des exclusions de l'Annexe A).
  - **Appui vérifié :** `sources/ch31-sources.md` (`L5`, `L64–L84`, `L121–L124`), `recherche/registre-statut-f.json` (`L29–L37`, `L62–L70`), `SRC-060.txt` (`[6]`), `SRC-061.txt` (`[7]`).
  - **Passe initiale :** écart rectifié · **Action :** dissocié les archives `publications.europa.eu` (`[6, 7]`) de l'exclusion `AMF` ; révision `REV-04` : remplacement des chemins internes d'atelier par leurs intitulés éditoriaux (`Annexe A`, `Annexe C`, `Annexe D`, `PRD-L4-015`), ajout explicite d'`EXIG-CON-30` (`PRD-L4-019`) et explicitation de `POR-006`, `POR-012`, `POR-013` (`PRD-L4-028`) · **Verdict : supporté**

### Section 31.1.1 — Limites des feuilles de route statiques et méthode `DAPP` (`L11–L17`)

- **C31-04 (`L13`)** — *Affirmation :* Sous incertitude profonde, aucun consensus probabiliste n'existe sur l'évolution du marché ou l'émergence d'un `CRQC` (`[3, 4]`), de sorte qu'une feuille de route optimisée pour un scénario unique génère des actifs échoués (`[1]`).
  - **Appui vérifié :** `SRC-112.txt` (`L76–L84`, `L221–L228`), `SRC-051.txt` (`L187–L205`), `SRC-052.txt` (`L179–L184`).
  - **Passe initiale :** conforme · **Action :** aucune · **Verdict : supporté**

- **C31-05 (`L15`)** — *Affirmation :* La méthode `DAPP` (Haasnoot, Warren et Kwakkel `[1]`) définit des points de bascule d'adaptation (`ATP`) et combine actions initiales sans regret, mesures préparatoires maintenant les options ouvertes, engagements conditionnels et signaux avancés (*signposts*) intégrant délai de mise en œuvre et coûts de transfert.
  - **Appui vérifié :** `SRC-112.txt` (`L27–L31`, `L78–L86`, `L146–L150`, `L237–L239`).
  - **Passe initiale :** conforme · **Action :** aucune · **Verdict : supporté**

- **C31-06 (`L17`)** — *Affirmation :* Le cadre retient un horizon préparatoire indicatif de `6` à `24 mois` (`Tome 4 § 25.1`, `Tome 7 § 12.4`) pour anticiper les bascules (`PQC`, remplacement des `CUA` par interfaces API typées en arithmétique décimale exacte, cloisonnement des six substrats) avant les butées externes `[3, 4, 5]`, et couple `DAPP` à `STPA`.
  - **Appui vérifié :** `Corpus/Tome 4` (`§ 25.1`, `L4930`), `Corpus/Tome 7` (`§ 12.4`, `L1828`), `SRC-051.txt` (`[3]`), `SRC-052.txt` (`[4]`), `SRC-065.txt` (`[5]`).
  - **Passe initiale :** écart rectifié · **Action :** attribué explicitement l'horizon `6–24 mois` au cadre interne (`Tome 4 § 25.1`, `Tome 7 § 12.4`) et précisé `interfaces API typées en arithmétique décimale exacte` · **Verdict : supporté**

### Section 31.1.2 — Désynchronisation des trois horloges, hypothèses `H1–H6` et scénarios (`L19–L36`, Tableau 31.1)

- **C31-07 (`L21`)** — *Affirmation :* Collision entre trois horloges (éditeurs trimestrielle, standards annuelle, régulateurs pluriannuelle) ; la proposition acceptée `MCP SEP-3398` (`14 octobre 2026`) instaure un cycle semestriel au dernier mardi de mars et de septembre, reportant au `30 mars 2027` l'échéance visée en décembre `2026` (`[10]`), tandis que les groupes `IETF` publient des jalons sujets à révision.
  - **Appui vérifié :** `SRC-082.txt` (`L6`, `L13–L17`, `L31`, `L203`), `Corpus/Tome 3` (`§ 49.3`, `L26784–L26809`).
  - **Passe initiale :** conforme · **Action :** aucune · **Verdict : supporté**

- **C31-08 (`L23`)** — *Affirmation :* Le *Ballot SC-081v3* (`CA/Browser Forum` `[2]`) abaisse la validité `TLS` maximale à `100 jours` au `15 mars 2027` puis à `47 jours` au `15 mars 2029` (et la réutilisation de validation domaine/IP à `100 jours` en `2027` puis `10 jours` au `15 mars 2029`) ; `BSIF E-23` entre en vigueur le `1er mai 2027` (`[5]`), le Règlement `(UE) 2026/1744` fixe l'Annexe III de l'`EU AI Act` au `2 décembre 2027` (`[6, 7]`) et `G7 CEG` / `NIST IR 8547` cadrent la transition `PQC` financière sur `2030–2035` (`[3, 4]`).
  - **Appui vérifié :** `SRC-053.txt` (`L199–L205`, `L1322–L1324`, `L2189–L2200`), `SRC-065.txt` (`L31`), `SRC-060.txt` (`L7331–L7339`), `SRC-061.txt` (`L709–L713`, `L1851`), `SRC-051.txt` (`L688–L692`), `SRC-052.txt` (`L189–L198`).
  - **Passe initiale :** écart rectifié · **Action :** rattaché explicitement le seuil `10 jours` de réutilisation domaine et IP à l'échéance du `15 mars 2029` (`[2]`) et scindé la phrase selon `CA-05` · **Verdict : supporté**

- **C31-09 (`L25`, `L27`)** — *Affirmation :* Risque de capture propriétaire dès `2027` ; six hypothèses falsifiables `H1–H6` issues de la synthèse du Corpus (`Tome 3 § 4.5`, `Tome 4 § 2.2`), trois issues géopolitiques incluant `GB/Z 185-2026` (source secondaire au Corpus sans texte officiel `L+`, `Tome 3 § 11.7`), et découplage protocolaire `ADR-004`.
  - **Appui vérifié :** `Corpus/Tome 3` (`§ 11.7`, `L5150–L5349`), `Corpus/Tome 4` (`§ 2.2`, `L413–L431`), `registre/matrice-exig-prr-c40.json` (`ADR-004`).
  - **Passe initiale :** écart rectifié · **Action :** attribué explicitement `H1–H6` et `GB/Z 185-2026` à la synthèse du Corpus et précisé l'absence de texte officiel `L+` pour `GB/Z 185-2026` · **Verdict : supporté**

- **C31-10 (`L29–L36`, Tableau 31.1)** — *Affirmation :* Confrontation des scénarios non probabilisés `A` (*Socle étendu*), `B` (*Archipel propriétaire*), `C` (*Blocs souverains*) et synthèse exploratoire `EMA` (`3 000` `LHS`, `DC-P12`).
  - **Appui vérifié :** `Corpus/Tome 4` (`§ 8.6`, `L1513`), `SRC-082.txt` (`[10]` pour `MCP`), `SRC-051.txt` / `SRC-052.txt` (`[3, 4]`), `SRC-060.txt` / `SRC-061.txt` (`[6, 7]` pour `EU AI Act`), `registre/ancres-chronologiques.json` (`2026-LOI25-ART12-1`, `ANC-009`).
  - **Passe initiale :** écart rectifié · **Action :** rattaché `[10]` uniquement à `MCP` (colonne `B`) et `[6, 7]` uniquement à `EU AI Act` (colonne `C`) · **Verdict : supporté**

### Section 31.2.1 — Trajectoires `DAPP`, `43 INI × 15 POR × 27 SIG` et rampe `90 j → 18 m` (`L38–L86`, Tableau 31.2, Figures 97–98)

- **C31-11 (`L42`, `L44`)** — *Affirmation :* Sous `EXIG-DAPP-01`, l'évaluation exclusivement artificielle exploratoire `FEDS`/`EMA` (`Borealis-Bench/feds-ema/modele_ema_trajectoires.py`, hors corpus `L+` fermé, `3 000` `LHS`, `seed=20261119`, `DC-P12` plafonnant `C07` à `65,0 %`, `Tome 4 § 8.6`) désigne le parcours `B` comme décision robuste (`92,53 %`, `95,70 %` gagnés, regret `p95 = 0,000` max `2,689`, `TCO 1,458`, transfert `1,319`, dette `39,13`, réversibilité `9,68 m.`, verrouillage `32,11/100`, exposition `14,44/100`) face à `A` (`TCO 1,233`, `X2 = +0,7531`, `18,10 %`, regret `13,858`) et `C` (`verrouillage 20,90/100`, `exposition 8,18/100`, `TCO 1,901`, dette `55,29`, `X8 = +0,7375`), avec bascule vers `CAP-027/033/034/041` dès `X34 ≥ 0,386`.
  - **Appui vérifié :** `Corpus/Tome 4` (`§ 8.6`, `L1513` ; `§ 25.6`, `L5021`), `Corpus/Tome 5` (`L1662`).
  - **Passe initiale :** écart rectifié · **Action :** qualifié explicitement le banc `FEDS`/`EMA` d'évaluation artificielle hors corpus `L+` fermé sans étude de cas humaine et scindé la phrase selon `CA-05` · **Verdict : supporté**

- **C31-12 (`L46`, `L48`)** — *Affirmation :* Le portefeuille SSOT (`registre/matrice-exig-prr-c40.json`) consolide `43` initiatives (`INI-001..029` et `INI-041..054`, tranche `030–040` réservée) couvrant `52` capacités en opérationnalisant le principe `DAPP` (`[1]`) : `29` sans regret (`67 %`) et `14` conditionnelles (`33 %`) ; au **Palier `P1` (`2028–2029`)**, `14` sans regret (`INI-001..014`) érigent le noyau possédé (dont passerelle aux cinq contrôles `CAP-022`), complétées par `INI-015` (extinction `CUA` sous `12 mois` en `B`/`C`).
  - **Appui vérifié :** `registre/matrice-exig-prr-c40.json` (`dapp_ini_43`, `cap_52`), `SRC-112.txt` (`[1]`), `Corpus/Tome 4` (`L4700–L4708`), `Corpus/Tome 5` (`L1629`).
  - **Passe initiale :** écart rectifié · **Action :** dissocié le principe méthodologique `[1]` du décompte SSOT `43 INI`/`52 CAP` et scindé le paragraphe selon `CA-05` · **Verdict : supporté**

- **C31-13 (`L50`)** — *Affirmation :* Au **Palier `P2` (`2030–2032`, Stade `3`)**, `9` initiatives sans regret (`INI-016..024`) déploient sémantique, mémoire bi-temporelle, topologies bornées, `PQC` hybride (`ML-DSA`, `SLH-DSA` `[3]`) dans la fenêtre prioritaire `G7` (`[4]`), continuité bimodèle, lecture ouverte sous cible réglementaire `99,5 %` (`POR-008`), `chargeback`, comptabilité carbone et miroir, avec `5` options propres (`INI-025..029`) et `INI-053`/`INI-054`.
  - **Appui vérifié :** `registre/matrice-exig-prr-c40.json` (`dapp_ini_43`, `POR-008`), `SRC-051.txt` (`L289–L292`, `[3]`), `SRC-052.txt` (`L196–L198`, `[4]`), `Corpus/Tome 4` (`L4705`, `L4782`), `Corpus/Tome 5` (`L1630`).
  - **Passe initiale :** écart rectifié · **Action :** ajouté le renvoi `[3]` pour `ML-DSA`/`SLH-DSA` et qualifié `99,5 %` de cible réglementaire du cadre (`POR-008`) · **Verdict : supporté**

- **C31-14 (`L52`)** — *Affirmation :* Au **Palier `P3` (`2033–2035`)**, postérieur au `30 juin 2033`, consolidation du Stade `3` et Stade `4` sélectif hors gestion privée et conformité interne ; `4` initiatives sans regret (`INI-041..044`) et `6` conditionnelles (`INI-045..050`), pilotées transversalement par `INI-051` et `INI-052`.
  - **Appui vérifié :** `registre/matrice-exig-prr-c40.json` (`dapp_ini_43`), `registre/concordance-taxonomies.json` (`L137`), `registre/ancres-chronologiques.json` (`ANC-109..111`), `Corpus/Tome 5` (`L1631–L1632`).
  - **Passe initiale :** conforme · **Action :** aucune · **Verdict : supporté**

- **C31-15 (`L54`, `L56`)** — *Affirmation :* Selon `EXIG-DAPP-03`, franchissement sur preuves devant `15` portes (`POR-001..009`, `POR-011..014`, `POR-015`, `POR-016` dans `matrice-exig-prr-c40.json`) : `POR-001` (`E-23` `[5]`, `0` secret, `TLS 47 j` `[2]`), `POR-002` (`6` substrats), `POR-003` visant `< 10 s` sous calibration artificielle `FEDS` (`Borealis-Bench`, hors `L+` fermé : `99,95 %`, `TTL ≤ 5 s` vs `15 min`), `POR-004` (`CPO`), `POR-005..009`, `POR-011..014`, `POR-015` (`< 60 s`) et `POR-016` (`CPO`, `2` trimestres déficitaires).
  - **Appui vérifié :** `registre/matrice-exig-prr-c40.json` (`dapp_por_15`), `SRC-065.txt` (`[5]`), `SRC-053.txt` (`[2]`), `Corpus/Tome 4` (`§ 24.5`, `L4877`), `Corpus/Tome 5` (`L1629`, `L1662`).
  - **Passe initiale :** écart rectifié · **Action :** rattaché les `15` portes à `matrice-exig-prr-c40.json` et qualifié `POR-003 < 10 s` de cible issue d'une calibration artificielle `FEDS` hors corpus `L+` fermé · **Verdict : supporté**

- **C31-16 (`L58`, `L60`, Figure 97)** — *Affirmation :* La `Figure 97` (`SCH-31-01.svg`) illustre le tronc commun de `29` initiatives sans regret amorcé au Palier `P1` (`14` en `P1`, `9` en `P2`, `4` en `P3`, `2` transversales ; `Z1`), la bifurcation `A`/`B`/`C` (`92,53 %`, `Z2`) et l'observatoire des `27` signaux couplé à `POR-015` et `POR-016` (`Z3`).
  - **Appui vérifié :** `specs/manifest.json` (`ch31`, `SCH-31-01`), `schemas/SCH-31-01.svg`, `registre/matrice-exig-prr-c40.json` (`dapp_ini_43`).
  - **Passe initiale :** écart rectifié · **Action :** corrigé la légende `L60` pour indiquer que les `29` initiatives sans regret s'amorcent au Palier `P1` (`14` en `P1`, `9` en `P2`, `4` en `P3`, `2` transversales) · **Verdict : supporté**

- **C31-17 (`L62–L67`)** — *Affirmation :* Sous `EXIG-DAPP-04`, `27` signaux (`SIG-001..017` et `SIG-101..110`), arbitrage sous `30 jours`, journal à `7` champs : `10` réglementaires (`[6, 7]`, `SIG-102` `AMF` en `statut F`, `SIG-109` plans climatiques `TBD` de `B-15` et télématique), `8` normatifs (`[10]`), `4` cryptographiques (`[2, 3, 4]`) et `5` de capacité/marché (`SIG-013` seuil interne `> 95 %` sur `> 2 h` face à `METR` `[8]`, `SIG-016` trajectoire haute AIE du Corpus `1 700 TWh` en `2035`).
  - **Appui vérifié :** `registre/matrice-exig-prr-c40.json` (`dapp_sig_27`), `Corpus/Tome 4` (`§ 25.2–25.4`, `L4945–L5009`), `SRC-060.txt` / `SRC-061.txt` (`[6, 7]`), `SRC-082.txt` (`[10]`), `SRC-051.txt` / `SRC-052.txt` / `SRC-053.txt` (`[2, 3, 4]`), `SRC-025.txt` (`[8]`).
  - **Passe initiale :** écart rectifié · **Action :** aligné `SIG-109` sur `dapp_sig_27`, mentionné le `statut F` d'`AMF` sur `SIG-102`, qualifié `SIG-013` de seuil interne face à `[8]` et rattaché `1 700 TWh` au Corpus AIE · **Verdict : supporté**

- **C31-18 (`L69`)** — *Affirmation :* Exigence `EXIG-DAPP-02` : interdiction d'écriture en production avant le verrouillage simultané des six priorités des `90` premiers jours (`13` semaines, Porte `1` / `J1`, avant le `1er mai 2027` `[5]` et en préparation du `2 décembre 2027` `[7]`).
  - **Appui vérifié :** `Corpus/Tome 7` (`§ 12.2`, `L1760–L1792`), `Corpus/Tome 2` (`§ 15.2`, `L6679–L6694`), `SRC-065.txt` (`[5]`), `SRC-061.txt` (`[7]`).
  - **Passe initiale :** conforme · **Action :** aucune · **Verdict : supporté**

- **C31-19 (`L71`, `L73`)** — *Affirmation :* Rampe `CRE-IA` (`0–3 m` `J1` `N0–N1`, `3–9 m` `J2` `E-23` `1er mai 2027` `[5]` et `MCP` `28 juillet 2027` `EXIG-MCP-22`, `9–18 m` `J2a` au plus tard `1er novembre 2027` préparant l'Annexe III et la référence publiée d'`EN 18286:2026` dont le texte payant relève du `statut F` avant le `2 décembre 2027` `[6, 7]`), `J3` (`Niveau 3` / `Stade 2`, `16` indicateurs `Tome 2 Tableau 61`, `11` risques `Tome 2 Tableau 62`), `J4` (`~36 m`) et `J5` (`~48 m`, `ISO/IEC 42001` en `statut F` sur la seule dimension Gouvernance).
  - **Appui vérifié :** `Corpus/Tome 2` (`§ 14.3`, `§ 15.1`, `Tableaux 58, 61, 62`, `L6581`, `L6625–L6769`), `registre/concordance-taxonomies.json` (`L122–L125`), `recherche/registre-statut-f.json` (`L117–L126`, `L216–L225`), `SRC-065.txt` (`[5]`), `SRC-060.txt` / `SRC-061.txt` (`[6, 7]`).
  - **Passe initiale :** écart rectifié · **Action :** rectifié le rôle préparatoire de `J2a` vis-à-vis de l'Annexe III et précisé le `statut F` d'`EN 18286:2026` et d'`ISO/IEC 42001` · **Verdict : supporté**

- **C31-20 (`L75–L82`, Tableau 31.2)** — *Affirmation :* Le `Tableau 31.2` arrime `J1–J5` et `P1–P3` (`DAPP-T5-01..06`) aux échéances externes `2018–2035` (`[2, 3, 4, 5, 6, 7, 10]`, plus repères `ancres-chronologiques.json`, en distinguant les textes `AMF`/`CRE-IA-QC`/`EN 18286`/`ISO 42001` en `statut F` et les échéances `EO 14412`/`AMOPS` propres aux administrations publiques).
  - **Appui vérifié :** `registre/ancres-chronologiques.json` (`ANC-001..046`, `ANC-101..121`, `DAPP-T5-01..06`), `SRC-051.txt` (`[3]`), `SRC-052.txt` (`[4]`), `SRC-053.txt` (`[2]`), `SRC-060.txt` (`[6]`), `SRC-061.txt` (`[7]`), `SRC-065.txt` (`[5]`), `SRC-082.txt` (`[10]`).
  - **Passe initiale :** écart rectifié · **Action :** ajouté les mentions explicites `statut F` et `adm. pub.` dans le `Tableau 31.2` et la date `12.1` en `Fondations` · **Verdict : supporté**

- **C31-21 (`L84`, `L86`, Figure 98)** — *Affirmation :* La `Figure 98` (`SCH-31-02.png`) visualise la désynchronisation des trois horloges (`Z1`), le sas `J0–J90` (`Z2`) et la rampe `J1–J5` jusqu'à `ACME`, `PQC` et `30 juin 2033` (`Z3`).
  - **Appui vérifié :** `specs/manifest.json` (`ch31`, `SCH-31-02`), `schemas/SCH-31-02.mmd`, `schemas/rendus/SCH-31-02.png`.
  - **Passe initiale :** conforme · **Action :** aucune · **Verdict : supporté**

### Section 31.2.2 — Tri épistémique, falaise `METR` et maturité `5×5` (`L88–L113`, Figure 99)

- **C31-22 (`L90`)** — *Affirmation :* Sous `EXIG-DAPP-05`, distinction entre **FAIT ÉTABLI** (au `2 décembre 2026`) et jalon **PROGRAMMÉ** (`BSIF E-23` `1er mai 2027` `[5]`, Annexe III `2 décembre 2027` `[7]`, `TLS 47 j` `15 mars 2029` `[2]`, échéances fédérales américaines `2030–2031` d'`EO 14412` `[3]` et expiration mécanique à `6 mois` des *Internet-Drafts* `IETF`).
  - **Appui vérifié :** `SRC-065.txt` (`[5]`), `SRC-061.txt` (`[7]`), `SRC-053.txt` (`[2]`), `SRC-051.txt` (`L206–L209`, `[3]`).
  - **Passe initiale :** écart rectifié · **Action :** ajouté le renvoi `[3]` et précisé la portée fédérale américaine d'`EO 14412` · **Verdict : supporté**

- **C31-23 (`L92`)** — *Affirmation :* Statuts **PROJETÉ** (`2030–2032` du `G7 CEG` `[4]`, `ANP`, `W3C Agent Trust`, `FIDO/AP2`) et **SPÉCULATIF** (`CRQC` `[3]`, boutade `claw`) ; vulnérabilité des plans figés illustrée par l'adoption de `MCP SEP-3398` (`14 octobre 2026`, reportant décembre `2026` au `30 mars 2027` `[10]`) et par la fusion antérieure d'`ACP` dans `A2A` (`← Chapitre 08`), avec requalification semestrielle.
  - **Appui vérifié :** `SRC-052.txt` (`[4]`), `SRC-051.txt` (`[3]`), `SRC-082.txt` (`[10]`, `SEP-3398`), `Chapitre 08.md`.
  - **Passe initiale :** conforme · **Action :** révision `REV-04` (`REF-005`) : suppression de la référence externe non indexée et réancrage sur la source `L+` `[10]` (`SRC-082`, `MCP SEP-3398`) et le renvoi interne `← Chapitre 08` · **Verdict : supporté**

- **C31-24 (`L94`, `L96`)** — *Affirmation :* L'étude `METR` (`Kwa et coll.`, `arXiv:2503.14499v4` `[8]`, `170` tâches `2019–2025` jusqu'à `o3`) mesure un doublement de `207 jours` à `50 %` (`204 jours` à `80 %`) et démontre une chute d'un facteur `4` à `6` (`~5×`) entre `50 %` et `80 %` ; la mise à jour ultérieure `METR Time Horizons v1.1` consignée au Corpus (`8 septembre 2026`, `Tome 3 § 49.2`, `Tome 4 § 6.1`, hors `L+` fermé) rapporte `Claude Mythos Preview` (`17,4 h` `[8,5–55 h]` à `50 %` vs `3,1 h` `[1,6–6,6 h]` à `80 %`), un plafonnement `> 16 h`, l'arrêt en septembre `2026` et un doublement de `~129 j` depuis `2023` (`~188 j` global).
  - **Appui vérifié :** `SRC-025.txt` (`L17`, `L68–L91`, `L238`, `L294–L295`, `[8]`), `Corpus/Tome 3` (`§ 49.2`, `L26748–L26764`), `Corpus/Tome 4` (`§ 6.1`, `L1154–L1156`).
  - **Passe initiale :** écart rectifié · **Action :** séparé rigoureusement les résultats vérifiés dans `SRC-025.txt` (`[8]`) des données ultérieures `Time Horizons v1.1` consignées au Corpus hors `L+` fermé · **Verdict : supporté**

- **C31-25 (`L98`)** — *Affirmation :* Deux prépublications de `2026` citées par résumé au Corpus (`Tome 3 § 49.2`, hors `L+` fermé) signalent `219` failles et contournements sur `10` bancs et des fuites/fraudes dans deux tiers des traces de deux des `15` bancs audités (`2 385` traces, scores de `0,45` à `1,00`) ; sur l'échelle `1–5` (`2028–2030`), priorité aux leviers déterministes (niveaux `2–3`) avant `Lean 4`/`TLA+` et *IA physique* sous `Simplex` (démarche préparatoire face à `IEC 61508`, norme payante en `statut F`).
  - **Appui vérifié :** `Corpus/Tome 3` (`§ 49.2`, `L26774`, `L27081–L27082`), `Corpus/Tome 4` (`§ 6.3`, `L1186–L1220`).
  - **Passe initiale :** écart rectifié · **Action :** attribué `219` failles et `2 385` traces aux deux résumés de prépublications du Corpus (`Tome 3 § 49.2`) et qualifié `IEC 61508` de norme payante en `statut F` en démarche préparatoire · **Verdict : supporté**

- **C31-26 (`L106`, `L108`)** — *Affirmation :* Modèle de maturité analytique `CRE-IA` (`Tome 2, chapitre 14`, proposition interne sans validation empirique externe `Tome 4 § 2.5.1`) croisant `5` niveaux (`1 Initial` à `5 Optimisé`, `3 Défini` à `~18 mois`) et `5` dimensions (dont `interopérabilité` adossée à `LCIM` et `ISO 11354`), borné à la dimension la plus faible, avec double cotation `kappa` (`100 %` classe élevée/`L4`, `20 %` autres classes), arrimé à `NIST AI RMF` et `ISO/IEC 42001` (norme payante en `statut F` : Niveau `3` déclaration d'applicabilité `§ 6.1.3`, Niveau `5` sur la seule dimension Gouvernance).
  - **Appui vérifié :** `Corpus/Tome 2` (`§ 14.1–14.3`, `L6511–L6582`), `Corpus/Tome 4` (`§ 2.5.1`, `L458–L460`), `registre/concordance-taxonomies.json` (`L109–L140`, `LCIM / ISO 11354 FEI`), `recherche/registre-statut-f.json` (`L216–L225`).
  - **Passe initiale :** écart rectifié · **Action :** précisé `Tome 2, chapitre 14`, l'adossement `LCIM`/`ISO 11354` de la dimension `interopérabilité`, le caractère analytique sans validation empirique et le `statut F` d'`ISO/IEC 42001` · **Verdict : supporté**

- **C31-27 (`L104`)** — *Affirmation :* Bilan des angles morts `2027–2032` : vide technique `C-15` sur l'organisme de normalisation des services bancaires ouverts (`Tome 1 § 32.1`), `40` entrées de lacunes (`Tome 1 § 49.12` : `11` du Vol. II, `22` numérotées du Vol. III dont `4` closes à leur source et `18` ouvertes ou partielles, `4` en prose, `3` absences de degré `3` sans cardinal exhaustif), `6` conditions d'inflexion d'ici `2032` (`Tome 1 § 49.11.4`), transmises avant revue annuelle et `30 juin 2033`.
  - **Appui vérifié :** `Corpus/Tome 1` (`§ 32.1`, `L7470–L7593` ; `§ 49.11.4`, `L11273` ; `§ 49.12`, `L11293–L11362`).
  - **Passe initiale :** écart rectifié · **Action :** remplacé l'approximation `> 40 lacunes non résolues` par le décompte exact vérifié dans `Tome 1 § 49.12` · **Verdict : supporté**

- **C31-28 (`L106`, `L108`, Figure 99)** — *Affirmation :* La `Figure 99` (`SCH-31-03.svg`) réunit le cône du tri épistémique et `40+` lacunes recensées (`Z1`), la falaise `METR` (`4–6×` `[8]` ; `17,4 h` vs `3,1 h` en série `v1.1` et `219` failles au Corpus, `Z2`) et la grille `5×5` bornée au maillon faible (`Z3`).
  - **Appui vérifié :** `specs/manifest.json` (`ch31`, `SCH-31-03`), `schemas/SCH-31-03.puml`, `schemas/rendus/SCH-31-03.svg`.
  - **Passe initiale :** écart rectifié · **Action :** aligné la légende `L108` sur la distinction entre `[8]` et la série `v1.1` / prépublications du Corpus · **Verdict : supporté**

- **C31-29 (`L110–L113`)** — *Affirmation :* Trois invariants exécutables du Chapitre 31 : (1) écriture bloquée à `J0–J90` avant les `6` fondations et arbitrage `A`/`B`/`C` ; (2) franchissement `P1 → P2 → P3` sur `15` portes `POR` (`< 10 s` cible synthétique `POR-003`, `< 60 s` `POR-015`) et arbitrage sous `30 jours` sur `27` signaux `SIG` ; (3) tri épistémique en `4` statuts, recalibrage `METR` `5` à `6` (`[8]`) et maturité `5×5` au maillon faible.
  - **Appui vérifié :** `SRC-025.txt` (`[8]`), `registre/matrice-exig-prr-c40.json`, `Corpus/Tome 4`, `Corpus/Tome 5`.
  - **Passe initiale :** conforme · **Action :** aucune · **Verdict : supporté**

### Section 31.3 — Exigences `EXIG-DAPP-01..06`, frontières et livrables (`L115–L134`, Tableau 31.3)

- **C31-30 (`L115–L128`, Tableau 31.3)** — *Affirmation :* Le `Tableau 31.3` synthétise `EXIG-DAPP-01` à `EXIG-DAPP-06` et leurs artefacts de preuve (`29`/`14` `INI-051` `X34 ≥ 0,386` `[1]`, `6` priorités `E-23` avant `1er mai 2027` `[5]`, `15` portes `POR`, `27` signaux `7` champs `30 jours` `[1]`, `40` entrées de lacunes et recalibrage `4–6×` `METR` `[8]`, `ACME` `100 j`/`47 j` `[2]` et `PQC` `NIST IR 8547`/`G7` `[3, 4]`).
  - **Appui vérifié :** `SRC-112.txt` `[1]`, `SRC-053.txt` `[2]`, `SRC-051.txt` `[3]`, `SRC-052.txt` `[4]`, `SRC-065.txt` `[5]`, `SRC-025.txt` `[8]`, `registre/matrice-exig-prr-c40.json`.
  - **Passe initiale :** écart rectifié · **Action :** aligné `EXIG-DAPP-05` sur `40` entrées de lacunes et `4–6×` `[8]` · **Verdict : supporté**

- **C31-31 (`L130`, `L132`)** — *Affirmation :* Frontières de non-redite (`CA-21`) en aval (`→` Ch03, Ch05, Ch06 `42` capacités, Ch07–09, Ch18, Ch25–26, Ch32) et en amont (`←` Ch01, Ch02, Ch12, Ch16, Ch18, Ch25–26, Ch33 `INI-043` `70 %`, Ch35 `EMA` `seed=20261119`).
  - **Appui vérifié :** `specs/manifest.json` (`ch31`, `owned_concepts`), `Corpus/Tome 4` (`L4733`), `verifie_manuscrit.py` (`CA-21`).
  - **Passe initiale :** conforme · **Action :** aucune · **Verdict : supporté**

- **C31-32 (`L134`)** — *Affirmation :* Cinq livrables (`43 INI × 15 POR × 27 SIG`, plan `13 semaines` + `J1–J5` `16` indicateurs, grille `5×5` `kappa`, rapport `EMA` `DC-P12`, registre trié des `40` entrées de lacunes et absences de degré `3` avant chaque revue annuelle et `30 juin 2033`) et transition vers le Chapitre 32.
  - **Appui vérifié :** `registre/matrice-exig-prr-c40.json`, `Corpus/Tome 1` (`§ 49.12`), `Corpus/Tome 2` (`Tableaux 55, 60, 61`), `Corpus/Tome 4` (`§ 8.6`).
  - **Passe initiale :** écart rectifié · **Action :** aligné le décompte du registre des lacunes sur les `40` entrées et absences de degré `3` · **Verdict : supporté**

- **C31-33 (`L17`, `L102`, § 31.1.1 & § 31.2.2 — cadrage Vague 2)** — *Affirmation :* La planification `DAPP` (`[1]`) régit la montée progressive de l'automatisation agentique au sein des écosystèmes d'entreprise devant les `15` portes `POR` jusqu'au repli `POR-015` en moins de `60 s`, tandis que la dissociation entre capacité d'*oracle* passif et agentivité orientée vers des buts et l'émergence de *group agency* par coordination (`Genewein et coll. [9]`) justifient d'encadrer cette automatisation sous la falaise de fiabilité `METR` (`50 %` face à `80 %` `[8]`) et dans l'enveloppe déterministe `80/20`.
  - **Appui vérifié :** `SRC-112.txt` (`[1]`), `SRC-025.txt` (`[8]`, `L68–91`), `SRC-001.txt` (`[9]`, `L939–962` *group agency*, `L1808–1832` oracle vs *agency*), `registre/matrice-exig-prr-c40.json` (`POR-015`).
  - **Passe Vague 2 :** intégré et vérifié · **Verdict : supporté**

- **C31-34 (`L82`, `L113`, § 31.2.1 & § 31.2.2 — enrichissement Option C1a)** — *Affirmation :* Dès le jalon `J1` (`90` jours, `EXIG-DAPP-02`), la découverte empirique des processus critiques candidats par fouille de traces en lecture seule hors requête directe `SoR` (`← Chapitre 14`) prévient toute agentification sur flux opaque ; la dimension `orchestration` de la grille analytique `5×5` aligne la couche d'orchestration d'entreprise des flux cloisonnés (`Niveau 1`) à l'articulation gouvernée *Process Mining* / `DMN` / enveloppes `BPMN`/durables / agents bornés (`Niveaux 3–5`).
  - **Appui vérifié :** Cadrage architectural interne (`Tome 2 ch. 14`, `EXIG-DAPP-02`, garde-fou `T5` sur la lecture seule hors `SoR`), `SRC-112.txt` (`[1]` actions préparatoires sans regret), `SRC-065.txt` (`[5]`), zéro source hors `SRC-001..SRC-135`.
  - **Passe Option C1a :** intégré et vérifié · **Verdict : supporté**
