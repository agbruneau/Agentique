# Audit de contenu du mémoire — 2026-12-01

## Périmètre

13 unités du manuscrit (`atelier/manuscrit/`), 29 figures (`atelier/figures/`), métadonnées d'assemblage (`assemble_memoire.py`, `manifest.json`). Les livrables `Memoire.md` et `Memoire.pdf` sont générés : ils ne sont corrigés que par reconstruction.

## Méthode

- Lecture intégrale du manuscrit, des annexes et des textes de figures.
- Vérification ciblée d'environ 60 assertions (chiffres, dates, dénombrements, définitions) contre `corpus-texte/*.jsonl`.
- Recomptage des citations (704 / 497 sections) et des entrées du glossaire (294).
- Cohérence interne texte / figures / tableaux / annexes.

## Synthèse

24 constats : 5 majeurs, 5 moyens, 14 mineurs. Aucune hallucination bibliographique : toutes les citations de section et de page vérifiées existent dans `corpus-index.json`. Les écarts portent sur la fidélité de formulation, la cohérence interne et la prudence des affirmations d'évaluation.

## Constats

| ID | Gravité | Localisation | Constat | Preuve | Correctif | Statut |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| AUD-01 | Majeure | Résumé, Abstract | Rendements décroissants affirmés « même au palier d'o3 » ; optimisation attribuée à « DeepSeek R1 / raisonnement ». | Huang, Preface p. xi : *même si* les capacités restaient au niveau d'o3 ; optimisation d'*entraînement* illustrée par DeepSeek. | E40, E42 | Corrigé |
| AUD-02 | Majeure | §2.2.1, §3.1.1 | Confusion entre les quatre notions (interfacing, connectivity, integration, interoperability) et les quatre degrés d'intégration. | Vernadat §3.1.2 p. 83–84 : deux listes distinctes. | E5, E9 | Corrigé |
| AUD-03 | Mineure | §6.3.3 | Vennaro « automatise 60 % ». | Huang §10.1.5 p. 311 : « vise jusqu'à 60 % ». | E32 | Corrigé |
| AUD-04 | Mineure | §6.3.1 | SWIFT « institué en 1977 ». | Vernadat §7.10.2 p. 285 : réseau ouvert en 1977. | E28 | Corrigé |
| AUD-05 | Mineure | §6.3.3 | FHIR « adossé à » HL7 V2.7. | Vernadat p. 283 : V2.7 complète FHIR. | E31 | Corrigé |
| AUD-06 | Mineure | §6.3.1 | Feedzai « +70 % d'acceptation ». | Huang p. 246 : +70 % de nouveaux clients intégrés (grande banque de détail). | E29 | Corrigé |
| AUD-07 | Mineure | §3.4.2 | AI16z « proche de 100 M$ ». | Huang p. 125 : pic de capitalisation. | E15 | Corrigé |
| AUD-08 | Mineure | §5.4.2, §6.3.1 | DORA « entré en vigueur le 17 janvier 2025 ». | Applicable depuis cette date ; compatible avec Huang p. 264. | E26, E30 | Corrigé |
| AUD-09 | Majeure | §4.5.2, Annexe B, §7.2.1 | Treillis de Soundness attribué aux « trois lemmes » ; `Relaxed` « viole » P1/P2. | Weske p. 377–378 : les lemmes 7.1–7.3 caractérisent ; les implications se déduisent ; Lazy peut violer P1–P4. | E19, E47, E38 | Corrigé |
| AUD-10 | Mineure | §4.1.3 | Classes de conformité BPMN imprécises. | Weske p. 211. | E17 | Corrigé |
| AUD-11 | Majeure | Ch. 1 | « Quatre verrous » jamais définis ; §1.3.2 parle de « six verrous ». | Collision avec Résumé et Fig. 1.3. | E1, E2 | Corrigé |
| AUD-12 | Moyenne | §3.1.1, §3.4.1, §7.3.1 | Énumérations annoncées « dix / dix / seize » mais incomplètes. | Vernadat p. 88–89, 175–176 ; 8 / 6 / 7 éléments listés. | E10, E13, E39 | Corrigé |
| AUD-13 | Moyenne | Fig. 3.2 | L4↔If.1 et L2↔If.3 contredisent Tableau 3.1, Annexe A et §3.2.1. | Cohérence interne. | E50 | Corrigé |
| AUD-14 | Moyenne | Ch. 1, 2, 3, 4, 7 | Tableaux appelés par numéro sans légende ; « Tableau ci-dessus » sans numéro. | Cohérence interne. | E4, E6, E7, E12, E14, E20, E35 | Corrigé |
| AUD-15 | Mineure | §6.1.1, §3.1.3 | `QuoteIssueTime` / `IssueQuoteTime` ; formulation obscure du corridor de KPI. | Weske p. 430 / 433. | E27, E11 | Corrigé |
| AUD-16 | Mineure | Ch. 4, Annexe C | « SysML 2 » vs « SysML v2 ». | Cohérence interne. | E18, E48 | Corrigé |
| AUD-17 | Mineure | Liminaire, Ch. 4 | ℕ₀ vs ℕ. | Weske Déf. 4.2 : ℕ inclut 0. | E16, E45 | Corrigé |
| AUD-18 | Mineure | §5.2.3, Annexe A | Renvois ambigus (« Table 7.2 », « §2.3.2 »). | Table de Vernadat vs section du mémoire. | E22, E46 | Corrigé |
| AUD-19 | Mineure | Fig. 7.1 | En-tête « Verrous (Ch. 1) » étiquette PC et SQD. | Cohérence interne. | E51 | Corrigé |
| AUD-20 | Mineure | `Memoire.md` (YAML) | Titre complet + sous-titre qui en répète la fin. | `assemble_memoire.py`, `build_yaml_header`. | E49 | Corrigé |
| AUD-21 | Majeure | Ch. 1, 2, 6, 7, liminaire | Validation empirique surévaluée (« validée », « prouve », « démontre », « Evaluated ») sans limite déclarée sur le caractère documentaire des cas. | Aucune expérimentation originale. | E3, E8, E33, E34, E37, E41, E43 | Corrigé |
| AUD-22 | Moyenne | Liminaire (sigles) | Développements télégraphiques et agrammaticaux ; SASM mal développé. | Vernadat p. xxi, 161 ; `glossaire-sigles.json`. | E44 | Corrigé |
| AUD-23 | Moyenne | Ch. 5 | Registre : « sûreté des corps », « lie droit BPM », « alignement des fins », « ruses sur la récompense », « chocs du milieu », « souci de l'humain », « durée de vie circulaire ». | Relecture linguistique. | E21, E23, E25 | Corrigé |
| AUD-24 | Mineure | Ch. 5, Ch. 7 | Anglicisme « régulé(s) ». | Relecture linguistique. | E24, E36 | Corrigé |

