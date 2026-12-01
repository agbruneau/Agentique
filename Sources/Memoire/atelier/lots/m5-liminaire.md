---
unit_id: liminaire
milestone: M5
target_file: manuscrit/00-liminaire.md
figures: []
author_worker: W-LIMINAIRE
---

# Fiche signalétique

| Champ | Spécification |
| :--- | :--- |
| **Titre complet** | Orchestration formelle et interopérabilité multidimensionnelle des systèmes multi-agents autonomes : architecture de référence, vérification de sûreté et gouvernance des flux de travaux d'entreprise |
| **Nature du document** | Mémoire professionnel de référence (portée consultative `non-avis`) |
| **Auteur** | André-Guy Bruneau, M.Sc IT |
| **Collection** | MÉMOIRE PROFESSIONNEL DE RÉFÉRENCE · ARCHITECTURE & SYSTÈMES MULTI-AGENTS |
| **Date de publication** | novembre 2026 (gel des faits : 30 novembre 2026) |
| **Régime de diffusion** | `CC BY 4.0` pour le manuscrit et les figures ; licence `MIT` pour l'outillage éditorial |
| **Champs disciplinaires** | Gestion des processus d'affaires (`BPM`), architectures d'entreprise et orientées services (`SOA`), interopérabilité des systèmes collaboratifs et automatisés, `Agentic AI`, systèmes multi-agents (`MAS`) et cybersécurité agentique |
| **Périmètre structurel** | 7 chapitres, 26 sections, 73 sous-sections, 29 figures, bibliographie primaire et 4 annexes techniques (`A` à `D`) |
| **Corpus fondateur exclusif** | Weske, 2024 ; Vernadat et al., 2025 ; Huang, 2025 (notices détaillées et index croisé dans la bibliographie primaire) |

# Résumé

La transformation numérique des organisations converge autour de trois dynamiques : l'orchestration formelle des processus (`Business Process Management — BPM`, `ERP`, `EAI`, `WfMS`, `RPA`, `SOA`), l'interopérabilité des systèmes collaboratifs (`Industry 4.0/5.0`, `Smart Manufacturing`, `CPS`, `IIoT`, `CNO`, modèle `4C`), et l'essor de l'`Agentic AI`. Tandis que le passage à l'échelle en données et paramètres atteint des rendements décroissants — même au palier de modèles tels qu'`OpenAI o3` —, une nouvelle loi d'échelle privilégie le *test-time compute*, les *process-based reward functions*, la synthèse de données et l'optimisation du raisonnement (`DeepSeek R1`). Des agents capables de planifier, d'invoquer des outils et de gérer leur mémoire deviennent moteurs des flux critiques et de l'`AI Agent Economy`.

L'industrialisation des `Multi-Agent Systems (MAS)` soulève toutefois quatre verrous. Premièrement, l'autonomie stochastique expose les exécutions aux hallucinations et aux dérives (`Motivation Drift`, `Representation Drift`), en tension avec le déterminisme `BPM`. Deuxièmement, l'hétérogénéité des cadriciels agentiques et des `Legacy Systems` (`PLM`, `ERP`, `MES`) freine l'interopérabilité `4C` sur ses quatre dimensions (`Technical and Syntactic`, `Semantic`, `Organizational`, `Legal`). Troisièmement, l'interaction dynamique élargit la surface offensive (`Software Supply Chain`, usurpation, `OWASP Top 10 for AI Agents`) et durcit la sûreté des `Embodied AI Agents`. Quatrièmement, l'opacité décisionnelle fragilise la `Human-AI Collaboration`, l'`Algorithmic Fairness` et la conformité transfrontalière.

