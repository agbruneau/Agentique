# Chapitre 17 — Délégation fédérée OBO à deux sauts, gestion d'exception cryptographique CIBA, KYA B2B et révocation SSF/CAEP

*Question directrice :* Comment propager l'imputabilité du mandant humain et le moindre privilège à travers le fournisseur d'identité (`IdP`), les agents et les référentiels métiers (`ERP`, `CRM`, `ITSM`) par délégation au nom du mandant (`OBO`, `On-Behalf-Of`) atténuée, sceller hors bande les exceptions via `CIBA`/`FIDO2` (*Fast Identity Online 2*) et révoquer en temps réel les sessions compromises ?

## 17.1 Résumé exécutif : endiguer l'escalade de privilèges et le consentement factice

> **Clause non-avis (`AO-05`)** — Arrêté au gel du 2 décembre 2026, ce chapitre demeure strictement technique et pédagogique ; il ne constitue ni un avis juridique ni une certification réglementaire au sens des lois applicables (telle la Loi 25 du Québec en vigueur depuis le 22 septembre 2023, `ANC-114` ; Annexe D, § 2).

Doter chaque agent d'une identité non humaine (`NHI`) attestée (← Chapitre 16) résout l'authentification de charge (`Q-A`), mais laisse entière la question du mandat (`Q-C`) : pour quel usager ou quelle autorité agit cet agent à l'instant précis de son appel d'outil, et sous quelles bornes vérifiables ? Dès qu'une requête traverse le portail employé et l'`IdP` d'entreprise vers un agent qui sollicite un sous-agent puis un serveur `MCP` devant progiciels de gestion intégrés (`ERP`), gestion de la relation client (`CRM`), gestion des services TI (`ITSM`) ou entrepôt `SQL`, transmettre naïvement le jeton usager initial — anti-patron nommé **passage de jeton** (*token passthrough*) — détruit la traçabilité. Cette pratique viole l'isolation d'audience exigée par `RFC 8693`, `RFC 8707` et `RFC 9700` [1, 2, 13] et expose l'organisation au détournement par mandataire confus (`OWASP ASI03`, `SRC-055` en corpus ouvert `L+`, → Chapitre 19).

Ce chapitre établit l'architecture normative de la délégation bornée, de l'approbation humaine hors bande et du retrait d'accès dans le domaine `D06`. Au gel du 2 décembre 2026, il confronte les spécifications `IETF` et `OpenID` ratifiées aux lacunes empiriques des chantiers inter-entreprises *Know Your Agent* (`KYA`) et de la révocation en cascade, en articulant l'ensemble sur les validateurs exécutables `obo_dpop.py`, `ciba_approval.py` et `revocation_fsm.py` vérifiés à la barrière `G0`. Sans contrôle cryptographique à chaque frontière entre processus ni rupture nette entre délibération probabiliste et approbation déterministe, tout sous-agent compromis par injection indirecte hérite de l'intégralité des droits de l'utilisateur appelant [1, 5, 13].

Cinq verrous cryptographiques et architecturaux forment l'ossature de la chaîne de mandat. Premièrement, tout passage de jeton entrant est prohibé sans dérogation (`EXIG-IAM-12`, `EXIG-MCP-11`) au profit d'une **délégation au nom du mandant** (`OBO`) conforme à la `RFC 8693`, strictement bornée à deux sauts d'acteurs (`act`) et assortie d'une réduction monotone des droits (`mandant ∩ agent ∩ tâche`) [1, 2, 3]. Deuxièmement, les requêtes d'autorisation riches `RAR` (`RFC 9396`) et l'adoption intra-domaine du **jeton de transaction** (`Txn-Token`, brouillon de groupe de travail `IETF WG` `draft-ietf-oauth-transaction-tokens-11`, expirant le 31 janvier 2027 et non ratifié comme `RFC` au gel, profilé à taille constante `O(1)` dans la trousse `G0`) préviennent l'amplification de privilèges et le gonflement linéaire des en-têtes [3, 7].

Troisièmement, la liaison cryptographique obligatoire des jetons à la clé du détenteur via `DPoP` (*Demonstrating Proof-of-Possession*, `RFC 9449`) ou `mTLS` (*Mutual TLS*, `RFC 8705`), sous un profil durci inspiré de `RFC 9700` et plafonné à une durée de vie `TTL ≤ 15 min` en paliers critiques (`EXIG-IAM-15`), neutralise le rejeu de jetons porteurs volés [4, 11, 13]. Quatrièmement, tout acte irréversible de portée `P3` (ou exception `P2` hors seuil) requiert une escalade humaine hors bande `OpenID Connect CIBA` (*Client-Initiated Backchannel Authentication*, `auth_req_id`) [5], couplée par l'architecture à `FIDO2` et scellée sur la **preuve d'action C.6** `h = SHA-256(JCS(...))` (`JCS`, *JSON Canonicalization Scheme*) après filtrage `I-JSON` strict (`RFC 7493`, `ciba_approval.py`) [6]. Le jeton signé demeure retenu à la passerelle `PEP` hors de portée du modèle [5].

Cinquièmement, face à zéro norme `KYA` ratifiée sur neuf chantiers recensés (0/9, relevé analytique du traité) et à l'absence de révocation en cascade dans les protocoles agentiques, la défense repose sur des contrats bilatéraux provisoires, des durées courtes et un automate temps réel `SSF`/`CAEP` (*Shared Signals Framework* / *Continuous Access Evaluation Profile*) reliant `IdP`, gestion des événements sécuritaires (`SIEM`), orchestration sécuritaire (`SOAR`) et `PEP` [8, 9, 10].