## Assertions vérifiées conformes

GOAT 97 %/88 % ; Arup HK$200 M / US$25,6 M, 15 virements ; vishing 3 s, 35 M$ (Brewster 2021), MGM ≈ 100 M$ ; pop-ups 86 %/47 % ; OWASP (Huang et 40 contributeurs) ; Olive 675 hôpitaux, 42 États, 100 M$ ; Dropzone 5–40 → 3 min ; WEF 75 M / 133 M d'ici 2030 ; Virtuals IAO 1 milliard ; GOAT 950 M$ ; Danske −60 %/+50 % ; HSBC 2–4×/−60 %/8 jours ; Klarna (2–3 M$ investis) ; Composabl mai 2024 ; Big Sleep oct. 2024 ; BlankBot juil. 2024 ; performatifs FIPA-ACL ; Smith 1980 ; Capability Framework niv. 6/11 ; R1 (MoE, MLA, sans modèle critique) ; FANUC/Yaskawa/Denso ; Jetson 275 TOPS ; DIGITS ; Open X-Embodiment 33 labos/22 morphologies ; Unitree ; Vernadat : 10 principes, 10 approches, EIF 2017/v2.0, LISI 0–5 et demi-échelons, LCIM/OIM/EIMM, ISO 15504:2001/33001, scénario A-Corp/B-Corp (4 ans, 100 000 u., 4 postes), Protocol Wars, ISO 20022, DICOM 22 parties, Chem eStandards, échelles de temps ISA-95 ; Weske : formule U, réduction multi-hit → U, Free Choice polynomial, 12 SIP, corridor KPI 84,6–93,6, suivi bimensuel, Mohan 2002, Burbeck, chiffres Disco ; Huang p. 24 « Development Tools » ; recomptage 704 citations / 497 sections ; glossaire 294 entrées.

