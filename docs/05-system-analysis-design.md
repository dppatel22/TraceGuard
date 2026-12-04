# 4.0 Introduction

Chapters One and Two identified the need for internal traceability tools for small and mid-size pharmaceutical manufacturers and distributors in Kenya. Chapter Three set out an iterative method for developing and testing a web-based prototype with synthetic data. This chapter translates those findings into requirements and a design for the proposed platform. The design covers product and batch records, GS1-aligned identifiers, custody events, recall tracing, deterministic reconciliation, behavioural anomaly review and compliance-readiness evidence. It also defines role permissions and the relationships among application components and stored data.

The proposed platform is an enterprise prototype. It does not allocate official GS1 prefixes, issue regulatory recalls, certify legal compliance or exchange data with a live national repository. Its records and identifiers are structured for possible future exchange. The models below describe the proposed system and provide a basis for implementation and the tests specified in Chapter Three (GS1, 2017, 2022).

# 4.1 System Requirements

Requirements are stated as observable behaviors or testable constraints. Each transaction quantity uses **saleable unit packs**: one quantity unit represents one serialized pack. A serialized movement carries its pack quantity and the corresponding serial identifiers. A batch-only movement carries a pack quantity without serial links. This distinction applies to the requirements, process models and data model.

## 4.1.1 Functional Requirements

| **ID** | **Requirement**                                                                                                                                                                                                                                 | **Verification basis**                                                                                 |
|--------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------|
| FR01   | The system shall authenticate users and enforce organization-scoped, role-based access to each operation and record.                                                                                                                            | Permitted and forbidden role requests return the expected result; cross-organization access is denied. |
| FR02   | The Organization Admin shall create, deactivate and assign roles to user accounts in that organization, without authority to create stock or approve compliance findings.                                                                       | Account management tests and denied stock or assessment requests.                                      |
| FR03   | The Quality Officer shall maintain product and trading-party master records; the Compliance Officer shall review them.                                                                                                                          | Required fields, ownership and role tests.                                                             |
| FR04   | The Warehouse or Operations Officer shall create batches and, where serialization applies, unique pack serials associated with a product and batch.                                                                                             | Valid records are saved; duplicates and invalid identifier structures are rejected.                    |
| FR05   | The system shall generate and validate GS1-aligned identifier data and code content for relevant product, batch, expiry and serial fields. It shall distinguish test identifiers from officially allocated identifiers.                         | Known valid and invalid test cases; generated fields match source records.                             |
| FR06   | The Warehouse or Operations Officer shall record dispatches, receipts and linked reversal events with party, location, time, batch and pack quantity. Serialized movements shall also list affected serials.                                    | Required-field and event-sequence tests.                                                               |
| FR07   | For serialized movements, the system shall reject or flag a discrepancy when the number of distinct attached pack serials differs from the recorded pack quantity. Batch-only movements shall permit a pack quantity with no serial links.      | Mismatch, duplicate-serial and batch-only tests.                                                       |
| FR08   | The system shall preserve committed custody events and audit entries as append-only records. Corrections shall create linked reversal or corrective events.                                                                                     | Edit and delete requests are denied; a correction retains the original event.                          |
| FR09   | Authorized users shall trace a selected batch or serial backward to its recorded source and forward to recorded recipients, with an event list and custody graph.                                                                               | Prepared multi-step trace scenarios.                                                                   |
| FR10   | Only the Quality Officer or Compliance Officer shall open an internal recall or quarantine case and link affected batches or serials and trace evidence.                                                                                        | Role and case-link tests.                                                                              |
| FR11   | A deterministic rules service shall check quantity, expiry, duplicate identifier and event-order conditions and return the failed rule with supporting evidence.                                                                                | Known valid and invalid transaction scenarios.                                                         |
| FR12   | A separate Isolation Forest service shall score eligible transaction patterns and produce review alerts. An alert shall be labelled as unusual behavior, not a confirmed diversion.                                                             | Synthetic labelled test data, precision, recall, F1 and alert-rate evaluation.                         |
| FR13   | Quality and Compliance Officers shall record investigation outcomes for alerts; Warehouse Officers shall not see alerts.                                                                                                                        | Role tests and saved review outcomes.                                                                  |
| FR14   | The compliance-readiness catalogue shall retain a requirement's source, version or effective date, applicability and evidence criteria. Assessments shall show satisfied, not satisfied, not evaluated or not applicable, with linked evidence. | Expected-result scenarios and source-version checks.                                                   |
| FR15   | Read-only Auditors shall inspect authorized custody, reconciliation, anomaly, compliance and audit records without modifying them.                                                                                                              | Read succeeds and all write attempts fail.                                                             |