## 17.2 Fédération OBO inter-systèmes, escalade supervisée CIBA et révocation temps réel SSF/CAEP

### 17.2.1 Délégation OBO (RFC 8693), DPoP et RAR

L'analyse normative de la `RFC 8693` (*OAuth 2.0 Token Exchange*, janvier 2020) met au jour un angle mort majeur désigné sous le nom de **rupture au deuxième saut** [1]. Sa section 4.1 définit la revendication imbriquée `act` pour signaler une délégation et identifier l'acteur intermédiaire, mais sa section 1 place hors périmètre la syntaxe interne, la sémantique applicative et les propriétés de sécurité des jetons échangés [1]. En pratique, un serveur de ressources recevant un jeton au deuxième saut évalue surtout le sujet (`sub`) et le dernier acteur déclaré, sans mécanisme universel permettant d'interroger toute la chaîne amont ni d'imposer une réduction de portée entre domaines distincts [1, 2].

La `RFC 8693` prévoit certes `may_act` (section 4.4), mais son interprétation reste circonscrite à un même domaine sans cascade opposable au-delà de deux relais [1]. Dès que la délégation traverse une passerelle `PEP` puis un second orchestrateur externe, la visibilité sur le mandat se dégrade sans renégociation explicite auprès du service d'autorisation [1, 2].

Pour éliminer ce défaut structurel tout en respectant `EXIG-IAM-08` à `EXIG-IAM-14`, `EXIG-MCP-11`, `EXIG-ORC-04`, `ADR-005`, `ADR-018`, `CAP-036` et les portes `PRR S-03`, `PRR S-04` et `PRR S-05`, le `PEP` et le service d'émission de jetons (`STS`) appliquent quatre invariants cumulatifs :

- **Prohibition absolue du passage de jeton** : aucun serveur `MCP` ou agent aval NE DOIT PAS accepter un jeton dont l'audience (`aud`) ne le désigne pas explicitement selon `RFC 8707` (*Resource Indicators*) [2]. Chaque franchissement impose un échange `RFC 8693` où l'agent appelant s'authentifie sans secret fixe via son justificatif `SPIFFE` (*Secure Production Identity Framework for Everyone* : `client_assertion` `JWT-SVID`, *JSON Web Token* / *SPIFFE Verifiable Identity Document*, ou `X.509-SVID` en `mTLS`, ← Chapitre 16) [1, 2].
- **Plafonnement à deux sauts et non-prolongation temporelle** : la profondeur de la chaîne `act` NE DOIT JAMAIS dépasser deux niveaux (`hops ≤ 2`), et l'expiration `exp` du jeton délégué NE DOIT JAMAIS excéder celle du parent (`exp ≤ parent_exp`) [1].
- **Intersection monotone à trois termes** : les droits effectifs au saut `k` résultent strictement de l'intersection entre privilèges du mandant (`sub`), enveloppe statutaire du gabarit de l'agent appelant et périmètre minimal requis par la tâche [1, 3].
- **Propagation nominative jusqu'aux dépôts et progiciels** : afin d'éviter les cinq ruptures d'héritage de listes de contrôle d'accès (`ACL`, *Access Control List*, distincte de la couche anti-corruption du ← Chapitre 12) documentées au ← Chapitre 10, l'identité nominale (`sub`) atteint les filtres niveau ligne (`RLS`) des bases `SQL` et les `API` `ERP`, `CRM` ou `ITSM`, le `PEP`/`MCP` projetant le périmètre réduit devant les progiciels sans support `RAR` natif [2, 3].

Les limites d'autorisation granulaires sont exprimées au moyen des requêtes d'autorisation riches `RAR` (`RFC 9396`, mai 2023) [3]. Plutôt que des chaînes `scope` grossières telles que `erp:write` ou `finance:write`, le champ structuré `authorization_details` précise type d'action métier, emplacements cibles, identifiants d'outils et plafonds chiffrés [3]. Un agent d'exploitation ne reçoit ainsi d'autorisation que pour un bon de commande `ERP` borné par fournisseur, un changement `ITSM` limité à un service ou un virement plafonné à `500 $ CA` sur un centre de coûts précis, empêchant tout mouvement latéral [3].

À l'intérieur d'un même domaine de confiance, l'empilement linéaire de signatures `OBO` cède la place au **jeton de transaction** (`Txn-Token`, brouillon de groupe de travail `IETF WG` `draft-ietf-oauth-transaction-tokens-11` du 30 juillet 2026 actualisant `-09`, expirant le 31 janvier 2027 et non ratifié comme `RFC` au gel) [7]. Émis par un service dédié (*Transaction Token Service*, `TTS`), ce jeton court scelle de façon immuable le sujet d'origine (`sub`), l'identifiant de transaction (`txn`), la charge appelante (`req_wl`) et l'objet contextuel `tctx` [7]. Dans le banc `pqc_http431.py` (`_build_tx_token_payload`, lignes 81–92, `G0`), `tctx` est condensé en chaîne hexadécimale `JCS SHA-256` et `req_wl` (`REQUIRED` au § 9.2 de `-11`) est omis par simplification — en production conforme au brouillon `-11`, `req_wl` DOIT être présent et `tctx` encapsulé en objet JSON (p. ex. `{"hash": "..."}`) — pour préserver une taille constante `O(1)` (→ Chapitre 18) [7].

