# Chapitre 18 — Automatisation PKI à 47 jours (ACME/SDS), agilité post-quantique ML-DSA/SLH-DSA et compatibilité des passerelles HTTP

*Question directrice :* Comment automatiser sans billet manuel le renouvellement des certificats `TLS` (*Transport Layer Security*) d'infrastructure à clés publiques (`PKI`, *Public Key Infrastructure*) ramenés à 47 jours et conduire la migration post-quantique (`ML-KEM`, `ML-DSA`, `SLH-DSA`) sans provoquer de rejets `HTTP 431` sur les passerelles et systèmes d'entreprise existants ni compromettre la valeur probatoire décennale ?

## 18.1 Résumé exécutif : automatisation ACME à 47 jours et maîtrise du choc PQC

> **Clause non-avis (`AO-05`)** — Arrêté au gel du 2 décembre 2026, ce chapitre demeure strictement technique et pédagogique ; ses analyses calendaires et prudentielles ne constituent ni un avis juridique ni une certification réglementaire (Annexe D, § 2).

Les identités non humaines parrainées (← Chapitre 16) et les chaînes de délégation au nom du mandant et d'approbation hors bande (`OBO`/`CIBA`, ← Chapitre 17) reposent entièrement sur la solidité opérationnelle et mathématique de la couche cryptographique sous-jacente. Or deux horloges irréversibles convergent entre 2026 et 2035. D'une part, le resserrement de l'écosystème web public réduira par paliers la durée maximale des certificats `TLS` jusqu'à 47 jours, rendant toute gestion manuelle par billets d'exploitation caduque [6, 10]. D'autre part, les normes post-quantiques (`PQC`, *Post-Quantum Cryptography*) du `NIST` et `NIST IR 8547` (octobre 2026) transforment la sortie de `RSA`, `ECDSA` et `EdDSA` en échéance programmée sur 2030–2035 [1, 2, 3, 4].

Ce chapitre clôt le domaine `D06` en traduisant ces deux contraintes en exigences exécutables (`EXIG-SEC-27`, `EXIG-SEC-28`, `DEC-012`, `PRI-012` — Certificats courts automatisés et transition post-quantique sans couture —, `POR-001`, `POR-007`, `POR-011`). Au gel du 2 décembre 2026, le banc `pqc_http431.py` montre que les signatures post-quantiques provoquent dès deux sauts le dépassement `HTTP 431` [7]. Ce blocage impose des références `kid` sur magasin de clés `JWKS` (*JSON Web Key Set*) et des **jetons de transaction** (`Txn-Token`, *Transaction Tokens*, brouillon de groupe de travail `IETF WG` `-11`) encodés en `CBOR` (*Concise Binary Object Representation*) et `COSE` (*CBOR Object Signing and Encryption*) de taille constante `O(1)` [7, 8].

Quatre principes gouvernent la résilience cryptographique des systèmes d'entreprise. Premièrement, le scrutin `Ballot SC-081v3` du *CA/Browser Forum* (mis à jour le 4 octobre 2026) imposera un plafond `TLS` public de 100 jours au 15 mars 2027 (`ANC-023`) puis de 47 jours au 15 mars 2029 (`ANC-030`, avec réutilisation de validation réduite à 10 jours) [6]. L'automatisation intégrale par `ACME` (*Automatic Certificate Management Environment*, `RFC 8555`) et `SPIFFE` / service de découverte de secrets `Envoy SDS` (*Secret Discovery Service*), éliminant tout billet manuel de gestion des services TI (`ITSM`), devient bloquante dès la rampe `J2` (`2027`, `DAPP-T5-02`) puis au Palier `DAPP` `P1` (`2028–2029`, `POR-001`, → Chapitre 31) [6, 10].

Deuxièmement, face à la menace rétroactive « récolter maintenant, déchiffrer ou falsifier plus tard », le théorème de Mosca (`X + Y > Z`) impose une décision anticipée dans la fenêtre 2026–2029 pour toute archive ou carte d'agent `A2A` à conservation longue (> 5 ans sous `EXIG-SEC-28`, p. ex. ≥ 7 ans), appuyée sur une nomenclature cryptographique (`CBOM`, *Cryptographic Bill of Materials*) et trois conditions de **crypto-agilité post-quantique** [4, 5]. Troisièmement, les calendriers officiels (`NIST IR 8547`, `G7`, décret exécutif `EO 14412`, mémorandum `OMB M-26-15` du *Office of Management and Budget*, repères canadiens et échéances prudentielles d'octobre 2028, fin 2028 et juin 2033) DOIVENT rester distingués selon leur portée juridique sans jamais être fusionnés [4, 5].