FR11 and FR12 produce different findings. A failed deterministic rule identifies a reproducible condition violation. A model alert identifies a statistically unusual pattern requiring human review. The system shall not convert either finding into an accusation or a regulatory decision (Chandola et al., 2009; Liu et al., 2008).

## 4.1.2 Non-Functional Requirements

| **ID** | **Quality requirement**                                                                                                                                                           | **Proposed acceptance check**                                                                                      |
|--------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------|
| NFR01  | Security: credentials shall be stored as password hashes; authenticated requests shall be checked against role and organization scope.                                            | Authentication, session and access-control tests, including direct API requests.                                   |
| NFR02  | Transport and secrets: deployed browser-to-API traffic shall use HTTPS; secrets and database credentials shall be held outside source code.                                       | Deployment configuration and network inspection.                                                                   |
| NFR03  | Integrity: committed custody and audit records shall remain available after reversal; database constraints shall enforce unique identifiers and valid references.                 | Mutation attempts, reversal tests and database constraint tests.                                                   |
| NFR04  | Usability: each role shall see relevant actions and clear validation messages; selected tasks shall be tested through walkthroughs.                                               | Task completion, time, error count and issue log.                                                                  |
| NFR05  | Performance: product lookup, event recording and trace queries shall be measured at fixed dataset sizes and simulated loads, reporting median and 95th-percentile response times. | Repeatable load-test report with environment, load and errors stated. No unsupported production target is assumed. |
| NFR06  | Reliability: database migrations, health checks, backup access and restoration procedure shall be checked before evaluation.                                                      | Deployment checklist and restoration exercise where the hosting environment permits it.                            |
| NFR07  | Maintainability: identifier validation, custody, rules, anomaly analysis and compliance assessment shall have separate service responsibilities and automated tests.              | Module review and unit or integration test results.                                                                |
| NFR08  | Compatibility: the React interface shall be checked in the current browsers available to the project, and the API shall use documented data contracts.                            | Browser walkthroughs and API contract tests.                                                                       |
| NFR09  | Auditability: security-sensitive and business actions shall record actor, organization, action, time and relevant record reference without placing secrets in logs.               | Audit scenarios and log inspection.                                                                                |

These checks follow the evaluation approach in Chapter Three and relevant quality and security categories in ISO/IEC 25010:2023 and OWASP ASVS (ISO, 2023; OWASP Foundation, 2021). Numeric service-level promises are not inferred from the university prototype's generic examples.

# 4.2 Requirements Traceability

| **Project objective from Chapter One**                      | **Design response**                                                               | **Main evaluation evidence**                   |
|-------------------------------------------------------------|-----------------------------------------------------------------------------------|------------------------------------------------|
| Objective 1: analyze current approaches and limitations     | Scope boundary, stakeholders and requirements derived from Chapters One to Three  | Source-to-requirement review                   |
| Objective 2: design the architecture                        | Architecture, use cases, process models, class model, DFDs, ERD and sequences     | Consistency review across models               |
| Objective 3: develop the platform and analytical components | FR01–FR15 and the separated rules and anomaly services                            | Unit, integration and system tests             |
| Objective 4: evaluate performance, accuracy and usability   | NFR checks, prepared rule cases, anomaly metrics and expected compliance outcomes | Chapter Three test matrix and recorded results |

The models use the same core objects: Organization, User, Product, TradingParty, Location, Batch, PackSerial, Movement, MovementSerial, CustodyEvent, RuleFinding, AnomalyAlert, RecallCase, ComplianceRequirement, ComplianceAssessment and AuditEntry. A movement describes a dispatch or receipt and its pack quantity. Its committed event and any subsequent reversal form an auditable history.

The initial catalogue will use clearly labelled **illustrative checks**, subject to confirmation against the cited source text before implementation. Examples are: whether a product record contains its GS1-aligned identifier fields; whether batch, expiry and serial data are present when required by the selected identification workflow; whether dispatch and receipt events retain product, location and time evidence; and whether an affected batch can be traced to recorded recipients. GS1's traceability and EPCIS standards inform the identifier and event checks (GS1, 2017, 2022). PPB guidance informs the Kenyan authentication and traceability context (PPB, 2025). These examples do not assign an unverified legal deadline or imply PPB certification. Each configured check must store its exact source passage, version and effective date for later review.

# 4.3 Stakeholders

