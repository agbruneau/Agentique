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
- Isolation : `git status --porcelain Compendium Tomes Sources Memoire/PRD.md` vide.
- Contrôle visuel : voir `rapport-visuel-pdf.md`, section « Contrôle visuel post-audit de contenu ».