Quatrièmement, les signatures atteignent 3 309 octets sous `ML-DSA-65` et montent jusqu'à 4 627 octets sous `ML-DSA-87`, soit cinquante à soixante-douze fois la taille d'`Ed25519` (64 octets) [2, 7, 9]. Elles franchissent le seuil `HTTP 431` (8 192 octets) des mandataires inverses sans bascule vers des jetons de transaction `CBOR-COSE O(1)`, `kid`/`JWKS`, transport `TLS 1.3` hybride `X25519MLKEM768` / `MLS` (*Messaging Layer Security*, `RFC 9420`, profil `PQC` distinct à confirmer) et rescellement `SCITT` (*Supply Chain Integrity, Transparency, and Trust*, `RFC 9943`) + `SLH-DSA` (`FIPS 205`) [1, 3, 7, 8, 11].

## 18.2 Automatisation PKI zéro billet à 47 jours et interopérabilité post-quantique sans rejet HTTP 431

### 18.2.1 Automatisation PKI zéro billet ITSM (TLS 100 j → 47 j) via ACME et Envoy SDS

L'interconnexion agentique multiplie les terminaisons cryptographiques : passerelle `PEP`, serveur `MCP` devant progiciel de gestion intégré (`ERP`), gestion de la relation client (`CRM`) ou système `ITSM`, façade `A2A`, service d'émission de jetons (`STS`), serveur `CIBA` et connecteur en zone démilitarisée industrielle (`IDMZ`). Après un plafond historique d'environ un an (398 puis 200 jours), `Ballot SC-081v3` impose deux marches fermes (`EXIG-SEC-27`, `PRI-012`) [6]. Au **15 mars 2027** (`ANC-023`), validité maximale et réutilisation de validation descendront à 100 jours ; au **15 mars 2029** (`ANC-030`), ce plafond tombera à 47 jours et la réutilisation de validation de domaine sera restreinte à 10 jours [6].

À 47 jours (renouvellement effectif tous les 25 à 30 jours), la fréquence des rotations est multipliée par huit par rapport au cycle annuel. Administrer ces certificats par billets manuels `ITSM` (`ServiceNow`, `Jira`), tableurs ou fenêtres humaines déclenche la **collision cryptographique** : les expirations s'accumulent plus vite que les interventions et provoquent des pannes en cascade sur `Temporal` et `OPA` (*Open Policy Agent*) / `Cedar`, tout en saturant les équipes d'ingénierie de la fiabilité (`SRE`) [6, 10]. La limite de 10 jours sur la réutilisation interdit par ailleurs toute validation manuelle trimestrielle [6, 10].

En conséquence, `EXIG-SEC-27`, `EXIG-IAM-15` et `INI-002` imposent l'automatisation déterministe à 100,0 % de l'émission, du renouvellement et du rechargement à chaud dès la rampe `J2` (`2027`, `DAPP-T5-02`, avant le jalon 100 jours du 15 mars 2027) et sa consolidation au Palier `DAPP` `P1` (`2028–2029`, `POR-001`, → Chapitre 31) pour ≤ 47 jours [6, 10] (Figure 68). En bordure, les passerelles exécutent `ACME` (`RFC 8555`, mars 2019 : défis `http-01`, `dns-01` ou `TLS-ALPN-01`) avec validation en intégration continue [10]. Après inventaire complet des points de terminaison (`MCP`, `A2A`, `OBO`, `CIBA`), les charges internes restent sous `SPIFFE`/`Envoy SDS` (1 h, ← Chapitre 16). L'ouverture au Palier `DAPP` `P2` (`POR-007`) demeure bloquée sans preuve automatisée d'un cycle ≤ 47 jours et d'un renouvellement d'urgence sans coupure de session [6, 10].

![Compte à rebours TLS 2027–2029 (100 j → 47 j) : éradiquer la collision cryptographique par ACME dès le Palier 1](../../schemas/rendus/SCH-18-01.png)

*Figure 68 — SCH-18-01 : Frise du raccourcissement CA/Browser Forum SC-081v3 (200 j → 100 j le 15 mars 2027 en rampe J2 → 47 j le 15 mars 2029 au Palier DAPP P1) illustrant le piège de collision sur billets manuels et l'automatisation ACME (RFC 8555) / Envoy SDS.*

