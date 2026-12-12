#!/usr/bin/env python3
"""Synthétiseur du graphe thématique unifié Compendium + Mémoire professionnel.

Construit ``Sources/Cartographie/donnees/synthese-transversale.json`` à partir :
- du registre ``Sources/Compendium/ouvrage/registre/mindmap-complet.json`` (`380` nœuds, `616` relations)
- du manifeste Compendium ``Sources/Compendium/ouvrage/specs/manifest.json`` (`42` unités)
- du manifeste Mémoire ``Sources/Memoire/atelier/specs/manifest.json`` (`13` unités)
- du glossaire ``Sources/Compendium/ouvrage/registre/glossaire-termes.json`` (`79` vedettes)
- de ``Sources/Cartographie/donnees/structure-integrale.json`` (`25` sections : `15` Compendium + `10` Mémoire)
- de ``Sources/Cartographie/donnees/inventaire-139-schemas-compendium.json`` (`140` schémas Compendium)
- de ``Sources/Cartographie/donnees/inventaire-30-figures-memoire.json`` (`30` figures Mémoire)
- de ``Sources/Cartographie/donnees/pivots-concordance.json``
- de ``Sources/Cartographie/donnees/schema-cartographie.json``

Préserve intégralement les `380` nœuds (`1` racine, `12` domaines `D01`–`D12`, `36` sous-domaines,
`71` familles, `260` thèmes) et les `616` relations du Compendium (`ouvrage_origin: "compendium"`),
enrichit les thèmes existants avec des occurrences vérifiées dans ``Compendium/Memoire.md``,
ajoute `12` thèmes dédiés au Mémoire (`THM_mem-*`, `1` par domaine `D01`–`D12`, `392` nœuds / `272` thèmes)
et `24` relations passerelles typées (`REL_MEM_001`..`REL_MEM_024`, `640` relations au total),
couvre `55 / 55` unités éditoriales (`42` Compendium + `13` Mémoire, `0` orphelin) et produit
la matrice de concordance `12 × 25` (`300` cellules : `180` Compendium + `120` Mémoire).
"""

from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys
from typing import Any
import unicodedata

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import extraire_structure as es  # noqa: E402

COMPENDIUM_PART_ORDER: list[str] = [
    "R", "LIM", "P01", "P02", "P03", "P04", "P05", "P06", "P07", "P08", "P09", "P10", "P11", "P12", "ANN"
]
MEMOIRE_SECTION_ORDER: list[str] = [
    "M-LIM", "M-C01", "M-C02", "M-C03", "M-C04", "M-C05", "M-C06", "M-C07", "M-BIB", "M-ANN"
]
PART_ORDER: list[str] = COMPENDIUM_PART_ORDER + MEMOIRE_SECTION_ORDER
PART_RANK: dict[str, int] = {pid: idx for idx, pid in enumerate(PART_ORDER)}
MEMOIRE_SECTION_SET: set[str] = set(MEMOIRE_SECTION_ORDER)

MEMOIRE_UNIT_ORDER: list[str] = [
    "mem-00-liminaire",
    "mem-ch01",
    "mem-ch02",
    "mem-ch03",
    "mem-ch04",
    "mem-ch05",
    "mem-ch06",
    "mem-ch07",
    "mem-08-bibliographie",
    "mem-annexe-a",
    "mem-annexe-b",
    "mem-annexe-c",
    "mem-annexe-d",
]

UNIT_TO_PRIMARY_DOMAIN: dict[str, str] = {
    "00-liminaire": "D02",
    "annexe-a": "D12",
    "annexe-b": "D12",
    "annexe-c": "D09",
    "annexe-d": "D12",
    "annexe-e": "D02",
    "mem-00-liminaire": "D01",
    "mem-ch01": "D01",
    "mem-ch02": "D02",
    "mem-ch03": "D02",
    "mem-ch04": "D05",
    "mem-ch05": "D07",
    "mem-ch06": "D10",
    "mem-ch07": "D11",
    "mem-08-bibliographie": "D12",
    "mem-annexe-a": "D02",
    "mem-annexe-b": "D05",
    "mem-annexe-c": "D03",
    "mem-annexe-d": "D12",
}

MEMOIRE_UNIT_SECONDARY_DOMAINS: dict[str, list[str]] = {
    "mem-00-liminaire": ["D02", "D12"],
    "mem-ch01": ["D02", "D05", "D10"],
    "mem-ch02": ["D03", "D05", "D01"],
    "mem-ch03": ["D03", "D04", "D05"],
    "mem-ch04": ["D04", "D08", "D03"],
    "mem-ch05": ["D06", "D09", "D02"],
    "mem-ch06": ["D08", "D04", "D09"],
    "mem-ch07": ["D01", "D06", "D08"],
    "mem-08-bibliographie": ["D02", "D05", "D03"],
    "mem-annexe-a": ["D03", "D04", "D05"],
    "mem-annexe-b": ["D02", "D08", "D12"],
    "mem-annexe-c": ["D04", "D07", "D09"],
    "mem-annexe-d": ["D07", "D08", "D02"],
}

MEMOIRE_UNIT_GUIDING_QUESTIONS: dict[str, str] = {
    "mem-00-liminaire": "Quels sont la portée du mémoire professionnel, les résumés analytiques, les 30 figures et les 335 sigles, entités et notations formelles ?",
    "mem-ch01": "Comment la loi d'échelle du test-time compute et l'AI Agent Economy transforment-elles le BPM et formulent-elles la problématique centrale (PC / SQD1–SQD3) ?",
    "mem-ch02": "Quelles sont les fondations et les lacunes d'intersection entre BPM (Weske), interopérabilité EIF/ISA-95/4C (Vernadat) et architectures multi-agents à 7 couches (Huang) ?",
    "mem-ch03": "Comment concevoir une architecture d'entreprise hybride et fédérée couplant Seven-Layer, WfMC/SOA, ISA-95, modèle collaboratif 4C et persistance CDE/Blockchain (SQD1) ?",
    "mem-ch04": "Comment combiner modélisation impérative (Petri/YAWL/BPMN), décisionnelle (DMN), déclarative, chorégraphies, ontologies MDI×SDI et vérification Soundness/DFGs (SQD2) ?",
    "mem-ch05": "Comment assurer cybersécurité offensive/défensive, Zero-Trust, PKI distribuée, alignement, sûreté des agents incarnés, Human Oversight Model et Legal Interoperability (SQD3) ?",
    "mem-ch06": "Comment évaluer la maturité (LCIM/EIMM/LISI/OIM), le Benchmarking et les DFGs à travers les cas manufacturier PLM–ERP–MES et réglementés (banque, assurance, santé, SOC) ?",
    "mem-ch07": "Quel bilan tirer de la convergence BPM × MAS × Interopérabilité, quelles en sont les limites et quels horizons technologiques (Edge–Cloud, diachronique, post-quantique) ?",
    "mem-08-bibliographie": "Quel est le socle tripartite exclusif du mémoire (Weske 2024, Vernadat et al. 2025, Huang 2025) et l'index croisé des 901 citations ?",
    "mem-annexe-a": "Comment s'alignent terme à terme les sept couches agentiques (L1–L7) avec WfMC, SOA/API, ISA-95/CPS et le modèle collaboratif 4C ?",
    "mem-annexe-b": "Quels patrons de contrôle (Control Flow Patterns), d'interaction (Service Interaction Patterns) et hiérarchies Soundness encadrent l'orchestration multi-agents ?",
    "mem-annexe-c": "Quelles normes d'interopérabilité, d'automatisation industrielle et de cybersécurité structurent la pile technique du mémoire ?",
    "mem-annexe-d": "Comment auditer opérationnellement un système multi-agents selon la grille croisée LCIM 0–4 × Human Oversight × Zero-Trust ?",
}

FRENCH_STOPWORDS: set[str] = {
    "avec", "dans", "pour", "sans", "sous", "entre", "vers", "chez", "cette", "cet", "cette",
    "leurs", "leur", "tout", "tous", "toute", "toutes", "plus", "moins", "tres", "autre",
    "autres", "comme", "ainsi", "donc", "mais", "alors", "apres", "avant", "contre", "selon",
    "rapport", "niveau", "niveaux", "modele", "modeles", "systeme", "systemes", "agent", "agents",
    "agentique", "agentiques", "entreprise", "architecture", "gouvernance", "cadre", "chapitre",
    "annexe", "section", "analyse", "gestion", "mise", "oeuvre", "etat", "passage", "echelle",
    "controle", "controles", "norme", "normes", "regle", "regles", "cycle", "chaine", "donnees",
}

MEMOIRE_CROSS_STOPWORDS: set[str] = FRENCH_STOPWORDS | {
    "risque", "risques", "securite", "conformite", "production", "processus", "execution",
    "validation", "evaluation", "integration", "decision", "decisions", "contexte", "service",
    "services", "domaine", "domaines", "principe", "principes", "methode", "methodes", "approche",
    "approches", "cadres", "limite", "limites", "impact", "matrice", "grille", "source", "sources",
    "table", "phase", "phases", "point", "points", "etape", "etapes", "forme", "suite", "suites",
    "plateforme", "plateformes", "organisation", "organisationnel", "organisationnelle", "technique",
    "techniques", "strategique", "operationnel", "operationnelle", "reglementaire", "reglementaires",
    "juridique", "juridiques", "humain", "humaine", "humains", "critique", "critiques", "autonome",
    "autonomes", "autonomie", "multi", "inter", "double", "triple", "quatre", "cinq", "trois",
    "deux", "sept", "huit", "douze", "vingt", "trente", "tome", "tomes", "volume", "volumes",
    "compendium", "corpus", "reference", "references", "profil", "profils", "secteur", "secteurs",
    "contrat", "contrats", "couche", "couches", "plan", "plans", "flux", "travail", "travaux",
    "donnees", "donnee", "outil", "outils", "reseau", "reseaux", "sortie", "entree", "acces",
    "action", "actions", "usage", "usages", "client", "clients", "tiers", "interne", "externe",
    "global", "globale", "local", "locale", "continu", "continue", "horloge", "horloges",
    "porte", "portes", "palier", "paliers", "niveau", "stade", "stades", "seuil", "seuils",
    "cout", "couts", "valeur", "valeurs", "mesure", "mesures", "preuve", "preuves", "bilan",
    "registre", "registres", "catalogue", "inventaire", "portefeuille", "trajectoire", "horizon",
    "horizons", "scenario", "scenarios", "etude", "etudes", "bascule", "rupture", "dette",
    "dettes", "derive", "derives", "mode", "modes", "echec", "echecs", "defaillance", "defaillances",
    "verification", "controle", "pilier", "piliers", "socle", "socles", "strate", "strates",
    "frontiere", "frontieres", "surface", "surfaces", "maillon", "maillons", "boucle", "boucles",
    "canal", "canaux", "schema", "schemas", "format", "formats", "protocole", "protocoles",
    "standard", "standards", "exigence", "exigences", "politique", "politiques", "obligation",
    "obligations", "clause", "clauses", "droit", "droits", "responsabilite", "imputabilite",
    "fiabilite", "resilience", "maturite", "qualite", "performance", "latence", "budget",
    "interoperabilite", "automatisation", "orchestration", "coordination", "collaboration",
    "identite", "identites", "memoire", "architecture", "architectures", "gouvernance",
    "supervision", "audit", "surveillance", "reprise", "continuite", "sinistre", "incident",
    "incidents", "menace", "menaces", "attaque", "attaques", "defense", "protection",
    "metier", "metiers", "transparence", "observations", "observation", "programme", "programmes",
    "finalite", "souverainete", "explicabilite", "sanctions", "sanction", "rectification",
    "deploiement", "transfert", "transferts", "separation", "confiance", "refutation",
    "transition", "calendrier", "retrait", "tableau", "tableaux", "tension", "tensions",
    "article", "articles", "classe", "classes", "traitement", "traitements", "structuree",
    "cartographie", "deplacements", "vecteurs", "signaux", "deterministes", "deterministe",
    "probabiliste", "probabilistes", "hybride", "hybrides", "cadre", "interne", "externe",
    "directement", "officiel", "prealable", "reforme", "federale", "regulee", "finance",
}

KNOWN_SHORT_TECH_ACRONYMS: set[str] = {
    "bpm", "bpmn", "dmn", "cmmn", "yawl", "eif", "fei", "erp", "mes", "plm", "rpa", "rag",
    "soa", "wfmc", "pki", "soc", "acl", "api", "cps", "iiot", "mas", "lcim", "eimm", "lisi",
    "oim", "dfg", "dfgs", "pqc", "tee", "mpc", "smpc", "cno", "cde", "mdi", "sdi", "b2mml",
    "opc", "ros", "iot", "llm", "slm", "mcp", "a2a", "did", "vlei", "nhi", "opa", "rbac",
    "abac", "nist", "iso", "gdpr", "dora", "owasp", "atlas", "mitm", "dos", "ddos", "crdt",
    "edge", "sandbox", "sandboxing", "blockchain", "ontologie", "ontologies", "ontologique",
    "quantique", "post quantique", "zero trust", "red teaming", "choregraphie", "choregraphies",
    "soundness", "petri", "hallucinations", "alignement", "robotique", "banque", "assurance",
}