| **Stakeholder**                                  | **Relationship to the prototype**                                                                    | **Main interest**                                                      |
|--------------------------------------------------|------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------|
| Organization Admin                               | Internal user; manages accounts and roles                                                            | Controlled account access and continuity of operation                  |
| Warehouse or Operations Officer                  | Internal user; creates stock identifiers and records movement                                        | Accurate pack quantities, serial lists and dispatch or receipt history |
| Quality Officer                                  | Internal user; maintains master data, reviews findings and opens internal recall or quarantine cases | Product integrity, investigation and affected-stock tracing            |
| Compliance Officer                               | Internal user; reviews records, findings and requirement evidence; may open a case                   | Explainable checks and documented readiness                            |
| Auditor                                          | Internal read-only user                                                                              | Inspectable, unaltered evidence and history                            |
| External trading partners                        | Represented as party and location records; no login in this prototype                                | Correct attribution of movements and trace results                     |
| PPB and future national traceability authorities | Regulatory context, not connected users                                                              | Possible future availability of structured enterprise evidence         |
| Developer or maintainer                          | Builds and maintains the prototype                                                                   | Testable modules, migration and deployment controls                    |

Role permissions are detailed below. “View” means access within the user's organization. The Organization Admin's access to custody history does not confer authority to review findings or change stock. An Auditor cannot perform business actions.

| **Action**                                | **Admin** | **Compliance** | **Warehouse** | **Quality** | **Auditor** |
|-------------------------------------------|-----------|----------------|---------------|-------------|-------------|
| Manage user accounts and roles            | Manage    | No             | No            | No          | No          |
| Product and trading-party records         | No        | Review         | No            | Manage      | View        |
| Create batches and serials                | No        | View           | Create        | Review      | View        |
| Dispatch, receipt and reversal events     | No        | View           | Record        | Review      | View        |
| Custody history and trace results         | View      | View           | View          | View        | View        |
| Open internal recall or quarantine case   | No        | Yes            | No            | Yes         | No          |
| Reconciliation findings                   | No        | Review         | No            | Review      | View        |
| Anomaly alerts and investigation outcomes | No        | Review         | No            | Review      | View        |
| Compliance evidence and assessments       | No        | Assess         | No            | Assess      | View        |
| Security and custody audit history        | No        | View           | No            | View        | View        |

# 4.4 System Models

The following figures show the proposed system from complementary structural, process and interaction perspectives. Each figure is followed by an explanation of its role in the design.

## 4.4.1 System Architecture

![Figure 4.1 System architecture](assets/05-system-analysis-design/media/image1.png)

**Figure 4.1 System architecture: text version**

```mermaid
flowchart TD
  U[Organisation users in browser] --> W[React web interface on Vercel]
  S[Trading-partner documents and scanner input] -->|entered or captured by authorised user| W
  W -->|HTTPS requests| A[FastAPI application on Render]
  subgraph SVC[Application services]
    S1[Authentication and role checks]
    S2[Master data and serialization]
    S3[Custody and recall tracing]
    S4[Deterministic reconciliation]
    S5[Isolation Forest scoring]
    S6[Versioned compliance assessment]
    S7[Audit writer]
  end
  A --> S1 & S2 & S3 & S4 & S5 & S6 & S7
  S1 & S2 & S3 & S4 & S5 & S6 & S7 --> DB[(PostgreSQL on Render)]
  DB -.->|structured records for possible future export| F[Future national or EPCIS-like integration boundary]
```

Notes: the dotted edge is future work, not a live interface. Scanner input is part of the user's capture workflow, not a trading-partner login. All seven services share one PostgreSQL database but keep separate responsibilities.


**Figure 4.1. Proposed platform system architecture.** The browser interface calls an organization-scoped API. Logical services share PostgreSQL but retain separate responsibilities. The dotted export boundary is future work, not a live interface. Scanner input is part of the user's capture workflow, not a trading-partner login.

## 4.4.2 Use Case Diagram

![Figure 4.2 Use case diagram](assets/05-system-analysis-design/media/image2.png)

**Figure 4.2 Use case diagram: text version**

Actors and the use cases they connect to. Arrow routing in the original figure is dense, so if this list ever disagrees with the role permission table in section 4.3, the table wins.

| Actor | Use cases |
| --- | --- |
| Organisation Admin | Manage users and roles; View custody trace |
| Warehouse Officer | Create batches and serials; Record dispatch or receipt; Record reversal; View custody trace |
| Quality Officer | Maintain master records; Open internal recall or quarantine case; Review rules and alerts; Assess readiness; Inspect read-only evidence; View custody trace |
| Compliance Officer | Open internal recall or quarantine case; Review rules and alerts; Assess readiness; Inspect read-only evidence; View custody trace |
| Auditor | Inspect read-only evidence; View custody trace |