En parallèle, un jeton porteur non lié à son détenteur constitue une vulnérabilité critique illustrée par les vols de jetons `OAuth` (campagne `UNC6395` d'août 2025 sur `Salesloft Drift` et `Salesforce`, repère hors sources `L+` du chapitre à confirmer). En articulation avec le socle `IAM` (← Chapitre 16, § 16.2.1), la meilleure pratique courante `RFC 9700` (`BCP 240`, *Best Current Practice*, janvier 2025) proscrit l'octroi par mot de passe (`MUST NOT`), déconseille l'implicite (`SHOULD NOT`, interdit par `EXIG-IAM-13`), prescrit `PKCE` (*Proof Key for Code Exchange*, généralisé en `PKCE S256`) et recommande des jetons liés à l'expéditeur [13]. Elle s'articule avec `RFC 9207` sur l'identification de l'émetteur (`iss`, prévenant la confusion d'émetteur) et `RFC 9728` sur les métadonnées de ressources protégées adoptées pour `MCP` [12, 13, 14] (Tableau 17.1).

Pour toute opération en palier `P2`, `P3`, `P1` sensible ou risque élevé (`EXIG-IAM-13` à `EXIG-IAM-15`), l'architecture impose soit `mTLS` (`RFC 8705`, `cnf["x5t#S256"]`), soit `DPoP` (`RFC 9449`) [4, 11, 13] (Figure 64). L'en-tête `dpop+jwt` lie l'empreinte de clé `cnf["jkt"]`, la méthode HTTP `htm`, l'URI cible `htu`, le condensat du jeton `ath` et un identifiant unique `jti` anti-rejeu [4]. Dans le sillage de la brièveté prônée par `RFC 9700` [13], le profil `EXIG-IAM-15` / `PRR S-05` plafonne la validité à 15 minutes (`TTL ≤ 15 min`) sans jeton de rafraîchissement silencieux pour les délégations autonomes.

En marge de ce socle ratifié, le Tome 1 (§ 17.6.2) évalue quatre approches de traçabilité multi-sauts : jetons imbriqués, accréditations vérifiables chaînées, journalisation corrélée et atténuation par *caveats* incluant `Macaroons`, `Biscuit` et `GNAP` (`RFC 9635`). La veille transversale des Tomes y ajoute les assertions `JWT` client (`RFC 7523`, `Tome 2 § 6.3`, `Tome 3 § 10`) ainsi que les pistes émergentes `IETF` `ID-JAG`, `agentproto` et `dawn` (`Tome 3`, `Tome 4 § 2.1.2`, `Tome 5 § 7.2`). Aucune ne remplace en production la combinaison `RFC 8693` + `DPoP`/`mTLS` au gel du 2 décembre 2026 [1, 4, 13].

![Délégation OBO à deux sauts (RFC 8693), réduction monotone RAR, preuve DPoP/mTLS et profil RFC 9700 (≤ 15 min)](../../schemas/rendus/SCH-17-01.svg)

*Figure 64 — SCH-17-01 : Séquence normative de délégation OBO à deux sauts maximum prohibant le passage de jeton, calculant l'intersection monotone via RAR et vérifiant la preuve cryptographique DPoP/mTLS sous profil RFC 9700 (TTL ≤ 15 min).*

