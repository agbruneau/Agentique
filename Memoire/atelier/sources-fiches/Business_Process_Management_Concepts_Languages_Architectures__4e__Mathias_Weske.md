# Business Process Management: Concepts, Languages, Architectures

- **Fichier source** : `Business_Process_Management_Concepts_Languages_Architectures__4e__Mathias_Weske.pdf`
- **Auteur** : Mathias Weske
- **Édition** : Fourth Edition
- **Maison d'édition** : Springer-Verlag GmbH, DE, part of Springer Nature
- **Année** : 2024 *(© 2007, 2012, 2019, 2024)*
- **ISBN** : 978-3-662-69517-3 (imprimé) / 978-3-662-69518-0 (eBook)
- **DOI** : https://doi.org/10.1007/978-3-662-69518-0
- **Pages (PDF)** : 464

## Abstract

> *Note : Ce PDF ne contient pas de section « Abstract » formelle. Les textes ci-dessous sont extraits de la `Preface` (p. XV) pour l'objet général de l'ouvrage et de `Preface to Fourth Edition` (p. IX–X) pour les ajouts de cette quatrième édition.*

### Présentation générale (`Preface`, p. XV)

The extensive ground covered by business process management is divided between representatives from two communities: business administration and computer science. Due to the increasingly important role of information systems in the realization of business processes, a common understanding of and productive interaction between these communities are essential.

Due to different viewpoints, however, the interaction between these communities is seldom seamless. Business administration professionals tend to consider information technology as a subordinate aspect in business process management that experts will take care of. On the other hand, computer science professionals often consider business goals and organizational regulations as terms that do not deserve much thought, but require the appropriate level of abstraction.

This book argues that we need to have a common understanding of the different aspects of business process management addressed by all communities involved. Robust and correct realization of business processes in software that increases customer satisfaction and ultimately contributes to the competitive advantage of an enterprise can only be achieved through productive communication between these communities.

By structuring business process management, this book aims at providing a step towards a better understanding of the concepts involved in business process management—from the perspective of a computer scientist.

If business persons find the book too technical, software people find it too non-technical, and formal persons find it too imprecise, but all of them have a better understanding of the ground covered by our discipline, this book has achieved its goal.

The Web site bpm-book.com contains additional information related to this book, such as links to references that are available online and exercises that facilitate the reader’s getting into deeper contact with the topics addressed. Teaching material is also available at that Web site.

### Nouveautés de la 4e édition (`Preface to Fourth Edition`, p. IX–X)

Since the third edition of this book was published in 2019, we have witnessed an increasing uptake of business process management techniques in the enterprise software industry. Major vendors base their system configurations on the business processes that are supported by those systems. But it is not only systems design where business processes have taken centre stage, but also process analytics in general and process mining in particular.

These developments have shaped the fourth edition of the BPM book. One can use processes to configure enterprise software systems only if there is a thorough understanding of the processes and the data objects involved, and of their relationships. To address those challenges, this edition extends the chapter on decisions with a framework that integrates data into business processes, both from a data model and from a data instance or data tuple perspective. Interestingly, this responds to a keynote speech at a BPM conference several years ago, which stated that processes and data are two sides of the same coin. I finally got it.

Listening to presentations at the International Conference on Process Mining in September 2023 in the wonderful Auditorium Antonianum in Rome, many colleagues used directly follows graphs to communicate their latest research results. In a split second it became clear to me that those graphs needed to be covered in the next edition of the BPM book. Their typical use is not designing intended processes, but visualizing executed ones. Still, they can be considered a process modelling language, since they represent, they model executed business processes. As a subtlety, I changed the chapter title from process orchestrations to process modelling languages.

In addition to those major changes, there are a number of updates to reflect other important developments in our field. The foundation chapter now covers a structuring continuum of business processes, ranging from highly structured business processes to unstructured ones.

In process modelling, declarative approaches allow for a more flexible way to model processes than traditional imperative languages do. A respective section in the process modelling chapter provides a basic understanding of declarative process modelling.

In process automation, a novel approach has recently emerged, which is based on software robots that mimic the behaviour of human users in desktop environments. Dedicated software interfaces are no longer required to execute business processes that span multiple information systems. This field is called Robotic Process Automation; the basic idea and some of the challenges that come with this new approach are introduced in the chapter on enterprise systems architectures.

## Table des matières

