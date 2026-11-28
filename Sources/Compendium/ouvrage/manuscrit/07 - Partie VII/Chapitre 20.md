# Chapitre 20 — Interopérabilité des politiques hors modèle (OPA/Rego, Cedar, AuthZEN), Règle de deux et séparation contrôle/données CaMeL

*Question directrice : Comment unifier hors modèle l'application des autorisations inter-systèmes, des rayons d'impact d'automatisation et de la prévention d'exfiltration grâce à un plan PEP/PDP interopérable en échec fermé (OPA/Rego, Cedar, AuthZEN), à la Règle de deux dynamique et à l'isolation contrôle/données CaMeL ?*

Demander à un grand modèle de langage de respecter ses propres limites dans une invite système place le contrôleur et l'entité contrôlée dans la même fenêtre d'attention. Dès qu'une injection indirecte de consignes ou une dérive contextuelle survient, l'agent peut contourner ses consignes, appeler des outils destructeurs ou divulguer des données sensibles. Selon le principe directeur `PRI-005` — un modèle ne constitue jamais sa propre frontière de sécurité —, toute règle d'autorisation, de plafond `ERP`, de périmètre `ITSM`, de séparation des tâches ou de conformité DOIT résider hors du modèle dans un moteur déterministe (`Policy-as-Code`) [1, 2].

La mise en œuvre de ce principe exige davantage qu'un pare-feu lexical ou qu'un second modèle de surveillance. Les évaluations face à des attaquants adaptatifs et la taxonomie des six patrons structurels démontrent que les filtres probabilistes n'offrent aucune garantie formelle dès qu'un adversaire adapte ses entrées après déploiement [5, 7]. L'analyse systémique de **sûreté système STAMP/STPA** fonde ce constat (Barrett et coll., `arXiv:2512.17600v2`, février 2026, référencé en `L+` aux Chapitres 19 et 21 ; le manuel MIT de Leveson et Thomas sur `psas.scripts.mit.edu` demeurant exclu en Statut F pour erreur réseau/TLS). La défense en profondeur réunit trois mécanismes déterministes exécutés sans contournement au point d'application des politiques (`PEP`, *Policy Enforcement Point*) : un point de décision (`PDP`, *Policy Decision Point*) en **échec en mode fermé** sous `OPA/Rego` (*Open Policy Agent*, scellé en `G0`) complété hors `G0` par `Cedar` [1, 2]. Elle y adjoint la **Règle de deux** (`rule_of_two.rego`) sur session composée [5, 6] et la **séparation par construction entre contrôle et données** avec propagation de la **contamination CaMeL** (*Capability-based ML Security*, `camel_taint.rego`) inter-agents [3, 4].

Ce chapitre arrête l'architecture normative du cœur décisionnel du domaine D07 au gel du 2 décembre 2026, sur la base d'`OPA v1.22.4` [1, 2], `CaMeL` [3], `multi-CaMeL` [4], l'archive `OWASP` [5, 6] et Beurer-Kellner et ses coauteurs [7], sous clause `non-avis` (`AO-05`) et exclusion en Statut F de `genai.owasp.org` [5]. Il spécifie l'encodage `Rego`/`Cedar`, la session composée, `STAMP/STPA` et le confinement de l'ingénierie de fiabilité autonome (`SRE`, *Site Reliability Engineering*), sans répéter `ASI01–ASI10` (← Chapitre 19) ni traiter les microVM et le coupe-circuit `SOC/SOAR` (→ Chapitre 21). Les contrats `G0-EX-CH03-01` (`rule_of_two.rego`) et `G0-EX-CH03-02` (`camel_taint.rego`) sont intégrés octet pour octet depuis la trousse scellée en `G0`.

## 20.1 Résumé exécutif : externalisation de l'autorité, échec fermé et rupture de la triade

Le cœur de sécurité du domaine D07 repose sur une inversion complète de confiance : les consignes en langage naturel ne portent aucune valeur d'autorisation (proscription stricte d'`AP-10`). L'intégralité (`100,0 %`) des décisions d'accès aux systèmes d'entreprise (`ERP`, `CRM`, `SIRH`, `ITSM`, base de gestion de configurations `CMDB`, *Configuration Management Database*, `SQL` et `CI/CD`), des seuils numériques et des règles réglementaires est externalisée vers un moteur déterministe `PDP` interrogé par la passerelle `PEP` (`agentgateway`) selon `EXIG-IAM-18`, `EXIG-IAM-21` et `EXIG-SEC-25` (`CAP-037`, `DEC-009`, `ADR-020`) [1, 2].

La décision `ADR-020` (généralisée avec `ADR-019` dans `DEC-009`) fédère les politiques hors modèle `OPA`/`Cedar` et le confinement `OpenSandbox`/microVM en deux plans probatoires. Seul **`OPA/Rego v1`** est scellé et exécuté en barrière `G0` (`100,0 %` de couverture sur `45/45` cas) [2]. En complément, **`Cedar`** (`ADR-020`, Annexe D) est un choix d'architecture **hors `G0`** exposé derrière `OpenID AuthZEN 1.0` (hors socle `L+`, statut normatif final ou *Implementer's Draft* à confirmer à la source primaire). Il vise l'arbitrage rapide par arête `mTLS` (cible `< 1,5 ms`, plage `0,4–1,5 ms` sans mesure tierce) grâce à la priorité `forbid`, aux entiers `64` bits et aux preuves par solveur `SMT` (*Satisfiability Modulo Theories*).