La conformité de cette barrière `OBO` et `DPoP` est vérifiée de façon déterministe à la porte `G0` par `obo_dpop.py` (couvert par `test_authz_pqc_audit.py` au sein des 23 tests d'`authz_pqc_audit` et des 83/83 tests `pytest` de la trousse). L'extrait synchronisé `G0-EX-CH02-01` (identifiant `CA-G0-SYNC` issu du Tome 8, Annexe D) montre `validate_obo_delegation` rejetant tout passage de jeton (`TOKEN_PASSTHROUGH_AUD_MISMATCH`), toute absence d'identité `NHI` (`MISSING_NHI_ACTOR`), tout dépassement de deux sauts (`MAX_HOPS_EXCEEDED`), toute prolongation illicite (`EXP_EXTENSION_FORBIDDEN`) ainsi que toute anomalie ou rejeu `DPoP` [1, 2, 4].

<!-- CA-G0-SYNC id="G0-EX-CH02-01" path="Sources/Tomes/Tome 8 - Ingénierie exécutable et homologation vérifiable/trousse/authz_pqc_audit/obo_dpop.py" lines="85-114" sha256="d3c2d0ce031a283ba8b3e85fc230c51f6fa036a46942a573dfd77351922d2991" -->
```python
def validate_obo_delegation(
    token_claims: dict[str, Any], expected_audience: str,
    parent_exp: int | None, dpop_proof: dict[str, Any] | None,
    http_method: str, http_uri: str, now_ts: int, max_hops: int = 2,
    access_token: str | None = None, used_dpop_jtis: set[str] | None = None,
) -> OboValidationResult:
    """Valide OBO <= max_hops, aud, parent_exp et liaison DPoP + cnf."""
    raw = token_claims.get("sub") if isinstance(token_claims, dict) else ""
    sub = raw if isinstance(raw, str) else ""
    chain = extract_act_chain(token_claims)
    hops, exp = len(chain), token_claims.get("exp") if sub else None
    if not sub or hops == 0:
        err = "MISSING_NHI_ACTOR"
    elif token_claims.get("aud") != expected_audience:
        err = "TOKEN_PASSTHROUGH_AUD_MISMATCH"
    elif hops > max_hops:
        err = "MAX_HOPS_EXCEEDED"
    elif isinstance(exp, bool) or not isinstance(exp, int) or exp <= now_ts:
        err = "TOKEN_EXPIRED"
    elif parent_exp is not None and exp > parent_exp:
        err = "EXP_EXTENSION_FORBIDDEN"
    else:
        err = _check_dpop_binding(
            token_claims, dpop_proof, http_method, http_uri, access_token,
            used_dpop_jtis)
    if err is not None:
        return OboValidationResult(False, sub, chain, hops, err)
    if used_dpop_jtis is not None and dpop_proof is not None:
        used_dpop_jtis.add(str(dpop_proof["jti"]))
    return OboValidationResult(True, sub, chain, hops, None)
```

À ce contrôle s'ajoutent les vérifications de `_check_dpop_binding`, qui refusent toute requête sans clé de confirmation (`MISSING_CNF_BINDING`) ou sans preuve (`MISSING_DPOP_PROOF`), tout type différent de `dpop+jwt` (`INVALID_DPOP_TYP`), toute discordance `htm` (`DPOP_HTM_MISMATCH`), `htu` (`DPOP_HTU_MISMATCH`), de clé (`DPOP_CNF_MISMATCH`) ou d'empreinte (`DPOP_ATH_MISMATCH`), et tout `jti` manquant (`MISSING_DPOP_JTI`) ou rejoué (`DPOP_JTI_REPLAY`), vérifiés par `test_authz_pqc_audit.py` [4, 13].

Une frontière stricte sépare toutefois ce socle vérifié en `G0` de la prescription normative `EXIG-IAM-15` (`Tome 2 § 9.3`) et `EXIG-IAM-10`. D'une part, `validate_obo_delegation` vérifie `exp > now_ts` et `exp ≤ parent_exp`, sans imposer seule le plafond `TTL ≤ 15 min` (`exp - iat ≤ 900 s`). D'autre part, `delegated_token_claims.schema.json` exige un tableau `authorization_details` (`RAR`), mais l'intersection sémantique monotone (`mandant ∩ agent ∩ tâche`) relève du `STS` à l'émission et du point de décision de politique (`PDP`, *Policy Decision Point*) à l'exécution, hors périmètre d'`obo_dpop.py`.

| Standard ou brouillon `IETF` / `OpenID` | Rôle précis dans la chaîne de mandat | Invariant technique imposé au `PEP` / `STS` | Rejet déterministe en cas de violation |
|---|---|---|---|
| `RFC 8693` (*Token Exchange*) | Échange explicite `OBO` par saut (`sub`, `act`) | `hops ≤ 2`, `exp ≤ parent_exp`, `client_assertion` `SVID` [1] | `MAX_HOPS_EXCEEDED` ou `EXP_EXTENSION_FORBIDDEN` |
| `RFC 8707` (*Resource Indicators*) | Ciblage strict d'une audience unique (`aud`) | Rejet du passage de jeton (`EXIG-MCP-11` / `EXIG-IAM-12`) [2] | `TOKEN_PASSTHROUGH_AUD_MISMATCH` |
| `RFC 9396` (`RAR`) et `Txn-Token -11` *(brouillon IETF WG, exp. 31 janvier 2027, non RFC)* | Détails fins (`authorization_details`) et trace `tctx` [3, 7] | Intersection `mandant ∩ agent ∩ tâche` ; profil `O(1)` `G0` [3, 7] | Refus de portée excédentaire au contrôle `PEP` |
| `RFC 9449` (`DPoP`) et `RFC 8705` (`mTLS`) | Preuve de possession de clé par requête/canal | Correspondance `cnf`, `htm`, `htu`, `ath`, `jti` unique [4, 11] | `DPOP_CNF_MISMATCH` ou `DPOP_JTI_REPLAY` |
| `RFC 9700`, `9207`, `9728` | Profil de sécurité `BCP 240` et découverte | `MUST NOT` mot de passe, `SHOULD NOT` implicite (`EXIG-IAM-13`), `PKCE S256`, `iss`, `TTL ≤ 15 min` (`EXIG-IAM-15`) [12, 13, 14] | Rejet d'émission au `STS` et d'admission au `PEP` |

*Tableau 17.1 — Articulation normative des standards OAuth 2.0 (BCP 240 / RFC 9700, préparant OAuth 2.1) et du brouillon Txn-Token dans la délégation OBO à deux sauts.*

La Figure 65 (`SCH-17-04`, insérée en complément direct de `SCH-17-01`) illustre la rupture au deuxième saut et la complémentarité entre `OBO`/`RAR` et le jeton de transaction `O(1)`.

![Rupture au deuxième saut RFC 8693, intersection monotone RAR et Jeton de transaction O(1)](../../schemas/rendus/SCH-17-04.svg)

*Figure 65 — SCH-17-04 : Angle mort au deuxième saut RFC 8693 (Z1), réduction RAR à hops ≤ 2 (Z2) et Jeton de transaction O(1) (brouillon IETF -11, Z3).*

### 17.2.2 Approbation CIBA, KYA et révocation SSF/CAEP

Même bornée par `RFC 8693` et `DPoP`, la délégation autonome s'arrête devant les actes irréversibles ou exceptions d'entreprise critiques (`EXIG-AUT-09` à `EXIG-AUT-16`, `ADR-012`, `ADR-018`, `ADR-025`, `CAP-002`, `PRR S-10`, `PRR S-15`, `SBB-SIGNED-HUMAN-APPROVAL`, → Chapitre 35) [5]. Ce périmètre couvre les bons de commande `ERP` hors seuil, les changements `ITSM` critiques, les écritures sensibles au système d'information des ressources humaines (`SIRH`) ainsi que, à titre prospectif, les rails de paiement agentique maintenus hors production au statut `Surveiller` (`AP2`, *Agent Payments Protocol*, `ACP` commercial — *Agentic Commerce Protocol*, distinct d'*Agent Communication Protocol* — et `UCP`, *Universal Commerce Protocol*, `EXIG-INT-22`, ← Chapitre 08). Ni un courriel hérité de la gestion de processus (`BPM`) ou de l'automatisation robotisée (`RPA`) ni une confirmation en clavardage ne font preuve : une injection indirecte peut altérer les arguments et le clic local nourrit la fatigue d'approbation (← Chapitre 05).