Fondé exclusivement sur Weske, Vernadat et al. et Huang, ce mémoire propose une architecture hybride fédérée (`Federated Versus Integrated`) articulant la `Seven-Layer AI Agent Architecture` avec le modèle `WfMC`, `SOA`, `ISA-95`, le modèle `4C` et une persistance mixte (`Common Data Environment — CDE` et `Blockchain` `Layer 1` / `Layer 2`). Les protocoles `MAS` (`Deliberative`, `Hybrid`, `Collaborative`, `Competitive`, `ACLs`) sont encadrés par la co-modélisation (`Petri Nets`, `Workflow Nets`, `YAWL`, `BPMN`, `Data Object Lifecycles`, `DMN`, `Hit Policies`, `Declarative Process Modelling`, `Case Handling`, chorégraphies `Public-to-Private`) et un ancrage ontologique (`Metadata`, `Thesauri`, `Semantic Annotations`, pontage `Model-Driven` / `Semantic-Driven`) prévenant le `Representation Drift`.

La sûreté d'exécution est vérifiée *a priori* par les critères de `Soundness` (`Structural`, classique, `Relaxed`, `Weak`, `Lazy`, `Decision`) et la résolution de conflits `MAS`, puis auditée *a posteriori* par `Directly Follows Graphs (DFGs)`. Le cadre intègre une `Zero-Trust Architecture`, l'authentification distribuée (`Distributed PKI`, `Blockchain`, comportementale), le `Human Oversight Model`, la `Legal Interoperability` (`EIF`, `FEI`, `Regulatory Sandboxes`) et l'`Agentic AI Governance`. Validée par évaluation conjointe (`LISI`, `OIM`, `EIMM`, `LCIM`, `Benchmarking` `MAS`, simulation) en industrie manufacturière (`PLM`–`ERP`–`MES`, `B2MML`, robotique) et secteurs réglementés (banque, assurance, santé, services publics, cyberdéfense), l'architecture examine ses limites (*test-time compute*, `DFGs`, friction patrimoniale) et les horizons de `Diachronic Interoperability`, du continuum `Edge–Cloud` et de la `Quantum-Resistant Cryptography`.

**Mots-clés :** `Agentic AI`, `Multi-Agent Systems (MAS)`, *test-time compute*, `BPM`, `BPMN`, `DMN`, `Petri Nets`, `Workflow Nets`, `Soundness`, `DFGs`, `Declarative Process Modelling`, `Case Handling`, `Process Choreographies`, `4C`, `ISA-95`, `B2MML`, `LCIM`, `EIMM`, `Ontological Approaches`, `SOA`, `Zero-Trust Architecture`, `Human Oversight Model`, `Legal Interoperability`, `Agentic AI Governance`.

# Abstract

Enterprise digital transformation converges along three structural axes: formal process orchestration (`Business Process Management — BPM`, `ERP`, `EAI`, `WfMS`, `RPA`, `SOA`), collaborative systems interoperability (`Industry 4.0/5.0`, `Smart Manufacturing`, `CPS`, `IIoT`, `CNO`, `4C` model), and the rise of `Agentic AI`. While traditional scaling in data and parameters faces diminishing returns — even around reasoning baselines exemplified by `OpenAI o3` — a complementary scaling law emphasizes *test-time compute*, *process-based reward functions*, synthetic data generation, and reasoning optimization (`DeepSeek R1`). Tool-using agents managing short- and long-term memory thus become central actors within critical workflows and the `AI Agent Economy`.

Yet industrializing `Multi-Agent Systems (MAS)` raises four interlocking challenges. First, stochastic autonomy exposes executions to hallucinations, goal misalignment (`Motivation Drift`), and conceptual divergence (`Representation Drift`), conflicting with deterministic termination guarantees in `BPM`. Second, heterogeneous frameworks and `Legacy Systems` (`PLM`, `ERP`, `MES`) impede interoperability across the `4C` ladder and its four dimensions (`Technical and Syntactic`, `Semantic`, `Organizational`, `Legal`). Third, dynamic multi-agent interaction broadens offensive attack surfaces (`Software Supply Chain`, spoofing, `OWASP Top 10 for AI Agents`) and tightens physical safety requirements for `Embodied AI Agents`. Fourth, opaque decision-making undermines `Human-AI Collaboration`, `Algorithmic Fairness`, and cross-border regulatory compliance.