- Foreword to Fourth Edition *(p. VII)*
- Preface to Fourth Edition *(p. IX)*
- Preface to Third Edition *(p. XI)*
- Preface to Second Edition *(p. XIII)*
- Preface *(p. XV)*
- Contents *(p. XVII)*
- Part I Foundation *(p. 1)*
  - 1 Introduction *(p. 3)*
    - 1.1 Motivation and Definitions *(p. 4)*
    - 1.2 Business Process Lifecycle *(p. 11)*
      - Design and Analysis *(p. 11)*
      - Configuration *(p. 13)*
      - Enactment *(p. 14)*
      - Evaluation *(p. 15)*
      - Administration and Stakeholders *(p. 15)*
    - 1.3 Classifying Business Processes *(p. 17)*
      - 1.3.1 Levels of Business Processes *(p. 17)*
      - 1.3.2 Degree of Structuring *(p. 18)*
      - 1.3.3 Degree of Automation *(p. 20)*
    - 1.4 Structure and Organization *(p. 21)*
  - 2 Evolution of Enterprise Systems Architectures *(p. 25)*
    - 2.1 Traditional Application Development *(p. 26)*
    - 2.2 Enterprise Applications and their Integration *(p. 28)*
      - 2.2.1 Enterprise Resource Planning Systems *(p. 29)*
      - 2.2.2 Enterprise Application Integration *(p. 32)*
        - Point-to-Point Integration *(p. 33)*
        - Hub-and-Spoke Integration *(p. 35)*
    - 2.3 Enterprise Modelling and Process Orientation *(p. 39)*
      - 2.3.1 Value Chains *(p. 39)*
      - 2.3.2 Organizational Business Processes *(p. 43)*
      - 2.3.3 Business-to-Business Processes *(p. 48)*
    - 2.4 Workflow Management *(p. 49)*
      - 2.4.1 Workflows and Applications *(p. 50)*
      - 2.4.2 System Workflows *(p. 51)*
      - 2.4.3 Human Interaction Workflows *(p. 53)*
      - 2.4.4 Challenges for Workflow Management *(p. 55)*
        - Lack of Adequate Support for Knowledge Workers *(p. 55)*
        - Technical Integration Challenges *(p. 56)*
        - Process Support Without Workflow Systems *(p. 56)*
    - 2.5 Robotic Process Automation *(p. 57)*
    - 2.6 Enterprise Services Computing *(p. 60)*
      - 2.6.1 Service-Oriented Architectures *(p. 61)*
      - 2.6.2 Enterprise Services *(p. 63)*
        - Composite Service-Based Applications *(p. 64)*
        - Enterprise Services and Service-Oriented Architectures *(p. 66)*
      - 2.6.3 Enterprise Services Bus *(p. 67)*
      - 2.6.4 Service Composition *(p. 67)*
    - 2.7 Summary *(p. 68)*
    - Bibliographical Notes *(p. 71)*