### 18.2.2 Transition post-quantique ML-DSA / SLH-DSA

Parallèlement à l'accélération des rotations `TLS`, le calcul quantique menace les fondations mathématiques de toute signature et de tout échange de clés reposant sur la factorisation d'entiers (`RSA`) ou le logarithme discret sur courbes elliptiques (`ECDSA`, `Ed25519`) via l'algorithme de Shor. Le 13 août 2024, le *National Institute of Standards and Technology* (`NIST`) a publié ses trois premières normes fédérales post-quantiques finales : `FIPS 203` pour l'encapsulation de clés `ML-KEM` (*Module-Lattice-Based Key-Encapsulation Mechanism*), `FIPS 204` pour la signature numérique sur réseaux euclidiens `ML-DSA` (*Module-Lattice-Based Digital Signature Standard*), et `FIPS 205` pour la signature sans état par arbres de hachage `SLH-DSA` (*Stateless Hash-Based Digital Signature Standard*) [1, 2, 3].

Le 21 octobre 2026 (date enregistrée dans le manifeste primaire [4], faisant foi sur un repère antérieur du 27 octobre 2026), la publication finale de `NIST IR 8547` (*Transition to Post-Quantum Cryptography Standards*) a fait basculer les jalons de transition du statut prospectif au statut **programmé** : dépréciation des algorithmes classiques après 2030, puis interdiction après 2035 [4]. Dans le secteur financier, le *G7 Cyber Expert Group* a publié le 14 janvier 2026 une feuille de route coordonnant la migration sur 2030–2035 (`2030-2035-G7-PQC-FINANCE`, jalons `ANC-040` au 31 décembre 2032 et `ANC-043` en 2035) [5].

Une erreur fréquente de gouvernance consiste toutefois à amalgamer des échéances issues de juridictions et de régimes juridiques hétérogènes. Une planification rigoureuse distingue sans les fusionner quatre familles de repères officiels :

- **Référentiels techniques internationaux** : `NIST IR 8547` (en continuité avec `SP 800-131A Rev. 3` [4]) fixe la dépréciation après 2030 et l'interdiction après 2035, tandis que la feuille de route `G7` coordonne la transition financière sur 2030–2035 (`ANC-040` fin 2032, `ANC-043` 2035, étalon haute assurance transposable à toute entreprise gérant des engagements longs ; veille `Europol` / `QSFF`, *Quantum-Safe Financial Forum*, au repérage du traité) [4, 5].
- **Mandats gouvernementaux américains** : dans le sillage de `Public Law 117-260`, le décret `EO 14412` (22 juin 2026) et le mémorandum `OMB M-26-15` (24 juin 2026) imposeront aux seules agences fédérales américaines `TLS 1.3` au 2 janvier 2030, l'établissement de clés `PQC` au 31 décembre 2030 et les signatures au 31 décembre 2031, sans lier les banques canadiennes [4]. Hors sources `L+` du chapitre, ces textes et dates exactes de publication restent à confirmer aux textes officiels américains en complément de [4].
- **Orientations canadiennes** : selon le repérage historique (`Tome 1 § 21.8`, hors sources primaires `L+` du chapitre), la feuille de route `ITSM.40.001` du Centre canadien pour la cybersécurité (`CCCS`, 23 juin 2025, date et jalons à confirmer à la publication officielle du `CCCS`) vise les systèmes fédéraux (fin 2031 prioritaires, fin 2035 autres) sans obliger le secteur privé, complétée par un bulletin `BSIF` de mars 2026 sans date contraignante (→ Chapitre 25).
- **Horizons probatoires au Canada et au Québec** : la conservation longue croise la Loi 25 du Québec (22 septembre 2023, art. 12.1, `ANC-114`), la fin des rétrofacturations sous `NC 31-103` (1er octobre 2028, `ANC-105`) et les divulgations portée 3 `BSIF B-15` (31 décembre 2028, `ANC-106`). Elle croise aussi la temporisation fédérale du 30 juin 2033 confirmée en `L+` (article 21(1) de la *Loi sur les banques*, 1991, ch. 46, `ANC-109`, et lois financières connexes `ANC-110`/`ANC-111`, → Chapitre 25).