Include relationships: "Record dispatch or receipt" includes "Run deterministic rules" and includes "Validate pack quantity and serials". Trading partners and regulators are not actors.


**Figure 4.2. Role-based use cases for the proposed platform.** The system boundary consists of the displayed use cases. Trading partners and regulators are absent as actors because they do not log in. The diagram's “review rules and alerts” use case contains distinct views and outcomes.

## 4.4.3 Flowcharts

![Figure 4.3 Dispatch capture flowchart](assets/05-system-analysis-design/media/image3.png)

**Figure 4.3 Dispatch capture flowchart: text version**

```mermaid
flowchart TD
  Start([Start dispatch]) --> In[Enter batch, recipient, location, pack quantity and time]
  In --> V{Required fields and role valid?}
  V -- No --> Err[Show error; do not commit]
  V -- Yes --> Ser{Serialized movement?}
  Ser -- Yes --> Att[Attach distinct pack serials]
  Att --> Cnt{Serial count equals pack quantity and serials eligible?}
  Cnt -- No --> Err
  Cnt -- Yes --> Rules
  Ser -- No --> Rules[Apply deterministic quantity, expiry and sequence rules]
  Rules --> Blk{Blocking rule violation?}
  Blk -- Yes --> Err
  Blk -- No --> Commit[Commit movement and append custody and audit events]
  Commit --> Ref[Show reference and recorded result]
  Ref --> End([End])
  Err --> End
```

Per the caption: batch-only dispatches have no attached serials but still pass pack-quantity and event checks. A correction after commitment takes the reversal path rather than editing the committed record (the reversal path is not drawn in the figure).


**Figure 4.3. Dispatch capture flowchart.** Batch-only dispatches have no attached serials but still pass pack-quantity and event checks. A correction after commitment takes the reversal path rather than changing the committed record.

![Figure 4.4 Trace and internal case flowchart](assets/05-system-analysis-design/media/image4.png)

**Figure 4.4 Trace and internal case flowchart: text version**

```mermaid
flowchart TD
  Start([Start review]) --> Sel[Select batch or serial and trace direction]
  Sel --> Get[Retrieve ordered custody events and parties]
  Get --> Show[Display event list and custody graph]
  Show --> Open{Open internal recall or quarantine case?}
  Open -- No --> End([End])
  Open -- Yes --> Role{Quality or Compliance role?}
  Role -- No --> Rej[Reject case creation]
  Role -- Yes --> Rec[Record case, affected stock, reason and trace evidence]
  Rec --> Aud[Append audit entry]
  Aud --> End
```

Viewing a trace is available to all five roles; opening a case is restricted to Quality and Compliance Officers.


**Figure 4.4. Trace and internal case flowchart.** Viewing a trace is available to all five roles; opening a case is restricted to Quality and Compliance Officers.

## 4.4.4 Class Diagram

![Figure 4.5 Class diagram](assets/05-system-analysis-design/media/image5.png)

**Figure 4.5 Class diagram: text version**

```mermaid
classDiagram
  class Organisation {
    +id
    +name
  }
  class User {
    +id
    +organisationId
    +role
    +active
  }
  class Product {
    +id
    +gtin
    +name
    +packUnit
  }
  class TradingParty {
    +id
    +name
    +partyType
  }
  class Location {
    +id
    +partyId
    +gln
  }
  class Batch {
    +id
    +productId
    +lot
    +expiry
    +packQuantity
  }
  class PackSerial {
    +id
    +batchId
    +serial
    +status
  }
  class Movement {
    +id
    +batchId
    +fromLocationId
    +toLocationId
    +packQuantity
    +mode
    +record()
  }
  class MovementSerial {
    +movementId
    +packSerialId
  }
  class CustodyEvent {
    +id
    +movementId
    +eventType
    +occurredAt
    +reversesEventId
    +append()
  }
  class RuleFinding {
    +id
    +eventId
    +ruleCode
    +evidence
  }
  class AnomalyAlert {
    +id
    +eventId
    +score
    +reviewOutcome
  }
  class AuditEntry {
    +id
    +actorId
    +action
    +occurredAt
    +recordRef
  }
  class RecallCase {
    +id
    +caseType
    +status
    +open()
  }
  class ComplianceRequirement {
    +id
    +source
    +version
    +effectiveDate
    +criterion
  }
  class ComplianceAssessment {
    +id
    +requirementId
    +status
    +evidenceRef
  }
  Organisation "1" --> "many" User
  Organisation "1" --> "many" Product
  Organisation "1" --> "many" TradingParty
  User "1" --> "many" AuditEntry
  Product "1" --> "many" Batch
  TradingParty "1" --> "many" Location
  Batch "1" --> "many" PackSerial
  Batch "1" --> "many" Movement
  PackSerial "1" --> "zero or many" MovementSerial
  Movement "1" --> "zero or many" MovementSerial
  Movement "1" --> "one or many" CustodyEvent
  CustodyEvent "1" --> "zero or many" RuleFinding
  CustodyEvent "1" --> "zero or many" AnomalyAlert
  ComplianceRequirement "1" --> "zero or many" ComplianceAssessment
```