- Part II Business Process Modelling *(p. 75)*
  - 3 Business Process Modelling Foundation *(p. 77)*
    - 3.1 Conceptual Model and Terminology *(p. 77)*
    - 3.2 Abstraction Concepts *(p. 79)*
      - 3.2.1 Horizontal Abstraction *(p. 79)*
      - 3.2.2 Vertical Abstraction *(p. 81)*
    - 3.3 From Business Functions to Business Processes *(p. 82)*
    - 3.4 Models and Instances *(p. 87)*
      - 3.4.1 Activities *(p. 87)*
      - 3.4.2 Processes *(p. 91)*
        - Process Models *(p. 92)*
        - Process Instances *(p. 96)*
    - 3.5 Interacting Business Processes *(p. 100)*
    - 3.6 Further Modelling Dimensions *(p. 102)*
      - 3.6.1 Modelling Process Data *(p. 102)*
      - 3.6.2 Modelling Organization *(p. 106)*
        - Direct Allocation *(p. 109)*
        - Role-Based Allocation *(p. 109)*
        - Deferred Allocation *(p. 110)*
        - Authorization *(p. 110)*
        - Separation of Duties *(p. 110)*
        - Case Handling *(p. 110)*
        - History-Based Allocation *(p. 110)*
        - Organizational Allocation *(p. 111)*
      - 3.6.3 Modelling Operation *(p. 111)*
    - 3.7 Business Process Flexibility *(p. 115)*
      - 3.7.1 Explicit Process Representations *(p. 115)*
      - 3.7.2 Organizational Modelling *(p. 117)*
      - 3.7.3 Selection of Business Partners in Process Choreographies *(p. 120)*
      - 3.7.4 Standardized Software Interfaces *(p. 121)*
    - 3.8 Architecture of Process Execution Environments *(p. 123)*
    - Bibliographical Notes *(p. 127)*
  - 4 Process Modelling Languages *(p. 129)*
    - 4.1 Control Flow Patterns *(p. 130)*
      - Sequence *(p. 130)*
      - And Split *(p. 132)*
      - And Join *(p. 133)*
      - X or Split *(p. 134)*
      - X or Join *(p. 134)*
      - Or Split *(p. 135)*
      - Or Join *(p. 135)*
      - Multiple Merge *(p. 137)*
      - Discriminator *(p. 139)*
      - N-out-of-M Join *(p. 141)*
      - Arbitrary Cycles *(p. 142)*
      - Implicit Termination *(p. 144)*
      - Multiple Instances Without Synchronization *(p. 144)*
      - Multiple Instances With A Priori Design Time Knowledge *(p. 145)*
      - Multiple Instances With A Priori Runtime Knowledge *(p. 146)*
      - Multiple Instances Without A Priori Runtime Knowledge *(p. 147)*
      - Deferred Choice *(p. 148)*
      - Sequential Execution without A Priori Design Time Knowledge *(p. 150)*
      - Milestone *(p. 150)*
      - Runtime Patterns *(p. 151)*
    - 4.2 Petri Nets *(p. 153)*
      - 4.2.1 Condition Event Nets *(p. 156)*
      - 4.2.2 Place Transition Nets *(p. 157)*
      - 4.2.3 Coloured Petri Nets *(p. 160)*
    - 4.3 Event-driven Process Chains *(p. 163)*
    - 4.4 Workflow Nets *(p. 173)*
      - 4.4.1 Definitions *(p. 174)*
      - 4.4.2 Control Flow in Workflow Nets *(p. 175)*
      - 4.4.3 Representing Process Instances *(p. 183)*
      - 4.4.4 Discussion *(p. 184)*
        - Data and Conditions *(p. 184)*
        - Temporal Aspects *(p. 185)*
    - 4.5 Yet Another Workflow Language *(p. 186)*
      - 4.5.1 Definitions *(p. 187)*
      - 4.5.2 Simple Control Flow Patterns *(p. 190)*
      - 4.5.3 Execution Semantics *(p. 191)*
        - Task Instances *(p. 191)*
        - Process Instances *(p. 194)*
        - Nested Processes *(p. 197)*
      - 4.5.4 Advanced Control Flow Patterns *(p. 198)*
        - Discriminator *(p. 198)*
        - N-out-of-M Join *(p. 200)*
        - Multiple Instances Tasks *(p. 201)*
      - 4.5.5 Discussion *(p. 203)*
    - 4.6 Graph-Based Process Modelling Language *(p. 204)*
      - 4.6.1 Process Metamodel *(p. 204)*
      - 4.6.2 Process Instances *(p. 208)*
      - 4.6.3 Discussion *(p. 209)*
    - 4.7 Business Process Model and Notation *(p. 210)*
      - 4.7.1 Principles *(p. 211)*
      - 4.7.2 Business Process Diagrams *(p. 212)*
        - Activities *(p. 216)*
        - Events *(p. 220)*
        - Sequence Flow and Gateways *(p. 228)*
        - Handling Data *(p. 234)*
        - Process Instantiation *(p. 236)*
      - 4.7.3 Collaborating Processes *(p. 237)*
      - 4.7.4 Executability and Exchange Format *(p. 241)*
    - 4.8 Directly Follows Graphs *(p. 242)*
      - 4.8.1 From Process Models to Directly Follows Graphs *(p. 243)*
      - 4.8.2 From Process Model Traces to DFGs *(p. 244)*
      - 4.8.3 Gateway Types and Directly Follows Graphs *(p. 245)*
      - 4.8.4 Formalizing Directly Follows Graphs *(p. 247)*
      - 4.8.5 Interpreting Directly Follows Graphs *(p. 253)*
        - Paths might not be Executions *(p. 253)*
        - Loops might not be Loops *(p. 254)*
      - 4.8.6 Practical Considerations *(p. 255)*
        - Event Log Filtering *(p. 255)*
        - Sample Claim Handling Process *(p. 257)*
    - 4.9 Declarative Process Modelling *(p. 259)*
      - 4.9.1 Declarative Rules *(p. 260)*
      - 4.9.2 Sample Declarative Process Model *(p. 261)*
    - Bibliographical Notes *(p. 264)*
  - 5 Data and Decisions *(p. 267)*
    - 5.1 Data in Business Processes *(p. 267)*
      - 5.1.1 Motivating Example *(p. 267)*
      - 5.1.2 Data Objects and Class Diagrams *(p. 269)*
      - 5.1.3 Data Object Lifecycles *(p. 273)*
      - 5.1.4 Input/Output Sets *(p. 275)*
    - 5.2 Decisions in Business Processes *(p. 277)*
      - 5.2.1 Decision Model and Notation Overview *(p. 280)*
      - 5.2.2 Decision Requirements Diagram *(p. 280)*
      - 5.2.3 Decision Logic *(p. 283)*
    - 5.3 Decision Tables *(p. 285)*
    - 5.4 Hit Policies *(p. 288)*
      - 5.4.1 Single Hit Policies *(p. 288)*
      - 5.4.2 Multi-Hit Policies *(p. 291)*
    - Bibliographical Notes *(p. 292)*
  - 6 Process Choreographies *(p. 295)*
    - 6.1 Motivation and Terminology *(p. 296)*
    - 6.2 Development Phases *(p. 299)*
    - 6.3 Process Choreography Design *(p. 301)*
      - 6.3.1 High-Level Design *(p. 302)*
      - 6.3.2 Collaboration Scenarios *(p. 303)*
      - 6.3.3 Compatibility *(p. 306)*
    - 6.4 Process Choreography Implementation *(p. 312)*
      - Consistency Criterion: Public-to-Private Approach *(p. 315)*
    - 6.5 Service Interaction Patterns *(p. 319)*
      - Send *(p. 320)*
      - Receive *(p. 320)*
      - Send/Receive *(p. 321)*
      - Racing Incoming Messages *(p. 322)*
      - One-To-Many Send *(p. 322)*
      - One-From-Many Receive *(p. 323)*
      - One-To-Many Send/Receive *(p. 324)*
      - Multi-Responses *(p. 324)*
      - Contingent Requests *(p. 325)*
      - Atomic Multicast Notification *(p. 325)*
      - Request With Referral *(p. 325)*
      - Relayed Request *(p. 327)*
    - 6.6 Let’s Dance *(p. 327)*
    - 6.7 Choreography Modelling in BPMN *(p. 331)*
    - Bibliographical Notes *(p. 341)*
  - 7 Properties of Business Processes *(p. 343)*
    - 7.1 Data Dependencies *(p. 344)*
    - 7.2 Object Lifecycle Conformance *(p. 346)*
    - 7.3 Structural Soundness *(p. 349)*
    - 7.4 Soundness *(p. 350)*
      - 7.4.1 Motivation of Soundness *(p. 350)*
      - 7.4.2 Definition *(p. 352)*
      - 7.4.3 Soundness Theorem *(p. 355)*
    - 7.5 Relaxed Soundness *(p. 358)*
    - 7.6 Further Soundness Criteria *(p. 363)*
      - 7.6.1 Weak Soundness *(p. 364)*
      - 7.6.2 Lazy Soundness *(p. 368)*
      - 7.6.3 Soundness Criteria Overview *(p. 376)*
    - 7.7 Decision Soundness *(p. 378)*
    - Bibliographical Notes *(p. 383)*