Appliquée aux transactions automatisées d'entreprise, la menace classique dite « récolter maintenant, déchiffrer plus tard » (*harvest now, decrypt later*) [4, 5] s'élargit au risque de **contrefaçon et répudiation rétroactive** (« récolter maintenant, falsifier plus tard »). Si un mandat ou un journal signé aujourd'hui en `ECDSA` ou `Ed25519` doit demeurer opposable 7 ans ou plusieurs décennies (dossiers cliniques, ingénierie manufacturière, contrats `B2B` pluriannuels, archives fiscales ou assurance-vie), un calculateur quantique (`CRQC`) à l'horizon 2030–2035 pourrait forger de fausses signatures indiscernables [4, 5]. L'absence d'horloge native sur `AgentCard` (← Chapitre 16) accentue encore ce risque pour les artefacts durables.

Le théorème de Mosca formalise cette urgence : lorsque la somme de la protection requise (`X`) et du délai de migration (`Y`) dépasse l'horizon quantique (`Z`, soit `X + Y > Z`), la transition DOIT s'engager sans délai [4]. Par calcul à rebours depuis 2030 (`Tome 1 § 21.9`), la fenêtre d'action inverse 2026–2029 enchaîne inventaire `CBOM` dès 2026–2027 [4, 5], validation des patrons en 2027–2028 puis bascule hybride. Cet inventaire recense quatre dimensions par actif — algorithmes et clés, rotations et révocation, conservation probatoire, régime réglementaire — pour prioriser les actifs exposés après 2030.

Pour satisfaire la **crypto-agilité post-quantique** (`EXIG-SEC-27`, `EXIG-SEC-28`), tout composant remplit trois conditions cumulatives. Premièrement, tout en-tête protégé DOIT nommer son algorithme (`alg` tel `ES256`, `ML-DSA-65` ou `ML-DSA-87`) [2, 7]. Deuxièmement, les schémas d'interface DOIVENT être versionnés et vérifiables (JSON Draft 2020-12 de l'Annexe C du Tome 2 et de la trousse Tome 8, → Chapitre 35) [7]. Troisièmement, l'organisation DOIT disposer d'une procédure testée de retrait des anciens jeux cryptographiques : zéro artefact sur cinq documentait ce retrait au `Tome 1 § 21.5`, créant un risque de repli vulnérable par attaque par rétrogradation (*downgrade attack*) [4, 5].

Quatre patrons encadrent la migration sans rompre la chaîne de confiance : coexistence temporaire de signatures, externalisation des clés publiques par `kid`/`JWKS`, enveloppes compactes `CBOR-COSE` et rescellement périodique des archives longues [2, 7, 8]. En transport (`EXIG-SEC-28`), `TLS 1.3` active l'échange hybride `X25519MLKEM768` (profil `IETF` distinct de `RFC 9420` associant `X25519` et `ML-KEM-768` [1] selon `NIST IR 8547` [4], spécification à confirmer), tandis que la préparation des liaisons `gRPC`/`MLS` (`RFC 9420`, juillet 2023 [11]) sous `SLIM`/`AGNTCY` reste au statut `Surveiller` hors production (`EXIG-INT-21`, ← Chapitre 08).

En archivage probatoire, journaux `C.8`, cartes d'agent et jetons `CIBA` conservés `> 5 ans` s'ancrent en arbre de Merkle conforme à **SCITT** (`RFC 9943`, juin 2026 [8], Figure 69). Ces preuves reçoivent un rescellement au plus tous les 5 ans par signatures sans état `SLH-DSA` (`FIPS 205`, variantes `SHA2-128s` à 7 856 o et `SHA2-128f` à 17 088 o, clé publique 32 o, dont la sûreté par hachage résistera au-delà de 2035, → Chapitre 22) [3, 8]. En `G0` (Tome 8), `slh_dsa_fips205.py` livre une implémentation Python pur sous licence `MIT` (`hashlib`/`hmac`, écartant le paquet PyPI `LGPL-3.0-or-later`), vérifiée sur les vecteurs `NIST FIPS 205 ACVP` (*Automated Cryptographic Validation Protocol* : `keyGen`, `sigGen`, `sigVer`). Dans `audit_scitt_focus.py`, `seal_merkle_root` retient `SLH-DSA-SHA2-128s` (7 856 o) hors des en-têtes HTTP par requête.

![Horloge post-quantique multi-sources (NIST IR 8547 2030/2035), fenêtre de Mosca 2026–2029 et rescellement SCITT](../../schemas/rendus/SCH-18-02.svg)

*Figure 69 — SCH-18-02 : Frise distinguant les calendriers officiels 2024–2035 (NIST FIPS 203/204/205, NIST IR 8547, G7 et repère ITSM.40.001 hors L+ à confirmer), la fenêtre d'action inverse de Mosca (2026–2029) et les trois conditions de crypto-agilité jusqu'au rescellement SCITT + SLH-DSA.*