Notes: MovementSerial links a serialized movement to each pack serial and is empty for a batch-only movement. RecallCase has no drawn associations here; case-to-stock links (CASE_BATCH) and assessment-to-evidence links are in the ERD.


**Figure 4.5. Principal domain classes and associations.** Classes represent the domain and application behaviour, whereas the ERD below specifies stored keys and relationships. MovementSerial allows a serialized movement to link each pack serial; it is empty for a batch-only movement. Case-to-stock and assessment-to-evidence links are detailed in the ERD.

## 4.4.5 Data Flow Diagrams

### 4.4.5.1 Context Diagram (Level 0)

![Figure 4.6 Context DFD (Level 0)](assets/05-system-analysis-design/media/image6.png)

**Figure 4.6 Context DFD (Level 0): text version**

Single process **0 Pharmaceutical Traceability Platform** with five external entities (all internal roles). Trading partners are data values, not entities; there is no national-system flow.

| External entity | Into the platform | Out of the platform |
| --- | --- | --- |
| Organisation Admin | account and role changes | account status and custody view |
| Warehouse Officer | batch, serial and movement data | validation and trace results |
| Quality Officer | master data, review and case decisions | findings, alerts, trace and readiness evidence |
| Compliance Officer | reviews, assessments and case decisions | findings, alerts, trace and readiness evidence |
| Auditor | read-only queries | authorised evidence and history |


**Figure 4.6. Context DFD.** The five internal roles supply or receive data through the proposed platform. External trading parties are data values in movements, not connected systems. The diagram has no national-system flow because no live exchange is in scope.

### 4.4.5.2 Level 1 Diagram

![Figure 4.7 Level 1 DFD](assets/05-system-analysis-design/media/image7.png)

**Figure 4.7 Level 1 DFD: text version**

**Data stores:** D1 Organisations and users; D2 Products, parties, locations, batches and serials; D3 Movements and custody events; D4 Internal cases; D5 Rule findings and anomaly alerts; D6 Requirements and assessments; D7 Append-only audit entries.

**Processes and flows** (transcribed from the figure):

| Process | Inputs and outputs | Stores touched |
| --- | --- | --- |
| 1.0 Access management | Admin sends account changes, receives account status | read/write D1 |
| 2.0 Master and identifier records | Warehouse sends batch and serial data; Quality sends product and party data; both receive record result | read/write D2; writes D7 |
| 3.0 Custody processing | Warehouse sends dispatch, receipt or reversal; receives validation and event reference | reads D2; writes D3; writes D7 |
| 4.0 Trace and cases | Admin, Warehouse, Quality, Compliance send trace requests (Quality and Compliance also case requests); Auditor sends read-only queries; all receive trace results (case results to Quality and Compliance) | reads D3; writes D4; writes D7 |
| 5.0 Reconciliation and anomaly review | Quality and Compliance send review decisions and receive separate findings and alerts | reads D3; read/write D5; writes D7 |
| 6.0 Compliance assessment | Quality and Compliance send assessment input and receive status and evidence | reads D3 and D5; read/write D6; writes D7 |

Design rules from the caption: D3 and D5 stay distinct so an invalid rule result is never stored as a model alert. Auditor read access to D5, D6 and D7 goes through authorised query views; there is no Auditor write flow.


**Figure 4.7. Level 1 DFD.** Processes separate user administration, record creation, custody, trace cases, analytical review and compliance assessment. D3 and D5 remain distinct so an invalid rule result is never stored as a model alert. Read-only Auditor access to D5, D6 and D7 is mediated by authorised query views; no Auditor write flow exists.

### 4.4.5.3 Level 2 Diagram for Process 3.0

![Figure 4.8 Level 2 DFD for process 3.0 custody processing](assets/05-system-analysis-design/media/image8.png)

**Figure 4.8 Level 2 DFD for process 3.0 custody processing: text version**