# 12 thèmes dédiés au Mémoire professionnel (1 par domaine D01–D12, rattachés aux FAM_* existantes)
MEMOIRE_DEDICATED_THEMES_SPEC: list[dict[str, Any]] = [
    {
        "node_id": "THM_mem-genese-test-time-compute-economie",
        "canonical_slug": "mem-genese-test-time-compute-economie",
        "parent_id": "FAM_D01_01_02",
        "domain_id": "D01",
        "owner_chapter": "mem-ch01",
        "title": "Genèse agentique, test-time compute, AI Agent Economy et problématique PC/SQD1–SQD3 (Mémoire)",
        "summary": (
            "Volet fondateur du Mémoire professionnel (Ch. 1) : filiation historique ERP/EAI/WfMC/SOA vers les AI Agents, "
            "bascule de la loi d'échelle du test-time compute (OpenAI o3, DeepSeek R1), émergence de l'AI Agent Economy, "
            "mutation de la RPA vers les réseaux collaboratifs (CNO) et formulation de la problématique centrale PC et des "
            "sous-questions directrices SQD1–SQD3."
        ),
        "autonomy_levels": ["L0", "L1", "L2", "L3"],
        "roles": ["AE", "AS", "Direction"],
        "horizons": ["2024-2026", "2027-2030"],
        "horizon": "2024-2030",
        "tags": ["memoire", "test-time-compute", "ai-agent-economy", "cno", "problematique-pc", "sqd1-sqd3"],
        "identifiers": ["PC", "SQD1", "SQD2", "SQD3", "MEM-PC", "FIG-MEM-1.1", "FIG-MEM-1.2", "FIG-MEM-1.3"],
        "primary_struct_uid": "m-c01-u0004",
        "secondary_struct_uids": ["m-c01-u0003", "m-c01-u0005", "m-c01-u0007", "m-c01-u0012", "m-lim-u0003"],
        "figures": ["FIG-MEM-1.1", "FIG-MEM-1.2", "FIG-MEM-1.3"],
    },
    {
        "node_id": "THM_mem-architecture-hybride-federee-7-couches",
        "canonical_slug": "mem-architecture-hybride-federee-7-couches",
        "parent_id": "FAM_D02_03_02",
        "domain_id": "D02",
        "owner_chapter": "mem-ch03",
        "title": "Architecture hybride fédérée Seven-Layer × WfMC/SOA, Build Time / Runtime et Annexe A (Mémoire)",
        "summary": (
            "Réponse architecturale à SQD1 (Ch. 2, Ch. 3 et Annexe A) : arbitrage Federated Versus Integrated, séparation "
            "Build Time / Runtime couplée au Case Handling, unification SELC/BPM, correspondance terme à terme entre la "
            "Seven-Layer AI Agent Architecture (L1–L7), le modèle de référence WfMC et les principes SOA."
        ),
        "autonomy_levels": ["L1", "L2", "L3"],
        "roles": ["AE", "AS", "Direction"],
        "horizons": ["2026-2028", "2028-2035"],
        "horizon": "2026-2035",
        "tags": ["memoire", "seven-layer", "wfmc", "soa", "architecture-federee", "case-handling", "annexe-a"],
        "identifiers": ["SQD1", "MEM-SQD1", "MEM-ANN-A-L1", "MEM-ANN-A-L7", "FIG-MEM-2.3", "FIG-MEM-2.4", "FIG-MEM-3.1", "FIG-MEM-3.2", "FIG-MEM-3.3"],
        "primary_struct_uid": "m-c03-u0007",
        "secondary_struct_uids": ["m-c03-u0003", "m-c02-u0012", "m-c02-u0017", "m-ann-u0002"],
        "figures": ["FIG-MEM-2.3", "FIG-MEM-2.4", "FIG-MEM-3.1", "FIG-MEM-3.2", "FIG-MEM-3.3"],
    },
    {
        "node_id": "THM_mem-modele-4c-interop-api-normes",
        "canonical_slug": "mem-modele-4c-interop-api-normes",
        "parent_id": "FAM_D03_03_02",
        "domain_id": "D03",
        "owner_chapter": "mem-ch03",
        "title": "Modèle collaboratif 4C, gouvernance d'API pour MAS et référentiel normatif Annexe C (Mémoire)",
        "summary": (
            "Déclinaison protocolaire du Mémoire (Ch. 2 §2.2, Ch. 3 §3.2.2 & §3.3, Annexe C) : distinction structurante "
            "Integration Versus Interoperability, quatre piliers du modèle 4C (Communication, Coordination, Cooperation, "
            "Collaboration), gouvernance d'API et ACL pour MAS, et consolidation des standards techniques en Annexe C."
        ),
        "autonomy_levels": ["L1", "L2", "L3"],
        "roles": ["AE", "AS", "SRE"],
        "horizons": ["2026-2028", "2028-2035"],
        "horizon": "2026-2035",
        "tags": ["memoire", "modele-4c", "interoperabilite", "api-mas", "normes", "annexe-c"],
        "identifiers": ["SQD1", "FIG-MEM-2.2", "FIG-MEM-3.5"],
        "primary_struct_uid": "m-c03-u0011",
        "secondary_struct_uids": ["m-c03-u0008", "m-c03-u0013", "m-c02-u0009", "m-ann-u0004"],
        "figures": ["FIG-MEM-2.2", "FIG-MEM-3.5"],
    },
    {
        "node_id": "THM_mem-ontologies-mdi-sdi-isa95-cde",
        "canonical_slug": "mem-ontologies-mdi-sdi-isa95-cde",
        "parent_id": "FAM_D04_01_01",
        "domain_id": "D04",
        "owner_chapter": "mem-ch04",
        "title": "Ontologies MDI×SDI contre le Representation Drift, projection ISA-95/CPS et persistance CDE (Mémoire)",
        "summary": (
            "Interopérabilité sémantique et ancrage des données dans le Mémoire (Ch. 3 §3.2.3 & §3.4, Ch. 4 §4.2.1 & §4.4) : "
            "pontage bidirectionnel Model-Driven / Semantic-Driven (MDI×SDI), ontologies et contrats préconditions/postconditions "
            "contre le Representation Drift, Data Object Lifecycles, projection verticale ISA-95/CPS et persistance hybride CDE/Blockchain."
        ),
        "autonomy_levels": ["L1", "L2", "L3"],
        "roles": ["AE", "AS"],
        "horizons": ["2026-2028", "2028-2035"],
        "horizon": "2026-2035",
        "tags": ["memoire", "ontologies", "mdi-sdi", "representation-drift", "isa-95", "cde", "blockchain"],
        "identifiers": ["SQD2", "FIG-MEM-3.4", "FIG-MEM-3.6", "FIG-MEM-4.4"],
        "primary_struct_uid": "m-c04-u0016",
        "secondary_struct_uids": ["m-c04-u0014", "m-c04-u0007", "m-c03-u0009", "m-c03-u0015"],
        "figures": ["FIG-MEM-3.4", "FIG-MEM-3.6", "FIG-MEM-4.4"],
    },
    {
        "node_id": "THM_mem-modelisation-formelle-bpmn-petri-soundness",
        "canonical_slug": "mem-modelisation-formelle-bpmn-petri-soundness",
        "parent_id": "FAM_D05_01_01",
        "domain_id": "D05",
        "owner_chapter": "mem-ch04",
        "title": "Modélisation formelle Petri/YAWL/BPMN/DMN, chorégraphies et théorème Soundness (Mémoire)",
        "summary": (
            "Cœur formel de SQD2 (Ch. 2 §2.1, Ch. 4 et Annexe B) : patrons de contrôle et d'interaction (Workflow Patterns, "
            "Service Interaction Patterns), sémantique opérationnelle des Petri Nets / Workflow Nets / YAWL, modélisation BPMN "
            "et couplage décisionnel DMN / déclaratif, Process Choreographies multi-agents et hiérarchie de correction Soundness."
        ),
        "autonomy_levels": ["L1", "L2", "L3", "L4"],
        "roles": ["AE", "AS", "SRE"],
        "horizons": ["2026-2028", "2028-2035"],
        "horizon": "2026-2035",
        "tags": ["memoire", "petri-nets", "workflow-nets", "yawl", "bpmn", "dmn", "soundness", "choregraphies", "annexe-b"],
        "identifiers": ["SQD2", "MEM-SQD2", "FIG-MEM-2.1", "FIG-MEM-4.1", "FIG-MEM-4.2", "FIG-MEM-4.3", "FIG-MEM-4.5"],
        "primary_struct_uid": "m-c04-u0019",
        "secondary_struct_uids": ["m-c04-u0004", "m-c04-u0005", "m-c04-u0008", "m-c04-u0011", "m-ann-u0003"],
        "figures": ["FIG-MEM-2.1", "FIG-MEM-4.1", "FIG-MEM-4.2", "FIG-MEM-4.3", "FIG-MEM-4.5"],
    },
    {
        "node_id": "THM_mem-identite-distribuee-pki-zero-trust-pqc",
        "canonical_slug": "mem-identite-distribuee-pki-zero-trust-pqc",
        "parent_id": "FAM_D06_01_02",
        "domain_id": "D06",
        "owner_chapter": "mem-ch05",
        "title": "Identité distribuée PKI/Blockchain, Zero-Trust inter-agents, SMPC et post-quantique (Mémoire)",
        "summary": (
            "Sécurisation des communications et de l'identité inter-agents dans le Mémoire (Ch. 5 §5.2 et Ch. 7 §7.3.3) : "
            "mitigation MITM/Spoofing/exfiltration entre agents, Zero-Trust Architecture, Secure Multi-party Computation (SMPC), "
            "Distributed PKI ancrée par Blockchain et préparation à la cryptographie post-quantique (Quantum-Resistant Cryptography)."
        ),
        "autonomy_levels": ["L1", "L2", "L3", "L4"],
        "roles": ["RSSI", "AS", "AE"],
        "horizons": ["2026-2028", "2030-2035"],
        "horizon": "2026-2035",
        "tags": ["memoire", "zero-trust", "distributed-pki", "smpc", "identite-blockchain", "post-quantique"],
        "identifiers": ["SQD3", "MEM-SQD3", "FIG-MEM-5.2"],
        "primary_struct_uid": "m-c05-u0008",
        "secondary_struct_uids": ["m-c05-u0007", "m-c07-u0011"],
        "figures": ["FIG-MEM-5.2"],
    },
    {
        "node_id": "THM_mem-cybersecurite-offensive-alignement-surete-incarnee",
        "canonical_slug": "mem-cybersecurite-offensive-alignement-surete-incarnee",
        "parent_id": "FAM_D07_01_02",
        "domain_id": "D07",
        "owner_chapter": "mem-ch05",
        "title": "Cybersécurité offensive (GOAT/PyRIT), alignement téléologique et sûreté des agents incarnés (Mémoire)",
        "summary": (
            "Défense en profondeur et sûreté comportementale du Mémoire (Ch. 5 §5.1 et §5.3) : opérations de Red Teaming "
            "automatisé (GOAT, PyRIT, Burpference), ingénierie sociale et supply chain OWASP, prévention du Motivation Drift "
            "et contrôle des hallucinations, et contraintes temps réel / sûreté physique des Embodied AI Agents."
        ),
        "autonomy_levels": ["L2", "L3", "L4"],
        "roles": ["RSSI", "SRE", "AS"],
        "horizons": ["2026-2028", "2028-2035"],
        "horizon": "2026-2035",
        "tags": ["memoire", "red-teaming", "goat", "pyrit", "owasp", "alignment-problem", "embodied-ai-agents"],
        "identifiers": ["SQD3", "MEM-SQD3", "FIG-MEM-5.1", "FIG-MEM-5.3"],
        "primary_struct_uid": "m-c05-u0003",
        "secondary_struct_uids": ["m-c05-u0005", "m-c05-u0011", "m-c05-u0013"],
        "figures": ["FIG-MEM-5.1", "FIG-MEM-5.3"],
    },
    {
        "node_id": "THM_mem-evaluation-lcim-benchmarking-dfgs",
        "canonical_slug": "mem-evaluation-lcim-benchmarking-dfgs",
        "parent_id": "FAM_D08_02_01",
        "domain_id": "D08",
        "owner_chapter": "mem-ch06",
        "title": "Protocole d'évaluation conjointe LCIM/EIMM/LISI/OIM, Benchmarking MAS et audit DFGs (Mémoire)",
        "summary": (
            "Dispositif d'évaluation et d'observabilité du Mémoire (Ch. 4 §4.5.3 et Ch. 6 §6.1) : grilles de maturité "
            "d'interopérabilité (LISI, OIM, EIMM, LCIM 0–4), méthodologies de Benchmarking MAS et simulation multi-scénarios, "
            "résolution des conflits inter-agents et filtrage des journaux d'événements pour Directly Follows Graphs (DFGs)."
        ),
        "autonomy_levels": ["L1", "L2", "L3"],
        "roles": ["AE", "AS", "SRE"],
        "horizons": ["2026-2028", "2028-2035"],
        "horizon": "2026-2035",
        "tags": ["memoire", "lcim", "eimm", "lisi", "oim", "benchmarking-mas", "dfgs", "conflits-mas"],
        "identifiers": ["SQD3", "FIG-MEM-4.6", "FIG-MEM-6.1"],
        "primary_struct_uid": "m-c06-u0003",
        "secondary_struct_uids": ["m-c06-u0004", "m-c06-u0005", "m-c04-u0020"],
        "figures": ["FIG-MEM-4.6", "FIG-MEM-6.1"],
    },
    {
        "node_id": "THM_mem-human-oversight-legal-interoperability-eif",
        "canonical_slug": "mem-human-oversight-legal-interoperability-eif",
        "parent_id": "FAM_D09_02_01",
        "domain_id": "D09",
        "owner_chapter": "mem-ch05",
        "title": "Human Oversight Model, séparation des devoirs et Legal Interoperability EIF/FEI (Mémoire)",
        "summary": (
            "Gouvernance socio-organisationnelle et juridique du Mémoire (Ch. 5 §5.4) : contrôle organisationnel "
            "(Authorization, Separation of Duties), irréductibilité du jugement moral et stratégique humain dans le "
            "Human Oversight Model, Organizational & Legal Interoperability (EIF, FEI) et Regulatory Sandboxes."
        ),
        "autonomy_levels": ["L0", "L1", "L2", "L3"],
        "roles": ["Juridique", "Direction", "AE", "RSSI"],
        "horizons": ["2026-2028", "2028-2035"],
        "horizon": "2026-2035",
        "tags": ["memoire", "human-oversight-model", "separation-of-duties", "legal-interoperability", "eif", "fei", "regulatory-sandboxes"],
        "identifiers": ["SQD3", "MEM-SQD3", "FIG-MEM-5.4"],
        "primary_struct_uid": "m-c05-u0017",
        "secondary_struct_uids": ["m-c05-u0015", "m-c05-u0016"],
        "figures": ["FIG-MEM-5.4"],
    },
    {
        "node_id": "THM_mem-etudes-cas-plm-erp-mes-secteurs-reglementes",
        "canonical_slug": "mem-etudes-cas-plm-erp-mes-secteurs-reglementes",
        "parent_id": "FAM_D10_01_02",
        "domain_id": "D10",
        "owner_chapter": "mem-ch06",
        "title": "Études de cas PLM–ERP–MES/B2MML et flux critiques réglementés banque, assurance, santé, SOC (Mémoire)",
        "summary": (
            "Validation sectorielle du cadre fédéré dans le Mémoire (Ch. 6 §6.2 et §6.3) : Étude de cas I industrielle "
            "PLM–ERP–MES avec alignement ontologique inter-ERP, B2MML, Composabl et robotique ; Étude de cas II sur les "
            "flux réglementés en banque, assurance (instanciation Seven-Layer), santé clinique, services publics et cyberdéfense SOC."
        ),
        "autonomy_levels": ["L1", "L2", "L3"],
        "roles": ["AE", "AS", "Direction", "RSSI"],
        "horizons": ["2026-2028", "2028-2035"],
        "horizon": "2026-2035",
        "tags": ["memoire", "plm-erp-mes", "b2mml", "composabl", "banque", "assurance", "sante", "soc"],
        "identifiers": ["SQD3", "FIG-MEM-6.2", "FIG-MEM-6.3", "FIG-MEM-6.4"],
        "primary_struct_uid": "m-c06-u0007",
        "secondary_struct_uids": ["m-c06-u0008", "m-c06-u0009", "m-c06-u0011", "m-c06-u0012", "m-c06-u0013"],
        "figures": ["FIG-MEM-6.2", "FIG-MEM-6.3", "FIG-MEM-6.4"],
    },
    {
        "node_id": "THM_mem-trajectoires-edge-cloud-diachronique-metiers",
        "canonical_slug": "mem-trajectoires-edge-cloud-diachronique-metiers",
        "parent_id": "FAM_D11_01_02",
        "domain_id": "D11",
        "owner_chapter": "mem-ch07",
        "title": "Synthèse PC/SQD, mutation des métiers, limites et horizons Edge–Cloud / Diachronic Interoperability (Mémoire)",
        "summary": (
            "Synthèse prospective du Mémoire (Ch. 7) : bilan de la convergence Agentic AI × BPM × Interopérabilité, "
            "recomposition des métiers et littératie en IA (horizon 2030), limites du test-time compute et asymétrie de "
            "cadence réglementaire, feuille de route Edge–Cloud, Diachronic Versus Synchronic Interoperability et post-quantique."
        ),
        "autonomy_levels": ["L1", "L2", "L3", "L4"],
        "roles": ["Direction", "AE", "AS", "Juridique"],
        "horizons": ["2027-2030", "2030-2035"],
        "horizon": "2027-2035",
        "tags": ["memoire", "edge-cloud", "diachronic-interoperability", "litteratie-ia", "limites-test-time-compute"],
        "identifiers": ["PC", "SQD1", "SQD2", "SQD3", "FIG-MEM-7.1", "FIG-MEM-7.2", "FIG-MEM-7.3"],
        "primary_struct_uid": "m-c07-u0003",
        "secondary_struct_uids": ["m-c07-u0004", "m-c07-u0006", "m-c07-u0009", "m-c07-u0010"],
        "figures": ["FIG-MEM-7.1", "FIG-MEM-7.2", "FIG-MEM-7.3"],
    },
    {
        "node_id": "THM_mem-socle-tripartite-audit-lcim-ca12",
        "canonical_slug": "mem-socle-tripartite-audit-lcim-ca12",
        "parent_id": "FAM_D12_03_02",
        "domain_id": "D12",
        "owner_chapter": "mem-annexe-d",
        "title": "Socle tripartite (Weske/Vernadat/Huang), porte AQ CA-01..CA-12 et grille d'audit Annexe D (Mémoire)",
        "summary": (
            "Appareil probatoire et d'homologation du Mémoire (Liminaire, Bibliographie et Annexe D) : corpus fondateur "
            "tripartite exclusif (1 245 p., 683 sections indexées, 901 citations vérifiées), 12 contrôles d'assurance "
            "qualité CA-01 à CA-12 tous PASS (0 collision 13-gramme, recollation aveugle 30/30) et grille d'audit LCIM 0–4."
        ),
        "autonomy_levels": ["L0", "L1", "L2", "L3"],
        "roles": ["AE", "RSSI", "Juridique", "Direction"],
        "horizons": ["2026-2028"],
        "horizon": "2026-2028",
        "tags": ["memoire", "socle-tripartite", "weske", "vernadat", "huang", "ca-01-ca-12", "annexe-d", "audit-lcim"],
        "identifiers": ["MEM-CA-01", "MEM-CA-12", "MEM-ANN-D-LCIM0", "MEM-ANN-D-LCIM4"],
        "primary_struct_uid": "m-ann-u0005",
        "secondary_struct_uids": ["m-bib-u0002", "m-bib-u0006", "m-lim-u0002", "m-lim-u0008", "m-lim-u0009"],
        "figures": [],
    },
]