Toutefois, le passage aux signatures `ML-DSA` (`FIPS 204`, sérialisées pour `JOSE`, *JSON Object Signing and Encryption*, et `COSE` par `RFC 9964` de mai 2026) déclenche le **choc d'en-têtes HTTP 431** (*Request Header Fields Too Large*) [2, 7]. Face à `Ed25519` (`RFC 8032`) et `ES256` à 64 octets, `ML-DSA` atteint 2 420 octets (`ML-DSA-44`), 3 309 octets (`ML-DSA-65`, ~ 52× `Ed25519`) et 4 627 octets (`ML-DSA-87`, ~ 72× `Ed25519`), auxquels s'ajoutent des clés publiques de 1 952 octets et 2 592 octets [2, 7, 9]. Sur une passerelle `PEP`, un pare-feu applicatif (`WAF`) ou un mandataire inverse patrimonial (Nginx ou Envoy devant `ERP`/`CRM`) plafonné à 8 192 octets (8 Kio), l'empilement linéaire en `O(sauts)` de jetons `OBO` (`JWT`, *JSON Web Token*) et de preuves `DPoP` encodés en Base64URL fait exploser la limite [7]. L'extrait synchronisé `G0-EX-CH02-03` (scellage `CA-G0-SYNC`, Annexe D) issu de `pqc_http431.py` (banc `G0` palliant l'absence sur disque de `Borealis-Bench`) reproduit et mesure cette saturation [2, 7] :

<!-- CA-G0-SYNC id="G0-EX-CH02-03" path="Sources/Tomes/Tome 8 - Ingénierie exécutable et homologation vérifiable/trousse/authz_pqc_audit/pqc_http431.py" lines="149-177" sha256="c5c72e27a3932180e70ba9ebd63c109c5cc146c3af50d1327aed293f0e614855" -->
```python
def build_signed_delegation_frame(
    alg: Literal["ML-DSA-65", "ML-DSA-87"], profile: PqcProfile, hops: int,
    claims: dict[str, Any], keypair: tuple[bytes, bytes] | None = None,
) -> bytes:
    """Construit et signe la trame JWT (RFC 9964) ou CBOR-COSE."""
    prof = PqcProfile(profile)
    if (alg not in ML_DSA_SPECS or type(hops) is not int or hops < 1
            or not isinstance(claims, dict)):
        raise ValueError(f"Parametres PQC invalides : {alg}, hops={hops}")
    pk, sk = keypair if keypair is not None else _default_keypair(alg)
    return _build_frame_bytes(alg, prof, hops, claims, pk, sk)

def evaluate_http_431(
    alg: Literal["ML-DSA-65", "ML-DSA-87"], profile: PqcProfile,
    hops: int, header_limit_bytes: int = 8192,
) -> Http431Measurement:
    """Mesure Authorization / Txn-Token et detecte HTTP 431."""
    prof = PqcProfile(profile)
    frame = build_signed_delegation_frame(
        alg, prof, hops, {"sub": "alice", "scope": "finance:read"}
    )
    wire = _b64u(frame).encode("ascii") if prof in _CBOR_PROFILES else frame
    pfx = _TX_PFX if "TRANSACTION_TOKEN" in prof.value else _AUTH_PFX
    total = len(pfx) + len(wire)
    exceeds = total > header_limit_bytes
    return Http431Measurement(
        alg, prof, hops, total, header_limit_bytes,
        exceeds, 431 if exceeds else 200,
    )
```

Les mesures déterministes délivrées par `evaluate_http_431` (Tableau 18.1) — dont la charge utile synthétique `{"sub": "alice", "scope": "finance:read"}` scellée en `G0` modélise de façon agnostique n'importe quelle portée métier d'entreprise (`erp:read`, `itsm:write`, `scm:approve` ou `finance:read`) — confirment l'ampleur du blocage d'interopérabilité : dès le premier saut, un jeton `JWT` embarquant la clé publique (`jwk` ou chaîne `x5c`) atteint 8 298 à 19 380 octets (`HTTP 431`). Même en substituant la clé embarquée par un simple identifiant `kid`, l'empilement sur deux sauts franchit la barre des 8 192 octets (9 624 octets sous `ML-DSA-65` et 13 140 octets sous `ML-DSA-87`), grimpant à 24 468–33 258 octets sur cinq sauts (et jusqu'à 71 198–97 403 octets avec chaînes `x5c` embarquées sur cinq sauts) [2, 7].