## Observations sans correctif

- Chronologie EIF 2017 / v2.0 fidèle au corpus (exclusivité du corpus respectée).
- Titres H4 de la bibliographie volontaires (profondeur de la table des matières).
- `atelier/lots/` : brouillons historiques non resynchronisés ; le manuscrit fait foi.

## Validation finale

Reconstruction et vérification exécutées le 2026-12-01 après application des 24 correctifs (48 modifications ponctuelles du manuscrit, 2 figures, 1 outil) :

- `ingere_corpus.py --verify` : 3/3 PDF indexés, 0 fuite de texte protégé (code 0).
- `compile_figures.py --strict --check-only` : 29/29 figures valides ; Fig. 3.2 et 7.1 recompilées et inspectées (code 0).
- `assemble_memoire.py --all` : `Memoire.md` et `Memoire.pdf` régénérés (code 0) ; titre YAML désormais sans doublon avec le sous-titre.
- `verifie_memoire.py --strict --check-deliverables` : **PASS 12/12** (`CA-01` à `CA-12`), 830 citations valides, 0 source externe.
- Volumétrie : corps numéroté 35 856 mots, total 38 287 mots ; 145 pages PDF dont 133 numérotées (borne 135). Mots par unité : liminaire 2 431 ; ch01 3 777 ; ch02 4 925 ; ch03 4 918 ; ch04 6 081 ; ch05 4 832 ; ch06 4 837 ; ch07 3 164 ; bibliographie 882 ; annexes A–D 596 / 611 / 618 / 615.
- Recomptage des citations inchangé : 62 / 128 / 117 / 125 / 112 / 103 / 57 par chapitre (Weske 202 / 125 sections, Vernadat et al. 162 / 106, Huang 340 / 266), soit les 704 citations et 497 sections annoncées par la bibliographie.
- `pytest test_outillage.py` : 37 réussis ; `pytest test_gabarit_pdf.py` : 19/19.
- Isolation : `git status --porcelain Compendium Tomes Sources Sources/Memoire/PRD.md` vide.
- Contrôle visuel : voir `rapport-visuel-pdf.md`, section « Contrôle visuel post-audit de contenu ».

---

## Audit approfondi — Passe 2 (2026-12-01)

### Périmètre et méthode

- Relecture intégrale des 13 unités du manuscrit (`atelier/manuscrit/`), sans exception.
- Audit complet des 29 sources de figures (`atelier/figures/*.svg`, `*.puml`, `*.mmd`) et inspection visuelle des rendus PDF à `200 DPI` (`atelier/build/preview/`).
- Vérification exhaustive des 335 entrées de `atelier/index/glossaire-sigles.json` (`294` sigles/acronymes, `27` entités nommées, `14` notations formelles) contre `corpus-texte/*.jsonl` et `corpus-index.json`.
- Vérification de conformité typographique, structurelle et de pagination sur `Compendium/Memoire.pdf` (`pymupdf`) et de l'ensemble des 12 critères `CA-01` à `CA-12`.

### Synthèse Passe 2

**34 constats additionnels (`AUD-25` à `AUD-58`) : 8 majeurs, 13 moyens, 13 mineurs — tous corrigés (`34/34`).** Les anomalies majeures concernaient une confusion auteur/produit (`Vennaro`), 3 hallucinations de définition dans `glossaire-sigles.json` (`BlankBot`, `COMPOSER`, `VAA`) et 4 erreurs factuelles ou formelles dans les figures (`Fig-1.1`, `Fig-2.3`, `Fig-4.1`, `Fig-4.6`/`Fig-7.2`). Par ailleurs, `Composabl` (`Fig-6.2.puml`) a été vérifié conforme au nom propre de la plateforme (`Huang, 2025, §5.6.5, p. 160`).