# 24 relations passerelles typées (3 par chacun des 8 types canoniques : 8 internes Mémoire + 16 passerelles Mémoire <-> Compendium)
MEMOIRE_BRIDGE_RELATIONS_SPEC: list[dict[str, Any]] = [
    # --- 8 relations internes Mémoire (colonne vertébrale PC / SQD1–SQD3) ---
    {
        "relation_id": "REL_MEM_001",
        "source": "THM_mem-genese-test-time-compute-economie",
        "target": "THM_mem-architecture-hybride-federee-7-couches",
        "type": "dependance_technique",
        "label": "Genèse test-time compute et problématique PC → architecture hybride fédérée (SQD1)",
        "justification": "Les tensions exposées au Ch. 1 entre autonomie stochastique des MAS et déterminisme BPM imposent l'architecture hybride fédérée Seven-Layer × WfMC/SOA du Ch. 3.",
    },
    {
        "relation_id": "REL_MEM_002",
        "source": "THM_mem-architecture-hybride-federee-7-couches",
        "target": "THM_mem-modele-4c-interop-api-normes",
        "type": "operationnalisation",
        "label": "Déclinaison protocolaire de la matrice L1–L7 × WfMC/SOA sur le modèle collaboratif 4C",
        "justification": "Le Ch. 3 (§3.3) et l'Annexe C déclinent concrètement les sept couches agentiques et les interfaces WfMC/SOA sur les quatre socles Communication, Coordination, Cooperation et Collaboration.",
    },
    {
        "relation_id": "REL_MEM_003",
        "source": "THM_mem-modelisation-formelle-bpmn-petri-soundness",
        "target": "THM_mem-ontologies-mdi-sdi-isa95-cde",
        "type": "dependance_technique",
        "label": "Dépendance de la correction Soundness envers l'ancrage ontologique MDI×SDI",
        "justification": "La vérification formelle (Soundness, Object Lifecycle Conformance) au Ch. 4 suppose des contrats préconditions/postconditions et un pontage ontologique MDI×SDI empêchant le Representation Drift.",
    },
    {
        "relation_id": "REL_MEM_004",
        "source": "THM_mem-identite-distribuee-pki-zero-trust-pqc",
        "target": "THM_mem-cybersecurite-offensive-alignement-surete-incarnee",
        "type": "attenuation_risque",
        "label": "Zero-Trust, SMPC et PKI distribuée en défense contre les attaques inter-agents",
        "justification": "Les contrôles cryptographiques et Zero-Trust du Ch. 5 (§5.2) réduisent les surfaces d'exploitation identifiées par le Red Teaming agentique (GOAT/PyRIT) et les menaces OWASP (§5.1).",
    },
    {
        "relation_id": "REL_MEM_005",
        "source": "THM_mem-human-oversight-legal-interoperability-eif",
        "target": "THM_mem-etudes-cas-plm-erp-mes-secteurs-reglementes",
        "type": "encadrement_normatif",
        "label": "Encadrement Human Oversight et Legal Interoperability sur les flux critiques réglementés",
        "justification": "Les études de cas II du Ch. 6 (banque, assurance, santé, services publics, SOC) instancient directement le Human Oversight Model, la séparation des devoirs et les exigences EIF/FEI du Ch. 5.",
    },
    {
        "relation_id": "REL_MEM_006",
        "source": "THM_mem-evaluation-lcim-benchmarking-dfgs",
        "target": "THM_mem-etudes-cas-plm-erp-mes-secteurs-reglementes",
        "type": "operationnalisation",
        "label": "Application du protocole LCIM/EIMM × Benchmarking × DFGs aux études de cas Ch. 6",
        "justification": "Le protocole d'évaluation conjointe (§6.1) est appliqué dans le scénario manufacturier PLM–ERP–MES (§6.2) et dans les flux réglementés (§6.3) pour qualifier maturité et traces DFGs.",
    },
    {
        "relation_id": "REL_MEM_007",
        "source": "THM_mem-socle-tripartite-audit-lcim-ca12",
        "target": "THM_mem-evaluation-lcim-benchmarking-dfgs",
        "type": "encadrement_normatif",
        "label": "Grille d'audit Annexe D (LCIM 0–4) et porte AQ CA-01..CA-12 comme étalon d'évaluation",
        "justification": "L'Annexe D formalise les critères d'homologation LCIM 0–4 × Human Oversight × Zero-Trust qui cadrent la mesure de maturité et les bancs de validation du Ch. 6.",
    },
    {
        "relation_id": "REL_MEM_008",
        "source": "THM_mem-etudes-cas-plm-erp-mes-secteurs-reglementes",
        "target": "THM_mem-trajectoires-edge-cloud-diachronique-metiers",
        "type": "projection_temporelle",
        "label": "Enseignements sectoriels Ch. 6 → feuille de route Edge–Cloud, diachronique et métiers (Ch. 7)",
        "justification": "Les contraintes de latence industrielle et de conformité observées au Ch. 6 alimentent la synthèse des limites (§7.2) et les horizons 2027–2035 du Ch. 7 (Edge–Cloud, interopérabilité diachronique, littératie IA).",
    },
    # --- 16 relations passerelles Mémoire <-> Compendium ---
    {
        "relation_id": "REL_MEM_009",
        "source": "THM_mem-genese-test-time-compute-economie",
        "target": "THM_systems-of-agency",
        "type": "concordance_inter_tomes",
        "label": "Convergence AI Agent Economy / test-time compute (Mémoire) ↔ Agentivité des systèmes (Compendium)",
        "justification": "Le Ch. 1 du Mémoire et le Ch. 1 du Compendium diagnostiquent la même bascule de l'automatisation déterministe vers des systèmes d'agentivité bornés au sein des écosystèmes d'entreprise.",
    },
    {
        "relation_id": "REL_MEM_010",
        "source": "THM_mem-genese-test-time-compute-economie",
        "target": "THM_economie-jetons-routage-slm",
        "type": "tension_arbitrage",
        "label": "Arbitrage coût de calcul du test-time compute face au budget de réflexion et routage SLM/LLM",
        "justification": "La loi d'échelle du test-time compute (Ch. 1 & §7.2.1 du Mémoire) crée une tension directe sur les coûts d'inférence que le Compendium arbitre par budget de réflexion et routage dynamique SLM/LLM.",
    },
    {
        "relation_id": "REL_MEM_011",
        "source": "THM_mem-architecture-hybride-federee-7-couches",
        "target": "THM_architecture-reference-6-couches-2-piliers",
        "type": "concordance_inter_tomes",
        "label": "Correspondance Seven-Layer × WfMC/SOA (Annexe A) ↔ Architecture de référence 6 couches + 2 piliers",
        "justification": "La matrice à 7 couches du Mémoire (Ch. 3, Annexe A) et l'architecture de référence à 6 couches et 2 piliers du Compendium mettent en regard contrôle, orchestration, outils, données et gouvernance.",
    },
    {
        "relation_id": "REL_MEM_012",
        "source": "THM_mem-architecture-hybride-federee-7-couches",
        "target": "THM_partition-hybride-80-20",
        "type": "amplification_synergie",
        "label": "Synergie entre séparation Build Time / Runtime fédérée et partition hybride 80/20",
        "justification": "L'isolation Build Time / Runtime et le couplage Case Handling du Mémoire (Ch. 3) renforcent la partition hybride 80 % déterministe / 20 % probabiliste du Compendium (Ch. 4).",
    },
    {
        "relation_id": "REL_MEM_013",
        "source": "THM_mem-modele-4c-interop-api-normes",
        "target": "THM_cadre-eif-4-couches",
        "type": "amplification_synergie",
        "label": "Complémentarité modèle collaboratif 4C / Annexe C ↔ interopérabilité stratifiée EIF/LCIM",
        "justification": "Le modèle 4C (Vernadat, Ch. 2–3 du Mémoire) et l'interopérabilité stratifiée EIF/LCIM du Compendium (Ch. 9) se complètent pour couvrir les couches technique, sémantique, organisationnelle et légale.",
    },
    {
        "relation_id": "REL_MEM_014",
        "source": "THM_mem-modele-4c-interop-api-normes",
        "target": "THM_protocole-mcp",
        "type": "operationnalisation",
        "label": "Opérationnalisation de la gouvernance d'API agentiques MAS via les façades d'intention MCP",
        "justification": "La gouvernance d'API et les couches anti-corruption pour MAS du Mémoire (§3.2.2) se matérialisent dans le Compendium par des façades MCP sans état bornées à ≤ 15 outils d'intention.",
    },
    {
        "relation_id": "REL_MEM_015",
        "source": "THM_mem-ontologies-mdi-sdi-isa95-cde",
        "target": "THM_dette-semantique-ontologies",
        "type": "attenuation_risque",
        "label": "Pontage MDI×SDI et ontologies contre le Representation Drift et la dette sémantique",
        "justification": "Les correspondances ontologiques et contrats préconditions/postconditions du Mémoire (§4.4) atténuent directement la dette sémantique et les dérives d'interprétation traitées au Ch. 10 du Compendium.",
    },
    {
        "relation_id": "REL_MEM_016",
        "source": "THM_mem-ontologies-mdi-sdi-isa95-cde",
        "target": "THM_encapsulation-patrimoine-it-ot",
        "type": "dependance_technique",
        "label": "Couplage projection ISA-95/CPS/CDE (Mémoire) ↔ encapsulation patrimoniale IT/OT (Compendium)",
        "justification": "La projection verticale ISA-95 et systèmes cyber-physiques du Mémoire (§3.2.3) s'appuie sur le sas OT déterministe et l'encapsulation patrimoniale du Compendium (Ch. 12).",
    },
    {
        "relation_id": "REL_MEM_017",
        "source": "THM_mem-modelisation-formelle-bpmn-petri-soundness",
        "target": "THM_enveloppes-bpmn-cas-routine",
        "type": "amplification_synergie",
        "label": "Fondement formel Petri/YAWL/Soundness des enveloppes BPMN et gestion de cas",
        "justification": "La sémantique opérationnelle des Workflow Nets, BPMN, DMN et Case Handling (Weske, Ch. 4 du Mémoire) fonde rigoureusement les enveloppes BPMN/CMMN préconisées au Ch. 13 du Compendium.",
    },
    {
        "relation_id": "REL_MEM_018",
        "source": "THM_mem-modelisation-formelle-bpmn-petri-soundness",
        "target": "THM_saga-compensatoire",
        "type": "tension_arbitrage",
        "label": "Arbitrage vérification statique Soundness (Build Time) ↔ compensation Saga à l'exécution",
        "justification": "La vérification a priori de correction Soundness (Ch. 4 du Mémoire) ne couvre pas les défaillances externes imprévues, d'où l'arbitrage avec le patron Saga compensable et le point pivot du Compendium (Ch. 15).",
    },
    {
        "relation_id": "REL_MEM_019",
        "source": "THM_mem-identite-distribuee-pki-zero-trust-pqc",
        "target": "THM_post-quantique-ml-dsa-slh-dsa",
        "type": "projection_temporelle",
        "label": "Convergence sur la transition post-quantique (Ch. 7 §7.3.3 ↔ FIPS 203/204/205)",
        "justification": "L'horizon Quantum-Resistant Cryptography du Mémoire (§7.3.3) rejoint le calendrier PQC FIPS 203/204/205 et le dimensionnement ML-DSA/SLH-DSA du Compendium (Ch. 18).",
    },
    {
        "relation_id": "REL_MEM_020",
        "source": "THM_mem-cybersecurite-offensive-alignement-surete-incarnee",
        "target": "THM_taxonomie-owasp-asi-mcp-maestro",
        "type": "attenuation_risque",
        "label": "Red Teaming agentique (GOAT/PyRIT) et sûreté incarnée face à OWASP ASI01–ASI10",
        "justification": "Le Red Teaming continu et la défense contre les dérives d'alignement du Mémoire (Ch. 5 §5.1 & §5.3) répondent opérationnellement aux vecteurs d'attaque cartographiés par OWASP ASI et MITRE ATLAS dans le Compendium (Ch. 19).",
    },
    {
        "relation_id": "REL_MEM_021",
        "source": "THM_mem-evaluation-lcim-benchmarking-dfgs",
        "target": "THM_banc-evalops-hermetique",
        "type": "tension_arbitrage",
        "label": "Arbitrage audit ex post par DFGs/simulation (Mémoire) ↔ bancs hermétiques EvalOps pass^k",
        "justification": "Le filtrage de journaux DFGs et la simulation (Ch. 6 §6.1 du Mémoire) observent les comportements émergents ex post, en arbitrage complémentaire avec les bancs hermétiques EvalOps E1–E3 et bornes de Wilson du Compendium (Ch. 23).",
    },
    {
        "relation_id": "REL_MEM_022",
        "source": "THM_mem-human-oversight-legal-interoperability-eif",
        "target": "THM_supervision-hitl-hotl-abstention",
        "type": "encadrement_normatif",
        "label": "Ancrage du Human Oversight Model et de la séparation des devoirs dans l'ergonomie HITL/HOTL",
        "justification": "Les principes d'irréductibilité du jugement humain et de Separation of Duties du Mémoire (§5.4) encadrent l'ergonomie anti-complaisance HITL/HOTL et l'abstention sécuritaire du Compendium (Ch. 5).",
    },
    {
        "relation_id": "REL_MEM_023",
        "source": "THM_mem-trajectoires-edge-cloud-diachronique-metiers",
        "target": "THM_trajectoires-adaptatives-dapp",
        "type": "projection_temporelle",
        "label": "Articulation horizons Edge–Cloud & Diachronic Interoperability (Ch. 7) ↔ trajectoire DAPP 2028–2035",
        "justification": "Les perspectives d'interopérabilité diachronique et de continuum Edge–Cloud du Mémoire (§7.3) éclairent les paliers P1–P3 et les signaux de bascule SIG de la trajectoire adaptative DAPP du Compendium (Ch. 31).",
    },
    {
        "relation_id": "REL_MEM_024",
        "source": "THM_mem-socle-tripartite-audit-lcim-ca12",
        "target": "THM_protocole-wyvern-g0-g5",
        "type": "concordance_inter_tomes",
        "label": "Concordance méthodologique porte AQ CA-01..CA-12 (Mémoire) ↔ chaîne probatoire Wyvern G0–G5",
        "justification": "La porte AQ déterministe CA-01 à CA-12 du Mémoire (901 citations, 611 ancrages PRD, recollation aveugle 30/30) et le protocole Wyvern G0–G5 du Compendium partagent la même discipline de traçabilité vérifiable.",
    },
]