| Profil de transport (`pqc_http431.py`) | 1 saut (`ML-DSA-65` / `87`) | 2 sauts (`ML-DSA-65` / `87`) | 5 sauts (`ML-DSA-65` / `87`) | Statut face à 8 192 o |
|---|---|---|---|---|
| `JWT_EMBEDDED_JWK` (`O(sauts)`) | 8 298 / 11 193 o | 16 634 / 22 424 o | 41 993 / 56 468 o | Rejet `HTTP 431` dès 1 saut |
| `JWT_X5C_CHAIN` (`O(sauts)`) | 14 139 / 19 380 o | 28 316 / 38 798 o | 71 198 / 97 403 o | Rejet `HTTP 431` dès 1 saut |
| `JWT_KID_REF` (`O(sauts)`) | 4 793 / 6 551 o | 9 624 / 13 140 o | 24 468 / 33 258 o | Rejet `HTTP 431` dès 2 sauts |
| `CBOR_COSE_CWT` (`O(sauts)`) | 4 692 / 6 449 o | 9 413 / 12 928 o | 23 880 / 32 666 o | Rejet `HTTP 431` dès 2 sauts |
| `TRANSACTION_TOKEN_JWT` (`O(1)`) | 4 778 / 6 536 o | 4 778 / 6 536 o | 4 778 / 6 536 o | `200 OK` constant (1..5 sauts) |
| `TRANSACTION_TOKEN_CBOR` (`O(1)`) | 4 757 / 6 514 o | 4 757 / 6 514 o | 4 757 / 6 514 o | `200 OK` constant (1..5 sauts) |

*Tableau 18.1 — Mesures exactes de taille d'en-tête HTTP sous ML-DSA-65 (3 309 o) et ML-DSA-87 (4 627 o) exécutées par pqc_http431.py.*

La parade s'articule en trois mesures (`EXIG-SEC-27`, `POR-007`). Premièrement, toute clé ou chaîne embarquée est remplacée par des références `kid` sur cache `JWKS`. Deuxièmement, l'intra-domaine adopte les **jetons de transaction** (`Txn-Token`, ← Chapitre 17, brouillon `IETF WG` `draft-ietf-oauth-transaction-tokens-11`, exp. 31 janvier 2027, non `RFC`) encodés en `CBOR-COSE` `ML-DSA` (`RFC 9964` [7], `FIPS 204` [2]). Le banc `pqc_http431.py` (`G0`) mesure un en-tête constant `O(1)` à 4 757 o (`ML-DSA-65`) et 6 514 o (`ML-DSA-87`), via une sérialisation `COSE` simplifiée de dimensionnement (`-49` repris pour `ML-DSA-87` au lieu de `-50` selon `RFC 9964 § 8.1.1`, et signature directe `prot + pay` hors `Sig_structure` `RFC 9052`, sans impact en octets).

Troisièmement, cette mesure unitaire révèle un enjeu de cumul critique (Figure 70) : hors maillage interne `mTLS` (*Mutual TLS* sur justificatifs `X.509-SVID`, `EXIG-IAM-14`), toute requête porte aussi une preuve `DPoP` (*Demonstrating Proof-of-Possession*, `dpop+jwt`, ← Chapitre 17) signée en `ML-DSA-65` (3 309 octets) ou `ML-DSA-87` (4 627 octets). Le cumul `Authorization`/`Txn-Token` + `DPoP` franchit alors 8 192 octets dès le premier saut, imposant des tampons HTTP ≥ 32 Kio (32 768 octets) dès le Palier `DAPP` `P1` (→ Chapitre 31) et la préférence pour `mTLS` en interne.

