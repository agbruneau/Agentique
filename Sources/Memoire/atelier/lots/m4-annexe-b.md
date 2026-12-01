---
unit_id: annexe-b
milestone: M4
target_file: manuscrit/annexe-b-patrons-soundness.md
figures: []
author_worker: W-ANN-AB
---

## Annexe B — Synthèse formelle des patrons de contrôle (`Control Flow Patterns`), des `Service Interaction Patterns` et de la hiérarchie des critères de `Soundness`

En appui aux sections §4.1, §4.3 et §4.5, cette synthèse condense les définitions formelles encadrant les processus agentiques : patrons de contrôle et langages d'orchestration, patrons d'interaction et chorégraphies, puis treillis complet des critères de `Soundness`.

| Famille de `Control Flow Patterns` | Sémantique opérationnelle et formalisation [Weske, 2024, §4.1, p. 130–153] | Supports formels (`WF-Nets`, `CPN`, `EPC`, `YAWL`, `BPMN`) |
| :--- | :--- | :--- |
| **Base et branchements** (`Sequence`, `And`/`Xor`/`Or Split–Join`) | Modèle $P=(N,E,\text{type})$, cycle $E_p$ (`init`, `ready`, `running`, `terminated`/`skipped`), ordre $t_a<e_b$ ; `Or Split` ($2^n-1$ cas) ; `Or Join` non local | `Condition Event` ($M(p)\le 1$), `Place Transition` $(P,T,F,\omega)$ [Weske, 2024, §4.2, p. 153–163], `EPC` $A=(E,F,V,m,C)$ [Weske, 2024, §4.3, p. 163–173] |
| **Synchronisations partielles** (`Multiple Merge`, `Discriminator`, `N-out-of-M Join`) | `Discriminator` ($\forall e_d,\, \exists t_b,t_c: t_b<e_d \lor t_c<e_d$, réarmement post-résiduel) ; `N-out-of-M` ($N\le M$ : $N=M \Rightarrow$ `And Join`, $N=1 \Rightarrow$ `Discriminator`) | `Workflow Nets` ($\bullet i=\emptyset$, $o\bullet=\emptyset$) [Weske, 2024, §4.4, p. 173–186] ; `Graph-Based PML` (`DPE`) [Weske, 2024, §4.6, p. 204–210] |
| **4 patrons d'instances multiples, `Deferred Choice`, `Milestone`, `rem(t)`** | Cardinalité absente, statique, connue au lancement ou dynamique sans connaissance *a priori* avec clôture ; choix différé, entrelacement et annulation | `Coloured Petri Nets` $(\Sigma,P,T,A,N,C,G,E,I)$ [Weske, 2024, §4.2.3, p. 160–161], `YAWL` $(C,i,o,T,F,\text{split},\text{join},\text{rem},\text{nofi})$ avec `rem(t)` [Weske, 2024, §4.5, p. 186–204], `BPMN` [Weske, 2024, §4.7, p. 210–242] |

Au niveau inter-organisationnel, les douze `Service Interaction Patterns` structurent les échanges bilatéraux et multilatéraux selon le nombre d'acteurs, le décompte des transmissions et la dynamique d'adressage [Weske, 2024, §6.5, p. 319–327] : `Send`, `Receive`, `Send/Receive` corrélé par identifiant, `Racing Incoming Messages`, `One-To-Many Send`, `One-From-Many Receive`, `One-To-Many Send/Receive`, `Multi-Responses`, `Contingent Requests`, `Atomic Multicast Notification`, `Request With Referral` (mobilité de lien) et `Relayed Request`. Leur vérification repose sur la `Compatibility` structurelle forte/faible et comportementale via `Workflow Module` $PN=(P,T,F)$ partitionné en $P = P^N \sqcup P^I \sqcup P^O$ [Weske, 2024, §6.3.3, p. 306–312]. Chaque partenaire dérive son orchestration privée sous *branching bisimulation* par raffinement `Public-to-Private` (`Loop`, `Detour`, `Concur`) [Weske, 2024, §6.4, p. 312–319], spécifié en `Let's Dance` (`Precedes`, `WeakPrecedes`, `Inhibits`, `Vice-versa-Inhibits`, `DPE`) [Weske, 2024, §6.6, p. 327–331] ou en chorégraphies `BPMN` (*enforceability*) [Weske, 2024, §6.7, p. 331–341].

| Critère de `Soundness` et préalables | Axiomes et caractérisation formelle | Tolérance et portée architecturale |
| :--- | :--- | :--- |
| **`Data Dependencies`** [Weske, 2024, §7.1, p. 344–346] | *Control flow follows data flow* (producteur avant consommateur) | Prévient les interblocages sur données |
| **`Object Lifecycle Conformance`** [Weske, 2024, §7.2, p. 346–349] | Couples $(d[s], d[s'])$ des `Input/Output Sets` conformes à l'automate | Cohérence des états en `Case Handling` |
| **`Structural Soundness`** [Weske, 2024, §7.3, p. 349–350] | Source unique $i$, puits unique $o$, tout nœud sur un chemin $i \to o$ | Filtre topologique minimal des graphes |
| **`Classical Soundness`** [Weske, 2024, §7.4, p. 350–358] | `P1` ($\forall M,\,[i]\xrightarrow{*}M \implies M\xrightarrow{*}[o]$), `P2` ($M\ge[o] \implies M=[o]$), `P3` (aucune transition morte) ; $PN$ sain $\iff$ fermeture bouclée $PN'$ vivante et bornée | Cœur critique ; décidable en temps polynomial pour *Free Choice Nets* |
| **`Relaxed Soundness`** [Weske, 2024, §7.5, p. 358–363] | `P4` : toute transition appartient à au moins un chemin $[i]\xrightarrow{\sigma}[o]$ | Tolère des chemins bloquants (`EPC`, plans exploratoires) |
| **`Weak Soundness`** [Weske, 2024, §7.6.1, p. 364–368] | `P1` $\land$ `P2` (sans `P3`) | Tolère des transitions mortes en `Workflow Modules` |
| **`Lazy Soundness`** [Weske, 2024, §7.6.2, p. 368–376] | $\forall M([i]\xrightarrow{*}M),\,\exists M': M\xrightarrow{*}M' \land M'(o)=1$, $M(o)\le 1$ | Tolère des jetons résiduels post-$o$ (`Discriminator`, `N-out-of-M`, MI) |
| **`Decision Soundness`** [Weske, 2024, §7.7, p. 378–382] | `Classical Soundness` + complétude `DMN`, couverture de sortie, zéro branche morte (+ *state-based*) | Couplage `DMN`–`BPMN` d'agents délibératifs |

Les trois lemmes d'équivalence en `P1`–`P4` et leurs implications structurent le treillis des quatre critères [Weske, 2024, §7.6.3, p. 376–378] : `Classical Soundness` implique `Weak` puis `Lazy Soundness`, ainsi que `Relaxed Soundness` (incomparable à `Weak` et `Lazy`). Définie séparément, `Decision Soundness` implique `Classical Soundness` [Weske, 2024, §7.7, p. 378–382].