def _norm(text: str) -> str:
    """Normalise en minuscules sans accents pour la recherche lexicographique."""
    decomposed = unicodedata.normalize("NFD", text.lower())
    stripped = "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")
    return re.sub(r"\s+", " ", stripped).strip()


def _clean_text(value: Any, *, preserve_en: bool = False) -> str:
    """Nettoie les chaînes éditoriales sans corrompre le code inline ni les termes anglais."""
    s = str(value or "").replace(r"\$", "$").strip()
    s = re.sub(r"\bL([1-9]\d*)-L?([1-9]\d*)\b", r"L\1–L\2", s)
    parts = re.split(r"(`[^`]*`)", s)
    for idx in range(0, len(parts), 2):
        part = parts[idx]
        part = part.replace("<->", "↔").replace("->", "→")
        if not preserve_en:
            part = (
                part.replace("Systems of Agency", "Systèmes d'agentivité")
                .replace("System of Agency", "Système d'agentivité")
                .replace("systems of agency", "systèmes d'agentivité")
            )
        parts[idx] = part
    return "".join(parts)


def _flatten_all_sections(
    struct_data: dict[str, Any],
    comp_lines: list[str],
    mem_lines: list[str],
    comp_manifest_units: dict[str, dict[str, Any]],
    mem_manifest_units: dict[str, dict[str, Any]],
) -> tuple[
    list[dict[str, Any]],
    list[dict[str, Any]],
    dict[str, dict[str, Any]],
    dict[str, dict[str, Any]],
    dict[str, dict[str, Any]],
]:
    """Extrait les sous-sections indexables, les 55 unités (42 Compendium + 13 Mémoire) et les index structurels."""
    comp_sections: list[dict[str, Any]] = []
    mem_sections: list[dict[str, Any]] = []
    unit_meta_by_cid: dict[str, dict[str, Any]] = {}
    struct_by_uid: dict[str, dict[str, Any]] = {}
    part_h1_by_part_id: dict[str, dict[str, Any]] = {}

    # Pour mem-00-liminaire qui s'étale sur 6 titres H1 consécutifs dans M-LIM, on agrège sa plage complète.
    mem_lim_nodes: list[dict[str, Any]] = []

    def resolve_source_file(cid: str, ouvrage: str, node: dict[str, Any]) -> str:
        if node.get("source_file"):
            return str(node["source_file"])
        if ouvrage == "memoire":
            mu = mem_manifest_units.get(cid, {})
            if mu.get("file"):
                return f"Sources/Memoire/atelier/{mu['file']}"
            return ""
        cu = comp_manifest_units.get(cid, {})
        if cu.get("file"):
            return f"Sources/Compendium/ouvrage/{cu['file']}"
        return ""

    def walk(
        node: dict[str, Any],
        part_id: str,
        ouvrage: str,
        md_file: str,
        pdf_file: str,
        lines_buf: list[str],
        current_unit_cid: str | None,
        current_unit_title: str,
    ) -> None:
        struct_by_uid[node["unit_id"]] = node
        cid = node.get("compendium_unit_id") or current_unit_cid
        kind = node.get("kind", "")
        title = node.get("title", "")
        level = int(node.get("level", 1))

        if level == 1 and kind in ("part", "liminaire", "annex", "chapter", "references") and part_id not in part_h1_by_part_id:
            part_h1_by_part_id[part_id] = node

        if ouvrage == "compendium":
            if node.get("compendium_unit_id") and ((level == 1 and cid == "00-liminaire") or level == 2):
                current_unit_title = title
                if cid not in unit_meta_by_cid:
                    unit_meta_by_cid[cid] = {
                        "ouvrage": "compendium",
                        "compendium_unit_id": cid,
                        "unit_key": cid,
                        "unit_id": node["unit_id"],
                        "part_id": part_id,
                        "section_id": part_id,
                        "file": md_file,
                        "pdf_file": pdf_file,
                        "source_file": resolve_source_file(cid, "compendium", node),
                        "part_title": node.get("part_title") or current_unit_title,
                        "chapter_title": title,
                        "line_start": int(node["line_start"]),
                        "line_end": int(node["line_end"]),
                        "pdf_page_start": node.get("pdf_page_start"),
                        "pdf_page_end": node.get("pdf_page_end"),
                        "reading_minutes": int(node.get("reading_minutes") or max(1, round(int(node.get("word_count", 0)) / 220))),
                        "guiding_question": node.get("guiding_question"),
                        "excerpt": node.get("excerpt", ""),
                        "identifiers": list(node.get("identifiers") or []),
                        "word_count": int(node.get("word_count", 0)),
                    }
        else:
            # Mémoire : 13 unités (mem-00-liminaire agrégé, mem-ch01..07 H1, mem-08-bibliographie H1, mem-annexe-a..d H2)
            if cid == "mem-00-liminaire" and level == 1:
                mem_lim_nodes.append(node)
                current_unit_title = "Liminaire — Fiche signalétique, résumés, avant-propos, liste des figures et sigles"
            elif node.get("compendium_unit_id") and (
                (level == 1 and kind in ("chapter", "references"))
                or (level == 2 and kind == "annex")
            ):
                current_unit_title = title
                if cid not in unit_meta_by_cid:
                    unit_meta_by_cid[cid] = {
                        "ouvrage": "memoire",
                        "compendium_unit_id": cid,
                        "unit_key": cid,
                        "unit_id": node["unit_id"],
                        "part_id": part_id,
                        "section_id": part_id,
                        "file": md_file,
                        "pdf_file": pdf_file,
                        "source_file": resolve_source_file(cid, "memoire", node),
                        "part_title": node.get("part_title") or current_unit_title,
                        "chapter_title": title,
                        "line_start": int(node["line_start"]),
                        "line_end": int(node["line_end"]),
                        "pdf_page_start": node.get("pdf_page_start"),
                        "pdf_page_end": node.get("pdf_page_end"),
                        "reading_minutes": int(node.get("reading_minutes") or max(1, round(int(node.get("word_count", 0)) / 220))),
                        "guiding_question": node.get("guiding_question") or MEMOIRE_UNIT_GUIDING_QUESTIONS.get(cid),
                        "excerpt": node.get("excerpt", ""),
                        "identifiers": list(node.get("identifiers") or []),
                        "word_count": int(node.get("word_count", 0)),
                    }

        children = node.get("children") or []
        skip_kinds = ("toc", "references", "part") if ouvrage == "compendium" else ("toc", "part")
        if cid and kind not in skip_kinds:
            l_start = int(node["line_start"])
            l_end = int(node["line_end"])
            is_leaf_or_h3 = (level >= 3) or (not children) or (ouvrage == "memoire" and cid == "mem-08-bibliographie" and level == 2)
            if is_leaf_or_h3 and l_end >= l_start:
                body = "\n".join(lines_buf[l_start - 1 : min(l_end, len(lines_buf))])
                sec_entry = {
                    "ouvrage": ouvrage,
                    "part_id": part_id,
                    "section_id": part_id,
                    "compendium_unit_id": cid,
                    "unit_key": cid,
                    "unit_id": node["unit_id"],
                    "file": md_file,
                    "pdf_file": pdf_file,
                    "source_file": resolve_source_file(cid, ouvrage, node),
                    "chapter": current_unit_title or title,
                    "section": title,
                    "level": level,
                    "line_start": l_start,
                    "line_end": l_end,
                    "pdf_page_start": node.get("pdf_page_start"),
                    "pdf_page_end": node.get("pdf_page_end"),
                    "reading_minutes": int(node.get("reading_minutes") or max(1, round(int(node.get("word_count", 0)) / 220))),
                    "excerpt": node.get("excerpt", ""),
                    "identifiers": set(node.get("identifiers") or []),
                    "norm_title": _norm(title),
                    "norm_body": _norm(body),
                }
                if ouvrage == "compendium":
                    comp_sections.append(sec_entry)
                else:
                    mem_sections.append(sec_entry)

        for ch in children:
            walk(ch, part_id, ouvrage, md_file, pdf_file, lines_buf, cid, current_unit_title)

    for sec_obj in struct_data["files"]:
        part_id = sec_obj.get("section_id") or sec_obj["tome_id"]
        ouvrage = sec_obj.get("ouvrage") or ("memoire" if part_id in MEMOIRE_SECTION_SET else "compendium")
        md_file = sec_obj.get("file") or ("Compendium/Memoire.md" if ouvrage == "memoire" else "Compendium/Compendium.md")
        pdf_file = sec_obj.get("pdf_file") or ("Compendium/Memoire.pdf" if ouvrage == "memoire" else "Compendium/Compendium.pdf")
        lines_buf = mem_lines if ouvrage == "memoire" else comp_lines
        if part_id == "R":
            for root_node in sec_obj["tree"]:
                struct_by_uid[root_node["unit_id"]] = root_node
            continue
        for root_node in sec_obj["tree"]:
            walk(
                root_node,
                part_id,
                ouvrage,
                md_file,
                pdf_file,
                lines_buf,
                root_node.get("compendium_unit_id"),
                root_node.get("title", ""),
            )

    if mem_lim_nodes:
        first_lim = mem_lim_nodes[0]
        last_lim = mem_lim_nodes[-1]
        resume_node = next((n for n in mem_lim_nodes if "résumé" in str(n.get("title", "")).lower()), first_lim)
        lim_words = sum(int(n.get("word_count", 0)) for n in mem_lim_nodes)
        lim_ids: list[str] = []
        seen_id: set[str] = set()
        for n in mem_lim_nodes:
            for ident in n.get("identifiers") or []:
                if ident not in seen_id:
                    seen_id.add(ident)
                    lim_ids.append(ident)
        unit_meta_by_cid["mem-00-liminaire"] = {
            "ouvrage": "memoire",
            "compendium_unit_id": "mem-00-liminaire",
            "unit_key": "mem-00-liminaire",
            "unit_id": first_lim["unit_id"],
            "part_id": "M-LIM",
            "section_id": "M-LIM",
            "file": "Compendium/Memoire.md",
            "pdf_file": "Compendium/Memoire.pdf",
            "source_file": resolve_source_file("mem-00-liminaire", "memoire", first_lim),
            "part_title": "Liminaire — Fiche signalétique, résumés, avant-propos, liste des figures et sigles",
            "chapter_title": "Liminaire — Fiche signalétique, résumés, avant-propos, liste des figures et sigles",
            "line_start": int(first_lim["line_start"]),
            "line_end": int(last_lim["line_end"]),
            "pdf_page_start": first_lim.get("pdf_page_start"),
            "pdf_page_end": last_lim.get("pdf_page_end"),
            "reading_minutes": max(1, round(lim_words / 220)),
            "guiding_question": MEMOIRE_UNIT_GUIDING_QUESTIONS["mem-00-liminaire"],
            "excerpt": resume_node.get("excerpt") or first_lim.get("excerpt", ""),
            "identifiers": lim_ids,
            "word_count": lim_words,
        }

    return comp_sections, mem_sections, unit_meta_by_cid, struct_by_uid, part_h1_by_part_id


def _extract_theme_signals(
    theme: dict[str, Any],
    matched_glossary: list[dict[str, Any]],
) -> tuple[list[str], list[str], set[str]]:
    """Extrait les mots-clés pondérés (forts vs généraux) et identifiants d'un thème."""
    strong_phrases: list[str] = []
    for tag in theme.get("tags") or []:
        nt = _norm(str(tag).replace("-", " "))
        if len(nt) >= 4 and nt not in FRENCH_STOPWORDS:
            strong_phrases.append(nt)
    slug_phrase = _norm(str(theme.get("canonical_slug", "")).replace("-", " "))
    if len(slug_phrase) >= 5:
        strong_phrases.append(slug_phrase)
    for g in matched_glossary:
        if g.get("fr"):
            strong_phrases.append(_norm(g["fr"]))
        if g.get("en"):
            strong_phrases.append(_norm(g["en"]))
    if theme["node_id"] == "THM_systems-of-agency":
        strong_phrases.extend(["agentivite des systemes", "system agency", "systemes d'agentivite"])

    raw_text = f"{theme.get('title', '')} {theme.get('summary', '')[:220]} {slug_phrase}"
    tokens: list[str] = []
    seen_tok: set[str] = set()
    for tok in re.findall(r"[a-z0-9]{4,}", _norm(raw_text)):
        if tok not in FRENCH_STOPWORDS and tok not in seen_tok:
            seen_tok.add(tok)
            tokens.append(tok)

    id_set = {str(x).strip() for x in (theme.get("identifiers") or []) if len(str(x).strip()) >= 2}
    return list(dict.fromkeys(strong_phrases)), tokens, id_set


def _score_section_for_theme(
    sec: dict[str, Any],
    strong_phrases: list[str],
    tokens: list[str],
    id_set: set[str],
) -> float:
    """Calcule un score de pertinence vérifiable entre un thème et une section Markdown."""
    score = 0.0
    ntitle = sec["norm_title"]
    nbody = sec["norm_body"]

    for phr in strong_phrases:
        if phr in ntitle:
            score += 6.0
        elif phr in nbody:
            score += 3.0

    for tok in tokens:
        if tok in ntitle:
            score += 2.5
        elif tok in nbody:
            score += 1.0

    sec_ids = sec["identifiers"]
    for ident in id_set:
        if ident in sec_ids:
            score += 3.5

    return score