Grounded strictly in Weske, Vernadat et al., and Huang, this monograph establishes a federated hybrid reference architecture (`Federated Versus Integrated`) aligning the `Seven-Layer AI Agent Architecture` with `WfMC`, `SOA`, `ISA-95`, `4C`, and hybrid persistence (`Common Data Environment — CDE` paired with `Layer 1` / `Layer 2` `Blockchain` ledgers). Multi-agent protocols (`Deliberative`, `Hybrid`, `Collaborative`, `Competitive`, `ACLs`) are constrained via imperative, decisional, and declarative co-modelling (`Petri Nets`, `Workflow Nets`, `YAWL`, `BPMN`, `Data Object Lifecycles`, `DMN`, `Hit Policies`, `Declarative Process Modelling`, `Case Handling`, `Public-to-Private` choreographies) and ontological grounding (`Metadata`, `Thesauri`, `Semantic Annotations`, `Model-Driven` / `Semantic-Driven` bridging) against `Representation Drift`.

Execution soundness is verified *a priori* via `Soundness` criteria (`Structural`, classical, `Relaxed`, `Weak`, `Lazy`, `Decision`) and `MAS` conflict resolution, then audited *a posteriori* using `Directly Follows Graphs (DFGs)`. Governance combines `Zero-Trust Architecture`, distributed authentication (`Distributed PKI`, `Blockchain`, behavioral verification), the `Human Oversight Model`, `Legal Interoperability` (`EIF`, `FEI`, `Regulatory Sandboxes`), and `Agentic AI Governance`. Evaluated through maturity assessment (`LISI`, `OIM`, `EIMM`, `LCIM`), `MAS` benchmarking, and simulation across manufacturing (`PLM`–`ERP`–`MES`, `B2MML`, robotics) and regulated domains (banking, insurance, healthcare, public services, cyber defense), the framework examines trade-offs (*test-time compute* overhead, `DFGs` bias, legacy friction) alongside `Diachronic Interoperability`, `Edge–Cloud` convergence, and `Quantum-Resistant Cryptography`.

**Keywords:** `Agentic AI`, `Multi-Agent Systems (MAS)`, *test-time compute*, `BPM`, `BPMN`, `DMN`, `Petri Nets`, `Workflow Nets`, `Soundness`, `DFGs`, `Declarative Process Modelling`, `Case Handling`, `Process Choreographies`, `4C`, `ISA-95`, `B2MML`, `LCIM`, `EIMM`, `Ontological Approaches`, `SOA`, `Zero-Trust Architecture`, `Human Oversight Model`, `Legal Interoperability`, `Agentic AI Governance`.

# Avant-propos et portée du document

Ce mémoire repose sur un parti pris méthodologique strict : croiser exclusivement trois ouvrages de référence publiés récemment dans leurs disciplines respectives — Weske pour l'orchestration formelle et la vérification des processus (`BPM`), Vernadat et al. pour les principes, dimensions et normes d'interopérabilité systémique, et Huang pour les fondements architecturaux, sécuritaires et applicatifs de l'`Agentic AI`. Aucune source bibliographique extérieure à ce corpus tripartite n'est mobilisée ; chaque définition formelle, mécanisme architectural ou cas sectoriel s'ancre explicitement par renvoi paginé vers ces trois textes fondateurs. Cette contrainte garantit l'homogénéité conceptuelle de la synthèse tout en révélant les complémentarités exactes entre vérification formelle, fédération des systèmes patrimoniaux et autonomie agentique.

Sur le plan de la transparence éditoriale, la conception intellectuelle, la problématique centrale, les exigences structurelles et le plan iconographique ont été arrêtés par l'auteur humain dans un **cahier des charges** formel (`Sources/Memoire/PRD.md`). La rédaction analytique des chapitres, l'extraction des index, le contrôle automatisé des citations et la recollation aveugle sur les ouvrages sources ont ensuite été exécutés par un processus **multi-agents** orchestré et audité.