Pour sceller l'acte soumis à visa humain, la passerelle `PEP` met en œuvre `OpenID Connect` **CIBA** (*Core 1.0*) [5], qui dissocie dispositif de consommation et dispositif d'authentification sans redirection par navigateur. L'architecture (`EXIG-AUT-09`, `EXIG-AUT-14`) lui associe une authentification biométrique `FIDO2`/`WebAuthn` sur un appareil distinct du canal de l'agent. Sur appel hors seuil, la passerelle intercepte l'appel, suspend le flux durable à coût `CPU` nul (`awakeable` `Temporal`, ← Chapitre 15) et passe en état `TASK_STATE_AUTH_REQUIRED`.

La sécurité du scellement repose sur la **preuve d'action C.6** (`h = SHA-256(JCS(...))`, Figure 66). Le filtrage `I-JSON` strict (`RFC 7493`, mars 2015 : `UTF-8` sans paires isolées, clés uniques, entiers dans `[-(2^53 - 1), +(2^53 - 1)]` [6]) est durci par `validate_ijson_strict` (`ciba_approval.py`), qui rejette tout flottant (`float`), `NaN` et `Infinity` au profit d'entiers exacts. L'objet canonisé selon `JCS` (`RFC 8785`, → Chapitre 22) assemble six champs immuables (outil, version, `definition_digest` du ← Chapitre 07, identifiant `NHI` d'agent, identifiant de tâche et arguments validés), et le condensat `h` s'affiche lisiblement sur le dispositif `FIDO2` hors bande [5, 6].

L'extrait synchronisé `G0-EX-CH02-02` (scellage `CA-G0-SYNC`, Annexe D) issu du module `ciba_approval.py` de la trousse Tome 8 (`SBB-SIGNED-HUMAN-APPROVAL`, → Chapitre 35) réalise ce verrouillage préalable [5, 6] :

<!-- CA-G0-SYNC id="G0-EX-CH02-02" path="Sources/Tomes/Tome 8 - Ingénierie exécutable et homologation vérifiable/trousse/authz_pqc_audit/ciba_approval.py" lines="106-117" sha256="423ebd61ce4996bf314c2fcecab18e48129d46e379a70eaf57780b5e1e395307" -->
```python
def compute_action_hash_h(
    outil: str, version: str, definition_digest: str,
    agent_id: str, task_id: str, arguments: dict[str, Any],
) -> str:
    """Valide I-JSON puis calcule h = SHA-256(JCS(action)) selon C.6."""
    obj = {
        "outil": outil, "version": version,
        "definition_digest": definition_digest,
        "agent_id": agent_id, "task_id": task_id, "arguments": arguments,
    }
    validate_ijson_strict(obj)
    return jcs_sha256_hex(obj)
```