def _extract_memoire_cross_signals(
    theme: dict[str, Any],
    matched_glossary: list[dict[str, Any]],
) -> tuple[list[str], list[str], set[str]]:
    """Extrait des signaux techniques spécifiques pour croiser un thème Compendium vers le Mémoire."""
    phrases: list[str] = []
    for tag in theme.get("tags") or []:
        nt = re.sub(r"[-–—/]+", " ", _norm(str(tag))).strip()
        nt = re.sub(r"\s+", " ", nt)
        if len(nt) >= 3 and nt not in MEMOIRE_CROSS_STOPWORDS:
            if len(nt) >= 5 or nt in KNOWN_SHORT_TECH_ACRONYMS or " " in nt:
                phrases.append(nt)
    for g in matched_glossary:
        for fld in ("fr", "en"):
            gv = re.sub(r"[-–—/]+", " ", _norm(str(g.get(fld) or ""))).strip()
            gv = re.sub(r"\s+", " ", gv)
            if len(gv) >= 5 and gv not in MEMOIRE_CROSS_STOPWORDS:
                phrases.append(gv)

    # Extraire les tokens discriminants (mots >= 5 car. hors stopwords transversaux + acronymes techniques >= 3 car.)
    title_slug_blob = re.sub(
        r"[-–—/]+",
        " ",
        _norm(f"{theme.get('title', '')} {str(theme.get('canonical_slug', '')).replace('-', ' ')}"),
    )
    summary_blob = re.sub(r"[-–—/]+", " ", _norm(str(theme.get("summary", ""))[:260]))
    full_blob = f"{title_slug_blob} {summary_blob}"
    tokens: list[str] = []
    seen: set[str] = set()
    for tok in re.findall(r"[a-z0-9]+", full_blob):
        if tok in seen or tok in MEMOIRE_CROSS_STOPWORDS:
            continue
        if tok.isdigit():
            continue
        if len(tok) >= 5 or tok in KNOWN_SHORT_TECH_ACRONYMS:
            seen.add(tok)
            tokens.append(tok)
            # Promouvoir les termes techniques majeurs présents dans le titre/slug comme signaux forts
            if tok in KNOWN_SHORT_TECH_ACRONYMS and tok in title_slug_blob:
                phrases.append(tok)

    for multi in ("post quantique", "zero trust", "red teaming", "case handling", "human oversight", "isa 95", "opc ua"):
        if multi in full_blob and multi not in phrases:
            phrases.append(multi)

    id_set = {str(x).strip() for x in (theme.get("identifiers") or []) if len(str(x).strip()) >= 3}
    return list(dict.fromkeys(phrases)), tokens, id_set


def _score_memoire_section_for_compendium_theme(
    sec: dict[str, Any],
    phrases: list[str],
    tokens: list[str],
    id_set: set[str],
) -> float:
    """Calcule un score strict d'ancrage d'un thème Compendium sur une section de ``Compendium/Memoire.md``."""
    ntitle = re.sub(r"\s+", " ", re.sub(r"[-–—/]+", " ", sec["norm_title"])).strip()
    nbody = re.sub(r"\s+", " ", re.sub(r"[-–—/]+", " ", sec["norm_body"])).strip()
    title_words = set(re.findall(r"[a-z0-9]+", ntitle))
    body_words = set(re.findall(r"[a-z0-9]+", nbody))

    score = 0.0
    strong_hits = 0
    title_hits = 0

    for phr in phrases:
        if " " in phr:
            if phr in ntitle:
                score += 10.0
                strong_hits += 1
                title_hits += 1
            elif phr in nbody:
                score += 5.5
                strong_hits += 1
        else:
            if phr in title_words:
                score += 8.5
                strong_hits += 1
                title_hits += 1
            elif phr in body_words:
                score += 4.5
                strong_hits += 1

    for tok in tokens:
        if tok in title_words:
            score += 4.5
            title_hits += 1
        elif tok in body_words:
            score += 1.5

    sec_ids = sec["identifiers"]
    for ident in id_set:
        if ident in sec_ids:
            score += 5.0
            strong_hits += 1

    # Exiger au moins un signal fort OU au moins deux tokens spécifiques dans le titre
    if strong_hits == 0 and title_hits < 2:
        return 0.0
    if sec["compendium_unit_id"] in ("mem-00-liminaire", "mem-08-bibliographie"):
        score *= 0.3
    return score


def _enrich_system_agency(node: dict[str, Any]) -> None:
    """Intègre explicitement « Agentivité des systèmes (system agency) » dans D01 / SUB_D01_01 / FAM_D01_01_01 / THM_systems-of-agency."""
    nid = node["node_id"]
    if nid == "DOM_D01":
        if "agentivité des systèmes" not in node["summary"].lower():
            node["summary"] = (
                "Passage de l'automatisation déterministe (L0) et des copilotes passifs à "
                "l'automatisation agentique au sein des écosystèmes d'entreprise (strate SoA subordonnée aux SoR, SoE et OT) "
                "et maîtrise de l'agentivité des systèmes (system agency), loi de fiabilité de Lusser, "
                "cascades inter-systèmes, constance multi-essais pass^k par rapport à pass@1, "
                "économie de l'interopérabilité de Coase et quadruple dette agentique."
            )
        for t in ("agentivite-des-systemes", "system-agency"):
            if t not in node["tags"]:
                node["tags"].append(t)
    elif nid == "SUB_D01_01":
        node["summary"] = (
            "Sous-domaine de D01 consacré à l'agentivité des systèmes (system agency), "
            "au passage de l'automatisation déterministe (L0) vers l'automatisation agentique en boucle fermée "
            "et à l'architecture SoR–SoE–SoA des écosystèmes d'entreprise."
        )
        for t in ("agentivite-des-systemes", "system-agency"):
            if t not in node["tags"]:
                node["tags"].append(t)
    elif nid == "FAM_D01_01_01":
        node["summary"] = (
            "Famille thématique regroupant les fondements de l'agentivité des systèmes "
            "(system agency), de l'automatisation agentique (strate d'action SoA) et du raccordement borné "
            "aux systèmes d'entreprise en production."
        )
        for t in ("agentivite-des-systemes", "system-agency"):
            if t not in node["tags"]:
                node["tags"].append(t)
    elif nid == "THM_systems-of-agency":
        node["title"] = (
            "Agentivité des systèmes (system agency) et constat empirique de fin 2026 : "
            "automatisation agentique bornée au sein des écosystèmes d'entreprise"
        )
        node["summary"] = (
            "Fondement conceptuel de l'agentivité des systèmes (system agency) : degré mesurable et borné "
            "d'initiative conféré à l'automatisation agentique (strate SoA) en aval de l'automatisation "
            "déterministe (L0) et en amont des systèmes d'enregistrement (SoR : ERP, SIRH, SCM), "
            "d'engagement (SoE : CRM, ITSM) et industriels (OT). Analyse empirique fin 2026 : "
            "écart entre usage exploratoire et exploitation maîtrisée (> 40 % d'annulations d'ici 2027 "
            "selon Gartner, 95 % des pilotes sans ROI chiffré selon MIT NANDA, trajectoire énergétique AIE "
            "415 → 945 TWh) et réduction N×M vers N+M contrats d'interopérabilité gouvernés."
        )
        for t in ("agentivite-des-systemes", "system-agency"):
            if t not in node["tags"]:
                node["tags"].append(t)


def _make_occurrence(sec: dict[str, Any], *, is_primary: bool) -> dict[str, Any]:
    """Construit une fiche d'occurrence vérifiée (Compendium ou Mémoire)."""
    pid = sec["part_id"]
    ucid = sec["compendium_unit_id"]
    ouvrage = sec["ouvrage"]
    occ: dict[str, Any] = {
        "ouvrage": ouvrage,
        "part_id": pid,
        "section_id": pid,
        "tome_id": pid,
        "compendium_unit_id": ucid,
        "unit_key": ucid,
        "unit_id": sec["unit_id"],
        "file": sec["file"],
        "pdf_file": sec["pdf_file"],
        "source_file": sec["source_file"],
        "chapter": sec["chapter"],
        "section": sec["section"],
        "line_start": sec["line_start"],
        "line_end": sec["line_end"],
        "pdf_page": sec.get("pdf_page_start"),
        "pdf_page_start": sec.get("pdf_page_start"),
        "pdf_page_end": sec.get("pdf_page_end"),
        "reading_minutes": sec.get("reading_minutes", 1),
        "excerpt": sec.get("excerpt", ""),
        "is_primary": is_primary,
        "role_in_unit": es.SECTION_DEFAULT_ROLES.get(pid, "synthese"),
    }
    return occ