```mermaid
flowchart LR
  WO[Warehouse Officer] -->|movement fields, pack quantity, optional serial list| P31
  D1[(D1 Users)] --> P31[3.1 Validate role and input]
  P31 -->|input rejection| WO
  P31 -->|validated request| P32[3.2 Check batch and serial eligibility]
  D2[(D2 Batches and serials)] --> P32
  P32 -->|eligibility rejection| WO
  P32 -->|eligible movement| P33[3.3 Check pack count and event rules]
  D3[(D3 Existing movements and events)] <--> P33
  P33 -->|count or rule rejection| WO
  P33 -->|failed rule and attempt reference| D5[(D5 Rule findings and anomaly alerts)]
  P33 -->|accepted movement| P34[3.4 Append movement and custody event]
  P34 --> D3
  P34 --> D7[(D7 Audit entries)]
  P34 -->|event reference| WO
  P34 -->|new event data| P35[3.5 Queue anomaly scoring]
  P35 --> D5
```

Notes: a serialized request needs a distinct serial count equal to its pack quantity; a batch-only request has no serial list. Deterministic checks happen before commitment; eligible committed events are scored separately afterwards. A reversal enters through the same process with a reference to the event it reverses.


**Figure 4.8. Level 2 DFD for custody processing.** This decomposes the Level 1 custody process. A serialized request must have a distinct serial count equal to its pack quantity; a batch-only request has no attached serial list. Deterministic checks occur before commitment. Eligible committed events may then be scored separately for unusual patterns. A reversal enters through the same process with a reference to the event it reverses.

## 4.4.6 Entity Relationship Diagram

![Figure 4.9 Logical ERD](assets/05-system-analysis-design/media/image9.png)

**Figure 4.9 Logical ERD: text version**

```mermaid
erDiagram
  ORGANISATION ||--o{ USER : has
  ORGANISATION ||--o{ TRADING_PARTY : records
  ORGANISATION ||--o{ PRODUCT : owns
  ORGANISATION ||--o{ RECALL_CASE : opens
  ORGANISATION ||--o{ AUDIT_ENTRY : contains
  ORGANISATION ||--o{ COMPLIANCE_ASSESSMENT : receives
  USER ||--o{ AUDIT_ENTRY : performs
  TRADING_PARTY ||--o{ LOCATION : has
  PRODUCT ||--o{ BATCH : has
  LOCATION ||--o{ MOVEMENT : origin_of
  LOCATION ||--o{ MOVEMENT : destination_of
  BATCH ||--o{ MOVEMENT : moved_in
  BATCH ||--o{ PACK_SERIAL : contains
  BATCH ||--o{ CASE_BATCH : included_in
  RECALL_CASE ||--o{ CASE_BATCH : affects
  MOVEMENT ||--o{ CUSTODY_EVENT : records
  MOVEMENT ||--o{ MOVEMENT_SERIAL : links
  PACK_SERIAL ||--o{ MOVEMENT_SERIAL : appears_in
  CUSTODY_EVENT ||--o{ RULE_FINDING : checked_by
  CUSTODY_EVENT ||--o{ ANOMALY_ALERT : scored_by
  COMPLIANCE_REQUIREMENT ||--o{ COMPLIANCE_ASSESSMENT : evaluated_as
  ORGANISATION {
    uuid organisation_id PK
    string name
  }
  USER {
    uuid user_id PK
    uuid organisation_id FK
    string role
    bool active
    string password_hash
  }
  TRADING_PARTY {
    uuid party_id PK
    uuid organisation_id FK
    string name
    string party_type
  }
  LOCATION {
    uuid location_id PK
    uuid party_id FK
    string gln
  }
  PRODUCT {
    uuid product_id PK
    uuid organisation_id FK
    string gtin
    string pack_unit
  }
  BATCH {
    uuid batch_id PK
    uuid product_id FK
    string lot
    date expiry_date
    int recorded_pack_quantity
  }
  PACK_SERIAL {
    uuid pack_serial_id PK
    uuid batch_id FK
    string serial
    string status
  }
  MOVEMENT {
    uuid movement_id PK
    uuid batch_id FK
    uuid from_location_id FK
    uuid to_location_id FK
    int pack_quantity
    string mode
  }
  MOVEMENT_SERIAL {
    uuid movement_id PK
    uuid pack_serial_id PK
  }
  CUSTODY_EVENT {
    uuid event_id PK
    uuid movement_id FK
    string event_type
    datetime occurred_at
    uuid reverses_event_id FK
  }
  RULE_FINDING {
    uuid finding_id PK
    uuid event_id FK
    string attempt_ref
    string rule_code
    string evidence
  }
  ANOMALY_ALERT {
    uuid alert_id PK
    uuid event_id FK
    float score
    string review_outcome
  }
  AUDIT_ENTRY {
    uuid audit_id PK
    uuid actor_id FK
    uuid organisation_id FK
    datetime occurred_at
    string action
    string record_ref
  }
  RECALL_CASE {
    uuid case_id PK
    uuid organisation_id FK
    string case_type
    string status
    uuid opened_by FK
    string trace_evidence_ref
  }
  CASE_BATCH {
    uuid case_id PK
    uuid batch_id PK
  }
  COMPLIANCE_REQUIREMENT {
    uuid requirement_id PK
    string source
    string version
    date effective_date
    string criterion
  }
  COMPLIANCE_ASSESSMENT {
    uuid assessment_id PK
    uuid requirement_id FK
    uuid organisation_id FK
    string status
    string evidence_ref
  }
```