À l'issue de la signature biométrique hors bande, le serveur d'approbation émet un jeton conforme au contrat `SBB-SIGNED-HUMAN-APPROVAL` (`ciba_approval.py`), de type `approbation+jwt` (interdisant toute confusion avec un jeton d'accès `at+jwt`), valide au plus 15 minutes et muni d'un identifiant `jti` unique. Ce jeton est remis exclusivement à la passerelle `PEP` — hors du contexte du modèle — et jamais à l'agent appelant, qui rejoue simplement son appel avec sa clé d'idempotence et la référence non secrète `auth_req_id` [5].

Avant de relâcher l'appel vers le système cible, le `PEP` vérifie la signature `JWS`, recalcule l'empreinte `h` via `compute_action_hash_h`, appelle `verify_ciba_approval_tokens` pour contrôler la séparation des tâches (`SoD`, *Separation of Duties* : `approver != sub` et double approbateur en `P3`) ainsi que l'unicité `jti`, puis scelle le journal d'audit `C.8` via `AuditChainLedger` (→ Chapitre 22) [5, 6]. Frontière `G0` : `verify_ciba_approval_tokens` valide `typ = approbation+jwt`, `action_sha256 == expected_h`, `exp > now_ts`, quorum et `jti` sur dictionnaires décodés, sans contrôler seule la signature `JWS` ni borner `exp - iat ≤ 900 s`.

![Approbation humaine hors bande CIBA + FIDO2 liée à l'empreinte JCS (h) : scellement cryptographique de l'acte](../../schemas/rendus/SCH-17-02.svg)

*Figure 66 — SCH-17-02 : Séquence d'approbation hors bande OpenID Connect CIBA + FIDO2 imposant le filtre I-JSON (RFC 7493), le calcul du condensat h = SHA-256(JCS(...)), le contrôle de séparation des tâches et la rétention du jeton au PEP hors du modèle.*

Si `OBO` et `CIBA` sécurisent les exécutions internes, l'admission d'agents tiers inter-entreprises (*Know Your Agent*, **KYA**) accuse un déficit normatif critique. Neuf chantiers ont été recensés dans six organismes internationaux (relevé du traité, Tome 1 § 18.1) :

- Au **W3C**, deux groupes communautaires (*Agent Identity Registry Protocol* et *AI Agent Protocol*) restent hors voie des normes sans Recommandation.
- À l'**OpenID Foundation**, le groupe communautaire `AIIM` (*AI Identity Management*) exclut de sa charte la production de protocoles mondiaux au profit d'un futur groupe de travail.
- À la **Decentralized Identity Foundation** (`DIF`), la spécification communautaire `KYA-OS` demeure en relecture sans ratification.
- À l'**IETF**, deux soumissions individuelles (`draft-sharif-openid-agent-identity` et `draft-drake-agent-identity-registry`) restent non adoptées, et `WIMSE` (*Workload Identity in Multi-System Environments*) porte `draft-ietf-wimse-aims-01` (2 novembre 2026, *Internet-Draft*, ← Chapitre 16).
- Au **NIST** (`NCCoE` / `CAISI`, *National Cybersecurity Center of Excellence* / *Center for AI Standards and Innovation*), les documents de concept restent non normatifs.
- Chez **Akamai**, une proposition commerciale propriétaire complète ce paysage sans statut de standard.

Sur ces neuf chantiers (2 + 1 + 1 + 3 + 1 + 1), aucune norme `KYA` n'est ratifiée au gel du 2 décembre 2026 (0/9), laissant la diligence entière à l'organisation réceptrice (agent tiers de gestion d'entrepôt `WMS`, automate `ITSM` infogéré ou agent `B2B`). Selon le Tome 1 (§ 18.4, hors sources `L+` du chapitre à confirmer), deux facteurs amplifient ce risque : la mutabilité continue des poids, invites ou outils entre admission et invocation (`arXiv:2605.30169`, repère hors `L+` à vérifier) et les fraudes par paiement autorisé (`APP`, *Authorized Push Payment*) assistées par hypertrucage (illustrées au Royaume-Uni, repère hors `L+` à confirmer, par le plafond de remboursement `PSR` de 85 000 £ depuis le 7 octobre 2024).

En attendant des fédérations accréditées inspirées d'`eIDAS 2.0` (audits tous les 24 mois et listes de confiance, → Chapitre 26) ou du service de métadonnées `FIDO MDS` (*Metadata Service*), l'admission `B2B` multisectorielle repose sur des contrats bilatéraux provisoires adossés à `Q-A`..`Q-E` (← Chapitre 16). Elle mobilise les substituts d'inventaire avant le 1er mai 2027 sous `BSIF E-23` et, à titre indicatif via la source secondaire `AIBanks.ca` (portail AMF en Statut F), sous le repère AMF [15].

À ce vide `KYA` s'ajoute **l'asymétrie entre l'émission et la révocation**. L'inventaire comparatif de dix mécanismes (Tome 1 § 20.4) relève trois pathologies récurrentes :

1. **Le silence normatif**, sur les quatorze champs de la carte d'agent `A2A` (`v1.0.0`/`v1.0.1`, sans `nbf`, `iat`, `exp` ni état, ← Chapitre 08) et sur la page d'autorisation `MCP 2025-11-25` (← Chapitre 07), comblé par `RFC 9700` [13].
2. **L'interdiction sans moyen de vérification**, telle l'obligation `MUST NOT` d'`A2A` sans point de statut, `RFC 7009` (`SHOULD` facultatif) et `RFC 8693` (sécurité des jetons hors périmètre [1]) face à l'introspection `RFC 7662`.
3. **L'état déclaré sans budget de fraîcheur**, observé dans les brouillons de registres (`CSA`, *Cloud Security Alliance*, et `AGNTCY ADS`, *Agent Directory Service*) ou dans les mandats `AP2` (← Chapitre 08).

Le précédent des infrastructures à clés publiques (`PKI`, Tome 1 § 20.5) confirme cette difficulté : latence de publication des listes de révocation (`CRL`, `RFC 5280`), état ponctuel des répondeurs en ligne (`OCSP`, `RFC 6960`) et abandon annoncé d'`OCSP` par *Let's Encrypt* le 6 août 2025 au profit de certificats courts (repère hors `L+` à confirmer). De plus, aucun standard agentique ratifié n'offre de **révocation en cascade** multi-sauts [1, 8] (Figure 67) : `draft-chen-oauth-agent-revocation-01` (30 octobre 2026) demeure une soumission individuelle non adoptée au 2 décembre 2026 [8].

![Angles morts B2B : 0/9 norme KYA ratifiée et asymétrie émission/révocation compensée par SSF/CAEP](../../schemas/rendus/SCH-17-03.svg)

*Figure 67 — SCH-17-03 : Matrice des angles morts B2B (zéro norme KYA ratifiée sur neuf chantiers, asymétrie sur dix mécanismes de révocation) et parades immédiates par contrats Q-A..Q-E, TTL ≤ 15 min et automate SSF/CAEP.*

L'architecture compense cette asymétrie par deux mécanismes éprouvés (Tableau 17.2). D'une part, la durée courte (`TTL ≤ 15 min` en `P2`/`P3`, `EXIG-IAM-15`) borne l'exposition résiduelle en cohérence avec le raccourcissement programmé des cycles `TLS` (*Transport Layer Security* : 100 jours à compter du 15 mars 2027, `ANC-023`, puis 47 jours à compter du 15 mars 2029, `ANC-030`) et la transition post-quantique 2030–2035 (`2030-2035-G7-PQC-FINANCE`, → Chapitre 18). D'autre part, un automate se branche sur les standards finalisés le 29 août 2025 **OpenID Shared Signals Framework (SSF 1.0)** et **Continuous Access Evaluation Profile (CAEP 1.0)** pour diffuser en temps réel des événements de sécurité (`SET`) vers chaque passerelle [9, 10].

Ces deux spécifications forment un bus temps réel reliant `IdP`, `SIEM`/`SOAR` et passerelles `PEP` en complément de la validation statique. `SSF 1.0` normalise l'inscription des récepteurs et le transport des jetons `SET` [9], tandis que `CAEP 1.0` définit la sémantique des changements d'état de session et de révocation en cours d'exécution [10]. Dès qu'une alerte `SOAR`, un départ au `SIRH` ou une dérive survient, le contrôleur central diffuse un signal `CAEP` sans attendre l'expiration naturelle des jetons.

| Mécanisme / Couloir | Émission contre révocation | Latence / Limite observée | Parade architecturale obligatoire |
|---|---|---|---|
| Carte d'agent `A2A` et clé (`RFC 7515`) | Signature spécifiée ; zéro statut ni fraîcheur | Interdiction `MUST NOT` sans répondeur ni horloge | Magasin d'ancrage gouverné et réinterrogation bornée (← Chapitre 08, ← Chapitre 16) |
| Échange `OBO` (`RFC 8693`) et `OAuth` (`7009`/`7662`) | Échange détaillé ; `7009` en `SHOULD`, cascade absente [1] | Révocation multi-sauts absente (`-01` non adopté) [8] | `TTL ≤ 15 min` (`EXIG-IAM-15`), `DPoP`/`mTLS` et `Txn-Token` [4, 7, 13] |
| Révocation `PKI` (`CRL` / `OCSP`) | Listes datées ou état ponctuel | Latence `CRL` ; arrêt annoncé d'`OCSP` *Let's Encrypt* (repère Tome 1, 6 août 2025, hors `L+` à confirmer) | Journalisation de fraîcheur `CRL`/`OCSP` et cycles courts (→ Chapitre 18) |
| Événements `SSF 1.0` / `CAEP 1.0` (`IdP`/`SIEM-SOAR` → `PEP`) | Diffusion asynchrone d'événements `SET` [9, 10] | Nécessite récepteur relié au `PEP` et moteur durable | Automate `ACTIVE ↔ SUSPENDED → REVOKED` terminal (`< 10 s` cible `PEP` `POR-003` / `PRR S-14`, `≤ 15 min` global, → Chapitre 21) |

*Tableau 17.2 — Synthèse de l'asymétrie émission/révocation et parades d'architecture déployées.*

Implémenté dans `revocation_fsm.py` (`G0`, matérialisant la porte bloquante `PRR S-14` du coupe-circuit centralisé du centre d'opérations de sécurité `SOC`), cet automate gère les transitions déterministes `ACTIVE ↔ SUSPENDED → REVOKED` (état terminal irréversible) sur événements `SSF`/`CAEP` ou `SOC`/`SOAR` [9, 10] : `assert_active` exige un sujet `ACTIVE` et un `jti` non révoqué (tout en ignorant `now_ts` et sans surveiller de battement réseau en `G0`). Cette brique exécutable se distingue de la prescription normative d'`EXIG-IAM-15`, `EXIG-IAM-18` et `EXIG-IAM-20` (`Tome 2 § 9.3–9.4`) : si le fournisseur impose `TTL > 15 min`, l'écart est compensé par la liaison `DPoP`/`mTLS` et la révocation temps réel ; sans `SSF`/`CAEP`, le `TTL` ne dépasse pas la cible du coupe-circuit ou reste confiné derrière la passerelle. Enfin, toute perte du canal `SSF`/`CAEP` ou état illisible déclenche un **échec en mode fermé** au `PEP`, avec expulsion `awakeable` `Temporal` et journalisation `CRL`/`OCSP`.

Enfin, raccourcir un justificatif `SPIFFE` à 24 heures — tel *Google Cloud Agent Identity* (avril 2026, repère secondaire du Tome 1 § 20.5 hors sources primaires `L+` du chapitre) — borne la fenêtre d'exploitation d'un secret volé sans remplacer la révocation immédiate ni l'inventaire gouverné (← Chapitre 16). Seule la combinaison `TTL ≤ 15` minutes (`EXIG-IAM-15`), `DPoP`/`mTLS` et `SSF`/`CAEP` au `PEP` maîtrise le retrait d'accès.

## 17.3 Synthèse des schémas, livrables, exigences probatoires et trois invariants exécutables

Les quatre figures structurent la chaîne de délégation : Figures 64 (`SCH-17-01`) et 65 (`SCH-17-04`, `OBO`, `RAR`, `Txn-Token O(1)`, `DPoP`/`mTLS`, § 17.2.1), puis Figures 66 (`SCH-17-02`, `CIBA` + `FIDO2` au `PEP`) et 67 (`SCH-17-03`, `KYA` 0/9 et `SSF`/`CAEP`, § 17.2.2).

En entrée, ce dispositif consomme `SPIFFE`/`SVID` et `Q-A`..`Q-E` (← Chapitre 16), l'ergonomie anti-complaisance (← Chapitre 05), `AP2`/`A2A` (← Chapitre 08) et la passerelle `PEP` (← Chapitre 09). Il reprend aussi l'héritage `ACL` des contrats `ODCS` (*Open Data Contract Standard*, ← Chapitre 10) et la veille `awakeable` durable (← Chapitre 15), en coordination avec `eIDAS 2.0` (→ Chapitre 26) et les blocs `SBB` exécutables (→ Chapitre 35).

En sortie, il alimente le confinement des injections (→ Chapitre 19), l'audit `JCS`/`SCITT` (*Supply Chain Integrity, Transparency, and Trust*) et `W3C Trace Context` (→ Chapitre 22), le rejet des comptes surprivilégiés (→ Chapitre 30), les registres `PRR` (→ Chapitre 34) et le dimensionnement post-quantique des en-têtes (→ Chapitre 18) [4, 7, 10] (Tableau 17.3).

| Livrable d'ingénierie | Exigences et contrats couverts | Vérification exécutable (`G0`–`G1`) |
|---|---|---|
| Courtier `OBO` `RFC 8693`/`8707`/`9396`/`9700` + `DPoP`/`mTLS` | `EXIG-IAM-08..15`, `EXIG-MCP-11`, `EXIG-ORC-04`, `ADR-005`, `ADR-018`, `CAP-036`, `PRR S-03`, `PRR S-04`, `PRR S-05` | Validation `obo_dpop.py` (`G0-EX-CH02-01`) : `aud`, `hops ≤ 2`, `exp ≤ parent_exp`, anti-rejeu `jti` `DPoP` ; intersection `RAR` et `TTL ≤ 15 min` appliqués au `STS`/`PEP` (`EXIG-IAM-10/15`) |
| Service d'approbation hors bande `CIBA` + `FIDO2` (`C.6`) | `EXIG-AUT-09..16`, `ADR-012`, `ADR-018`, `ADR-025`, `CAP-002`, `PRR S-10`, `PRR S-15`, `SBB-SIGNED-HUMAN-APPROVAL` | Validation `ciba_approval.py` (`G0-EX-CH02-02`) : filtrage `I-JSON`, `h = SHA-256(JCS(...))`, `approver != sub`, rétention `PEP` (signature `JWS` et scellement `C.8` au `PEP`) |
| Automate de révocation temps réel `SSF 1.0` / `CAEP 1.0` | `EXIG-IAM-15/18/20`, `EXIG-SEC-25`, `PRR S-14`, `RFC 7009`/`7662`, `OpenID SSF/CAEP` | Validation `revocation_fsm.py` (`G0`) : `REVOKED` terminal (`PRR S-14` `< 10 s`) ; norme `EXIG-IAM-15/18` imposant échec fermé sur perte `SSF`/`CAEP`, expulsion `Temporal` et `TTL ≤ 15 min` |
| Protocole contractuel `KYA` provisoire `B2B` multisectoriel | `Q-A`..`Q-E`, substituts internes logistiques/TI et jalon du 1er mai 2027 (`BSIF E-23` / repère AMF via `AIBanks.ca`, portail AMF en Statut F [15]) | Clôture bilatérale de responsabilité avant admission `B2B` et refus fermé sur mutation non réadmise |

*Tableau 17.3 — Livrables d'ingénierie, exigences normatives et preuves exécutables du Chapitre 17.*

La base documentaire fermée au 2 décembre 2026 s'appuie sur les quinze sources primaires vérifiées [1] à [15] et les modules `obo_dpop.py`, `ciba_approval.py` et `revocation_fsm.py` validés en `G0` (clause non-avis en Annexe D). Les exclusions Statut F `lautorite.qc.ca` et `genai.owasp.org` (Annexe A) sont compensées respectivement sous réserve via `AIBanks.ca` [15] et par `SRC-055` (→ Chapitre 19), préparant l'automatisation `TLS` à 47 jours et `ML-DSA` (→ Chapitre 18).

> **Trois invariants exécutables — Chapitre 17**
>
> 1. **Échange `OBO` atténué à deux sauts et zéro passage de jeton (`EXIG-IAM-08..14`, `EXIG-MCP-11`)** : tout passage de frontière impose un échange `RFC 8693` ciblé par audience unique (`RFC 8707`), borné à ≤ 2 niveaux `act`, sous intersection monotone `mandant ∩ agent ∩ tâche` (`RAR RFC 9396`), liaison `DPoP`/`mTLS` (`RFC 9700`) et `TTL ≤ 15 min` (`EXIG-IAM-15`) sans prolongation d'expiration.
> 2. **Scellement `CIBA` + `FIDO2` sur `h = SHA-256(JCS(...))` retenu au `PEP` (`EXIG-AUT-09/12..15`)** : toute opération `P3` ou critique rejette les flottants hors profil `C.6` (`I-JSON RFC 7493`), lie la biométrie hors bande au condensat canonique `h`, impose `approver != sub` et retient le jeton `approbation+jwt` à `jti` unique exclusivement à la passerelle hors de portée du modèle.
> 3. **Compensation de l'asymétrie `KYA` et de révocation (`SSF 1.0`/`CAEP 1.0`, `PRR S-14`)** : en l'absence de norme `KYA` ratifiée (0/9) et de révocation en cascade automatique, tout mandat délégué expire en ≤ 15 minutes (`EXIG-IAM-15`) et tout événement `SSF`/`CAEP` bascule irréversiblement l'automate en état `REVOKED` terminal avec expulsion des tâches en veille.