def build_synthese_payload(repo_root: Path) -> dict[str, Any]:
    """Construit le graphe unifié ``synthese-transversale.json`` (Compendium + Mémoire)."""
    ouv = repo_root / "Sources" / "Compendium" / "ouvrage"
    mem_atelier = repo_root / "Sources" / "Memoire" / "atelier"
    donnees = repo_root / "Sources" / "Cartographie" / "donnees"

    mm = json.loads((ouv / "registre" / "mindmap-complet.json").read_text(encoding="utf-8"))
    comp_manifest = json.loads((ouv / "specs" / "manifest.json").read_text(encoding="utf-8"))
    mem_manifest = json.loads((mem_atelier / "specs" / "manifest.json").read_text(encoding="utf-8"))
    gloss = json.loads((ouv / "registre" / "glossaire-termes.json").read_text(encoding="utf-8"))
    schema_carto = json.loads((donnees / "schema-cartographie.json").read_text(encoding="utf-8"))
    struct_data = json.loads((donnees / "structure-integrale.json").read_text(encoding="utf-8"))
    comp_inv = json.loads((donnees / "inventaire-139-schemas-compendium.json").read_text(encoding="utf-8"))
    mem_inv = json.loads((donnees / "inventaire-30-figures-memoire.json").read_text(encoding="utf-8"))
    pivots = json.loads((donnees / "pivots-concordance.json").read_text(encoding="utf-8"))

    comp_lines = (repo_root / "Compendium" / "Compendium.md").read_text(encoding="utf-8").splitlines()
    mem_lines = (repo_root / "Compendium" / "Memoire.md").read_text(encoding="utf-8").splitlines()

    comp_manifest_units = {u["id"]: u for u in comp_manifest["units"]}
    mem_manifest_units: dict[str, dict[str, Any]] = {}
    for mu in mem_manifest["units"]:
        ukey = es.MEMOIRE_MANIFEST_ID_TO_UNIT_KEY.get(mu["unit_id"], f"mem-{mu['unit_id']}")
        mem_manifest_units[ukey] = mu

    comp_sections, mem_sections, unit_meta_by_cid, struct_by_uid, part_h1_by_part_id = _flatten_all_sections(
        struct_data,
        comp_lines,
        mem_lines,
        comp_manifest_units,
        mem_manifest_units,
    )

    comp_unit_ids = [u["id"] for u in comp_manifest["units"]]
    all_unit_order = comp_unit_ids + MEMOIRE_UNIT_ORDER
    unit_rank = {u: idx for idx, u in enumerate(all_unit_order)}

    missing_units = [u for u in all_unit_order if u not in unit_meta_by_cid]
    if len(unit_meta_by_cid) != 55 or missing_units:
        raise ValueError(
            f"55 unités attendues dans structure-integrale.json, trouvées {len(unit_meta_by_cid)} (manquantes : {missing_units})"
        )

    sections_by_unit: dict[str, list[dict[str, Any]]] = {}
    for sec in comp_sections + mem_sections:
        sections_by_unit.setdefault(sec["compendium_unit_id"], []).append(sec)

    mem_section_by_uid: dict[str, dict[str, Any]] = {sec["unit_id"]: sec for sec in mem_sections}

    # Index schémas Compendium (140) et figures Mémoire (30)
    schemas_by_slug: dict[str, list[str]] = {}
    schemas_by_unit: dict[str, list[str]] = {}
    for fig in comp_inv["figures"]:
        sid = fig["schema_id"]
        schemas_by_unit.setdefault(fig["unit"], []).append(sid)
        for slug in fig.get("themes_vulgarized") or []:
            schemas_by_slug.setdefault(slug, []).append(sid)

    mem_figures_by_unit: dict[str, list[str]] = {}
    mem_figure_ids_all: set[str] = set()
    for mfig in mem_inv["figures"]:
        fid = mfig["schema_id"]
        mem_figure_ids_all.add(fid)
        mem_figures_by_unit.setdefault(mfig["unit"], []).append(fid)

    # Glossaires Compendium (79) et Mémoire (335)
    terms_all: list[dict[str, Any]] = gloss["terms"]
    terms_by_owner: dict[str, list[dict[str, Any]]] = {}
    for t in terms_all:
        terms_by_owner.setdefault(t.get("chapitre_proprietaire", ""), []).append(t)

    mem_gloss_terms: list[dict[str, Any]] = (pivots.get("glossaire_pivot") or {}).get("glossaire_memoire") or []
    mem_terms_by_unit: dict[str, list[dict[str, Any]]] = {}
    for mg in mem_gloss_terms:
        owner = mg.get("chapitre_proprietaire") or ""
        if owner:
            mem_terms_by_unit.setdefault(owner, []).append(mg)

    # Reconstruire NODE_ROOT + les 380 nœuds Compendium + les 12 thèmes dédiés Mémoire (392 nœuds)
    cm_pivots = pivots["collection_metrics"]
    pdf_pages = int(cm_pivots["compendium_pdf_pages"])
    combined_pdf_pages = int(cm_pivots.get("combined_pdf_pages") or (pdf_pages + int(cm_pivots.get("memoire_pdf_pages", 147))))
    combined_units_cnt = len(all_unit_order)
    combined_schemas_cnt = len(comp_inv["figures"]) + len(mem_inv["figures"])
    doms_cnt = len(mm["domains"])
    chaps_cnt = len(mm["subdomains"])
    fams_cnt = len(mm["families"])
    comp_themes_cnt = len(mm["themes"])
    total_themes_cnt = comp_themes_cnt + len(MEMOIRE_DEDICATED_THEMES_SPEC)
    total_rels_cnt = len(mm["relations"]) + len(MEMOIRE_BRIDGE_RELATIONS_SPEC)
    combined_gloss_cnt = len(terms_all) + len(mem_gloss_terms)
    lplus_cnt = cm_pivots.get("sources_l_plus", 135)
    jalons_cnt = len(pivots.get("timeline") or []) or 85

    domain_node_ids = [d["node_id"] for d in mm["domains"]]
    root_node: dict[str, Any] = {
        "node_id": "NODE_ROOT",
        "canonical_slug": "corpus-agentique-racine",
        "parent_id": None,
        "children_ids": domain_node_ids,
        "depth": 0,
        "node_kind": "root",
        "domain_id": None,
        "subdomain": None,
        "family": None,
        "ouvrage_origin": "compendium",
        "ouvrages_present": ["compendium", "memoire"],
        "title": (
            f"Compendium & Mémoire professionnel — Interopérabilité et Automatisation Agentique "
            f"({combined_pdf_pages} pages · {combined_units_cnt} unités · {combined_schemas_cnt} schémas & figures)"
        ),
        "summary": (
            f"Cartographie unifiée du traité « Interopérabilité et Automatisation Agentique au sein des écosystèmes d'entreprise » "
            f"(Compendium, {pdf_pages} p., 42 unités, 140 schémas) et du Mémoire professionnel "
            f"(« Orchestration formelle et interopérabilité multidimensionnelle des systèmes multi-agents autonomes », "
            f"{cm_pivots.get('memoire_pdf_pages', 147)} p., 13 unités, 30 figures) : {doms_cnt} domaines (D01–D12), "
            f"{chaps_cnt} sous-domaines, {fams_cnt} familles, {total_themes_cnt} thèmes ({comp_themes_cnt} Compendium + 12 Mémoire), "
            f"{total_rels_cnt} interrelations systémiques, {combined_gloss_cnt} vedettes du glossaire (79 Compendium + 335 Mémoire), "
            f"{lplus_cnt} sources L+, {jalons_cnt} jalons chronologiques, homologation Wyvern G0–G5 et porte AQ CA-01..CA-12."
        ),
        "autonomy_levels": ["L0", "L1", "L2", "L3", "L4"],
        "roles": ["AE", "AS", "RSSI", "Juridique", "SRE", "Direction"],
        "horizons": ["2023-2035"],
        "horizon": "2023-2035",
        "tags": [
            "compendium-integral", "memoire-professionnel", "interoperabilite",
            "automatisation-agentique", "ecosystemes-entreprise", "80/20", "DAPP",
            "Wyvern", "agentivite-des-systemes", "soundness", "seven-layer",
        ],
        "identifiers": ["CRE-IA-2026-01", "PRR-75", "C01–C40", "DIV-02", "G0–G5", "PC", "SQD1", "SQD2", "SQD3", "CA-01–CA-12"],
        "roles_in_tome": ["synthese", "fondation", "architecture", "etat_de_l_art", "patron", "norme", "gouvernance", "prospective", "executable"],
        "tomes_present": ["R", "T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8"],
        "parts_present": list(PART_ORDER),
        "units_present": list(all_unit_order),
        "owner_chapter": "00-liminaire",
        "compendium_schemas": sorted(f["schema_id"] for f in comp_inv["figures"]),
        "memoire_figures": sorted(mem_figure_ids_all),
        "glossary_terms": [],
        "source_shards": ["mindmap-complet", "structure-integrale", "synthetiseur_graphe"],
        "occurrences": [],
        "chapter_unit_ids": [],
        "occurrence_count": 0,
        "relation_degree": 0,
    }

    domains_list = [dict(d) for d in mm["domains"]]
    subs_list = [dict(s) for s in mm["subdomains"]]
    fams_list = [dict(f) for f in mm["families"]]
    comp_themes_list = [dict(t) for t in mm["themes"]]

    # Préserver intégralement les 380 nœuds du Compendium avec ouvrage_origin="compendium"
    for n in domains_list + subs_list + fams_list + comp_themes_list:
        n["ouvrage_origin"] = "compendium"
        n["ouvrages_present"] = ["compendium"]
        n["memoire_figures"] = []
        if "children_ids" in n and isinstance(n["children_ids"], list):
            n["children_ids"] = list(n["children_ids"])

    fam_by_id: dict[str, dict[str, Any]] = {f["node_id"]: f for f in fams_list}
    sub_owner_chapter: dict[str, str] = {s["node_id"]: s["chapter_id"] for s in subs_list}
    fam_owner_chapter: dict[str, str] = {
        f["node_id"]: sub_owner_chapter[f["parent_id"]] for f in fams_list
    }

    # Construire les 12 thèmes dédiés Mémoire (THM_mem-*, 1 par domaine D01–D12) et les rattacher aux FAM_*
    mem_themes_list: list[dict[str, Any]] = []
    seen_mem_domains: set[str] = set()
    for spec in MEMOIRE_DEDICATED_THEMES_SPEC:
        parent_fam = fam_by_id.get(spec["parent_id"])
        if parent_fam is None:
            raise ValueError(f"Famille parente introuvable pour {spec['node_id']} : {spec['parent_id']}")
        if parent_fam["domain_id"] != spec["domain_id"]:
            raise ValueError(f"Incohérence de domaine sur {spec['node_id']} : {spec['domain_id']} != {parent_fam['domain_id']}")
        seen_mem_domains.add(spec["domain_id"])

        # Rattacher dans parent_fam["children_ids"]
        if spec["node_id"] not in parent_fam["children_ids"]:
            parent_fam["children_ids"].append(spec["node_id"])

        # Vérifier les figures associées
        for fid in spec["figures"]:
            if fid not in mem_figure_ids_all:
                raise ValueError(f"Figure Mémoire introuvable dans inventaire-30-figures-memoire.json : {fid}")

        # Construire les occurrences vérifiées dans Compendium/Memoire.md
        occs_mem: list[dict[str, Any]] = []
        prim_uid = spec["primary_struct_uid"]
        if prim_uid not in mem_section_by_uid:
            raise ValueError(f"Unité structurelle primaire Mémoire introuvable : {prim_uid}")
        occs_mem.append(_make_occurrence(mem_section_by_uid[prim_uid], is_primary=True))
        for suid in spec["secondary_struct_uids"]:
            if suid not in mem_section_by_uid:
                raise ValueError(f"Unité structurelle secondaire Mémoire introuvable : {suid}")
            occs_mem.append(_make_occurrence(mem_section_by_uid[suid], is_primary=False))

        occs_mem.sort(key=lambda o: (0 if o["is_primary"] else 1, PART_RANK.get(o["part_id"], 99), o["line_start"]))
        parts_pres = sorted({o["part_id"] for o in occs_mem}, key=lambda p: PART_RANK.get(p, 99))
        units_pres = sorted({o["compendium_unit_id"] for o in occs_mem}, key=lambda u: unit_rank.get(u, 999))
        roles_in_tome = sorted({o["role_in_unit"] for o in occs_mem})

        # Associer quelques vedettes clés du glossaire Mémoire présentes dans le titre/résumé/tags
        m_blob = _norm(f"{spec['title']} {spec['summary']} {' '.join(spec['tags'])}")
        matched_mem_gloss: list[str] = []
        for mg in mem_terms_by_unit.get(spec["owner_chapter"], []):
            sig = str(mg.get("fr") or mg.get("sigle") or "").strip()
            if len(sig) >= 3 and _norm(sig) in m_blob:
                exp = str(mg.get("en") or mg.get("expansion_en") or mg.get("expansion_fr") or "").strip()
                lbl = f"{sig} ({exp})" if exp and _norm(exp) != _norm(sig) else sig
                if lbl not in matched_mem_gloss:
                    matched_mem_gloss.append(lbl)
            if len(matched_mem_gloss) >= 6:
                break

        mem_theme: dict[str, Any] = {
            "node_id": spec["node_id"],
            "canonical_slug": spec["canonical_slug"],
            "parent_id": spec["parent_id"],
            "children_ids": [],
            "depth": 4,
            "node_kind": "theme",
            "domain_id": spec["domain_id"],
            "subdomain": parent_fam.get("subdomain"),
            "family": parent_fam.get("family") or parent_fam.get("title"),
            "ouvrage_origin": "memoire",
            "ouvrages_present": ["memoire"],
            "title": _clean_text(spec["title"]),
            "summary": _clean_text(spec["summary"]),
            "autonomy_levels": list(spec["autonomy_levels"]),
            "roles": list(spec["roles"]),
            "horizons": list(spec["horizons"]),
            "horizon": spec["horizon"],
            "tags": list(spec["tags"]),
            "identifiers": list(spec["identifiers"]),
            "roles_in_tome": roles_in_tome,
            "tomes_present": [],
            "parts_present": parts_pres,
            "units_present": units_pres,
            "owner_chapter": spec["owner_chapter"],
            "compendium_schemas": [],
            "memoire_figures": sorted(spec["figures"]),
            "glossary_terms": matched_mem_gloss,
            "chapter_unit_ids": sorted({o["unit_id"] for o in occs_mem}),
            "source_shards": ["memoire-professionnel", "structure-integrale"],
            "occurrences": occs_mem,
            "occurrence_count": len(occs_mem),
            "relation_degree": 0,
        }
        mem_themes_list.append(mem_theme)

    if len(mem_themes_list) != 12 or len(seen_mem_domains) != 12:
        raise ValueError(f"12 thèmes Mémoire couvrant D01–D12 attendus, obtenus {len(mem_themes_list)} ({len(seen_mem_domains)} domaines)")

    themes_list = comp_themes_list + mem_themes_list
    all_nodes: list[dict[str, Any]] = [root_node] + domains_list + subs_list + fams_list + themes_list
    if len(all_nodes) != 392:
        raise ValueError(f"392 nœuds exacts attendus, obtenus {len(all_nodes)}")

    node_by_id: dict[str, dict[str, Any]] = {n["node_id"]: n for n in all_nodes}

    # Vérifier les 616 relations Compendium + 24 relations passerelles Mémoire (640 total)
    valid_rel_types = {rt["type_id"] for rt in schema_carto.get("relation_types", [])}
    deg_counter: Counter[str] = Counter()
    for rel in mm["relations"]:
        src, tgt = rel["source"], rel["target"]
        if src not in node_by_id or tgt not in node_by_id or src == tgt:
            raise ValueError(f"Arête invalide dans mindmap-complet.json : {rel}")
        deg_counter[src] += 1
        deg_counter[tgt] += 1

    seen_rel_ids: set[str] = {r["relation_id"] for r in mm["relations"] if r.get("relation_id")}
    mem_rel_types_used: set[str] = set()
    for mrel in MEMOIRE_BRIDGE_RELATIONS_SPEC:
        rid = mrel["relation_id"]
        src, tgt, rtype = mrel["source"], mrel["target"], mrel["type"]
        if rid in seen_rel_ids:
            raise ValueError(f"ID de relation dupliqué : {rid}")
        seen_rel_ids.add(rid)
        if src not in node_by_id or tgt not in node_by_id or src == tgt:
            raise ValueError(f"Relation Mémoire invalide : {mrel}")
        if valid_rel_types and rtype not in valid_rel_types:
            raise ValueError(f"Type de relation Mémoire inconnu '{rtype}' : {mrel}")
        if not str(mrel.get("justification", "")).strip():
            raise ValueError(f"Justification vide sur {rid}")
        mem_rel_types_used.add(rtype)
        deg_counter[src] += 1
        deg_counter[tgt] += 1

    if len(MEMOIRE_BRIDGE_RELATIONS_SPEC) != 24 or len(mem_rel_types_used) != 8:
        raise ValueError(
            f"24 relations Mémoire couvrant les 8 types attendues, obtenues {len(MEMOIRE_BRIDGE_RELATIONS_SPEC)} ({len(mem_rel_types_used)} types)"
        )

    # Nettoyer les chaînes éditoriales des nœuds Compendium et enrichir D01 / Agentivité des systèmes
    for n in all_nodes:
        if n["node_id"] != "NODE_ROOT" and n.get("ouvrage_origin") == "compendium":
            n["title"] = _clean_text(n["title"])
            n["summary"] = _clean_text(n["summary"])
            n["tags"] = [str(x) for x in (n.get("tags") or [])]
            n["identifiers"] = [str(x) for x in (n.get("identifiers") or [])]
            n["tomes_present"] = list(n.get("tomes_present") or [])
        _enrich_system_agency(n)
        n["relation_degree"] = deg_counter.get(n["node_id"], 0)

    # Enregistrer d'abord la couverture des 12 thèmes Mémoire dans unit_to_themes
    unit_to_themes: dict[str, list[str]] = {u: [] for u in all_unit_order}
    for mth in mem_themes_list:
        slug = mth["canonical_slug"]
        for occ in mth["occurrences"]:
            ucid = occ["compendium_unit_id"]
            unit_to_themes.setdefault(ucid, [])
            if slug not in unit_to_themes[ucid]:
                unit_to_themes[ucid].append(slug)

    # Extraire pour chaque thème Compendium :
    # (a) ses occurrences vérifiées dans Compendium/Compendium.md (100 % préservées + ouvrage="compendium")
    # (b) des occurrences transversales vérifiées dans Compendium/Memoire.md (is_primary=False, ouvrage="memoire")
    enriched_comp_themes_count = 0
    for th in comp_themes_list:
        tid = th["node_id"]
        slug = th["canonical_slug"]
        owner_ch = fam_owner_chapter[th["parent_id"]]
        th["owner_chapter"] = owner_ch

        cand_terms = terms_by_owner.get(owner_ch, [])
        th_norm_blob = _norm(f"{th['title']} {th['summary']} {' '.join(th['tags'])} {slug}")
        matched_gloss: list[dict[str, Any]] = []
        for gt in cand_terms:
            fr_n = _norm(gt["fr"])
            en_n = _norm(gt["en"])
            if fr_n in th_norm_blob or en_n in th_norm_blob or (
                tid == "THM_systems-of-agency" and "agentivite" in fr_n
            ):
                matched_gloss.append(gt)

        strong_phrases, tokens, id_set = _extract_theme_signals(th, matched_gloss)

        # 1. Ancrage obligatoire dans owner_ch (Compendium/Compendium.md)
        owner_secs = [s for s in sections_by_unit.get(owner_ch, []) if s["ouvrage"] == "compendium"]
        scored_owner = sorted(
            ((_score_section_for_theme(sec, strong_phrases, tokens, id_set), sec) for sec in owner_secs),
            key=lambda x: (-x[0], x[1]["line_start"]),
        )
        chosen_comp_secs: list[dict[str, Any]] = []
        if scored_owner:
            chosen_comp_secs.append(scored_owner[0][1])
            if len(scored_owner) > 1 and scored_owner[1][0] >= 3.0:
                chosen_comp_secs.append(scored_owner[1][1])

        # 2. Meilleures occurrences transversales Compendium
        other_scored: list[tuple[float, dict[str, Any]]] = []
        for sec in comp_sections:
            ucid = sec["compendium_unit_id"]
            if ucid == owner_ch:
                continue
            sc = _score_section_for_theme(sec, strong_phrases, tokens, id_set)
            if ucid == "annexe-a":
                sc *= 0.25
            if sc >= 5.0:
                other_scored.append((sc, sec))
        other_scored.sort(key=lambda x: (-x[0], x[1]["line_start"]))

        seen_units_for_th: set[str] = {s["compendium_unit_id"] for s in chosen_comp_secs}
        for _, sec in other_scored:
            if len(chosen_comp_secs) >= 5:
                break
            ucid = sec["compendium_unit_id"]
            if ucid not in seen_units_for_th:
                chosen_comp_secs.append(sec)
                seen_units_for_th.add(ucid)

        primary_sec_uid = (
            chosen_comp_secs[0]["unit_id"]
            if (chosen_comp_secs and chosen_comp_secs[0]["compendium_unit_id"] == owner_ch)
            else None
        )
        occs: list[dict[str, Any]] = []
        for sec in chosen_comp_secs:
            occs.append(_make_occurrence(sec, is_primary=(sec["unit_id"] == primary_sec_uid)))
            ucid = sec["compendium_unit_id"]
            unit_to_themes.setdefault(ucid, [])
            if slug not in unit_to_themes[ucid]:
                unit_to_themes[ucid].append(slug)

        # 3. Enrichissement transversal vérifié dans Compendium/Memoire.md (is_primary=False, max 2 occurrences)
        mem_phrases, mem_tokens, mem_ids = _extract_memoire_cross_signals(th, matched_gloss)
        mem_scored: list[tuple[float, dict[str, Any]]] = []
        for msec in mem_sections:
            sc_m = _score_memoire_section_for_compendium_theme(msec, mem_phrases, mem_tokens, mem_ids)
            if sc_m >= 8.5:
                mem_scored.append((sc_m, msec))
        mem_scored.sort(key=lambda x: (-x[0], x[1]["line_start"]))

        chosen_mem_units: set[str] = set()
        added_mem_count = 0
        for _, msec in mem_scored:
            if added_mem_count >= 2:
                break
            mucid = msec["compendium_unit_id"]
            if mucid not in chosen_mem_units:
                occs.append(_make_occurrence(msec, is_primary=False))
                chosen_mem_units.add(mucid)
                added_mem_count += 1
                unit_to_themes.setdefault(mucid, [])
                if slug not in unit_to_themes[mucid]:
                    unit_to_themes[mucid].append(slug)

        if added_mem_count > 0:
            enriched_comp_themes_count += 1

        occs.sort(key=lambda o: (0 if o["is_primary"] else 1, PART_RANK.get(o["part_id"], 99), o["line_start"]))

        parts_pres = sorted({o["part_id"] for o in occs}, key=lambda p: PART_RANK.get(p, 99))
        units_pres = sorted({o["compendium_unit_id"] for o in occs}, key=lambda u: unit_rank.get(u, 999))
        ouvrages_pres = sorted(
            {o["ouvrage"] for o in occs} | {"compendium"},
            key=lambda w: 0 if w == "compendium" else 1,
        )
        c_schemas = sorted(set(schemas_by_slug.get(slug, [])))
        g_labels = [f"{g['fr']} ({g['en']})" for g in matched_gloss]

        th["occurrences"] = occs
        th["occurrence_count"] = len(occs)
        th["parts_present"] = parts_pres
        th["units_present"] = units_pres
        th["ouvrages_present"] = ouvrages_pres
        th["compendium_schemas"] = c_schemas
        th["memoire_figures"] = []
        th["glossary_terms"] = g_labels
        th["chapter_unit_ids"] = sorted({o["unit_id"] for o in occs})
        th["source_shards"] = ["mindmap-complet", "structure-integrale"]

    # S'assurer qu'aucune des 55 unités (42 Compendium + 13 Mémoire) n'est orpheline
    for uid in all_unit_order:
        if not unit_to_themes.get(uid):
            fallback_slugs = {
                "00-liminaire": ["systems-of-agency", "partition-hybride-80-20", "concordance-div-02"],
                "annexe-a": ["architecture-reference-6-couches-2-piliers", "noyau-controle-possede-cap"],
                "annexe-b": ["topologies-oo1-oo4-catalogue-ferme", "boucle-fermee-defaillances-mast"],
                "annexe-c": ["concordance-div-02", "discordance-disc-01-a-05"],
                "annexe-d": ["exigences-cre-ia-305", "grille-prr-75-portes-bloquantes"],
                "annexe-e": ["gabarit-typst-edition-4542-pages", "protocole-wyvern-g0-g5"],
                "mem-00-liminaire": ["mem-genese-test-time-compute-economie", "mem-socle-tripartite-audit-lcim-ca12"],
                "mem-08-bibliographie": ["mem-socle-tripartite-audit-lcim-ca12"],
                "mem-annexe-a": ["mem-architecture-hybride-federee-7-couches"],
                "mem-annexe-b": ["mem-modelisation-formelle-bpmn-petri-soundness"],
                "mem-annexe-c": ["mem-modele-4c-interop-api-normes"],
                "mem-annexe-d": ["mem-socle-tripartite-audit-lcim-ca12"],
            }.get(uid, ["systems-of-agency"])
            valid_slugs = [
                sl for sl in fallback_slugs
                if any(t["canonical_slug"] == sl for t in themes_list)
            ] or [themes_list[0]["canonical_slug"]]
            unit_to_themes[uid] = valid_slugs
            target_th = next(t for t in themes_list if t["canonical_slug"] == valid_slugs[0])
            target_secs = sections_by_unit.get(uid, [])
            if target_secs:
                sec = target_secs[0]
                target_th["occurrences"].append(_make_occurrence(sec, is_primary=False))
                target_th["occurrence_count"] = len(target_th["occurrences"])
                if sec["part_id"] not in target_th["parts_present"]:
                    target_th["parts_present"] = sorted(
                        target_th["parts_present"] + [sec["part_id"]],
                        key=lambda p: PART_RANK.get(p, 99),
                    )
                if uid not in target_th["units_present"]:
                    target_th["units_present"] = sorted(
                        target_th["units_present"] + [uid],
                        key=lambda u: unit_rank.get(u, 999),
                    )
                if sec["ouvrage"] not in target_th["ouvrages_present"]:
                    target_th["ouvrages_present"] = sorted(
                        set(target_th["ouvrages_present"]) | {sec["ouvrage"]},
                        key=lambda w: 0 if w == "compendium" else 1,
                    )
                if sec["unit_id"] not in target_th["chapter_unit_ids"]:
                    target_th["chapter_unit_ids"] = sorted(target_th["chapter_unit_ids"] + [sec["unit_id"]])

    # Rattacher la section R (Compendium/README.md — Sommaire des douze parties) aux thèmes phares Compendium par domaine
    readme_path = repo_root / "Compendium" / "README.md"
    readme_sec_for_score: dict[str, Any] | None = None
    readme_summary_uid = "r-u0004"
    if readme_path.is_file():
        r_text = readme_path.read_text(encoding="utf-8")
        r_file_entry = next((f for f in struct_data.get("files", []) if (f.get("section_id") or f.get("tome_id")) == "R"), None)
        if r_file_entry and r_file_entry.get("tree"):
            r_children = r_file_entry["tree"][0].get("children") or []
            for rc in r_children:
                if "sommaire" in str(rc.get("title", "")).lower():
                    readme_summary_uid = rc["unit_id"]
                    break
        readme_sec_for_score = {
            "norm_title": _norm("Interopérabilité et Automatisation Agentique au sein des écosystèmes d'entreprise Compendium Sommaire des douze parties"),
            "norm_body": _norm(r_text),
            "identifiers": set(es.detect_identifiers(r_text)),
        }

    if readme_sec_for_score is not None:
        for dom in domains_list:
            did = dom["domain_id"]
            dom_thms = [t for t in comp_themes_list if t["domain_id"] == did]
            if not dom_thms:
                continue
            scored_r = []
            for t in dom_thms:
                sp, tk, ids = _extract_theme_signals(t, [])
                sc_r = _score_section_for_theme(readme_sec_for_score, sp, tk, ids)
                scored_r.append((sc_r, int(t.get("relation_degree", 0)), t))
            scored_r.sort(key=lambda x: (-x[0], -x[1], x[2]["node_id"]))
            picked_r = [item[2] for item in scored_r[:2] if item[0] >= 4.0] or [scored_r[0][2]]
            for r_th in picked_r:
                if "R" not in r_th["parts_present"]:
                    r_th["parts_present"] = sorted(
                        r_th["parts_present"] + ["R"],
                        key=lambda p: PART_RANK.get(p, 99),
                    )
                if readme_summary_uid not in r_th["chapter_unit_ids"]:
                    r_th["chapter_unit_ids"] = sorted(r_th["chapter_unit_ids"] + [readme_summary_uid])

    # Propager parts_present, units_present, ouvrages_present, compendium_schemas, memoire_figures, glossary_terms, occurrence_count vers FAM, SUB, DOM, ROOT
    def propagate_node(node: dict[str, Any]) -> None:
        if node["node_kind"] == "theme":
            return
        children = [node_by_id[cid] for cid in node.get("children_ids") or [] if cid in node_by_id]
        for ch in children:
            propagate_node(ch)

        parts_acc: set[str] = set()
        units_acc: set[str] = set()
        ouv_acc: set[str] = {node.get("ouvrage_origin", "compendium")}
        sch_acc: set[str] = set()
        mfig_acc: set[str] = set()
        gl_acc: set[str] = set()
        unit_ids_acc: set[str] = set()
        occ_sum = 0
        for ch in children:
            parts_acc.update(ch.get("parts_present") or [])
            units_acc.update(ch.get("units_present") or [])
            ouv_acc.update(ch.get("ouvrages_present") or [])
            sch_acc.update(ch.get("compendium_schemas") or [])
            mfig_acc.update(ch.get("memoire_figures") or [])
            gl_acc.update(ch.get("glossary_terms") or [])
            unit_ids_acc.update(ch.get("chapter_unit_ids") or [])
            occ_sum += int(ch.get("occurrence_count", 0))

        node["parts_present"] = sorted(parts_acc, key=lambda p: PART_RANK.get(p, 99))
        node["units_present"] = sorted(units_acc, key=lambda u: unit_rank.get(u, 999))
        node["ouvrages_present"] = sorted(ouv_acc, key=lambda w: 0 if w == "compendium" else 1)
        node["compendium_schemas"] = sorted(sch_acc)
        node["memoire_figures"] = sorted(mfig_acc)
        node["glossary_terms"] = sorted(gl_acc)
        node["chapter_unit_ids"] = sorted(unit_ids_acc)
        node["occurrence_count"] = occ_sum
        if node["node_kind"] == "family":
            owner_ch = fam_owner_chapter[node["node_id"]]
            node["owner_chapter"] = owner_ch
            prim_counts: Counter[str] = Counter()
            for ch in children:
                if ch.get("ouvrage_origin") != "compendium":
                    continue
                for occ in ch.get("occurrences") or []:
                    if occ.get("is_primary") and occ.get("ouvrage") == "compendium" and occ.get("unit_id"):
                        prim_counts[occ["unit_id"]] += 1
            best_uid = prim_counts.most_common(1)[0][0] if prim_counts else unit_meta_by_cid[owner_ch]["unit_id"]
            st_node = struct_by_uid.get(best_uid) or unit_meta_by_cid.get(owner_ch)
            if st_node:
                node["primary_struct_unit_id"] = st_node["unit_id"]
                node["pdf_page_start"] = st_node.get("pdf_page_start")
                node["pdf_page_end"] = st_node.get("pdf_page_end")
                node["word_count"] = st_node.get("word_count")
                node["reading_minutes"] = st_node.get("reading_minutes")
                node["guiding_question"] = st_node.get("guiding_question")
                node["excerpt"] = st_node.get("excerpt", "")
        elif node["node_kind"] == "subdomain":
            owner_ch = sub_owner_chapter[node["node_id"]]
            node["owner_chapter"] = owner_ch
            um_sub = unit_meta_by_cid.get(owner_ch)
            if um_sub:
                node["primary_struct_unit_id"] = um_sub["unit_id"]
                node["pdf_page_start"] = um_sub.get("pdf_page_start")
                node["pdf_page_end"] = um_sub.get("pdf_page_end")
                node["word_count"] = um_sub.get("word_count")
                node["reading_minutes"] = um_sub.get("reading_minutes")
                node["guiding_question"] = um_sub.get("guiding_question")
                node["excerpt"] = um_sub.get("excerpt", "")
        elif node["node_kind"] == "domain":
            ch_owners = sorted({sub_owner_chapter[cid] for cid in node["children_ids"] if cid in sub_owner_chapter})
            node["owner_chapter"] = ch_owners[0] if ch_owners else None
            dom_num = str(node.get("domain_id") or "")[1:]
            part_node = part_h1_by_part_id.get(f"P{dom_num}")
            if part_node:
                node["primary_struct_unit_id"] = part_node["unit_id"]
                node["pdf_page_start"] = part_node.get("pdf_page_start")
                node["pdf_page_end"] = part_node.get("pdf_page_end")
                node["word_count"] = part_node.get("word_count")
                node["reading_minutes"] = part_node.get("reading_minutes")
                node["excerpt"] = part_node.get("excerpt", "")
        elif node["node_kind"] == "root":
            lim_um = unit_meta_by_cid.get("00-liminaire")
            if lim_um:
                node["primary_struct_unit_id"] = lim_um["unit_id"]
                node["pdf_page_start"] = 1
                node["pdf_page_end"] = pdf_pages
                total_w = int(cm_pivots.get("compendium_md_words") or 253609) + int(cm_pivots.get("memoire_md_words") or 42989)
                node["word_count"] = total_w
                node["reading_minutes"] = max(1, round(total_w / 220))
                node["guiding_question"] = lim_um.get("guiding_question")
                node["excerpt"] = lim_um.get("excerpt", "")

    propagate_node(root_node)

    # Construire les 616 relations Compendium + 24 relations passerelles Mémoire = 640 relations
    relations_out: list[dict[str, Any]] = []
    for rel in mm["relations"]:
        r_copy = dict(rel)
        r_copy["label"] = _clean_text(r_copy["label"])
        r_copy["justification"] = _clean_text(r_copy["justification"])
        src_node = node_by_id[r_copy["source"]]
        tgt_node = node_by_id[r_copy["target"]]
        r_parts = sorted(
            set(src_node.get("parts_present") or []) | set(tgt_node.get("parts_present") or []),
            key=lambda p: PART_RANK.get(p, 99),
        )
        r_copy["parts"] = r_parts
        r_copy["ouvrage_origin"] = "compendium"
        r_copy["ouvrages"] = ["compendium"]
        relations_out.append(r_copy)

    for mrel in MEMOIRE_BRIDGE_RELATIONS_SPEC:
        src_node = node_by_id[mrel["source"]]
        tgt_node = node_by_id[mrel["target"]]
        r_parts = sorted(
            set(src_node.get("parts_present") or []) | set(tgt_node.get("parts_present") or []),
            key=lambda p: PART_RANK.get(p, 99),
        )
        r_tomes = sorted(
            set(src_node.get("tomes_present") or []) | set(tgt_node.get("tomes_present") or [])
        )
        if not r_tomes:
            r_tomes = [p for p in r_parts if p in MEMOIRE_SECTION_SET]
        rel_ouvs = ["memoire"]
        if src_node.get("ouvrage_origin") == "compendium" or tgt_node.get("ouvrage_origin") == "compendium":
            rel_ouvs = ["memoire", "compendium"]
        relations_out.append(
            {
                "relation_id": mrel["relation_id"],
                "source": mrel["source"],
                "target": mrel["target"],
                "type": mrel["type"],
                "label": _clean_text(mrel["label"]),
                "justification": _clean_text(mrel["justification"]),
                "tomes": r_tomes,
                "parts": r_parts,
                "ouvrage_origin": "memoire",
                "ouvrages": rel_ouvs,
            }
        )

    # Construire les 55 entrées `chapters` (42 Compendium + 13 Mémoire)
    chapters_out: list[dict[str, Any]] = []
    sub_by_chapter = {s["chapter_id"]: s for s in subs_list}

    for u in comp_manifest["units"]:
        cid = u["id"]
        um = unit_meta_by_cid[cid]
        sub_match = sub_by_chapter.get(cid)
        if sub_match:
            primary_dom = sub_match["domain_id"]
            own_themes = [t for t in comp_themes_list if t.get("owner_chapter") == cid]
            themes_addr = [t["canonical_slug"] for t in own_themes]
            for sl in unit_to_themes.get(cid, []):
                if sl not in themes_addr:
                    themes_addr.append(sl)
            sec_doms = sorted(
                {
                    node_by_id[r["target"]]["domain_id"]
                    for t in own_themes
                    for r in relations_out
                    if r["source"] == t["node_id"] and node_by_id[r["target"]].get("domain_id") != primary_dom
                }
            )[:3]
        else:
            primary_dom = UNIT_TO_PRIMARY_DOMAIN.get(cid, "D12")
            themes_addr = list(unit_to_themes.get(cid, []))
            sec_doms = ["D01", "D02", "D12"] if cid == "00-liminaire" else ["D02", "D08"]
            sec_doms = [d for d in sec_doms if d != primary_dom][:3]

        unit_terms = [f"{t['fr']} ({t['en']})" for t in terms_by_owner.get(cid, [])]
        unit_schemas = sorted(schemas_by_unit.get(cid, []))
        chapters_out.append(
            {
                "ouvrage": "compendium",
                "compendium_unit_id": cid,
                "unit_key": cid,
                "unit_id": um["unit_id"],
                "part_id": um["part_id"],
                "section_id": um["part_id"],
                "tome_id": um["part_id"],
                "file": "Compendium/Compendium.md",
                "pdf_file": "Compendium/Compendium.pdf",
                "source_file": um["source_file"],
                "part_title": um["part_title"],
                "chapter_title": um["chapter_title"],
                "line_start": um["line_start"],
                "line_end": um["line_end"],
                "pdf_page_start": um.get("pdf_page_start"),
                "pdf_page_end": um.get("pdf_page_end"),
                "word_count": um.get("word_count", 0),
                "reading_minutes": um.get("reading_minutes", 1),
                "guiding_question": um.get("guiding_question"),
                "excerpt": um.get("excerpt", ""),
                "summary": _clean_text(sub_match["summary"] if sub_match else u["title"]),
                "primary_domain": primary_dom,
                "secondary_domains": sec_doms,
                "themes_addressed": themes_addr,
                "key_terms": unit_terms,
                "normative_refs": um["identifiers"][:12],
                "compendium_schemas": unit_schemas,
                "memoire_figures": [],
            }
        )

    for cid in MEMOIRE_UNIT_ORDER:
        um = unit_meta_by_cid[cid]
        mu = mem_manifest_units.get(cid, {})
        primary_dom = UNIT_TO_PRIMARY_DOMAIN.get(cid, "D12")
        sec_doms = list(MEMOIRE_UNIT_SECONDARY_DOMAINS.get(cid, []))
        own_mem_themes = [t for t in mem_themes_list if t.get("owner_chapter") == cid]
        themes_addr = [t["canonical_slug"] for t in own_mem_themes]
        for sl in unit_to_themes.get(cid, []):
            if sl not in themes_addr:
                themes_addr.append(sl)
        unit_m_terms = [
            f"{mg.get('fr') or mg.get('sigle')} ({mg.get('en') or mg.get('expansion_en') or mg.get('expansion_fr')})"
            if (mg.get("en") or mg.get("expansion_en") or mg.get("expansion_fr"))
            else str(mg.get("fr") or mg.get("sigle") or "")
            for mg in mem_terms_by_unit.get(cid, [])[:12]
        ]
        unit_m_figs = sorted(mem_figures_by_unit.get(cid, []))
        summary_txt = mu.get("h1_title") or um["chapter_title"]
        chapters_out.append(
            {
                "ouvrage": "memoire",
                "compendium_unit_id": cid,
                "unit_key": cid,
                "unit_id": um["unit_id"],
                "part_id": um["part_id"],
                "section_id": um["part_id"],
                "tome_id": um["part_id"],
                "file": "Compendium/Memoire.md",
                "pdf_file": "Compendium/Memoire.pdf",
                "source_file": um["source_file"],
                "part_title": um["part_title"],
                "chapter_title": um["chapter_title"],
                "line_start": um["line_start"],
                "line_end": um["line_end"],
                "pdf_page_start": um.get("pdf_page_start"),
                "pdf_page_end": um.get("pdf_page_end"),
                "word_count": um.get("word_count", 0),
                "reading_minutes": um.get("reading_minutes", 1),
                "guiding_question": um.get("guiding_question") or MEMOIRE_UNIT_GUIDING_QUESTIONS.get(cid),
                "excerpt": um.get("excerpt", ""),
                "summary": _clean_text(summary_txt),
                "primary_domain": primary_dom,
                "secondary_domains": sec_doms,
                "themes_addressed": themes_addr,
                "key_terms": unit_m_terms,
                "normative_refs": um["identifiers"][:12],
                "compendium_schemas": [],
                "memoire_figures": unit_m_figs,
            }
        )

    # Construire concordance_matrix : 12 domaines × 25 sections (15 Compendium + 10 Mémoire) = 300 cellules
    concordance_matrix: list[dict[str, Any]] = []
    for dom in domains_list:
        did = dom["domain_id"]
        dom_themes = [t for t in themes_list if t["domain_id"] == did]
        for pid in PART_ORDER:
            is_mem_sec = pid in MEMOIRE_SECTION_SET
            sec_ouvrage = "memoire" if is_mem_sec else "compendium"
            if pid == "R":
                file_path = "Compendium/README.md"
                matching_themes = [t for t in dom_themes if "R" in (t.get("parts_present") or [])]
                occ_cnt = len(matching_themes)
                ch_cnt = 1 if matching_themes else 0
                roles_in_sec = ["synthese"] if ch_cnt else []
                sample_ids = sorted(
                    {ident for t in matching_themes for ident in (t.get("identifiers") or [])}
                )[:8]
            else:
                file_path = "Compendium/Memoire.md" if is_mem_sec else "Compendium/Compendium.md"
                matching_themes = [t for t in dom_themes if pid in (t.get("parts_present") or [])]
                occ_cnt = sum(
                    sum(1 for o in (t.get("occurrences") or []) if o["part_id"] == pid)
                    for t in matching_themes
                )
                ch_cnt = len(
                    {
                        o["compendium_unit_id"]
                        for t in matching_themes
                        for o in (t.get("occurrences") or [])
                        if o["part_id"] == pid
                    }
                )
                roles_in_sec = sorted(
                    {
                        o["role_in_unit"]
                        for t in matching_themes
                        for o in (t.get("occurrences") or [])
                        if o["part_id"] == pid
                    }
                )
                sample_ids = sorted(
                    {ident for t in matching_themes for ident in (t.get("identifiers") or [])}
                )[:8]

            concordance_matrix.append(
                {
                    "granularity": "domain",
                    "ouvrage": sec_ouvrage,
                    "domain_id": did,
                    "subdomain": None,
                    "part_id": pid,
                    "section_id": pid,
                    "tome_id": pid,
                    "file": file_path,
                    "node_count": len(matching_themes),
                    "occurrence_count": occ_cnt,
                    "chapter_count": ch_cnt,
                    "roles_in_tome": roles_in_sec,
                    "top_node_ids": [t["node_id"] for t in matching_themes[:5]],
                    "sample_identifiers": sample_ids,
                }
            )

    rel_by_type = dict(sorted(Counter(r["type"] for r in relations_out).items()))
    nodes_by_kind = dict(sorted(Counter(n["node_kind"] for n in all_nodes).items()))
    total_structural_links = sum(len(t.get("occurrences") or []) for t in themes_list)
    memoire_occurrences_total = sum(
        sum(1 for o in (t.get("occurrences") or []) if o.get("ouvrage") == "memoire")
        for t in themes_list
    )

    # Validation intégrale des occurrences et des fichiers source sur disque
    comp_line_max = len(comp_lines)
    mem_line_max = len(mem_lines)
    mem_pdf_max = int(cm_pivots.get("memoire_pdf_pages") or 147)
    for th in themes_list:
        for occ in th.get("occurrences") or []:
            sf = occ.get("source_file") or ""
            if not sf or not (repo_root / sf).is_file():
                raise ValueError(f"source_file absent sur disque pour {th['node_id']} : {sf!r}")
            max_ln = mem_line_max if occ["ouvrage"] == "memoire" else comp_line_max
            max_pg = mem_pdf_max if occ["ouvrage"] == "memoire" else pdf_pages
            if not (1 <= int(occ["line_start"]) <= int(occ["line_end"]) <= max_ln):
                raise ValueError(f"Plage de lignes invalide sur {th['node_id']} : {occ}")
            p0 = int(occ.get("pdf_page_start") or 0)
            p1 = int(occ.get("pdf_page_end") or 0)
            if not (1 <= p0 <= p1 <= max_pg):
                raise ValueError(f"Plage de pages PDF invalide sur {th['node_id']} : {p0}..{p1} (max {max_pg})")

    orphan_units = [c["compendium_unit_id"] for c in chapters_out if not c["themes_addressed"]]
    validation_report = {
        "broken_edges": 0,
        "self_loops": 0,
        "orphan_chapters": len(orphan_units),
        "orphan_structural_units_level12": len(orphan_units),
        "domains_covered": len({d["domain_id"] for d in domains_list}),
        "files_covered": len(PART_ORDER),
        "compendium_sections_covered": len(COMPENDIUM_PART_ORDER),
        "memoire_sections_covered": len(MEMOIRE_SECTION_ORDER),
        "units_covered": len(chapters_out),
        "compendium_units_covered": sum(1 for c in chapters_out if c["ouvrage"] == "compendium"),
        "memoire_units_covered": sum(1 for c in chapters_out if c["ouvrage"] == "memoire"),
        "concordance_cells": len(concordance_matrix),
        "compendium_concordance_cells": sum(1 for c in concordance_matrix if c["ouvrage"] == "compendium"),
        "memoire_concordance_cells": sum(1 for c in concordance_matrix if c["ouvrage"] == "memoire"),
        "compendium_themes_enriched_with_memoire": enriched_comp_themes_count,
        "memoire_occurrences_total": memoire_occurrences_total,
        "passed": (
            len(orphan_units) == 0
            and len(all_nodes) == 392
            and len(themes_list) == 272
            and len(relations_out) == 640
            and len(chapters_out) == 55
            and len(concordance_matrix) == 300
        ),
    }

    mat = pivots["matrices"]
    return {
        "schema_version": "2.1.0",
        "generated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "lang": "fr-CA",
        "generator": "Sources/Cartographie/outils/synthetiser_graphe.py",
        "totals": {
            "total_nodes": len(all_nodes),
            "compendium_nodes": 380,
            "memoire_nodes": len(mem_themes_list),
            "theme_nodes": len(themes_list),
            "compendium_theme_nodes": len(comp_themes_list),
            "memoire_theme_nodes": len(mem_themes_list),
            "nodes_by_kind": nodes_by_kind,
            "relations": len(relations_out),
            "compendium_relations": len(mm["relations"]),
            "memoire_relations": len(MEMOIRE_BRIDGE_RELATIONS_SPEC),
            "relations_by_type": rel_by_type,
            "chapters_mapped": len(chapters_out),
            "compendium_chapters_mapped": len(comp_unit_ids),
            "memoire_chapters_mapped": len(MEMOIRE_UNIT_ORDER),
            "structural_units_linked": total_structural_links,
            "memoire_occurrences_linked": memoire_occurrences_total,
            "compendium_themes_enriched_with_memoire": enriched_comp_themes_count,
            "domains_covered": len(domains_list),
            "files_covered": len(PART_ORDER),
            "concordance_cells": len(concordance_matrix),
            "compendium_schemas": len(comp_inv["figures"]),
            "memoire_figures": len(mem_inv["figures"]),
            "combined_schemas": combined_schemas_cnt,
            "glossary_terms": len(terms_all),
            "memoire_glossary_terms": len(mem_gloss_terms),
            "combined_glossary_terms": combined_gloss_cnt,
        },
        "hierarchy_levels": schema_carto["thematic_hierarchy_levels"] if "thematic_hierarchy_levels" in schema_carto else [],
        "nodes": all_nodes,
        "relations": relations_out,
        "chapters": chapters_out,
        "concordance_matrix": concordance_matrix,
        "pivots_summary": {
            "collection_metrics": pivots["collection_metrics"],
            "cinq_discordances_count": len(pivots["discordances_resolues"]["cinq_discordances_tome_8"]["entries"]),
            "div_02_statut": pivots["discordances_resolues"]["div_02_tome_5"]["statut"],
            "exig_total": mat["exig_cre_ia_2026_v1_2"]["total"],
            "cap_total": len(mat["cap_52"]),
            "pex_total": len(mat["pex_24"]),
            "prr_total": mat["prr_75"]["total"],
            "prr_blocking": mat["prr_75"]["blocking_count"],
            "memoire_traceability_total": len(mat.get("memoire_traceability_28") or []),
            "memoire_aq_passed": int(cm_pivots.get("memoire_aq_controls_passed") or 12),
            "memoire_aq_total": int(cm_pivots.get("memoire_aq_controls_total") or 12),
        },
        "validation_report": validation_report,
    }