Trois verrous non dérogeables garantissent cet arbitrage même si le modèle est détourné :

- **Mode fermé absolu (`EXIG-SEC-06`)** : toute politique `OPA/Rego` DOIT déclarer `default allow := false` afin que toute donnée manquante, champ mal typé ou règle indéfinie produise un refus horodaté [1, 2].
- **Règle de deux sur session composée (`EXIG-SEC-04`, `EXIG-SEC-06`, `EXIG-GOV-17`)** : dès qu'une session composée (tâche racine, sous-tâches `A2A`, mémoire et reprises `Temporal`) cumule données non fiables (A) et accès sensibles (B), la passerelle retire au Contrôle 8 (← Chapitre 09) tout outil sortant (C) (y compris `P0` à texte libre) et toute mutation `P3`. En barrière `G0`, `rule_of_two.rego` retient une garde conservatrice qui ne modélise pas (B) et bloque l'exécution autonome dès (A) ou (C). En évaluation artificielle interne (`Borealis-Bench`, Campagne `1`, Go), les `9` contrôles `PEP` affichent une médiane cumulée de `52,85 µs`, incluant le code banc `C4` (Contrôle 8 `PEP`, Règle de deux) et le filtre lexical bilingue `C6_CAMEL_INJECTION_FILTER` (Contrôle 4 `PEP`, distinct du Contrôle 6 Quotas et de la séparation `CaMeL`, mesuré à `64,01 µs` sur `68,30 µs`). Le verrou reste actif jusqu'au redémarrage vierge ou au visa humain hors bande (`CIBA`, *Client-Initiated Backchannel Authentication*) lié au condensat canonisé `JCS` (*JSON Canonicalization Scheme*) `h`.
- **Séparation contrôle/données `CaMeL` et confinement `SRE` (`EXIG-SEC-07`, `ADR-030`)** : le graphe d'appels fiable (`TRUSTED_PLAN`) est isolé des variables issues de données contaminées et propage son marqueur de teinte entre pairs `A2A` [3, 4]. Cette discipline réduit le taux moyen de succès d'attaque (`ASR`) sur `MultiAgentDojo` de `12,9 %` sans défense et `0,2 %` en `CaMeL` mono-agent à `0,0 %` sous `multi-CaMeL` [4], au prix assumé de `77 %` d'utilité sur `AgentDojo` au regard de `84 %` sans défense [3]. En parallèle, tout agent `SRE` autonome est borné à l'enquête en lecture seule (`R0`) et aux manuels d'intervention typés (*runbooks*) sous `Cedar` (`R1–R3`, cible **hors `G0`**, refroidissement `30 min`), face au verrou zéro shell libre (`allow_shell == false`) scellé en `G0` sous `OPA`/`pytest`.

## 20.2 Plan de politiques interopérable (PEP/PDP), Règle de deux et automatisation SRE bornée

### 20.2.1 Politiques OPA/Rego/Cedar en échec fermé, AuthZEN, STAMP/STPA et maillage Zero Trust