![Choc d'en-têtes HTTP 431 sous ML-DSA (50–72×) : passer des chaînes O(sauts) aux jetons de transaction O(1) et kid/JWKS](../../schemas/rendus/SCH-18-03.png)

*Figure 70 — SCH-18-03 : Comparatif avant/après démontrant l'explosion linéaire des en-têtes HTTP sous ML-DSA-65/87 (rejet HTTP 431 > 8 192 o) et sa neutralisation en taille constante O(1) (4 757–6 514 o) par jetons de transaction CBOR-COSE (brouillon IETF -11), références kid/JWKS et tampons ≥ 32 Kio (32 768 o).*

La base probatoire arrêtée au 2 décembre 2026 s'appuie sur les onze sources primaires ouvertes vérifiées [1] à [11] (`NIST`, `IETF`, *CA/Browser Forum*, `G7`) et sur les vecteurs exécutables `G0` ; aucune exclusion en Statut F n'est propre à la base documentaire du Chapitre 18 (registre global des exclusions en Annexe A et clause non-avis en Annexe D).

## 18.3 Synthèse des schémas, livrables, exigences probatoires et trois invariants exécutables

Les trois figures du chapitre matérialisent la trajectoire cryptographique complète : la Figure 68 (`SCH-18-01`) trace le raccourcissement `TLS` à 47 jours sous `ACME` en section 18.2.1, la Figure 69 (`SCH-18-02`) distingue les calendriers post-quantiques et la fenêtre de Mosca jusqu'au rescellement `SCITT` + `SLH-DSA`, et la Figure 70 (`SCH-18-03`) oppose le choc `HTTP 431` à la neutralisation `O(1)` en section 18.2.2.

Sur le plan transversal, le présent chapitre s'appuie en amont sur les tunnels `SLIM`/`MLS` du tissu horizontal (← Chapitre 08), la passerelle IA d'entreprise (`AI Gateway` / `PEP`, ← Chapitre 09), les autorités `SVID` et cartes d'agent (← Chapitre 16) ainsi que les jetons de transaction `O(1)` (← Chapitre 17), sur lesquels il projette en retour les exigences de tampons `≥ 32 Kio`, de latence et de renouvellement post-quantique. En aval, il prescrit le rescellement des journaux sans reconstruire le double couloir (→ Chapitre 22), prépare les liaisons `IDMZ` et `B2B` (→ Chapitre 25), s'articule avec le séquencement `DAPP` (*Dynamic Adaptive Policy Pathways*, `J2` et `P1`–`P3`, `DEC-012` et signaux `SIG-009` à `SIG-012`, → Chapitre 31), les schémas `JSON` versionnés (→ Chapitre 35) et les règles d'actualisation à 30 jours du corpus source (`Annexe N` du corpus, → Chapitre 36). Le Tableau 18.2 consolide les livrables et critères d'acceptation exécutables.

| Livrable et jalon | Exigences et portes associées | Critère d'acceptation exécutable (`G0`–`G1`) |
|---|---|---|
| Chaîne `ACME` (`RFC 8555`) et `Envoy SDS` `TLS ≤ 47 j` | `EXIG-SEC-27`, `ANC-023`, `ANC-030`, `PRI-012`, `POR-001`, `POR-007`, `INI-002` | 100,0 % de rotation automatisée sans coupure ni billet manuel `ITSM` dès `J2` (`100 j`, 15 mars 2027) ; validation domaine ≤ 10 j prête avant le 15 mars 2029 [6, 10] |
| Inventaire `CBOM` et acquisitions crypto-agiles (3 conditions) | `EXIG-SEC-27`, `EXIG-SEC-28`, `ADR-006`, `DEC-012`, `CAP-040`, `SIG-010`, `SIG-011` | Paramètre `alg` nommé, schéma versionné (`Annexe C` du Tome 2 / Tome 8), procédure de retrait testée (0/5 au `Tome 1 § 21.5`) et fenêtre Mosca 2026–2029 [4, 5] |
| Banc `pqc_http431.py` et migration `CBOR-COSE O(1)` + `kid`/`JWKS` | `EXIG-SEC-27`, `RFC 9964`, `POR-007` (`G0-EX-CH02-03`) | Tampons passerelle ≥ 32 Kio (32 768 o) dès le Palier `DAPP` `P1` ; en-têtes `O(1)` à 4 757 o (`ML-DSA-65`) et 6 514 o (`ML-DSA-87`) validés à `HTTP 200` [2, 7] |
| Rescellement `SCITT` (`RFC 9943`) + `SLH-DSA` et `X25519MLKEM768` | `EXIG-SEC-28`, `ANC-040`, `ANC-043`, `FIPS 203`/`205`, `RFC 9420`, `POR-007`/`011` | `TLS 1.3` hybride `X25519MLKEM768` et préparation `SLIM`/`MLS` (`RFC 9420`, profil `IETF` à confirmer, sous réserve `EXIG-INT-21`) ; rescellement ≤ 5 ans vérifié sur `slh_dsa_fips205.py` et `NIST ACVP` [1, 3, 8, 11] |

*Tableau 18.2 — Livrables, jalons d'architecture et critères de validation du Chapitre 18.*

Le Tableau 18.3 ci-dessous consolide l'échelonnement progressif depuis la rampe `J2` (2027) jusqu'aux trois paliers `DAPP` `P1` à `P3` (→ Chapitre 31) afin de guider les arbitrages budgétaires et contractuels sans rupture de service :

| Palier `DAPP` | Horizon et porte | Mesures cryptographiques déployées | Condition de passage |
|---|---|---|---|
| Rampe `J2` : Plateforme | 2027 (`DAPP-T5-02`, `ANC-023`) | Automatisation `ACME` 100 % (`100 j` au 15 mars 2027) et inventaire initial `TLS` | Zéro renouvellement manuel résiduel avant le 15 mars 2027 [6, 10] |
| Palier `P1` (Socle consolidé) | 2028–2029 (`DAPP-T5-04`, `INI-002`, `POR-001`, `ANC-030`) | Bascule `TLS ≤ 47 j` (15 mars 2029), tampons ≥ 32 Kio (32 768 o), `CBOM`, `TLS 1.3` hybride `X25519MLKEM768` et préparation `SLIM`/`MLS` sous réserve `EXIG-INT-21`, clauses crypto-agiles | Zéro billet manuel `TLS` ; `CBOM` complet et tests de retrait validés [6, 10, 11] |
| Palier `P2` (Hybride `PQC`) | 2030–2032 (`INI-019`, `POR-007`, `ANC-040`) | Signatures hybrides `ML-DSA`, jetons de transaction `CBOR-COSE O(1)` (brouillon `IETF -11` / norme finale) + `kid`/`JWKS`, rescellement `SCITT + SLH-DSA ≤ 5 ans` | 0 rejet `HTTP 431` ; preuves longues rescellées face à la fenêtre `G7` 2030–2032 [3, 5, 7, 8] |
| Palier `P3` (Natif `PQC`) | 2033–2035 (`INI-041`, `POR-011`, `ANC-043`) | Retrait complet des primitives asymétriques classiques vulnérables (`NIST IR 8547 > 2035`) et réhorodatage continu `SLH-DSA` | Achèvement vérifié de la chaîne de réhorodatage et conformité 2035 [3, 4] |

*Tableau 18.3 — Trajectoire échelonnée J2 et P1–P3 de l'agilité cryptographique et de la transition post-quantique.*

Avec `TLS` automatisé à 47 jours, jetons de transaction `O(1)` et `SCITT` + `SLH-DSA`, le domaine `D06` livre le socle d'identités et de preuves sur lequel la Partie VII érige la défense hors modèle et le confinement déterministe (→ Chapitre 19).

> **Trois invariants exécutables — Chapitre 18**
>
> 1. **Automatisation `ACME`/`SPIFFE` 100,0 % avant le 15 mars 2027 et le 15 mars 2029 (`EXIG-SEC-27`, `POR-001`)** : aucun certificat `TLS` de passerelle, de serveur `MCP`/`A2A` ou de courtier `STS` NE DOIT dépendre d'un renouvellement manuel ; la rotation automatisée `RFC 8555` garantit 100 jours dès la rampe `J2` (2027) puis ≤ 47 jours et validations ≤ 10 jours sans coupure au Palier `DAPP` `P1`.
> 2. **Maîtrise du choc `HTTP 431` sous `ML-DSA-65/87` (`G0-EX-CH02-03`, `RFC 9964`)** : face aux signatures de 3 309 octets (`ML-DSA-65`) et 4 627 octets (`ML-DSA-87`), toute chaîne bascule vers `kid`/`JWKS` et jetons de transaction `CBOR-COSE O(1)` (4 757–6 514 octets). Hors `mTLS`, le cumul avec `DPoP` (`dpop+jwt`) franchit 8 192 octets dès le premier saut et impose des tampons passerelle ≥ 32 Kio (32 768 octets) dès le Palier `DAPP` `P1`.
> 3. **Crypto-agilité en trois conditions et rescellement `SCITT` + `SLH-DSA` (`EXIG-SEC-28`, `NIST IR 8547`)** : toute primitive longue durée spécifie son algorithme nommé, versionne ses schémas, teste sa procédure de retrait, active `TLS 1.3` hybride `X25519MLKEM768` (avec préparation `SLIM`/`MLS` sous réserve `EXIG-INT-21`) et rescelle les preuves > 5 ans au plus tous les 5 ans sous `RFC 9943` et `FIPS 205`.