def main() -> int:
    """Point d'entrée CLI générant ``Sources/Cartographie/donnees/synthese-transversale.json``."""
    parser = argparse.ArgumentParser(description="Synthétise le graphe thématique unifié Compendium + Mémoire.")
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=Path(__file__).resolve().parents[3],
        help="Racine du dépôt Agentique.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Chemin de sortie JSON (défaut : Sources/Cartographie/donnees/synthese-transversale.json).",
    )
    args = parser.parse_args()

    repo_root = args.repo_root.resolve()
    out_path = args.output or (repo_root / "Sources" / "Cartographie" / "donnees" / "synthese-transversale.json")
    payload = build_synthese_payload(repo_root)
    serialized = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    if r"\$" in serialized:
        raise ValueError(f"Séquence littérale \\$ détectée avant écriture de {out_path}")
    out_path.write_text(serialized, encoding="utf-8", newline="\n")
    raw_bytes = out_path.read_bytes()
    if b"\r\n" in raw_bytes or raw_bytes.startswith(b"\xef\xbb\xbf"):
        raise ValueError(f"BOM ou CRLF détecté dans {out_path}")

    t = payload["totals"]
    print(
        f"Synthèse Compendium + Mémoire -> {out_path} : {t['total_nodes']} nœuds ({t['theme_nodes']} thèmes : "
        f"{t['compendium_theme_nodes']} Comp. + {t['memoire_theme_nodes']} Mém.), "
        f"{t['relations']} relations ({t['compendium_relations']} + {t['memoire_relations']}), "
        f"{t['chapters_mapped']} unités ({t['compendium_chapters_mapped']} + {t['memoire_chapters_mapped']}), "
        f"{t['structural_units_linked']} occurrences vérifiées ({t['memoire_occurrences_linked']} Mémoire, "
        f"{t['compendium_themes_enriched_with_memoire']} thèmes Compendium enrichis), "
        f"{t['concordance_cells']} cellules matrice (12×25)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