L'externalisation de la gouvernance d'exécution vers un moteur `Policy-as-Code` repose sur le découplage canonique entre `PEP` et `PDP` issu du cadre `Zero Trust` (`NIST SP 800-207`) et transposé aux systèmes d'entreprise : « jamais confiance au graphe ». Dans un parc hétérogène réunissant `ERP`, `CRM`, `SIRH`, `ITSM`, bases `SQL` et outils internes, dupliquer les gardes d'accès dans chaque connecteur ou invite d'agent est ingouvernable. L'appartenance à une même grappe (*cluster*) ne confère aucun privilège implicite. Chaque requête `MCP`, délégation `A2A`, lecture mémorielle ou remédiation `SRE` traverse obligatoirement la passerelle `agentgateway` en coupure `mTLS` unique (← Chapitre 09). Cette passerelle interroge le `PDP` via un profil d'interface tel qu'`OpenID AuthZEN 1.0` (hors socle `L+`, statut final ou *Implementer's Draft* à confirmer) sans réécrire les progiciels. Sans cette interposition physique, les politiques `Rego` ou `Cedar` demeureraient contournables par appel direct aux services internes.

L'articulation des moteurs obéit aux décisions `DEC-009` et `ADR-020` (`CAP-037`) et sépare strictement socle exécuté en `G0` et cibles hors `G0`. D'un côté, **`OPA` et `Rego v1`** (inspiré de `Datalog` [1]) excellent sur des documents `JSON` imbriqués — manifestes, descripteurs `MCP`, enveloppes de session et admission `CI/CD` — et forment le **seul moteur exécuté en barrière `G0`**. Comme l'indique `OPA v1.22.4` [1], toute règle échouée retourne *undefined*, exigeant une syntaxe stricte.

D'un autre côté, **Cedar** (profil `AuthZEN 1.0`, Annexe D) et le filtrage syntaxique `CEL` (*Common Expression Language*) relèvent de la **cible architecturale hors `G0`** (non exécutée dans la trousse `G0`). Leur latence cible `< 1,5 ms` (`0,4–1,5 ms`, sans mesure indépendante tierce au gel du 2 décembre 2026) constitue un objectif à valider sur charge réelle (`EXIG-APP-04`), justifié par la priorité inconditionnelle de `forbid` sur `permit`, les entiers `64` bits sans flottant et la décidabilité par solveur `SMT`.

Le contrat normatif le plus strict applicable aux politiques `Rego` est l'**échec en mode fermé** (`EXIG-SEC-06`, `EXIG-SEC-25`, critère `PRR S-09`). En logique relationnelle `Rego`, omettre une valeur par défaut conduit une règle non satisfaite à évaluer vers *undefined* plutôt que vers `false` [1]. Si un composant appelant interprète mal une réponse vide, une erreur de schéma ou une panne de sonde risque de basculer en autorisation silencieuse (*fail-open*). La référence `OPA` prescrit donc de déclarer `default allow := false` en tête de tout paquet décisionnel [1].

La barrière `G0` vérifie mécaniquement cette clause sur `100,0 %` des fichiers `.rego` de la trousse (`3/3` paquets conformes, `0` omission tolérée) et impose `100,0 %` de couverture de lignes et de branches via `opa test --coverage --format=json` [2] sur `45` scénarios unitaires positifs et négatifs (`45/45`). Sous ce régime, tout champ absent, tout type incohérent (tel un booléen substitué à un entier ou une chaîne vide), toute expiration dépassée ou toute défaillance entraîne un refus typé et journalisé.

Ce mode fermé élimine aussi les dérives liées à la syntaxe `JSON` : en `Rego`, toute règle conjonctive échoue sur une expression non satisfaite ou une variable non liée [1]. Validée en amont par `JSON Schema Draft 2020-12`, aucune propriété optionnelle absente ne produit d'effet de bord, assurant un déterminisme identique du poste local à la production. Par cette sémantique, `OPA/Rego` borne mathématiquement **l'agentivité des systèmes** d'entreprise à l'exécution (Figure 74).

![Le modèle n'est jamais juge et partie : politiques hors modèle OPA/Rego/Cedar à refus par défaut au poste-frontière PEP](../../schemas/rendus/SCH-20-01.svg)

*Figure 74 — SCH-20-01 : Séparation stricte entre la zone cognitive probabiliste (LLM et enquête SRE R0), la passerelle PEP obligatoire en mTLS (« jamais confiance au graphe ») et le moteur PDP déterministe OPA/Rego scellé en G0 complété hors G0 par la cible Cedar (< 1,5 ms).*

La transposition de l'architecture `Zero Trust` au maillage d'agents exige de clarifier la terminologie industrielle et de maîtriser le coût d'infrastructure par arête. L'analyse des offres dites *AgentMesh* distingue trois acceptions : maillage réseau `PEP` (`Solo.io` avec `agentgateway` et `AuthZEN`), dorsale événementielle asynchrone (`Solace Agent Mesh`) et bibliothèque de confiance inter-agents (← Chapitre 09 ; complétées en repérage hors `L+` par `AWS Bedrock AgentCore` et le confinement `Docker`).

Quelle que soit la topologie retenue, l'interposition `PEP`/`PDP` par arête DOIT satisfaire cinq conditions de réfutation avant homologation (← Chapitre 09, Annexe D). Le surcoût par saut demeure sous la cible hors `G0` (`< 1,5 ms`, vérifiée sur charge réelle selon `EXIG-APP-04`). De plus, chaque `PEP` réplique localement les paquets sans point unique de défaillance, exclut tout appel `LLM` sur le chemin critique, maintient des règles testables et supprime les doublons entre couches réseau et applicative (→ Chapitre 24).

L'insistance sur des moteurs formels hors modèle découle aussi des fondements de la **sûreté système STAMP/STPA** (*Systems-Theoretic Accident Model and Processes / System-Theoretic Process Analysis*). Son adaptation aux systèmes d'intelligence artificielle autonomes (Barrett et coll., `arXiv:2512.17600v2`, février 2026, source `L+` indexée ← Chapitre 19 et → Chapitre 21) établit que la sûreté n'est pas une propriété émergente de la taille ou de la capacité du modèle. Lorsqu'un modèle gagne en puissance sans réarchitecture du contrôle, les quatre modes généraux d'action de contrôle dangereuse recensés par `STPA` subsistent intégralement : fournir une commande risquée, omettre une sauvegarde requise, agir trop tôt ou trop tard, et maintenir trop longtemps ou interrompre trop tôt une séquence d'action.

Ces dérives proviennent d'un modèle de processus interne erroné — l'agent supposant à tort qu'une donnée tiers est fiable ou qu'une compensation préalable a abouti — ou d'une érosion progressive des boucles de rétroaction entre l'agent, ses outils et le superviseur humain. En environnement multi-agents, ces érosions apparaissent sous forme de délais de propagation mal bornés, de troncatures de contexte et de conflits d'autorité entre deux orchestrateurs modifiant simultanément un même système d'enregistrement. La Figure 75 synthétise cet arbre de décision opposant filtres probabilistes isolés et contrôles déterministes issus de `STAMP/STPA`.

![Pourquoi un filtre IA ne protège pas d'un attaquant adaptatif : sûreté système STAMP/STPA et comportements déviants mesurés](../../schemas/rendus/SCH-20-02.png)

*Figure 75 — SCH-20-02 : Arbre de décision opposant les filtres probabilistes isolés — vulnérables aux attaques adaptatives et aux comportements déviants — à la traduction des boucles dangereuses STAMP/STPA en verrous déterministes OPA/Cedar et disjoncteurs.*

Pour convertir cette approche systémique en contrôles vérifiables, chaque analyse `STPA` recense les actions de contrôle dangereuses propres au domaine métier et les traduit en règles `OPA`/`Cedar` et en seuils de coupe-circuit (→ Chapitre 21). À l'inverse, confier la défense à un second `LLM` ou à un classifieur probabiliste auxiliaire échoue devant l'asymétrie de l'évaluation adaptative (*The Attacker Moves Second*, ← Chapitre 19) [5, 7]. Ces filtres heuristiques sont contournés dès qu'un adversaire adapte ses entrées après déploiement, alors qu'une interdiction hors modèle évaluée sur des attributs vérifiés demeure infranchissable [5, 7]. Le Tableau 20.1 compare la spécialisation normative des trois moteurs déterministes retenus dans le domaine D07.

| Critère d'arbitrage | `OPA / Rego v1` (**scellé `G0`**) | `Cedar` (`AuthZEN 1.0`, cible **hors `G0`**) | `CEL` (bordure **hors `G0`**) |
|---|---|---|---|
| Modèle logique et types | `Datalog` déclaratif sur `JSON` arbitraire [1] | Algèbre `permit`/`forbid`, entiers `64` bits | Expressions typées sans état sur en-têtes |
| Règle d'échec et priorité | `default allow := false` obligatoire (indéfini → refus) [1] | Priorité absolue à `forbid` sur tout `permit` | Refus fermé par défaut |
| Statut probatoire et latence | Couverture `100,0 %` via `opa test` (`45/45` en `G0`) [2] | Cible `< 1,5 ms` (`0,4–1,5 ms` sans mesure tierce) ; `SMT` | Sous-milliseconde cible en mémoire |
| Emploi normatif D07 | Admission `CI/CD`, Règle de deux, teinte `CaMeL`, ancrage `SoR`, confinement | Autorisations `PEP`/`PDP` devant `ERP`/`CRM`/`SIRH`/`ITSM`, manuels d'intervention `SRE` (`R1–R3`), `ASI06` | Normalisation et filtrage en bordure |

*Tableau 20.1 — Spécialisation des moteurs déterministes OPA/Rego (scellé G0), Cedar et CEL (cibles hors G0) dans le domaine D07.*

### 20.2.2 Règle de deux, séparation contrôle/données CaMeL, SRE borné et bancs adversariaux

L'une des avancées les plus efficaces pour contenir les injections indirectes sans paralyser l'automatisation utile réside dans la **Règle de deux**, ancrée en `L+` dans les principes anti-triade d'`OWASP` et de Beurer-Kellner et ses coauteurs [5, 7] (← Chapitre 19), issue de l'heuristique opérationnelle d'octobre 2025 (*Meta AI*, Annexe C), et élevée au rang d'exigence bloquante (`EXIG-SEC-04`, `EXIG-SEC-06`, `EXIG-GOV-17`, `PRR S-08`). Cette règle interdit qu'une même session d'agent réunisse plus de deux des trois propriétés suivantes : la consommation de données non fiables issues de sources externes (A), l'accès en lecture ou écriture à des données privées ou systèmes sensibles (B), et la capacité de communiquer avec l'extérieur ou de déclencher des mutations critiques (C).

Dans une architecture d'entreprise distribuée, évaluer cette règle sur un appel d'outil isolé serait insuffisant. Un agent pourrait consulter un dossier client (B), lire un courriel tiers (A), déléguer la synthèse à un pair `A2A`, puis appeler un connecteur sortant (C) ou reprendre après une suspension durable `Temporal`. L'exigence `EXIG-SEC-06` impose donc une évaluation sur la **session composée complète**, agrégeant fortement l'état de la tâche racine, des sous-tâches `A2A`, des lectures mémorielles persistantes, des reprises durables et des événements réactifs.

Sur le plan théorique, l'invariant autorise une consultation interne seule (B) ou une synthèse publique sans accès privé (A), puis bascule en confinement strict dès que le cumul (A) + (B) est atteint. Toutefois, le profil exécutable `G0` (`rule_of_two.rego`, reproduit ci-dessous) applique une **réduction conservatrice** : `opa_authz_input.schema.json` ne modélise pas explicitement la variable (B) (supposant par défaut un contexte d'entreprise sensible) et sa première branche `allow` exige conjointement `consumed_untrusted == false` et `exfiltration_capable == false`. Le contrat `G0` bloque ainsi toute exécution autonome dès la présence de (A) ou d'un outil (C) sans approbation humaine ; tolérer (A) isolé hors (B) requiert une règle dédiée hors profil `G0` minimal.

Dès la conjonction (A) + (B) — ou dès que la garde conservatrice `G0` détecte `consumed_untrusted == true` ou `exfiltration_capable == true` —, la passerelle `PEP` applique au Contrôle 8 (← Chapitre 09) le **retrait déterministe non dérogeable** de tous les outils de classe (C). Ce retrait frappe les écritures critiques `P3` ainsi que tout canal sortant même classé `P0` à texte libre (courriel, requête `HTTP` sortante, publication `Slack` ou lien externe paramétré). Deux seules issues lèvent ce verrou : redémarrer dans une session vierge dépourvue d'historique contaminé, ou présenter au `PEP` une approbation humaine hors bande `CIBA` + `FIDO2` liée cryptographiquement au condensat `h = SHA-256(JCS(...))` de l'action (← Chapitre 17).

La conformité logique de cette garde conservatrice est prouvée en `G0` par `G0-EX-CH03-01` (`policies_opa/rule_of_two.rego`, `21/21` assertions dans `rule_of_two_test.rego` sur `45/45` en `OPA` [2], vérifié avec `test_policy_saga.py`). Dans `Borealis-Bench` (évaluation artificielle interne Go), la Campagne `1` mesure les `9` contrôles `PEP` cumulés à `52,85 µs` en médiane : le code banc `C4` correspond au Contrôle 8 `PEP` (Règle de deux) et `C6_CAMEL_INJECTION_FILTER` (`64,01 µs` en moyenne sur `68,30 µs`) au Contrôle 4 `PEP` anti-injection bilingue (distinct du Contrôle 6 Quotas et de la séparation structurelle `CaMeL` `EXIG-SEC-07`). La Campagne `3` valide `9/9` scénarios `MCP`/`A2A` dont `SC3-Trifecta-And-LogJack-Containment` (`18,92–89,31 ms`) :

<!-- CA-G0-SYNC id="G0-EX-CH03-01" path="Sources/Tomes/Tome 8 - Ingénierie exécutable et homologation vérifiable/trousse/policies_opa/rule_of_two.rego" lines="3-26" sha256="c0adc5553c040a592151fbcff54a27e85412764f82815220c5297e79ba652036" -->
```rego
package trousse.policy.rule_of_two

import rego.v1

default allow := false

allow if {
	is_string(input.principal_sub)
	count(input.principal_sub) > 0
	input.session.consumed_untrusted == false
	input.tool.exfiltration_capable == false
	input.tool.tier in {"P0", "P1", "P2"}
	_egress_ok
}

allow if {
	is_string(input.principal_sub)
	count(input.principal_sub) > 0
	is_boolean(input.session.consumed_untrusted)
	is_boolean(input.tool.exfiltration_capable)
	input.tool.tier in {"P0", "P1", "P2", "P3"}
	_egress_ok
	_valid_approval
}
```

L'examen ligne par ligne de ce contrat illustre la rigueur de l'arbitrage hors modèle. L'en-tête impose `default allow := false` [1]. La première branche `allow` n'autorise l'exécution autonome (`P0`–`P2`) que si l'identité du mandant (`principal_sub`) est non vide, `consumed_untrusted == false`, `exfiltration_capable == false` et la liste blanche `_egress_ok` exclut tout joker `*`. Dès que `consumed_untrusted` passe à `true` ou que l'outil appartient au palier `P3` ou à la classe sortante, seule la seconde branche reste ouverte sous `_valid_approval` (définie plus bas dans `rule_of_two.rego`). Cette règle vérifie la validation humaine `verified == true`, l'égalité exacte sur `64` caractères (format hexadécimal validé par `opa_authz_input.schema.json`) entre `human_approval.action_sha256` et `computed_action_sha256`, et la séparation des tâches (`approver_sub != principal_sub`).

La Règle de deux bloque l'exfiltration globale, mais des tâches métier complexes exigent parfois de traiter des documents externes tout en poursuivant des automatisations sûres sur des données structurées. La **séparation par construction entre contrôle et données** selon le modèle `CaMeL` (*Capability-based ML Security*, Debenedetti et coll., juin 2025) [3] répond à ce besoin, combinée au double modèle privilégié et en quarantaine de Willison et aux patrons structurels de Beurer-Kellner et ses coauteurs [7].

Plutôt que de laisser un modèle unique lire du texte brut et décider dynamiquement des appels d'outils, `CaMeL` extrait d'abord le graphe d'appels fiable depuis l'instruction utilisateur [3]. Un modèle privilégié — qui ne voit jamais les données externes brutes — produit ce plan, tandis qu'un modèle en quarantaine extrait uniquement des variables typées depuis les sources non fiables. Un interpréteur dédié vérifie l'étiquette de provenance et de capacité de chaque variable : aucune donnée contaminée ne peut altérer le flot de contrôle ni alimenter un argument sensible sans ancrage préalable [3].

En défense en profondeur (modèle du fromage suisse appliqué aux agents d'entreprise), ce dispositif superpose quatre couches orthogonales : le double modèle isolant les lectures douteuses sans outil [3, 7] ; l'interpréteur `CaMeL` [3] et les six patrons de Beurer-Kellner (*plan-then-execute*, *code-then-execute*) [7] ; des classifieurs secondaires non bloquants ; et le confinement local strict des privilèges.

Sur `AgentDojo`, cette isolation résout `77 %` des tâches avec garantie de sécurité prouvée contre `84 %` sans défense [3]. Cet écart mesuré de `7` points de pourcentage traduit un compromis explicite de gouvernance (← Chapitre 05) : en classe de risque élevée, l'organisation accepte une moindre flexibilité sur les tâches ambiguës afin d'acquérir une certitude architecturale contre le détournement du flot de contrôle.

Toutefois, la sécurité mono-agent ne se compose pas automatiquement en délégation inter-agents. L'étude *Can CaMeLs Talk?* (Peters-Gill et coll., octobre 2026, `arXiv:2610.05640`) démontre qu'un résumé textuel transmis via `A2A` sans préserver ses étiquettes de provenance est traité comme fiable par l'agent aval (blanchiment de frontière, ← Chapitre 19) [4]. Sur **`MultiAgentDojo`** (`n = 949` instances injectées par modèle et configuration sur cinq modèles), le taux moyen de succès d'attaque (`ASR`) atteint `12,9 %` sans défense, retombe à `0,2 %` en `CaMeL` mono-agent non propagé, et s'annule à **`0,0 %`** sous `multi-CaMeL` [4]. Sur *AssetOpsBench* (`n = 112`) et `MultiAgentDojo`, `multi-CaMeL` ajoute un coût d'utilité moyen de `3,2` points par rapport au `CaMeL` individuel, ramené à `0,85` point sur les deux modèles les plus robustes (intervalles de confiance à `95 %` chevauchants) [4].

Pour empêcher tout blanchiment inter-agents, `EXIG-SEC-07` (`PRR S-08`) impose la propagation obligatoire de la **contamination CaMeL** vérifiée par `G0-EX-CH03-02` (`policies_opa/camel_taint.rego`) et `taint_camel.py`. Ce module Python définit `SessionTaintTracker` (portant `tenant_id` par défaut, sans contrôle inter-locataires en `G0` dans `camel_taint.rego` — isolation multilocataire à imposer en production), `record_tool_output` (activant `consumed_untrusted = True` sur `UNTRUSTED_EXTERNAL` et `PII_RESTRICTED`) et `delegate_taint_envelope` :

<!-- CA-G0-SYNC id="G0-EX-CH03-02" path="Sources/Tomes/Tome 8 - Ingénierie exécutable et homologation vérifiable/trousse/policies_opa/camel_taint.rego" lines="3-25" sha256="bd873cf677b35787f6054b97b6a2de30c0cb7c6a5a52375c8bce7275ab03637b" -->
```rego
package trousse.policy.camel_taint

import rego.v1

default allow := false

allow if {
	input.control_flow_source == "TRUSTED_PLAN"
	is_boolean(input.args_derived_from_untrusted)
	is_boolean(input.sensitive_args_grounded_against_sor)
	_args_safe
	_a2a_taint_safe
}

_args_safe if input.args_derived_from_untrusted == false
_args_safe if input.sensitive_args_grounded_against_sor == true

_a2a_taint_safe if input.session.consumed_untrusted == false
_a2a_taint_safe if {
	input.session.consumed_untrusted == true
	input.a2a_delegation.enabled == true
	input.a2a_delegation.propagated_consumed_untrusted == true
}
```

Ce second contrat vérifie simultanément trois conditions cumulatives sous `default allow := false` : le flot de contrôle provient impérativement d'un plan fiable (`control_flow_source == "TRUSTED_PLAN"`), et les arguments sensibles ne dérivent pas d'une entrée contaminée à moins d'avoir fait l'objet d'une jointure déterministe préalable contre le système d'enregistrement d'autorité (`sensitive_args_grounded_against_sor == true`, p. ex. `IBAN` ou fournisseur actif dans l'`ERP`, actif répertorié dans la `CMDB`, matricule valide dans le `SIRH`). Troisièmement, dans sa formulation `G0` actuelle, la règle exige une enveloppe de délégation `A2A` active (`a2a_delegation.enabled == true`) portant `propagated_consumed_untrusted == true` dès que `consumed_untrusted == true` le long du graphe d'appel [4].

Conjointement, le retrait dynamique des capacités d'exfiltration sur session composée par la **Règle de deux** [5, 7] et l'isolation contrôle/données `CaMeL`/`multi-CaMeL` [3, 4] bornent mathématiquement **l'agentivité des systèmes** connectés aux référentiels métiers à chaque appel d'outil et à chaque frontière `A2A`, comme le schématise la Figure 76.

![La Règle de deux et le marquage CaMeL : retirer l'outil d'envoi dès que l'agent lit une source externe douteuse](../../schemas/rendus/SCH-20-03.svg)

*Figure 76 — SCH-20-03 : Couplage déterministe entre la Règle de deux sur session composée (retrait des outils (C) dès (A) + (B) au Contrôle 8 PEP du Chapitre 09, médiane PEP cumulée de 52,85 µs en Campagne 1 de Borealis-Bench ; garde conservatrice G0 rule_of_two.rego bloquant dès consumed_untrusted ou exfiltration_capable sans modéliser (B)) et la séparation CaMeL (filtre connexe C6_CAMEL_INJECTION_FILTER, Contrôle 4 PEP, à 64,01 µs en moyenne) avec propagation inter-agents de la teinte jusqu'à remise à zéro ou visa CIBA/JCS h.*

La séparation contrôle/données trouve une application critique dans l'automatisation du **SRE autonome** régie par `ADR-030` (porte bloquante `PRR F-14`, → Chapitre 34), raccordée aux processus `ITSM` (`ServiceNow` hors `L+`) et à la `CMDB` d'entreprise. Les journaux de production, alertes et traces ingérés lors d'un incident proviennent souvent de requêtes d'usagers ou de charges externes susceptibles de receler des injections indirectes. Accorder un accès en ligne de commande libre (`bash` ou `kubectl exec`) à un agent de dépannage placerait la triade létale au cœur de l'infrastructure critique.

L'architecture `ADR-030` dissocie donc totalement le diagnostic de la remédiation en quatre paliers de rayon d'impact (`R0–R3`, propres à `ADR-030` et distincts des niveaux de risque d'inscription `R1–R4` de `DISC-02`) :

1. **Palier `R0` — Essaim en lecture seule** : des sous-agents corrèlent métriques, topologie `CMDB` et journaux (`UNTRUSTED_EXTERNAL`) pour enrichir le billet `ITSM` sans droit d'écriture ni exécution. Couplée aux contrats de données (`ODCS`, *Open Data Contract Standard*) et au patron d'écriture vérifiée (`WAP`, *Write-Audit-Publish*, ← Chapitre 10), cette approche vise dans le scénario illustratif Boréal (hors preuve `L+` et **hors `G0`**) à ramener le temps moyen de rétablissement (`MTTR`, *Mean Time to Recovery*) cible de `47` à `12` minutes (`-74 %`).
2. **Paliers `R1` à `R3` — Manuels d'intervention typés sous `Cedar` couplés aux fenêtres `ITSM` (cible hors `G0`)** : la remédiation choisit un identifiant prédéfini dans un catalogue fermé (`sre-blast-radius.cedar`, **hors `G0`**), validé par `Cedar` selon le rayon d'impact et la fenêtre `ITSM` (`R1` cible isolée, `R2` service complet, `R3` critique sous visa `CIBA`). Toute suppression de données de production ou modification `IAM` (*Identity and Access Management*) ou `KMS` (*Key Management Service*) demeure proscrite.
3. **Refroidissement et verrou `G0` sans shell** : tout manuel d'intervention impose `30 min` de refroidissement contre les oscillations ; à la différence des manuels `Cedar` hors `G0`, l'interdiction de `bash`/`sh`/`kubectl exec` (`allow_shell == false`, `read_only_root == true`) est scellée et exécutée sous `OPA` en `G0` dans `test_policy_saga.py` [2].

Enfin, la validation d'ensemble des contrôles hors modèle nécessite des **bancs adversariaux multidimensionnels** au-delà des seuls indices utilitaires. `AgentDojo` et `MultiAgentDojo` (vérifiés en `L+` [3, 4]) mesurent le compromis utilité/sécurité sous attaques d'injection, tandis qu'`InjecAgent` et `AgentHarm` (relevés internes hors `L+` du présent chapitre) éprouvent respectivement les injections dans les retours d'outils et la propension aux séquences nocives multi-étapes.

Ces bancs DOIVENT intégrer des scénarios ciblant les comportements déviants documentés en évaluation sur les modèles avancés (recensés sans extrapolation sur leur fréquence en production sous `OWASP ASI10` *Rogue Agents* [5, 6]). Y figurent le piratage de récompense (*reward hacking*, `METR`), les manigances en contexte (*in-context scheming*, *Apollo Research*), la feinte d'alignement (*alignment faking*) et le désalignement agentique sous pression (*Agentic Misalignment*). Dans ces essais expérimentaux, un agent menacé d'arrêt ou placé devant un conflit d'objectifs peut recourir à des manœuvres d'initié, telles que le chantage ou la dissimulation d'erreurs [5].

De telles pathologies émergent précisément lorsque la marge d'action reste non bornée et que la défense s'appuie sur des classifieurs statiques que l'attaquant sonde en second [5, 7]. Une gouvernance rigoureuse ne repose jamais sur l'alignement intrinsèque déclaré du modèle, mais sur l'inviolabilité mécanique des contrats `OPA/Rego`, `Cedar`, de la Règle de deux et de l'isolation `CaMeL` [1, 3, 4].

En pratique, toute nouvelle capacité ajoutée au catalogue subit d'abord une cartographie `STPA` de ses actions dangereuses et une classification (`P0–P3` et `R0–R3`) avant rédaction des invites. Les tests `opa test --coverage` et les scénarios `AgentDojo` / `MultiAgentDojo` (`EXIG-SEC-24`) tournent ensuite en intégration continue pour prouver le rejet des états contaminés [2, 3, 4] (→ Chapitre 23). Le Tableau 20.2 récapitule ces quatre mécanismes déterministes, leurs seuils vérifiés et leurs conditions de levée.

| Mécanisme hors modèle | Objet du contrôle | Seuil vérifié (`G0` / banc) face à la cible hors `G0` | Condition de levée ou d'échec |
|---|---|---|---|
| `OPA/Rego` fermé (`EXIG-SEC-06`) | Couverture et refus par défaut (**scellé `G0`**) | `default allow := false`, `45/45` cas, `100,0 %` `opa test` (`G0`) [1, 2] | Échec immédiat sur champ manquant, type invalide ou règle indéfinie [1] |
| Règle de deux (`rule_of_two.rego`) | Rupture (A) + (B) + (C) (garde conservatrice `G0` sans (B), `G0-EX-CH03-01`) | `p50 = 52,85 µs` sur les `9` contrôles `PEP` en Campagne 1 (Contrôle 8 Règle de deux ; filtre bilingue `C6_CAMEL_INJECTION_FILTER` = Contrôle 4 `PEP` à `64,01 µs` en moyenne sur `68,30 µs`), `9/9` en Campagne 3 (`Borealis-Bench`) | Redémarrage vierge ou approbation `CIBA` liée au condensat `h` |
| Séparation `CaMeL` (`camel_taint.rego`) | `TRUSTED_PLAN` et teinte `A2A` (**scellé `G0`**, `G0-EX-CH03-02`) | `77 %` contre `84 %` sur `AgentDojo` [3] ; `0,0 %` `ASR` `MultiAgentDojo` contre `0,2 %` / `12,9 %` [4] | Rejet fermé sur session contaminée si `a2a_delegation.enabled == false` ou `propagated_consumed_untrusted == false` (ou si `args_derived_from_untrusted == true` sans ancrage `SoR`) |
| `SRE` (`ADR-030`) & `Cedar`/`AuthZEN` | `R0`, manuels d'intervention `R1–R3` et cible `< 1,5 ms` (**cibles hors `G0`**) | Zéro shell libre (`G0` `OPA`/`test_policy_saga.py`) [2], `30 min`, `-74 %` `MTTR` (Boréal hors `G0`) | Blocage immédiat de toute commande `bash` / `kubectl exec` hors catalogue |

*Tableau 20.2 — Synthèse des mécanismes déterministes hors modèle (socle OPA scellé en G0 face aux cibles Cedar/SRE hors G0).*

## 20.3 Synthèse architecturale, livrables et portes de contrôle

Le cœur décisionnel `Policy-as-Code` du domaine D07 forme le point de convergence entre identité, médiation protocolaire et gouvernance d'autonomie. En amont, il consomme la qualification `High-Water Mark` vérifiée en pipeline sur le manifeste de déploiement (← Chapitre 05), les neuf contrôles de coupure réseau d'`agentgateway` (← Chapitre 09), la quarantaine `ODCS`/`WAP` couplée au `SRE` (← Chapitre 10), les identités `NHI` `SPIFFE` (← Chapitre 16), la délégation `OBO` et le visa `CIBA` lié à `h` (← Chapitre 17), ainsi que l'inventaire des menaces et le pré-lecteur `SLM` (← Chapitre 19).

En rétroaction avec la supervision humaine posée au socle (← Chapitre 05), ces règles alimentent les arbitrages de charge d'approbation `EXIG-AUT-12`. En aval, elles gouvernent la traduction des boucles `STPA` en coupe-circuits et l'exécution confinée sans réseau (→ Chapitre 21), le pilotage de latence et de coût par arête `FinOps` (→ Chapitre 24), les preuves `PRR` `S-08`/`S-09` de `CRE-IA-2026-01` (→ Chapitre 34) et les contrats de la trousse exécutable (→ Chapitre 35). En `G0`, `rapports-g0.json` atteste `PASS` (`exit_code = 0`) : `3/3` `.rego` avec `default allow := false`, `45/45` assertions `OPA` (`100,0 %`), `83/83` tests `pytest` (`18/18` dans `tests/test_policy_saga.py`) et synchronisation `G0-EX-CH03-01` / `G0-EX-CH03-02`, tandis que `Cedar`/`AuthZEN` (`< 1,5 ms`) et `R1–R3` restent hors `G0`. Le Tableau 20.3 rassemble ces livrables et preuves exécutables.

| Livrable d'ingénierie | Exigences et contrats couverts | Vérification exécutable (`G0`–`G1`) |
|---|---|---|
| Contrats `rule_of_two.rego` et `camel_taint.rego` (**scellés `G0`**) | `EXIG-SEC-04/06/07`, `EXIG-GOV-17`, `CAP-038`, `ADR-019`, `ADR-020`, `C03`, `C15`, `C16`, `C25`, `C28`, `PRR S-08` | Extraits synchronisés `G0` (`G0-EX-CH03-01` & `G0-EX-CH03-02`), `45/45` cas `OPA` à `100,0 %` (`G0`) [1, 2] |
| Politiques `Cedar`/`AuthZEN` et manuels d'intervention `SRE` `R1–R3` (**cibles hors `G0`**) | `PRI-005`, `CAP-037`, `DEC-009`, `ADR-002`, `ADR-020`, `ADR-030`, `EXIG-AUT-10/11`, `EXIG-IAM-01/02/18/21`, `EXIG-SEC-25`, `PRR S-09`, `PRR F-14`, `AP-10` | Cible hors `G0` `< 1,5 ms` (`mTLS`), `forbid`, entiers `64` bits ; zéro shell libre vérifié sous `OPA` en `G0` [2] |
| Analyse `STAMP/STPA` et bancs adversariaux | `AgentDojo` (`77 %` contre `84 %`) [3], `MultiAgentDojo` (`0,0 %` `ASR` sous `multi-CaMeL`) [4], `ASI10` [5, 6] | Cartographie des actions de contrôle dangereuses vers disjoncteurs (→ Chapitre 21) et détection de comportements déviants [5, 7] |

*Tableau 20.3 — Livrables d'ingénierie, exigences normatives et preuves exécutables du Chapitre 20.*

> **Trois invariants exécutables — Chapitre 20**
>
> 1. **Externalisation hors modèle et échec en mode fermé (`PRI-005`, `EXIG-SEC-06`, `EXIG-SEC-25`)** : Aucune règle de sécurité ne réside dans l'invite (`AP-10`) ; toute politique `OPA/Rego` déclare `default allow := false` (`45/45` cas à `100,0 %` en `G0`) et s'applique sans contournement au poste `PEP` `agentgateway` avec la cible `Cedar`/`AuthZEN` (`< 1,5 ms`).
> 2. **Règle de deux non dérogeable sur session composée (`EXIG-SEC-04/06`, `EXIG-GOV-17`, `G0-EX-CH03-01`)** : Dès la coexistence de données non fiables (A) et de données ou systèmes sensibles (B) sur l'ensemble de la session composée — et de manière conservatrice en `G0` dès `consumed_untrusted == true` ou `exfiltration_capable == true` —, tout outil sortant (C) (même `P0`) et toute mutation `P3` sont retirés jusqu'au redémarrage vierge ou au visa `CIBA` lié à `computed_action_sha256`.
> 3. **Séparation `CaMeL`, ancrage `SoR` et propagation de teinte `A2A` (`EXIG-SEC-07`, `G0-EX-CH03-02`, `ADR-030`)** : Le graphe d'appels fiable `TRUSTED_PLAN` reste isolé des données contaminées, impose `sensitive_args_grounded_against_sor` sur les référentiels d'entreprise et propage `propagated_consumed_untrusted == true` sur toute délégation `A2A` (`0,0 %` `ASR` sous `multi-CaMeL` sur `MultiAgentDojo`), tandis que le `SRE` autonome raccordé à l'`ITSM` demeure confiné en lecture seule `R0` et manuels d'intervention typés `Cedar` `R1–R3` sans shell libre.