Le présent document revêt une portée strictement consultative **`non-avis`** : il constitue un ouvrage de synthèse architecturale et méthodologique à vocation analytique. Il ne saurait être interprété comme un avis juridique, une opinion d'ingénierie certifiée, une attestation de conformité réglementaire ou une recommandation professionnelle engageant la responsabilité de l'auteur dans un déploiement particulier.

# Liste des figures

Les vingt-neuf figures du mémoire sont recensées ci-dessous dans l'ordre d'apparition.

| Figure | Légende exacte | Section |
| :--- | :--- | :---: |
| Figure 1.1 | Frise de co-évolution des architectures d'entreprise, de l'interopérabilité système et de la loi d'échelle du _test-time compute_ | §1.1.2 |
| Figure 1.2 | Matrice de mutation structurelle des flux de travaux et des organisations collaboratives en réseau | §1.2.2 |
| Figure 1.3 | Cartographie systémique des quatre verrous d'ingénierie, des questions directrices (`PC`, `SQD1`–`SQD3`) et du plan du mémoire | §1.3.3 |
| Figure 2.1 | Cycle de vie `BPM` et comparaison topologique des architectures d'intégration d'entreprise | §2.1.2 |
| Figure 2.2 | Opposition structurelle `Integration Versus Interoperability` et cube normatif `EIF`/`FEI` × `ISA-95` × `4C` | §2.2.3 |
| Figure 2.3 | `Seven-Layer AI Agent Architecture`, taxonomie des huit archétypes et continuum `Digital Workers` → `AI Agents` → `MAS` | §2.3.3 |
| Figure 2.4 | Diagramme de Venn des angles morts d'intersection `BPM` × Interopérabilité × `MAS` | §2.4.3 |
| Figure 3.1 | Architecture fédérée `Build Time` / `Runtime`, couplage `Case Handling`–mémoire agentique et cycle d'ingénierie unifié | §3.1.3 |
| Figure 3.2 | Architecture de référence hybride : alignement `Seven-Layer AI Agent Architecture` × `WfMC Reference Architecture` × composition `SOA` | §3.2.2 |
| Figure 3.3 | Projection verticale sur la pyramide d'automatisation `ISA-95`, les `CPS` et les modules de contrôle robotique hybride | §3.2.3 |
| Figure 3.4 | Pile protocolaire et fonctionnelle des quatre paliers du modèle `4C` pour l'orchestration multi-agents | §3.3.3 |
| Figure 3.5 | Architecture hybride de persistance (`Common Data Environment` par opposition à `Blockchain` `Layer 1` / `Layer 2`) et boucle d'incitatifs tokenisés | §3.4.2 |
| Figure 4.1 | Orchestration d'instances multiples dynamiques et de synchronisation partielle en `BPMN` et traduction formelle en `Workflow Net` / `YAWL` | §4.1.3 |
| Figure 4.2 | Architecture de co-modélisation hybride : `Data Object Lifecycles`, `Decision Requirements Diagram (DRD)` `DMN` et garde-fous déclaratifs | §4.2.3 |
| Figure 4.3 | Chorégraphie multi-agents de négociation et de compétition, et critère de raffinement `Public-to-Private` | §4.3.2 |
| Figure 4.4 | Architecture d'ancrage ontologique et pontage bidirectionnel `Model-Driven` × `Semantic-Driven` contre le `Representation Drift` | §4.4.3 |
| Figure 4.5 | Treillis hiérarchique des critères de `Soundness` et de conformité données–décisions pour les flux de travaux agentiques | §4.5.2 |
| Figure 4.6 | Boucle de résolution des conflits `MAS` et rétro-analyse des traces d'exécution en `Directly Follows Graphs (DFGs)` | §4.5.3 |
| Figure 5.1 | Cartographie de la surface d'attaque agentique : chaîne offensive, `Software Supply Chain` et `OWASP Top 10 for AI Agents` | §5.1.3 |
| Figure 5.2 | Architecture de communication inter-agents `Zero-Trust` et cadre intégré d'authentification `MAS` | §5.2.3 |
| Figure 5.3 | Défense en profondeur pour l'alignement téléologique, le contrôle des hallucinations et la sûreté des `Embodied AI Agents` | §5.3.3 |
| Figure 5.4 | Matrice de gouvernance articulant le `Human Oversight Model`, la séparation des tâches `BPM` et la `Legal Interoperability` | §5.4.3 |
| Figure 6.1 | Protocole d'évaluation en boucle fermée : maturité (`LCIM`/`EIMM`/`LISI`/`OIM`), `Benchmarking` `MAS`, simulation et audit `DFG` | §6.1.3 |
| Figure 6.2 | Architecture manufacturière `PLM`–`ERP`–`MES` (`B2MML`, ontologies inter-`ERP`) et intégration d'agents industriels et robotiques | §6.2.3 |
| Figure 6.3 | Instanciation en banque et assurance : flux de travaux `BPMN`/`DMN` de conformité et de traitement antifraude des sinistres (`Claim Handling`) | §6.3.2 |
| Figure 6.4 | Architecture collaborative multi-agents en santé clinique, services publics et opérations de cyberdéfense (`Defensive Security`) | §6.3.3 |
| Figure 7.1 | Matrice de synthèse intégrative : traçabilité `PC`/`SQD1`–`SQD3`, apports architecturaux et adaptation de la main-d'œuvre | §7.1.2 |
| Figure 7.2 | Quadriptyque des limites et frontières de compromis théoriques et opérationnels | §7.2.2 |
| Figure 7.3 | Feuille de route technologique et normative : continuum `Edge–Cloud`, `Diachronic Interoperability` et ère post-quantique | §7.3.3 |

