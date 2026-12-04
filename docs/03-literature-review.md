CHAPTER TWO

**LITERATURE REVIEW**

***A Web-Based GS1-Aligned Traceability Platform for Enhancing Pharmaceutical Supply Chain Compliance in Kenya***

# 2.0 Introduction
This chapter reviews the knowledge, standards, technologies, and implemented systems that inform the development of a web-based, GS1-aligned pharmaceutical traceability platform for Kenya. It first analyses three relevant projects - Pulse by NABP, Germany's securPharm, and Nigeria's Mobile Authentication Service and pharmaceutical traceability framework - before comparing their capabilities and limitations. The chapter then relates the literature to the project's objectives by examining GS1 identification and event standards, serialization, chain-of-custody and recall, implementation challenges, deterministic reconciliation, compliance monitoring, and machine-learning-based behavioural anomaly detection. The review establishes the design principles and the enterprise-side gap addressed by the proposed platform.

# 2.1 Analysis, Comparison and Criticism of Existing Projects
Pharmaceutical traceability systems differ in scale, governance, and intended users. Some verify a serialized pack at the point of dispensing, some connect trading partners for trace requests and verification, and others offer consumer-facing authentication. These approaches are related but are not interchangeable. Authentication asks whether an identifier is recognized or credible; traceability reconstructs the history and location of a product; and an enterprise compliance system helps an organization create, validate, retain, reconcile, and report the data needed to participate in a wider traceability environment. The three projects below were selected because they represent these different layers and provide useful lessons for a Kenyan enterprise-focused platform.

The review uses the same criteria for each project: operating context, purpose, principal functions, achievements, strengths, weaknesses, and relevance to the proposed study. Criticism is therefore based on fitness for the present research problem, rather than on a claim that a system has failed merely because it was designed for another purpose. This distinction is important because a national repository, an interoperable communications network, a point-of-dispensing verification service, and a manufacturer's internal record system can be complementary parts of one traceability ecosystem.

## 2.1.1 Pulse by NABP
**System:** Pulse by NABP

**Country and application context:** United States platform; East African pilot implementation in Kenya and Uganda