### Constats Passe 2 (`AUD-25` à `AUD-58`)

| ID | Gravité | Localisation | Constat | Preuve corpus / vérification | Correctif appliqué | Statut |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| AUD-25 | Majeure | `ch06` (§6.3.3), `Fig-6.4.puml` | `Vennaro` présenté comme un produit concurrent d'Olive. | Huang §10.1.5 p. 311 : Nicholas Vennaro est un auteur cité à propos des cobots administratifs. | Reformulé dans `ch06` (« cobots administratifs examinée par Vennaro ») et `Fig-6.4.puml` (`Cobots admin. · Olive`). | Corrigé |
| AUD-26 | Majeure | `glossaire-sigles.json` (`BlankBot`) | Défini comme « Security Research Agent » (`§6.3.5`). | Huang §6.3.6 p. 180–181 : cheval de Troie bancaire Android. | Remplacé par `Android Banking Trojan` (`§6.3.6`). | Corrigé |
| AUD-27 | Majeure | `glossaire-sigles.json` (`COMPOSER`) | Défini comme « Oncology Decision Agent ». | Huang §10.1.2 p. 307 : système prédictif de sepsis à UC San Diego. | Remplacé par `Sepsis Prediction System (UC San Diego)`. | Corrigé |
| AUD-28 | Majeure | `glossaire-sigles.json` (`VAA`) | Défini comme « Virtual Agent Authorization ». | Huang §8.2.2 p. 245 : *Visa's Advanced Authorization*. | Remplacé par `Visa Advanced Authorization` et explicité en `ch06`. | Corrigé |
| AUD-29 | Majeure | `Fig-1.1.svg` | Courbe de saturation du pré-entraînement étiquetée `Pré-entr. (o3)` alors qu'`o3`/`R1` illustrent `Test-time compute`. | Huang Preface p. xi, §4.1.3 p. 106–107. | Étiquettes rétablies (`Pré-entr. (saturation)` et `Test-time compute (o3 · R1)`), placement ajusté et vérifié à 200 DPI. | Corrigé |
| AUD-30 | Majeure | `Fig-2.3.svg`, `ch02` (§2.3.2) | Hiérarchie inversée `Digital Workers → AI Agents` et collision notationnelle `L1–L5`/`L6+` avec les couches `L1–L7`. | Huang §8.3.1 p. 260–263 : `AI Agents (1–5) → Digital Workers → Multi-Agent Ecosystems (6–11)`. | Axe et paliers corrigés dans `Fig-2.3.svg` (`Niv. 1–5` / `Niv. 6–11`) et `ch02:L78` ; légende `![Figure 2.3 — ...]` maintenue (gelée par `PRD.md` pour `CA-05`). | Corrigé |
| AUD-31 | Majeure | `Fig-4.1.svg` | Diagramme d'états YAWL omettant `enabled`, traitant `enable` comme état et rattachant `rem` à `exit`. | Weske Fig. 4.58–4.59 p. 193–194, Déf. 4.12 p. 197. | 4 états exacts (`init`, `enabled`, `running`, `terminated`) et transitions conformes. | Corrigé |
| AUD-32 | Majeure | `Fig-4.6.svg`, `Fig-7.2.svg` | `Fig-4.6` inventait un nœud `CF` inexistant (`ABDBDCF`) ; `Fig-7.2` réduisait `B→C ‖ D→E` à `B‖D`. | Weske Fig. 4.114 & §4.8.5 p. 255. | Graphe acyclique `B→C ‖ D→E`, cycle `B↔D`, arc `D→C` et trace `⟨A,B,D,B,D,C,F⟩` corrigés dans `Fig-4.6` et `Fig-7.2`. | Corrigé |
| AUD-33 | Moyenne | `ch05` (§5.4.1), `Fig-5.4.svg`, `annexe-d` | « audits de code » (faux-sens), « coupe-circuits auto », `24/7` attribué à `Autonomous Worker`, abréviation `Disj.`. | Huang §5.3.3–5.3.5 p. 148–151 (`24/7` relève d'`Autonomous Organization` ; *algorithmic audits and bias checks*). | Corrigé en `en continu` / `Action cont. bornée` / `exécution continue bornée`, `audits algorithmiques et vérifications de biais`, `6 gardes · Kill sw.`. | Corrigé |
| AUD-34 | Moyenne | `ch06` (§6.1.2) | *Domain randomization* rattaché à `§11.3.1` ; mentions `RGB-D` et latence absentes de `§11.3.8`. | Huang §11.3.1–11.3.2 p. 329, §11.3.8 p. 333 (LiDAR, caméras, IMU). | Citations séparées (`§11.3.1` / `§11.3.2, p. 329` / `§11.3.8, p. 333`) et capteurs recalés sur la source. | Corrigé |
| AUD-35 | Moyenne | `Fig-3.4.puml` | `ISO 15000` rattachée à `Open-EDI` au lieu d'`ebXML`. | Vernadat et al. §7.7.1 p. 262. | `ISO 15000` déplacée sous `ebXML`. | Corrigé |
| AUD-36 | Moyenne | `Fig-6.2.puml` | `GTFS` (transport en commun) dans les normes manufacturières et `O(N²)` attribué à Vernadat `§6.4.2`. | Vernadat et al. §6.4.2, §7.8. | Remplacé par `MTConnect · MMS` et `REST/OAuth (direct)`. | Corrigé |
| AUD-37 | Moyenne | `00-liminaire.md`, `annexe-b`, `glossaire-sigles.json` | Divergence `>_L` vs `a -> a'`, omission du second quantificateur de *Lazy Soundness*, `\mathbb{N}_0` résiduel et inversion `V`/`C` en EPC. | Weske Déf. 4.2, Déf. 4.7, Déf. 7.8 p. 374. | Notations DFG, EPC (`V` connecteurs, `C` arêtes), `\mathbb{N}` et *Lazy Soundness* ($\forall M([i]\xrightarrow{*}M): M(o)\le 1$) harmonisés. | Corrigé |
| AUD-38 | Moyenne | `glossaire-sigles.json` | 16 références de sections ou développements erronés/imprécis (`AD/ADF/ADL`, `CSV`, `DLT`, `EIMM`, `iPaaS`, `MESA`, `MTConnect`, `NFV`, `OIM`, `QKD`, `RLHF`, `RSA-2048`, `S-BPM`, `SDN`, `V2X`, `XAI`). | Vérification directe contre `corpus-index.json` et `corpus-texte/*.jsonl`. | Les 16 entrées corrigées dans `glossaire-sigles.json`. | Corrigé |
| AUD-39 | Moyenne | `annexe-c` | Identifiant interne `` (`ch06`) `` exposé dans le tableau public et anglicisme `régulation IA`. | Relecture éditoriale et normes fr-CA. | Remplacé par `Normes sectorielles (Chapitre 6)` et `réglementation de l'IA`. | Corrigé |
| AUD-40 | Moyenne | `08-bibliographie.md` | Assertion inexacte sur les pages biographiques finales de Huang et compteurs à resynchroniser. | Inspection directe des 12 fins de chapitres de Huang ; recomptage exact post-correctifs. | Formulation corrigée (notices s'amorçant sur la dernière page de *References* des 12 chapitres et s'y achevant aux ch. 5 et 10) ; compteurs mis à jour à `708` citations / `500` sections uniques. | Corrigé |
| AUD-41 | Moyenne | `ch07`, `annexe-a..d` | Backticks et italiques dans des titres `H2`/`H3` créant des pastilles monospace en rupture avec `ch01`–`ch06` (corps et TDM). | Inspection visuelle PDF (`200 DPI`). | Titres uniformisés en police serif standard. | Corrigé |
| AUD-42 | Moyenne | `Fig-4.4.svg` | Underscores littéraux `m_~ · m_⊇ · m_⊆` non rendus en indices. | Inspection visuelle `Fig-4.4` à 200 DPI. | Remplacés par de vrais indices SVG `<tspan>` (`m~ · m⊇ (gap) · m⊆`). | Corrigé |
| AUD-43 | Moyenne | `Fig-7.3.svg` | Pléonasme `RL & FL fédérés` et erreur `12 normes (§8.2.7)`. | Huang §8.2.7 (12 axes thématiques de normalisation). | Corrigé en `RL & Fed. Learning` et `12 axes (§8.2.7)`. | Corrigé |
| AUD-44 | Moyenne | `rapport-visuel-pdf.md` | Caractère `\a` mangé en L128 (` q/audit-contenu.md`) et métriques antérieures à la Passe 2. | Lecture directe de `rapport-visuel-pdf.md`. | Chemin réparé (`aq/audit-contenu.md`) et section Passe 2 ajoutée. | Corrigé |
| AUD-45 | Moyenne | `ch04` (§4.2.2) | Exemple DMN/déclaratif de Weske qualifié de « remboursement » au lieu de « traitement de sinistre ». | Weske §4.9.2 p. 261–264 (*claim handling*). | Remplacé par « huit règles de traitement de sinistre ». | Corrigé |
| AUD-46 | Mineure | `ch02` (§2.2.1) | Citation des 4 dimensions EIF sans ancrage de page d'ouverture. | Vernadat et al. §1.4 p. 9–10. | Citation précisée à `§1.4, p. 9–10`. | Corrigé |
| AUD-47 | Mineure | `ch02` (§2.2.1) | `ISO 11354-2` sans référence à Table 7.1. | Vernadat et al. §7.4 p. 212 (Table 7.1). | Ancrage `§7.4, p. 212` ajouté. | Corrigé |
| AUD-48 | Mineure | `ch03` (§3.2.2), `annexe-a` | `OIDC` non développé à l'apparition ; gabarits `{id}` hétérogènes en Annexe A. | Cohérence interne et sigles. | `OpenID Connect (OIDC)` explicité ; `{agent_id}` et `{tool_id}` uniformisés. | Corrigé |
| AUD-49 | Mineure | `ch03` (§3.3.2) | Liaison `TOGAF`/`ISO 15704` imprécise ; `ArchiMate 3.2` sans citation dédiée. | Vernadat et al. §7.5.2 p. 227. | Formulation précisée et `[Vernadat et al., 2025, §7.5.2, p. 227]` ajouté. | Corrigé |
| AUD-50 | Mineure | `ch04` (§4.1.3) | Dénombrement imprécis des types d'événements BPMN. | Weske Fig. 4.85 p. 221 (1 non typé `None` + 12 déclencheurs). | Précisé « Treize types d'événements ». | Corrigé |
| AUD-51 | Mineure | `ch04` (§4.4.1) | 15 descripteurs du `Dublin Core` sans citation de sous-section dédiée. | Vernadat et al. §7.6.6 p. 258. | `[Vernadat et al., 2025, §7.6.6, p. 258]` ajouté. | Corrigé |
| AUD-52 | Mineure | `ch06` (§6.2.1) | `Protégé` non rattaché à sa sous-section dédiée. | Vernadat et al. §6.3.3 p. 188–190. | Ancrage `§6.3.3, p. 188–190` ajouté. | Corrigé |
| AUD-53 | Mineure | `ch06` (§6.2.1, §6.2.3) | `V2X` peu explicité ; « 23 à 43 moteurs » imprécis pour Unitree G1. | Huang §11.1 / §11.2. | Précisé `V2X` (V2V/V2I) et `23 à 43 moteurs d'articulation (joint motors)`. | Corrigé |
| AUD-54 | Mineure | `ch06` (§6.3.1, §6.3.3) | Imprécisions quantitatives : « plus de 70 pays » (`ISO 20022`), profit `Klarna`, formulation `Erica` et mortalité `COMPOSER`. | Vernadat et al. §7.10.2 ; Huang §8.2.2, §10.1.2. | Recalé : `70 pays`, « amélioration de profit estimée à 40 millions de dollars en 2024 », « totalise 2 milliards d'interactions », « baisse relative de 17 % de la mortalité hospitalière par sepsis à UC San Diego ». | Corrigé |
| AUD-55 | Mineure | `annexe-d` | Citation des 7 domaines humains non délégables limitée à `§5.4.1` et `§5.4.7`. | Huang §5.4 p. 151–155. | Remplacée par `[Huang, 2025, §5.4, p. 151–155]`. | Corrigé |
| AUD-56 | Mineure | `Fig-3.3.svg`, `Fig-5.1.svg`, `Fig-7.1.mmd` | Écarts mineurs de notation (`ISO 62264`, `$25.6M`, `LCIM`). | Cohérence typographique fr-CA et normative. | Harmonisé en `ISO/IEC 62264`, `25,6 M$` et `LCIM 0–4`. | Corrigé |
| AUD-57 | Mineure | `Fig-4.6.svg` | Formule `(A,B) ∈ O ⇔ fₗ ≥ d` trop serrée dans la boîte 3 et cartouche bas-droite frôlant le cadre. | Inspection visuelle `200 DPI` post-recompilation. | Boîte 3 élargie (`w=304`), opérateurs espacés et cartouche ramenée à `Cycle B↔D : ⟨A,B,D,B,D,C,F⟩` (vérifié à 200 DPI). | Corrigé |
| AUD-58 | Mineure | `Fig-5.4.svg` | Libellés normatifs/juridiques raccourcis. | Cohérence avec `ch05` (§5.4.2). | Harmonisé en `EIF (Legal) · 5 niv. ISO` et `EU AI Act · GDPR · DORA`. | Corrigé |

### Validation finale Passe 2

Reconstruction complète et vérifications exécutées le 2026-12-01 après application des 34 correctifs Passe 2 (`12` unités du manuscrit, `14` figures, `glossaire-sigles.json` et `2` rapports AQ) :

- `ingere_corpus.py --verify` : 3/3 PDF indexés, JSONL et glossaire conformes, 0 fuite de texte protégé (code 0).
- `compile_figures.py --strict` : 29/29 figures valides, 0 manquante, 0 échec (code 0).
- `assemble_memoire.py --all` : `Memoire.md` (`337 287` octets) et `Memoire.pdf` (`4 833 321` octets) régénérés (code 0).
- `verifie_memoire.py --strict --check-deliverables` : **PASS 12/12** (`CA-01` à `CA-12`), `833` citations valides (`708` ch. 1–7 + `125` annexes), `611/611` ancrages PRD, `0` source externe, `0` collision 13-gramme verbatim.
- Volumétrie finale : corps numéroté `35 964` mots (`[35 000 ; 44 000]`), total `38 403` mots (`[37 500 ; 47 000]`) ; **`147` pages PDF totales (`[115 ; 150]`) dont `135` pages numérotées (`[105 ; 135]`)**, `126` signets TOC (`N1: 15`, `N2: 34`, `N3: 77`), `0` débordement hors `page.rect`. Mots par unité : liminaire `2 439` ; ch01 `3 777` ; ch02 `4 946` ; ch03 `4 932` ; ch04 `6 098` ; ch05 `4 836` ; ch06 `4 868` ; ch07 `3 164` ; bibliographie `903` ; annexes A–D `596` / `614` / `620` / `610`.
- Recomptage des citations (ch. 1–7) : `62(53)` / `129(112)` / `118(108)` / `126(102)` / `112(93)` / `104(86)` / `57(55)` ; par ouvrage : Weske `202` (`125` sections), Vernadat et al. `165` (`108` sections), Huang `341` (`267` sections), soit `708` citations et `500` sections uniques concordant avec `08-bibliographie.md`.
- `pytest -p no:cacheprovider Sources/Memoire/atelier/outils/test_outillage.py -q` : **37/37 PASS** ; `pytest -p no:cacheprovider Sources/gabarit-pdf/test_gabarit_pdf.py -q` : **19/19 PASS**.
- Contrôle visuel : voir `rapport-visuel-pdf.md`, section « Contrôle visuel post-audit Passe 2 (2026-12-01) ».