# Liste des sigles, acronymes et notations formelles

## Sigles et acronymes

Les sigles majeurs figurent ci-dessous ; les 294 entrées complètes sont indexées dans `Sources/Memoire/atelier/index/glossaire-sigles.json`.

| Sigle | Signification | Sigle | Signification |
| :--- | :--- | :--- | :--- |
| `4C` | Modèle collaboratif 4C | `MDA` | Architecture par modèles |
| `ACLs` | Langages communication agentique | `MDI` | Interopérabilité par modèles |
| `AI` | Intelligence artificielle | `MELT` | Métriques, événements, journaux, traces |
| `AMRs` | Robots mobiles autonomes | `MES` | Pilotage de production |
| `API` | Interface applicative | `MITM` | Attaque homme du milieu |
| `B2MML` | Balisage ERP–MES | `NFV` | Virtualisation réseau |
| `BPM` | Gestion processus d'affaires | `NHI` | Identités non humaines |
| `BPMN` | Notation des processus | `NIST` | Institut normalisation américain |
| `CDE` | Environnement données partagé | `OIM` | Modèle d'interopérabilité organisationnelle |
| `CNO` | Organisations en réseau | `OPC UA` | Architecture unifiée OPC |
| `CPS` | Systèmes cyber-physiques | `OWASP` | Sécurité applicative ouverte |
| `DFG` / `DFGs` | Graphe(s) succession directe | `OWL` | Langage ontologies Web |
| `DLT` | Registres distribués | `PC` | Problématique centrale |
| `DMN` | Notation de décision | `PKI` | Infrastructure à clés publiques |
| `DPE` | Élimination chemins morts | `PLM` | Cycle vie produit |
| `DRD` | Exigences décisionnelles | `QKD` | Distribution quantique clés |
| `EAI` | Intégration applicative | `RAG` | Génération augmentée |
| `EIF` | Cadre européen interopérabilité | `RAMI4.0` | Référence Industrie 4.0 |
| `EIMM` | Maturité interopérabilité entreprise | `RDF` | Description des ressources |
| `EPC` | Chaînes événementielles | `RM-ODP` | Traitement distribué ISO/IEC 10746 |
| `ERP` | Progiciel gestion intégré | `RPA` | Automatisation robotisée processus |
| `ESB` | Bus de services d'entreprise | `SASM` | Annotation sémantique structurelle |
| `FEI` | Cadre ISO 11354 | `SDI` | Interopérabilité sémantique |
| `FIPA-ACL` | Langage FIPA-ACL | `SDN` | Réseautique définie logiciel |
| `GDPR` | Protection données RGPD | `SIEM` | Événements de sécurité |
| `HIPAA` | Confidentialité santé É.-U. | `SMPC` | Calcul multipartite sécurisé |
| `HITL` | Humain dans la boucle | `SOA` | Architecture orientée services |
| `HL7 FHIR` | Normes santé HL7 FHIR | `SOAR` | Orchestration sécurité |
| `IaaS` | Interopérabilité en service | `SQD1`–`SQD3` | Sous-questions directrices 1–3 |
| `IIoT` | Internet industriel objets | `TEE` | Exécution de confiance |
| `iPaaS` | Plateforme d'intégration en service | `TSDFs` | Distance signée tronquée |
| `ISA-95` | Pyramide entreprise–contrôle | `TSN` | Réseautique sensible temps |
| `ISMS` | Sécurité de l'information | `V2X` | Véhicule-à-tout (SAE J2735) |
| `LCIM` | Interopérabilité conceptuelle | `VLM` | Modèle vision–langage |
| `LISI` | Interopérabilité systèmes | `WfMC` | Coalition gestion flux |
| `LLM` | Grand modèle langage | `WfMS` | Gestionnaires de flux |
| `MARL` | Renforcement multi-agents | `XDR` | Détection réponse étendues |
| `MAS` | Systèmes multi-agents | `YAWL` | Langage formel flux |