**URL/source:** Pulse by NABP (https://pulse.pharmacy/) and NABP's Operation African Star 2 programme report (nabp.pharmacy)

Pulse is a secure digital platform developed by the National Association of Boards of Pharmacy to support communication, verification, and interoperability among pharmaceutical manufacturers, distributors, dispensers, solution providers, and regulators. Its original operating context is the United States Drug Supply Chain Security Act environment, where supply-chain actors must exchange standardized transaction information and respond to verification or trace requests. Pulse presents itself as a network through which verified organizations can communicate consistently while retaining control of their own data (National Association of Boards of Pharmacy \[NABP\], 2026a; Pulse by NABP, n.d.).

The platform's functions include establishing verified trading-partner relationships, routing standardized trace requests, supporting secure regulator-to-industry communication, and providing a product verification service. For manufacturers, Pulse emphasizes responses to trace and verification requests and the identification of direct and indirect partners. For distributors and dispensers, it emphasizes synchronized communication with upstream and downstream partners. Its architecture is therefore network-oriented: it connects participants and their existing systems rather than replacing every participant's internal inventory, serialization, or enterprise resource planning application.

Pulse is directly relevant to Kenya because NABP, the International Narcotics Control Board, and national regulators in Kenya and Uganda used it in the mid-2025 Operation African Star 2 pilot. Participants conducted workshops and a field operation that followed medicines from port entry to pharmacy shelves. NABP reported that the exercise identified diverted products and that national authorities initiated investigations. This achievement demonstrates that an interoperable platform and common scanning workflow can produce actionable visibility in an East African setting (NABP, 2026a). The result should, however, be interpreted as a pilot achievement rather than evidence of nationwide implementation or universal coverage.

**Strengths.**

Pulse's principal strength is its focus on relationships and interoperable communication across organizational boundaries. Pharmaceutical traceability often fails when each actor holds information in an isolated system and a regulator or partner must locate the correct contact before a trace can begin. A shared directory, verified identities, standardized messages, and a secure request channel reduce that coordination problem. The platform also accommodates distinct roles across the supply chain and provides a practical bridge between regulators and industry. Its use in Kenya and Uganda gives it contextual relevance that a purely foreign desk study would not provide.

A second strength is its complementary design. Pulse does not require every actor to abandon existing technology; it can connect to solution providers and help route requests across a mixed technology environment. This is consistent with the wider traceability principle that interoperability is achieved by shared identifiers, event semantics, and exchange protocols, not necessarily by placing every organization in one database. For Kenya, where participants will vary greatly in digital maturity, a network that can coexist with different enterprise systems is more realistic than a single monolithic application.

**Weaknesses and relevance to the proposed study.**

Pulse is not primarily an internal batch-production, stock-control, or compliance-readiness application for a small manufacturer or distributor. Its value depends on participants being able to capture reliable product and transaction data in the first place. An organization that lacks structured batch records, serial identifiers, custody events, or reliable quantity balances may still struggle to answer a trace request even when the communication channel is available. Pulse also operates within governance and legal assumptions established for the United States, and the East African work reported by NABP was a bounded pilot rather than a replacement for Kenya's national regulatory infrastructure.

The proposed platform therefore occupies a different layer. It is intended to help a Kenyan enterprise create and manage the internal evidence that can later be exchanged through a national or interoperable network: batches, GS1-aligned identifiers, dispatch and receipt events, quantity reconciliation, recall queries, audit records, and transparent compliance checks. Pulse contributes lessons about verified parties, standardized communication, and regulator access, while the proposed system concentrates on enterprise data readiness and operational controls.

## 2.1.2 securPharm
**System:** securPharm

**Country:** Germany, within the European Medicines Verification System

**URL/source:** securPharm system and coding rules (securpharm.de) and the EMA Falsified Medicines overview (ema.europa.eu)

securPharm is Germany's national medicines verification arrangement and forms part of the European Medicines Verification System. It implements the end-to-end verification model established under the European Union Falsified Medicines Directive and Commission Delegated Regulation (EU) 2016/161. Most prescription medicine packs and specified non-prescription products carry a unique identifier in a two-dimensional code together with an anti-tampering device. Manufacturers upload identifier data to the repository, while pharmacies and hospitals verify and decommission packs before dispensing them (European Medicines Agency \[EMA\], 2019).

The encoded data identify an individual pack and include a product code, serial number, batch or lot number, and expiry date. securPharm's coding rules allow the German product number to be represented through the Pharmacy Product Number or a National Trade Item Number structure. The serial number must be generated by the manufacturer and must be difficult to predict. At the dispensing end, a scan checks the identifier and its status against the repository. A code that is unknown, inactive, previously decommissioned, or inconsistent can generate an alert that must be handled through the applicable process (securPharm e.V., 2025).

The project has achieved nationwide integration into a mature European verification network. It demonstrates high-volume package-level serialization, standardized data submission, and real-time status verification across manufacturers, wholesalers, pharmacies, hospitals, and repositories. The approach separates responsibilities: manufacturers and marketing authorization holders generate and upload data; supply-chain participants perform required verification; and dispensing points decommission the pack. The model protects patients by making simple reuse of a legitimate serial number more likely to be detected when the duplicate is scanned.

**Strengths.**

securPharm's strongest feature is a clear and enforceable end-to-end verification process. The unique identifier connects a physical pack to a repository record, while decommissioning changes its status at the point of supply. The system also shows how governance, technical specifications, and operational responsibilities must align: a barcode alone is not a traceability system, and a repository alone cannot compensate for poor code quality or missing manufacturer data. Mature coding rules, repository interfaces, and defined exception handling reduce ambiguity for implementers.

The system further illustrates privacy and commercial-confidentiality considerations in multi-party architecture. Verification can occur without exposing all commercial transactions to every participant. This principle is relevant to Kenya, where organizations may resist a design that unnecessarily centralizes sensitive business information. Role separation, limited disclosure, auditable status changes, and controlled regulator access are therefore useful architectural lessons.

**Weaknesses and relevance to the proposed study.**

securPharm is primarily a medicine-verification system, not a complete chain-of-custody ledger for every commercial movement. Its central question is whether a pack's identifier and status are valid at designated verification points. It does not, by itself, provide a small enterprise with all functions needed for internal batch creation, stock reconciliation, dispatch-to-receipt matching, behavioural analysis, or a Kenya-specific compliance-readiness matrix. It also assumes that pharmaceutical companies possess the equipment, software, expertise, and quality processes required to generate, print, inspect, upload, and maintain large volumes of serial data.

These assumptions make direct reproduction inappropriate for a resource-constrained capstone and for smaller enterprises that may be beginning their digital transition. Research on Irish manufacturing sites found that serialization imposed substantial capital and operating costs and affected packaging-line availability, illustrating that implementation burden is not trivial even in a mature market (O'Mahony et al., 2024). The proposed platform inherits securPharm's principles of unique identification, controlled status changes, and exception investigation, but it narrows the implementation to affordable enterprise-side traceability and compliance preparation rather than attempting to reproduce a national European repository.

## 2.1.3 Nigeria's NAFDAC Pharmaceutical Traceability and Mobile Authentication Service Framework
**System/framework:** NAFDAC Mobile Authentication Service and Pharmaceutical Products Traceability Framework

**Country:** Nigeria

**URL/source:** NAFDAC MAS Guidelines and Pharmaceutical Products (Traceability) Regulations, 2024 (nafdac.gov.ng)

Nigeria provides a useful African case because it shows a progression from consumer authentication toward regulated supply-chain traceability. The National Agency for Food and Drug Administration and Control introduced the Mobile Authentication Service (MAS) in 2010 as one response to substandard and falsified medicines. Under MAS, a consumer scratches a panel to reveal a one-time personal identification number, sends the number by SMS to a short code, and receives a response stating that the product is genuine or suspected to be fake. Following the pilot, NAFDAC deployed the scheme for antimalarial and antibiotic medicines and accredited multiple service providers (NAFDAC, 2023).

MAS was designed around accessibility. It works with ordinary mobile phones, does not require a smartphone application, and involves the consumer at the point of purchase. The framework can therefore extend authentication beyond formal pharmacies and sophisticated scanning environments. It also distributes service provision among approved technology companies, which reduces dependence on a single vendor. As an anti-counterfeiting measure, this approach is valuable because it gives a purchaser an immediate signal and creates a channel through which suspicious products can be reported.

Nigeria has subsequently established a broader legal basis for traceability. The Pharmaceutical Products (Traceability) Regulations, 2024 define traceability in relation to the history, application, and location of a pharmaceutical product and impose obligations connected to unique identification and supply-chain records (Federal Republic of Nigeria, 2024). NAFDAC guidance also identifies GS1 standards as a common language for products, locations, and data exchange. This shift reflects an important distinction: a consumer authentication response can indicate whether a code is recognized, whereas end-to-end traceability requires master data, transaction data, and events that record how a product moved through legitimate parties.

**Strengths.**

MAS demonstrates the value of selecting technology that fits local infrastructure and user capability. SMS offers broad reach, a simple interaction, and low equipment requirements. The later traceability regulations strengthen this approach by moving beyond isolated verification toward standardized identification and accountable supply-chain records. Nigeria's experience therefore shows that consumer engagement and enterprise traceability can coexist, while also showing why policy, provider accreditation, and common data standards are necessary.

The Nigerian framework is particularly relevant to Kenya because both countries must serve a diverse pharmaceutical market containing multinational firms, local manufacturers, large distributors, small wholesalers, and retail outlets with unequal technical capacity. A phased model can protect accessibility while progressively increasing the granularity and quality of data. The use of global standards also reduces the risk that a national system becomes technically isolated from manufacturers and trading partners in other countries.

**Weaknesses and relevance to the proposed study.**

Consumer authentication is not equivalent to full chain-of-custody control. A valid code may confirm that an identifier was issued, but it does not by itself show every dispatch, receipt, aggregation, return, or transfer associated with the product. Scratch-code schemes can also be limited by consumer participation, message delivery, provider coverage, and the separation of authentication data from an enterprise's operational records. The existence of multiple service providers further makes governance and interoperability essential.

The broader 2024 traceability framework addresses some of these limitations at regulatory level, but rules do not automatically provide each smaller organization with affordable internal software. The proposed platform therefore draws on MAS's accessibility principle and NAFDAC's move toward standardized traceability while adding enterprise batch management, custody events, forward and backward recall queries, deterministic reconciliation, behavioural anomaly review, and compliance evidence. It is not designed as a consumer authenticity service and does not claim to issue official GS1 identifiers.

## 2.1.4 Summary of Comparison of the Systems
Table 2.1 compares the three existing approaches with the proposed platform using criteria that are directly relevant to pharmaceutical traceability. The entries describe the primary documented role of each system; a term such as 'limited' or 'not primary' does not imply that participating organizations cannot provide the capability through another connected system.

**Table 2.1  
Comparison of Existing Systems and the Proposed Platform**

| **Criterion**                 | **Pulse by NABP**                                           | **securPharm**                                                              | **Nigeria MAS and traceability**                               | **Proposed platform**                                                                |
|-------------------------------|-------------------------------------------------------------|-----------------------------------------------------------------------------|----------------------------------------------------------------|--------------------------------------------------------------------------------------|
| Primary layer                 | Inter-organizational communication and trace requests       | National/EU pack verification                                               | Consumer authentication plus regulatory traceability           | Enterprise operations and compliance readiness                                       |
| Main users                    | Manufacturers, distributors, dispensers, regulators         | Manufacturers, wholesalers, pharmacies, hospitals                           | Consumers, authorization holders, providers, regulator         | Small and mid-size manufacturers/distributors and auditors                           |
| Unique serialization          | Uses partner/source data; not its main creation function    | Yes, package-level                                                          | MAS uses unique PINs; regulations broaden identification       | Creates structurally valid test/company-configured serial records                    |
| GS1 alignment                 | Supports interoperable DSCSA ecosystem                      | GS1 NTIN option and regulated DataMatrix model                              | GS1-based direction in traceability framework                  | GTIN, GLN, SSCC and AI validation; EPCIS-like event mapping                          |
| Custody/events                | Trace and communication workflows                           | Limited: verification/status model is primary                               | Broader framework; MAS alone is limited                        | Dispatch, receipt, return, reversal, recall and audit events                         |
| Recall support                | Standardized trace requests                                 | Pack status verification assists investigation                              | Framework supports traceability; MAS is authentication-focused | Forward/backward batch and serial queries with quantities                            |
| Reconciliation rules          | Not the primary documented function                         | Repository/status checks, not enterprise stock reconciliation               | Not a primary MAS function                                     | Explainable quantity, sequence, expiry, duplicate and completeness rules             |
| Behavioural anomaly review    | Not the primary documented function                         | Not the primary documented function                                         | Not the primary MAS function                                   | Isolation Forest ranks unusual transactions for investigation                        |
| Compliance view               | DSCSA workflows and partner communication                   | Compliance through regulated verification process                           | Regulatory obligations and provider requirements               | Requirement-evidence-status matrix for enterprise readiness                          |
| Kenyan relevance              | Piloted in Kenya and Uganda                                 | Mature foreign reference model                                              | African accessibility and policy comparison                    | Designed for small and mid-size Kenyan pharmaceutical manufacturers and distributors |
| Key limitation for this study | Requires reliable participant data; not a full internal ERP | High-capability national environment; verification is narrower than custody | Authentication does not equal end-to-end custody               | Prototype, synthetic evaluation, and no live national integration                    |

The comparison shows that the existing projects solve different layers of the same problem. Pulse provides cross-organizational connectivity and trace-request workflows; securPharm provides mature package verification and decommissioning within a regulated repository network; and Nigeria's MAS provides accessible consumer authentication while the newer regulations establish a broader traceability direction. The proposed platform does not replace these national or network functions. Its contribution is to combine the internal controls that a small or mid-size Kenyan manufacturer or distributor needs before it can reliably participate in a wider traceability ecosystem.

# 2.2 Literature Review Based on Research Objectives
The discussion is organized around the four objectives established in Chapter One. Section 2.1 addresses Objective 1 by analysing existing pharmaceutical traceability and compliance approaches and identifying limitations relevant to smaller Kenyan enterprises. Sections 2.2.1 to 2.2.3 provide the standards, event-data, recall, and implementation evidence needed for Objective 2, which concerns the system architecture. Sections 2.2.4 and 2.2.5 support Objective 3 by examining the deterministic reconciliation and machine-learning components to be implemented. The evaluation implications of each topic, including rule correctness, usability, precision, recall, and F1 score, connect the review to Objective 4. This structure keeps the literature review focused on evidence that informs a specific design or evaluation decision rather than presenting an unrelated catalogue of technologies.

## 2.2.1 GS1 Standards and Pharmaceutical Traceability
Traceability requires consistent answers to two related questions: what object is being identified and what happened to it. GS1 standards separate identification, data capture, and data sharing so that different organizations can interpret the same information. Trade items can be identified by a Global Trade Item Number (GTIN), locations and parties by a Global Location Number (GLN), and logistics units by a Serial Shipping Container Code (SSCC). These identifiers become more useful when combined with production attributes such as batch or lot number, expiry date, and serial number (GS1, 2017).

In healthcare, GS1 DataMatrix is commonly used on saleable packs because a small two-dimensional symbol can encode a GTIN and variable attributes. Application Identifier 01 denotes the GTIN, AI 10 the batch or lot, AI 17 the expiry date, and AI 21 the serial number. GS1-128 can carry similar structured data on logistics labels, while an SSCC identifies a particular logistics unit. The data carrier is therefore not the identifier itself; it is a machine-readable means of capturing standardized data. This distinction prevents a common design error in which a system prints a visually plausible barcode without validating the length, check digit, syntax, or ownership of the underlying identifier (GS1, n.d.-a).

A standards-aligned prototype must also distinguish structural correctness from authority. GS1 company prefixes and official GTIN allocations are issued through GS1 member organizations. A university project can validate Application Identifier structure and generate demonstration codes from configured test data, but it should not claim that those codes are officially allocated identifiers. The proposed platform therefore stores the organization's configured identification data, validates format, separates test and production modes, and treats official allocation as an external governance process.

Identification alone is insufficient for traceability. The GS1 Global Traceability Standard describes Critical Tracking Events, such as commissioning, packing, shipping, receiving, and transforming, together with Key Data Elements that explain each event. EPCIS provides a shared event model that answers what, when, where, and why for the objects involved. Its event types can represent an observed object, an aggregation relationship, a transaction association, or a transformation (GS1, n.d.-b; GS1, n.d.-c). This event-centered perspective is directly relevant to a custody ledger because it models a product's history as a sequence of accountable observations rather than as a single mutable status field.

For the proposed platform, these standards shape the data model without requiring full national EPCIS infrastructure. Products, batches, serialized units, locations, parties, and logistics units are separate entities. Custody records carry an event time, recording time, event type, source, destination, quantity, responsible actor, and business meaning. This structure supports future mapping to EPCIS-like exports while keeping the first implementation proportionate to an academic project. It also supports Objective 2 by giving the architecture a standards-based vocabulary that can later interoperate with Kenyan regulatory systems.

## 2.2.2 Serialization, Chain of Custody, and Recall Management
Serialization assigns a unique identifier to an individual saleable unit, while lot-level traceability identifies a group produced under common conditions. Lot-level records are useful for quality control and recall, but item-level serialization adds the ability to distinguish two packs from the same batch. This granularity can support verification, duplicate detection, status control, and more precise recall accounting. It also increases data volume and operational burden, which is why phased national programmes often begin with batch and expiry information before requiring universal package-level serialization (WHO, 2021).

A chain of custody records who controlled a product and how that control changed. Relevant events include commissioning, packing, dispatch, receipt, return, destruction, and dispensing. A defensible custody model should preserve original evidence: when a correction is required, the preferred pattern is a linked reversal or supplementary event rather than silent alteration of the original record. The event log should distinguish the time at which the business event occurred from the time at which it was recorded, and it should retain the actor and source system. These properties improve auditability and allow later reconciliation.

Traceability is bidirectional. Backward tracing follows a product from a current location to its source, while forward tracking identifies the downstream parties and locations that received affected units. GS1 notes that standardized product and location identifiers support precise recall, and its traceability model links recalls to reliable event and transaction data (GS1, 2017). In practice, a recall query must identify the affected batch or serial range, locate related dispatch and receipt events, calculate quantities at each node, and record the status of response actions.

A graph representation is helpful because pharmaceutical distribution is rarely a simple line. A batch may be divided across multiple distributors, combined into logistics units, returned, or redistributed. In the proposed platform, relational tables remain the system of record, but the application can project parties and custody events into a directed graph for forward and backward exploration. This approach supports Objective 3 without requiring a separate graph database. Query results should show evidence and quantities rather than merely drawing connections, because a visually attractive graph is not useful if the underlying event relationships are incomplete.

Recall performance depends on data quality before the incident. Missing locations, inconsistent product codes, delayed receipt confirmation, or overwritten records will weaken any query. The literature therefore supports validation at data-entry and event-capture time, not only when a recall occurs. Required fields, referential integrity, permitted status transitions, and immutable audit records are practical controls that increase the reliability of later recall and compliance evidence.

## 2.2.3 Challenges of Existing Pharmaceutical Traceability Systems
**Cost and operational burden.**

Serialization involves more than software. Organizations may need printing and inspection equipment, line integration, scanners, network connectivity, master-data governance, data storage, staff training, and continuing support. WHO recommends explicit costing and sustainability analysis because traceability costs can affect stakeholders and access to medicines (WHO, 2021). O'Mahony et al. (2024) similarly found substantial costs and production effects across Irish pharmaceutical sites. These findings make affordability and phased functionality central requirements for a system targeting smaller Kenyan enterprises.

**Interoperability and fragmentation.**

A traceability chain is only as connected as its participants. Organizations may use different product identifiers, event names, file structures, and communication methods. Ringsberg and Stefansson (2020) identify interoperability as a significant challenge in pharmaceutical traceability, particularly where organizational and technical boundaries intersect. Common standards reduce semantic differences, but implementation profiles, governance, and conformance testing are still required. The proposed platform therefore uses a normalized event vocabulary and preserves an export layer rather than binding core records to one external interface.

**Data quality and timeliness.**

Incorrect identifiers, duplicate serials, missing timestamps, unmatched dispatches, and late entries can make a technically connected system unreliable. GS1's global standard emphasizes that inaccurate data shared by one partner can harm trace requests and recall activity across the chain (GS1, 2017). Automated syntax checks cannot establish that a physical shipment actually occurred, so digital controls must be combined with accountable roles, scan procedures, and exception review. The architecture should therefore expose validation results and unresolved discrepancies instead of hiding them behind a single compliance score.

**Unequal readiness and connectivity.**

National programmes include organizations with very different resources. WHO's country-experience review notes that the evidence base for implementation remains limited and that countries must adapt traceability to their capacity and supply-chain conditions (WHO, 2025). Smaller firms may rely on spreadsheets or paper records, lack integration staff, or operate in locations with intermittent connectivity. A web platform can lower deployment overhead, but it does not eliminate these constraints. Simple workflows, bulk import, clear error messages, and a staged adoption path are therefore more credible than assuming immediate fully automated scanning.

**Security, privacy, and commercial sensitivity.**

Traceability records reveal supplier relationships, volumes, product movement, and exceptions. Centralizing more information than necessary may create security risk and reduce participation. Systems need role-based access, strong authentication, encrypted transport, audit logging, retention rules, and separation between organizational data. Regulators may require evidence, but this does not mean every trading partner should see all records. The proposed system uses organization-scoped access and explicit export or reporting functions, while its architecture leaves national exchange governance outside the prototype.

**Scope mismatch between authentication and operational traceability.**

Consumer verification and point-of-dispensing authentication answer valuable questions, but they do not automatically reconcile inventory or reconstruct every custody transfer. Conversely, an internal enterprise ledger cannot establish a national trust framework by itself. This scope distinction connects the reviewed challenges to the project objectives: Objective 1 establishes the limitations of existing approaches; Objective 2 responds with a bounded enterprise architecture; Objective 3 implements reconciliation and anomaly-detection controls; and Objective 4 tests their correctness, performance, and usability rather than assuming effectiveness. The project therefore complements external verification and regulatory infrastructure instead of presenting its enterprise platform as a national repository.

## 2.2.4 Rules-Based Reconciliation and Compliance Monitoring
Deterministic rules are appropriate when the condition being tested is objectively defined. Examples include a dispatch quantity greater than available stock, a receipt with no corresponding dispatch, a sale recorded before receipt, use of a duplicate serial identifier, movement of expired stock, or absence of a required data element. These are not predictions. The system can show the violated rule, the records involved, and the expected condition, which makes the finding reproducible and suitable for correction or audit.

Reconciliation compares related records and quantities across events. At minimum, the system should track opening quantity, additions, removals, reversals, returns, losses, and closing balance for a batch or serialized population. Dispatch and receipt records can be paired using shipment references, parties, products, and time windows. A mismatch may result from an operational error, delayed entry, damaged goods, partial delivery, or misconduct; the rule establishes the inconsistency but does not determine motive. This evidence-based wording is important in a regulated system.

Rules also support data quality before exchange. Identifier validation can check required Application Identifiers, date format, check digits, uniqueness within the organization, and the relationship between a serial and its product. Event validation can enforce permitted transitions and required actors. These controls reduce the risk that invalid internal records are propagated to external networks. They also give users immediate feedback, which is more useful than discovering the error when responding to a recall or regulator request.

Compliance monitoring should be transparent. A percentage labeled 'compliant' can conceal which evidence is missing and how the result was calculated. The proposed compliance-readiness matrix therefore maps each selected requirement to a rule, evidence source, result, and remediation status. A requirement may be satisfied, not satisfied, not evaluated, or not applicable. This design supports Objective 4 because correctness can be tested against prepared scenarios: given known records, the matrix should return the expected status and identify the exact evidence used.

The rules engine and compliance matrix must remain configurable because regulatory requirements and implementation phases can change. Rules should be versioned, associated with an effective date and source, and evaluated without rewriting historical results. The prototype can demonstrate this pattern with a bounded set of requirements derived from documented standards. It should avoid claiming legal certification; the output is a readiness assessment that supports internal review and should be validated against current official guidance before operational use.

## 2.2.5 Machine-Learning-Based Behavioural Anomaly Detection
Rules cannot anticipate every unusual pattern. A deterministic alert identifies a reproducible violation of a known condition, whereas a behavioural anomaly score identifies a transaction that differs from patterns in the available data. A transaction can therefore be unusual while remaining valid, and an invalid transaction may receive an ordinary anomaly score. The platform must present these findings separately, retain the evidence behind each result, and require human review before any conclusion about diversion or misconduct is recorded. Machine-learning anomaly detection consequently complements deterministic controls rather than replacing them.

Anomaly detection is commonly used where labelled examples of every problematic behaviour are scarce. Chandola et al. (2009) define anomalies as patterns that do not conform to expected behaviour and emphasize that domain interpretation is necessary. Isolation Forest is suitable for the prototype because it isolates observations through random partitions rather than estimating a complete distribution of normal data. Anomalous observations tend to require fewer partitions and therefore receive a stronger anomaly score. The method is computationally efficient and can operate without a training set containing labelled anomalies (Liu et al., 2008).

For pharmaceutical transactions, features could include quantity relative to the product and partner baseline, frequency within a time window, time since the previous event, number of counterparties, turnover velocity, proportion of reversals, and unusual source-destination combinations. Feature construction must avoid data leakage, such as using a later investigation outcome that would not have been known when the transaction occurred. Categorical relationships also require careful representation so that a new but legitimate partner is not treated as proof of wrongdoing.

The output must be described conservatively. An anomaly is an unusual pattern that requires investigation; it is not proof of diversion, counterfeiting, fraud, or regulatory breach. Legitimate seasonal demand, emergency procurement, stock redistribution, data-entry correction, or a new customer may all produce an unusual score. The interface should therefore show contributing features, relevant transactions, and an investigation status. Human review can classify the case, record a reason, and provide feedback for later analysis.

The project uses synthetic transaction data because confidential real-world enterprise data are unavailable. Normal transactions can be generated within stated distributions and labelled anomalies can be injected to test whether the model separates the designed scenarios. Precision measures the proportion of flagged records that correspond to injected anomaly labels; recall measures the proportion of injected anomalies detected; and F1 summarizes their balance. These metrics evaluate performance on the synthetic test design, not real-world ability to detect diversion. The report must therefore document the generation assumptions, train-test separation, contamination setting, threshold, and confusion matrix.

Isolation Forest should be compared with simple baselines such as z-score or interquartile-range thresholds for relevant numeric features. If a simple rule performs similarly, the additional machine-learning complexity may not be justified. Evaluation should also consider alert volume and stability because a model that flags too many routine records will be ignored. These design choices align the anomaly component with Objective 4 and keep its role subordinate to auditable business rules.

## 2.2.6 Benefits of the Proposed System
**Accessible enterprise-side data readiness.**

The platform brings product, batch, identifier, party, location, and event records into one web-based environment designed for smaller organizations. It reduces dependence on disconnected spreadsheets and makes required fields and validation rules visible. Because it uses standards-aligned structures, the same internal data can be prepared for future exchange without claiming that the prototype is already connected to a national repository.

**Improved recall and custody visibility.**

Forward and backward queries can locate affected batches and the parties that handled them. A visual custody graph helps users understand distribution paths, while the underlying event list and quantities provide audit evidence. This combination can support faster investigation and more targeted recall preparation than searching separate paper or spreadsheet records, although the benefit depends on complete and timely data capture.

**Explainable reconciliation and compliance monitoring.**

Deterministic rules identify invalid or inconsistent records and explain exactly which condition failed. The compliance-readiness matrix links a requirement to its evidence and result rather than presenting an opaque score. This improves accountability, supports corrective action, and allows the project to test correctness using known scenarios.

**Risk-focused review of unusual behaviour.**

Behavioural anomaly scores help a compliance officer prioritize technically valid transactions that differ from historical patterns. The benefit is not automated accusation; it is structured triage. By keeping the model separate from deterministic violations and requiring investigation outcomes, the design reduces the risk that statistical novelty is misrepresented as confirmed diversion.

**Modular and future-oriented architecture.**

The modules share a common database and audit trail but remain logically separate. Identifier validation, custody events, reconciliation, anomaly scoring, and compliance rules can evolve without replacing the entire application. An export and integration boundary preserves a path toward EPCIS-like exchange and future Kenyan national interfaces. This modularity also makes the prototype easier to evaluate because each component has defined inputs, outputs, and test conditions.

**Appropriate scope for the Kenyan context.**

Kenya's Pharmacy and Poisons Board has published standards emphasizing near-real-time supply-chain integrity and location visibility, while the Ministry of Health has announced national track-and-trace platforms (Ministry of Health, 2026; Pharmacy and Poisons Board \[PPB\], 2025). The proposed project responds at enterprise level and does not claim to invent a new identifier, traceability standard, or analytical algorithm. Its contribution is the context-specific integration of GS1-aligned data, auditable business rules, Isolation Forest anomaly ranking, and compliance evidence for smaller Kenyan enterprises, while official identifier allocation and national governance remain with the responsible institutions.

# 2.4 Architectural Model
Figure 2.1 presents the proposed logical architecture and distinguishes inherited or existing ecosystem components from the capabilities added or improved by the project. Grey components represent standards, regulatory requirements, trading partners, and capture devices that already exist outside the proposed platform. Blue and green components represent the web application, enterprise traceability services, analytical controls, and evidence store developed by the project. The arrows show the principal direction of data or process flow; they do not imply that the prototype is already connected to a live national repository.

![Figure 2.1 Architectural model (inherited vs new components)](assets/03-literature-review/media/image1.png)

**Figure 2.1 Architectural model (inherited vs new components): text version**

```mermaid
flowchart TD
  subgraph EXIST[Inherited or existing ecosystem - grey]
    E1[GS1 standards and identifiers]
    E2[Kenyan regulatory requirements and future national interfaces]
    E3[Trading partners and custody documents]
    E4[Barcode scanners and web browsers]
  end
  UI[Role-based web interface]
  API[API and application services]
  SER[Serialization and batch management]
  CUS[Custody, trace and recall service]
  CMP[Compliance-readiness matrix - green]
  REC[Deterministic reconciliation rules]
  ANO[Behavioural anomaly ranking - green]
  EXP[Export and integration boundary]
  DB[(PostgreSQL traceability and audit store)]
  E1 --> UI
  E4 --> UI
  E2 --> API
  E3 --> CUS
  UI --> API
  API --> SER & CUS & CMP
  CUS --> REC
  CUS --> ANO
  CMP --> EXP
  REC --> DB
  ANO <--> DB
  EXP --> DB
```

Legend: grey = inherited or existing; blue = new platform service; green = new analytical or compliance service (the compliance-readiness matrix and behavioural anomaly ranking). Arrows show principal data or process flow; they do not imply a live connection to a national repository.


*Figure 2.1. Architectural model of the proposed GS1-aligned enterprise traceability platform.*

Users interact through a role-based React web interface, while FastAPI and Python provide the API and application services defined in Chapter One. PostgreSQL stores product, batch, serial, party, location, event, alert, assessment, and append-only audit records, and scikit-learn provides the Isolation Forest implementation. The serialization, custody and recall, reconciliation, anomaly, and compliance modules remain logically separate even though they share this store. This separation preserves the difference between an objective rule violation and an unusual pattern, supports requirement-level compliance evidence, and leaves selected records available to the future export boundary.

The architecture inherits identifiers and event semantics from GS1 and receives business observations from existing scanners, browsers, and trading-partner documents. It does not issue official GS1 prefixes, replace the regulator, or assert live interoperability that has not been implemented. This separation of responsibility supports a credible prototype: internal functions can be developed and evaluated with synthetic data, while external interfaces remain explicit integration points for future work.

# 2.3 Chapter Summary
This chapter reviewed Pulse, securPharm, and Nigeria's MAS and traceability framework, and related the evidence to the four project objectives. The literature shows that effective traceability depends on standardized identifiers, reliable event records, forward and backward recall, secure exchange, clear governance, and sustainable implementation. It also identifies cost, data quality, unequal readiness, interoperability, security, and scope mismatch as constraints on adoption. The proposed architecture responds through GS1-aligned data management, custody and recall services, explainable reconciliation rules, a transparent compliance-readiness matrix, and Isolation Forest anomaly ranking. Rule violations and statistical anomalies remain distinct: the former identify reproducible condition failures, while the latter identify unusual patterns requiring investigation and do not prove diversion. The study's contribution is therefore the integration of established standards and methods for smaller Kenyan pharmaceutical enterprises, providing the foundation for the development and evaluation methodology in Chapter Three.

# References
Chandola, V., Banerjee, A., & Kumar, V. (2009). Anomaly detection: A survey. ACM Computing Surveys, 41(3), Article 15. https://doi.org/10.1145/1541880.1541882

European Medicines Agency. (2019, February 8). New safety features for medicines sold in the EU. https://www.ema.europa.eu/en/news/new-safety-features-medicines-sold-eu

Federal Republic of Nigeria. (2024). Pharmaceutical Products (Traceability) Regulations, 2024. https://nafdac.gov.ng/wp-content/uploads/Files/Resources/Regulations/REGULATIONS_2021/NAFDAC-Pharmaceutical-Products-Traceability-Regulations-2024.pdf

GS1. (2017). GS1 Global Traceability Standard (Release 2.0). https://www.gs1.org/standards/gs1-global-traceability-standard/current-standard

GS1. (n.d.-a). 2D barcodes in healthcare. https://www.gs1.org/industries/healthcare/2d-barcode-healthcare

GS1. (n.d.-b). Healthcare traceability and GS1 standards. https://www.gs1.org/industries/healthcare/traceability

GS1. (n.d.-c). EPCIS and CBV. https://www.gs1.org/standards/epcis

Liu, F. T., Ting, K. M., & Zhou, Z.-H. (2008). Isolation Forest. In 2008 Eighth IEEE International Conference on Data Mining (pp. 413-422). IEEE. https://doi.org/10.1109/ICDM.2008.17

Ministry of Health, Kenya. (2026, June 26). MoH reaffirms commitment to stronger pharmaceutical regulation and digital health transformation. https://www.health.go.ke/index.php/moh-reaffirms-commitment-stronger-pharmaceutical-regulation-and-digital-health-transformation

National Agency for Food and Drug Administration and Control. (2023). Guidelines for procurement and the management of the Mobile Authentication Service scheme in Nigeria. https://www.nafdac.gov.ng/wp-content/uploads/Files/Resources/Guidelines/PVG_GUIDELINES/NAFDAC-MAS-Guidelines-Recent.pdf

National Association of Boards of Pharmacy. (2026a, January 14). Navigating the digital future: How NABP program enhancements are empowering pharmacists and regulators. https://nabp.pharmacy/news/blog/navigating-the-digital-future-how-nabp-program-enhancements-are-empowering-pharmacists-and-regulators/

National Association of Boards of Pharmacy. (2026b, February 11). Inside the fight against falsified medications: How traceability protects patients. https://nabp.pharmacy/news/blog/inside-the-fight-against-falsified-medications-how-traceability-protects-patients/

O'Mahony, D., Lynch, A., & McDermott, O. (2024). The impact of serialisation on operational efficiency and productivity in Irish pharmaceutical sites. Therapeutic Innovation & Regulatory Science. https://doi.org/10.1007/s43441-024-00662-1

Pharmacy and Poisons Board. (2025). Standards for authentication and traceability of health products and technologies. https://web.pharmacyboardkenya.org/download/standards-for-authentication-and-traceability-of-health-products-and-technologies/

Pulse by NABP. (n.d.). Pulse by NABP. https://pulse.pharmacy/

Ringsberg, H., & Stefansson, G. (2020). Interoperability challenges in traceability of pharmaceuticals. In The 32nd Annual NOFOMA Conference, Book of Abstracts (Paper 34). Nordic Logistics Research Network. https://research.chalmers.se/en/publication/533755

securPharm e.V. (2025). securPharm coding rules. https://www.securpharm.de/wp-content/uploads/2025/10/securPharm-Codierregeln-en-GB.pdf

World Health Organization. (2021). Policy paper on traceability of medical products. https://www.who.int/publications/i/item/policy-paper-on-traceability-of-medical-products

World Health Organization. (2025). Country experiences on implementation of traceability for medical products. https://www.who.int/publications/b/76612