Constraints stated in the caption below must be enforced in code or the database.


**Figure 4.9. Proposed logical ERD.** MOVEMENT.pack_quantity is a positive integer measured in saleable unit packs. MOVEMENT.mode is serialized or batch-only. A database or service constraint shall require the number of distinct MOVEMENT_SERIAL rows to equal pack_quantity for a serialized movement and to be zero for a batch-only movement. Product and batch identifiers, serials and role-scoped references require uniqueness and foreign-key checks within the organization. reverses_event_id links a later reversal to its original event without deleting it. A rule finding for a rejected attempt has an attempt reference and no committed event ID; a post-commit finding can link to an event. CASE_BATCH records affected batches; serial-level case selection can be derived from linked movement and serial records. The requirement catalogue is versioned independently of assessment results so past evidence retains its source context.

## 4.4.7 Sequence Diagrams

### 4.4.7.1 Organization Admin Sequence Diagram

![Figure 4.10 Organization Admin sequence](assets/05-system-analysis-design/media/image10.png)

**Figure 4.10 Organization Admin sequence: text version**

```mermaid
sequenceDiagram
  actor Admin as Organisation Admin
  participant UI as React interface
  participant API as FastAPI
  participant ACC as Access service
  participant DB as PostgreSQL
  Admin->>UI: Sign in and submit user role change
  UI->>API: Authenticated role-change request
  API->>ACC: Verify active session, organisation and Admin role
  ACC->>DB: Read actor and target account
  DB-->>ACC: Organisation and role records
  alt Same organisation and permitted action
    ACC-->>API: Authorised
    API->>DB: Save account change and append audit entry
    DB-->>API: Saved account reference
    API-->>UI: Account status
    UI-->>Admin: Display result
  else Invalid role or organisation scope
    ACC-->>API: Denied
    API-->>UI: Access denied
  end
```


**Figure 4.10. Organization Admin account-management sequence.** The Admin manages access but does not create stock or sign off on inspections. The API checks both role and organization scope before changing an account.

### 4.4.7.2 Warehouse User Sequence Diagram

![Figure 4.11 Warehouse dispatch sequence](assets/05-system-analysis-design/media/image11.png)

**Figure 4.11 Warehouse dispatch sequence: text version**

```mermaid
sequenceDiagram
  actor WO as Warehouse Officer
  participant UI as React interface
  participant API as FastAPI
  participant ACC as Access service
  participant CUS as Custody service
  participant RUL as Rules service
  participant DB as PostgreSQL
  participant ANO as Anomaly service
  WO->>UI: Enter dispatch, pack quantity and serials if serialized
  UI->>API: Submit movement request
  API->>ACC: Check Warehouse role and organisation
  ACC-->>API: Authorised or denied
  alt Authorised
    API->>CUS: Validate movement
    CUS->>DB: Read batch, serials and prior events
    DB-->>CUS: Records
    CUS->>RUL: Check count, expiry, quantity and sequence
    alt Invalid or blocking violation
      RUL-->>CUS: Failed rule and evidence
      CUS-->>API: Reject with explanation
      API-->>UI: Validation result
    else Valid movement
      RUL-->>CUS: Passed
      CUS->>DB: Append movement, custody event and audit entry
      DB-->>CUS: Event reference
      CUS-->>API: Committed event
      API-->>UI: Event reference and confirmation
      CUS->>ANO: Submit eligible event features for later scoring
      ANO->>DB: Store separate alert if flagged
    end
  else Denied
    API-->>UI: Access denied
  end
  UI-->>WO: Display result without anomaly alerts
```