- Part III Architectures and Methodologies *(p. 385)*
  - 8 Business Process Management Architectures *(p. 387)*
    - 8.1 Workflow Management Architectures *(p. 387)*
      - 8.1.1 Build Time and Runtime *(p. 388)*
      - 8.1.2 Workflow Management Systems Architectures *(p. 389)*
      - 8.1.3 WfMC Reference Architecture *(p. 390)*
    - 8.2 Web Services and their Composition *(p. 392)*
      - 8.2.1 Web Services Technology *(p. 392)*
      - 8.2.2 Web Services Composition *(p. 394)*
      - Service Composition in Enterprise Application Integration *(p. 398)*
    - 8.3 Advanced Service Composition *(p. 401)*
      - 8.3.1 Static and Dynamic Service Binding *(p. 402)*
      - 8.3.2 Ontologies and Data Mappings *(p. 405)*
      - 8.3.3 Preconditions and Postconditions *(p. 407)*
      - 8.3.4 Advanced Service Composition by Example *(p. 408)*
    - 8.4 Data-Driven Processes: Case Handling *(p. 410)*
      - 8.4.1 Case Handling Example *(p. 412)*
      - 8.4.2 Case Handling Metamodel *(p. 415)*
    - Bibliographical Notes *(p. 418)*
  - 9 Business Process Management Methodology *(p. 421)*
    - 9.1 Dependencies between Processes *(p. 421)*
    - 9.2 Methodology Overview *(p. 424)*
    - 9.3 Phases in Detail *(p. 426)*
      - 9.3.1 Strategy and Organization *(p. 426)*
      - 9.3.2 Process Landscape Design *(p. 426)*
      - 9.3.3 Process Design *(p. 428)*
        - Process Modelling *(p. 428)*
        - Process Improvement and Measurement Definition *(p. 429)*
      - 9.3.4 Process Implementation *(p. 431)*
        - Platform Selection *(p. 431)*
        - Implementation Aspects *(p. 432)*
        - Measurement Implementation *(p. 432)*
        - Test and Deployment *(p. 433)*
      - 9.3.5 Operations and Controlling *(p. 434)*
    - Bibliographical Notes *(p. 435)*
- References *(p. 437)*
- Index *(p. 451)*