## Notations formelles

| Notation | Signification | Référence |
| :--- | :--- | :--- |
| $P=(N,E,\text{type})$ | Modèle processus (nœuds, arêtes) | Weske 2024, ch. 4 |
| $N=(P,T,F)$ | Réseau de Petri / *Workflow Net* | Weske 2024, ch. 4 |
| $M:P\to\mathbb{N}_0,\;i,\;o$ | Marquage, source $i$, puits $o$ | Weske 2024, ch. 4 |
| $M_1\xrightarrow{t}M_2,\;M_1\xrightarrow{*}M_2$ | Franchissement et accessibilité | Weske 2024, ch. 4 |
| $\text{CPN}=(\Sigma,P,T,A,N,C,G,E,I)$ | Nonuplet *Coloured Petri Net* | Weske 2024, ch. 4 |
| $A=(E,F,V,m,C)$ | Graphe *Event-driven Process Chain* | Weske 2024, ch. 4 |
| $W=(C,i,o,T,F,\text{split},\text{join},\text{rem},\text{nofi})$ | Nonuplet YAWL | Weske 2024, ch. 4 |
| $G=(N,O),\;\text{>}_L,\;a\to a'$ | *Directly Follows Graph* ($\text{start},\text{end}\in N$) | Weske 2024, ch. 4 |
| $PN=(P,T,F),\;P=P^N\sqcup P^I\sqcup P^O$ | *Workflow Module* (interne, entrée, sortie) | Weske 2024, ch. 6 |
| $\text{P1..P4},\;\forall M([i]\xrightarrow{*}M)\,\exists M':M\xrightarrow{*}M'\land M'(o)=1,\,M(o)\le 1$ | Critères *Soundness* et *Lazy Soundness* | Weske 2024, ch. 7 |
| $\text{LCIM}_0\text{–}\text{LCIM}_4$ | Niveaux 0 à 4 LCIM | Vernadat et al. 2025, ch. 3 |
| $SA=\{\mathcal{M}(\mathcal{E},\mathcal{P}(\mathcal{O})),\mathcal{A}\}$ | Annotation sémantique SASM | Vernadat et al. 2025, ch. 5 |
| $\text{PC},\;\text{SQD}_1\text{–}\text{SQD}_3$ | Problématique et sous-questions | Chapitre 1 (§1.3.3) |