**Figure 4.11. Warehouse dispatch sequence.** The sequence follows Level 2 process 3.0. A Warehouse Officer receives validation or commitment feedback but no anomaly alert. The model runs separately after a valid event and its result is available only to authorised reviewers.

### 4.4.7.3 Quality or Compliance Officer Sequence Diagram

![Figure 4.12 Quality or Compliance Officer sequence](assets/05-system-analysis-design/media/image12.png)

**Figure 4.12 Quality or Compliance Officer sequence: text version**

```mermaid
sequenceDiagram
  actor QC as Quality or Compliance Officer
  participant UI as React interface
  participant API as FastAPI
  participant ACC as Access service
  participant TRC as Trace and case service
  participant REV as Review and assessment service
  participant DB as PostgreSQL
  QC->>UI: Select batch or serial and forward or backward direction
  UI->>API: Submit authenticated trace query
  API->>ACC: Check active role and organisation scope
  ACC-->>API: Authorised
  API->>TRC: Trace selected stock in requested direction
  TRC->>DB: Read batch, serial, movement and custody records
  DB-->>TRC: Ordered events and connected parties
  TRC-->>API: Trace graph and event evidence
  API-->>UI: Display trace result
  QC->>UI: Open internal recall or quarantine case
  UI->>API: Submit case type, reason and affected stock
  API->>ACC: Check Quality or Compliance role and scope
  ACC-->>API: Authorised
  API->>TRC: Create case linked to affected stock and trace evidence
  TRC->>DB: Save case and append audit entry
  DB-->>TRC: Case reference
  TRC-->>API: Case result
  API-->>UI: Display case reference
  opt Review an anomaly alert
    QC->>UI: Open alert and record investigation outcome
    UI->>API: Submit alert review
    API->>REV: Check role and save outcome
    REV->>DB: Read alert and event evidence, save outcome and audit entry
    DB-->>REV: Updated alert
    REV-->>API: Review result
    API-->>UI: Display review result
  end
  opt Review a compliance assessment
    QC->>UI: Open requirement status and linked evidence
    UI->>API: Request assessment
    API->>REV: Check role and retrieve versioned requirement
    REV->>DB: Read requirement, assessment and evidence references
    DB-->>REV: Source version, status and evidence
    REV-->>API: Assessment result
    API-->>UI: Display status and evidence
  end
  UI-->>QC: Show authorised case and review results
```


**Figure 4.12. Quality or Compliance Officer trace, case and review sequence.** The officer queries custody history in either direction, opens an internal case linked to affected stock and its trace evidence, and may review an anomaly alert or compliance assessment. A model alert remains separate from a compliance status. Case creation and investigation actions are recorded in the audit history.

# 4.5 Chapter Summary

This chapter converted the project objectives and Chapter Three method into testable requirements, role permissions and system models. The proposed platform records pack quantities for both serialized and batch-only movements. Serialized movements link one distinct pack serial per recorded pack. Committed custody events and audit records remain available after correction through linked reversals. Internal recall or quarantine cases, deterministic rule findings, anomaly alerts and versioned compliance assessments have separate responsibilities and access controls. The architecture and diagrams provide a consistent basis for implementation and for the functional, security, performance and accuracy tests planned in Chapter Three.

# References

Chandola, V., Banerjee, A., & Kumar, V. (2009). Anomaly detection: A survey. *ACM Computing Surveys, 41*(3), Article 15. <https://doi.org/10.1145/1541880.1541882>

GS1. (2017). *GS1 Global Traceability Standard* (Release 2.0). <https://ref.gs1.org/standards/global-traceability/2.0.0/>

GS1. (2022). *EPCIS and CBV standard* (Release 2.0). <https://ref.gs1.org/standards/epcis/2.0.0/>

International Organization for Standardization. (2023). *ISO/IEC 25010:2023 systems and software engineering: Systems and software Quality Requirements and Evaluation (SQuaRE): Product quality model*. <https://www.iso.org/standard/78176.html>

Liu, F. T., Ting, K. M., & Zhou, Z.-H. (2008). Isolation Forest. In *2008 Eighth IEEE International Conference on Data Mining* (pp. 413–422). IEEE. <https://doi.org/10.1109/ICDM.2008.17>

OWASP Foundation. (2021). *OWASP Application Security Verification Standard 4.0.3*. <https://owasp.org/www-project-application-security-verification-standard/>

Pharmacy and Poisons Board. (2025). *Standards for authentication and traceability of health products and technologies*. <https://web.pharmacyboardkenya.org/download/standards-for-authentication-and-traceability-of-health-products-and-technologies/>
