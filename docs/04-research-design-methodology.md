**CHAPTER THREE**

**RESEARCH DESIGN AND METHODOLOGY**

# 3.0 Introduction

This chapter explains how the proposed web-based, GS1-aligned pharmaceutical traceability platform will be designed, developed and evaluated. The study uses descriptive research to examine the current traceability and compliance problem, and applied system development to produce a working prototype. An iterative Software Development Life Cycle guides the work from planning to evaluation. The chapter also defines the testing plan, security checks, data handling methods, development tools and ethical safeguards. Each SDLC stage is linked to the four project objectives so that the method remains focused on the stated research problem.

# 3.1 Locality of the Project and Beneficiaries

The project is situated in Kenya's pharmaceutical supply chain. Its main implementation context is a small or mid-size pharmaceutical manufacturer or distributor that needs an internal system for batch and serial records, custody events, recall queries, reconciliation and compliance evidence. The prototype will not operate as a national repository and will not replace the Pharmacy and Poisons Board or any future national traceability platform. It will prepare enterprise data for possible future exchange through standards-aligned identifiers and event structures.

The choice of locality reflects Kenya's move toward authentication and traceability of health products. The Pharmacy and Poisons Board standards call for traceability technology that improves visibility of product location and supply chain integrity. The project therefore focuses on functions that an enterprise can control, including product master data, batch records, serialized identifiers, dispatch and receipt events, audit history and compliance checks (Pharmacy and Poisons Board \[PPB\], 2025). GS1 guidance also treats traceability as a combination of identification, data capture and data sharing rather than a barcode alone (GS1, 2017).

The direct beneficiaries are organisation administrators, compliance officers, warehouse or operations officers, quality officers and read-only auditors. Small and mid-size manufacturers and distributors may benefit from a structured alternative to disconnected paper records and spreadsheets. Regulatory stakeholders benefit indirectly when enterprises can produce clearer trace records and compliance evidence. Patients and healthcare providers are indirect beneficiaries because better product visibility and recall readiness can support supply chain integrity. The prototype does not process patient clinical records.

# 3.2 Research Design Approach

The study combines descriptive and applied research. The descriptive part defines the problem, existing approaches, user roles, regulatory expectations and system requirements. The applied part converts these findings into a web application and evaluates whether the application performs the required tasks. This combination is suitable because the project must first understand a real compliance problem and then produce a practical software response.

## 3.2.1 Descriptive Design

Descriptive work addresses Objective 1. Evidence will be drawn from official Kenyan traceability guidance, GS1 standards, relevant system documentation and the literature reviewed in Chapter Two. The analysis will identify the information that must be recorded, the weaknesses of existing approaches for smaller enterprises and the boundaries of the proposed solution. The output will be a set of functional and non-functional requirements. No questionnaire or population survey is planned because the main unit of analysis is the traceability process and the software artefact, not attitudes within a large human population.

## 3.2.2 Applied System Development

Applied development addresses Objectives 2 and 3. The study will design the system architecture, database, interfaces, business rules and security controls, then implement them as a working prototype. The design will use GS1-aligned data structures for products, locations, logistics units and supply chain events. The Global Traceability Standard requires traceability systems to record critical tracking events and the key data that describe them. EPCIS further represents event data in terms of what happened, when, where and why (GS1, 2017, 2022). The prototype will apply these ideas without claiming formal certification or live connection to a national service.

## 3.2.3 Evaluation Design

Evaluation addresses Objective 4. The prototype will be tested with prepared scenarios and synthetic transaction data whose expected outcomes are known. Functional tests will determine whether each module returns the correct result. Performance tests will record response time and throughput under controlled loads. Security tests will check the main application controls. Usability will be assessed through task-based walkthroughs and interface checks. The anomaly model will be evaluated using precision, recall and F1 score against injected synthetic anomaly labels. The compliance-readiness matrix will be evaluated by comparing its result with an expected result prepared for each requirement scenario.

# 3.3 Software Development Life Cycle Approach

An iterative SDLC will guide development. ISO/IEC/IEEE 12207:2017 provides a common framework for defining and managing software life cycle processes, but it does not require one rigid development model (International Organization for Standardization \[ISO\], 2017). An iterative approach is appropriate here because identifier rules, custody workflows, reconciliation logic and test findings may require revision as the prototype develops. Work will still follow the lecturer's seven stages: planning, analysis, design, implementation, testing, deployment and maintenance.

## 3.3.1 Planning

Planning defines the problem, objectives, scope, users, resources and delivery schedule. It confirms that the project will build an enterprise prototype for a bounded Kenyan pharmaceutical setting and will use synthetic data. It also identifies exclusions, such as issuing official GS1 company prefixes, replacing the regulator, processing patient records or connecting to a live national repository. This stage mainly supports Objective 1 and prevents the implementation from expanding beyond the stated problem.

## 3.3.2 Analysis

Analysis converts the findings from Chapters One and Two into testable requirements. It defines the user roles, core records, event sequence, business rules, security needs and evaluation measures. Functional requirements include creating products and batches, generating structurally valid GS1-aligned data, recording custody events, tracing forward and backward, reconciling quantities, ranking unusual transactions and producing requirement-level compliance evidence. Non-functional requirements cover security, usability, performance, reliability, maintainability and compatibility. This stage supports Objectives 1 and 2.

## 3.3.3 Design

Design produces the architecture, data model, API contracts, interface layouts and test cases before full implementation. The architecture will separate the React interface, FastAPI services, PostgreSQL database, deterministic rules engine and Isolation Forest component. Role-based access control and an append-only audit history will be designed across the modules. GS1 identifiers and event fields will be represented consistently so that an export boundary can later support EPCIS-like exchange. This stage directly supports Objective 2.

## 3.3.4 Implementation

Implementation builds the planned modules in small increments. The first increment will establish authentication, roles and master data. Later increments will add serialization, custody events, recall queries, reconciliation, anomaly analysis and the compliance-readiness matrix. Unit tests will be written alongside the main rules and API functions. Version control will record changes and allow defects to be traced to a specific revision. This stage supports Objective 3.

## 3.3.5 Testing

Testing checks each increment and the integrated system. Expected results will be defined before execution so that a pass or failure is based on evidence. Defects will be recorded, corrected and retested. The final evaluation will cover functional correctness, performance, usability, compatibility, security, anomaly detection metrics and compliance matrix correctness. ISO/IEC 25010:2023 will guide the selection of relevant software quality characteristics, especially functional suitability, performance efficiency, interaction capability, reliability and security (ISO, 2023). This stage directly supports Objective 4.

## 3.3.6 Deployment

The React frontend will be deployed on Vercel, while the FastAPI backend and PostgreSQL database will be hosted on Render. Environment variables will store the backend URL, database connection details and application secrets. The deployment will use the platforms' managed frontend and Python runtimes. Database migrations, health checks, access permissions, backups and authorized test accounts will be verified before evaluation. The deployment remains an academic prototype, not a production rollout in a licensed pharmaceutical company. This stage supports Objectives 3 and 4.

## 3.3.7 Maintenance

Maintenance covers defect correction, dependency updates, backup checks, rule changes and model review after deployment. Compliance rules will include a source and effective date so that a later change does not silently alter past results. Model performance and alert volume will also be reviewed because changes in transaction patterns may reduce usefulness over time. Maintenance is limited to the project period, but the design will record the procedures needed for continued support.

![Figure 3.1 Iterative SDLC and links to objectives](assets/04-research-design-methodology/media/image1.png)

**Figure 3.1 Iterative SDLC and links to objectives: text version**

```mermaid
flowchart LR
  P[Planning: O1] --> A[Analysis: O1, O2] --> D[Design: O2] --> I[Implementation: O3] --> T[Testing: O4] --> DP[Deployment: O3, O4] --> M[Maintenance: O1-O4]
  T -.->|feedback| A
  DP -.->|feedback| D
```

Caption in the figure: feedback from testing and deployment is used to revise requirements, design and implementation. The exact feedback targets are drawn as a loop beneath the stages in the original.


*Figure 3.1. Iterative SDLC stages and their links to the project objectives.*

**Table 3.1  
SDLC Stages, Outputs and Objective Links**

| **SDLC stage** | **Main output for this project**                               | **Objective link**      |
|----------------|----------------------------------------------------------------|-------------------------|
| Planning       | Scope, risks, resources and project plan                       | Objective 1             |
| Analysis       | Requirements, roles, workflows and evaluation criteria         | Objectives 1 and 2      |
| Design         | Architecture, database, interfaces, controls and test design   | Objective 2             |
| Implementation | Working web platform, rules engine and anomaly module          | Objective 3             |
| Testing        | Functional, security, performance, usability and model results | Objective 4             |
| Deployment     | Controlled prototype environment and deployment evidence       | Objectives 3 and 4      |
| Maintenance    | Defect fixes, updates, rule versioning and model review        | Supports all objectives |

# 3.4 System Testing Plan

Testing will use a requirements traceability matrix. Each test case will contain a requirement identifier, input, procedure, expected result, actual result and status. Unit tests will check individual functions, integration tests will check communication among the interface, API, database and analytical services, and system tests will exercise complete user tasks. Failed tests will be corrected and repeated. Test evidence will include automated test reports, response-time records, screenshots where useful and defect logs.

**Table 3.2  
System Testing Areas and Acceptance Measures**

| **Test area**   | **What will be checked**                                                                      | **Main measure**                                                  |
|-----------------|-----------------------------------------------------------------------------------------------|-------------------------------------------------------------------|
| Functional      | Product, batch, identifier, custody, recall, reconciliation, anomaly and compliance workflows | Expected result obtained for every critical test case             |
| Data validation | Required fields, formats, check digits, duplicate serials, dates and permitted event sequence | Invalid records rejected with a clear message                     |
| Integration     | React, FastAPI, PostgreSQL, rules engine and model exchange data correctly                    | No loss or unintended change of data across modules               |
| Performance     | Common reads, writes, recall queries and scoring under controlled concurrent requests         | Median and 95th percentile response time; throughput; error rate  |
| Usability       | Login, batch creation, event recording, recall search, alert review and evidence retrieval    | Task completion, errors, time and observed interface problems     |
| Compatibility   | Current desktop and mobile browser layouts and common screen sizes                            | Critical tasks remain usable without clipping or blocked controls |
| Recovery        | Backup restoration, failed request handling and safe transaction rollback                     | Data restored and partial updates prevented                       |
| Model           | Isolation Forest results on labelled synthetic scenarios                                      | Precision, recall, F1 score, confusion matrix and alert volume    |
| Compliance      | Requirement-evidence-status logic for prepared cases                                          | Matrix result exactly matches the expected result                 |

## 3.4.1 Functional and Data Validation Tests

Functional cases will cover both normal and invalid workflows. Positive cases will create a product, batch and serialized units, record dispatch and receipt events, trace the affected items and produce an audit trail. Negative cases will attempt duplicate serials, invalid check digits, missing event fields, receipt before dispatch, dispatch above available quantity and movement of expired stock. The expected rule and evidence must appear in the result. Recall tests will confirm both backward tracing to the source and forward tracing to affected parties.

## 3.4.2 Performance, Compatibility and Usability Tests

Performance tests will run the same scenarios with increasing request volumes in a fixed environment. The report will state the dataset size, number of simulated users, test duration and hardware so that results are reproducible. Median and 95th percentile response times will be reported instead of a single average. Compatibility checks will cover the main current browsers available to the project. Usability will be assessed through defined tasks and a short heuristic review of clarity, consistency, feedback, error prevention and recovery. Findings will be reported as observed issues, not as claims about all Kenyan users.

# 3.5 Security Testing

Security testing is important because the platform stores commercially sensitive product, party and movement records. The test plan will use OWASP Application Security Verification Standard areas that are relevant to the prototype, including authentication, session management, access control, input validation, stored cryptography, logging, data protection and API security (OWASP Foundation, 2021). Testing will take place only in the controlled project environment.

> \- Authentication and session tests will check password controls, invalid login handling, token expiry, logout and protection against repeated attempts.
>
> \- Authorization tests will confirm that each role can perform only its approved actions and cannot read or change another organisation's records.
>
> \- Input and API tests will check malformed identifiers, injection attempts, invalid object references, unexpected fields and unsafe error messages.
>
> \- Data protection tests will check transport encryption in deployment, secure handling of secrets, password hashing, backup access and removal of sensitive values from logs.
>
> \- Integrity tests will confirm that critical custody and audit events cannot be silently edited or deleted through normal application functions.
>
> \- Dependency and configuration reviews will identify known vulnerable packages, debug settings, permissive cross-origin rules and exposed administrative endpoints.

A security finding will record the affected function, test evidence, severity, likely effect, corrective action and retest result. Automated scans will support the review but will not be treated as proof that the application is secure. High-risk findings that affect authentication, access control, data integrity or secret exposure must be corrected before the final demonstration.

# 3.6 Data Handling and Analysis

## 3.6.1 Data Sources and Preparation

The study will use three data sources. First, official standards and regulatory documents will provide identifier, event and compliance requirements. Second, system-generated logs and test reports will provide evidence about function, performance and security. Third, a synthetic generator will create transaction records for manufacturers, distributors and pharmacies. The synthetic records will include products, batches, serials, locations, dispatches, receipts, returns, reversals, quantities and timestamps. No patient data or confidential company transaction data will be used.

Normal synthetic transactions will follow stated ranges and permitted event sequences. Labelled anomaly scenarios will then be injected, such as unusual quantity, rapid repeated movement, an uncommon partner relationship or abnormal reversal frequency. Deterministic violations will be stored separately from statistical anomalies. This distinction is necessary because an invalid rule condition and an unusual pattern are not the same finding. An anomaly indicates a case for review, not proof of diversion or misconduct (Chandola et al., 2009).

## 3.6.2 Analysis of Test Results

Functional and compliance results will be summarized using counts and pass rates, supported by the failed test cases and their causes. Performance results will use median, 95th percentile and maximum response time, throughput and error rate. Usability results will use task completion, time, error count and a short issue log. Security results will be grouped by control area and severity. These measures will be interpreted within the test environment and will not be generalized to a national production deployment.

The Isolation Forest model will be fitted on a training portion of the synthetic data and evaluated on a separate labelled test portion using a fixed random seed. Precision will show the proportion of flagged records that are labelled anomalies. Recall will show the proportion of labelled anomalies that were flagged. F1 score will summarize the balance between precision and recall. A confusion matrix and the total alert rate will also be reported. Isolation Forest is suitable for this prototype because it can identify unusual observations without requiring a large labelled training set (Liu et al., 2008). The model will also be compared with a simple numeric threshold baseline where appropriate.

The compliance-readiness matrix will be tested with prepared requirement scenarios. For each scenario, the expected status and evidence will be defined before execution. The system result must match the expected status and point to the correct records. Results will use clear states such as satisfied, not satisfied, not evaluated and not applicable. The platform will describe this output as readiness evidence rather than legal certification.

## 3.6.3 Data Quality and Storage

Data quality checks will cover completeness, validity, uniqueness, consistency and sequence. Generated datasets will be versioned with their parameters and random seed. Test output will be stored with the software version that produced it. Access to the development database and backups will be limited to authorized project accounts. Data that are no longer required will be removed according to the project retention plan. These controls also support the principles of purpose limitation, data minimization, accuracy and security in Kenya's Data Protection Act, 2019 (Republic of Kenya, 2019).

# 3.7 Tools for Application Development

The tools were selected to match the architecture defined in Chapter Two and the project's available resources. All tools will be recorded with their versions in the final implementation report.

**Table 3.3  
Development and Evaluation Tools**

| **Area**         | **Tool**                                         | **Use in the project**                                                                        |
|------------------|--------------------------------------------------|-----------------------------------------------------------------------------------------------|
| Frontend         | React                                            | Role-based web interface, forms, dashboards and trace views                                   |
| Backend          | FastAPI and Python                               | REST API, validation, business rules and integration with the model                           |
| Database         | PostgreSQL                                       | Products, batches, serials, parties, locations, events, alerts and audit records              |
| Machine learning | scikit-learn                                     | Isolation Forest training, scoring and evaluation                                             |
| Testing          | pytest and API test tools                        | Unit, integration and automated endpoint tests                                                |
| Performance      | Load-testing tool selected during implementation | Controlled request load, response time, throughput and error rate                             |
| Security         | OWASP guidance and dependency scanning           | Manual control checks, configuration review and known-vulnerability checks                    |
| Version control  | Git                                              | Source history, issue-linked changes and release tagging                                      |
| Deployment       | Vercel, Render and Render PostgreSQL             | Deploy the React frontend, FastAPI backend and project database in managed cloud environments |

# 3.8 Ethical Considerations

The project will follow the ethical principles below throughout development and evaluation.

> \- Privacy and confidentiality. The prototype will use synthetic records and will not collect patient data or confidential operational data from pharmaceutical companies. If personal account data are used during demonstration, only the minimum fields needed for access control will be stored.
>
> \- Purpose limitation. Test data and logs will be used only for development, evaluation and academic reporting. Access will be restricted and sensitive values will not be placed in screenshots or public repositories.
>
> \- Accurate claims. Structurally valid GS1-aligned test identifiers will not be presented as official GTINs, GLNs or SSCCs. The prototype will not claim regulatory approval, legal certification or live national interoperability.
>
> \- Responsible anomaly reporting. A model alert will be described as an unusual pattern that needs human review. It will not be presented as proof of fraud, counterfeiting or diversion. False positives and false negatives will be reported.
>
> \- Safe security testing. Vulnerability checks will be limited to the project's controlled environment. No third-party production system will be scanned or attacked.
>
> \- Research integrity. Sources, open-source software and reused standards will be acknowledged. Results, limitations and failed tests will be reported honestly rather than removed to improve the appearance of the prototype.

These safeguards are consistent with Kenya's Data Protection Act, which requires lawful and fair processing, explicit purposes, data minimization, accuracy, limited retention and appropriate protection of personal data (Republic of Kenya, 2019). They also reduce the risk that an academic prototype is mistaken for an operational regulatory system.

# 3.9 Chapter Summary

This chapter has presented the methodology for developing and evaluating the proposed pharmaceutical traceability platform. The study combines descriptive research with applied system development and uses an iterative SDLC. Planning and analysis support Objective 1, design supports Objective 2, implementation supports Objective 3, and testing provides evidence for Objective 4. The evaluation uses prepared functional cases, performance and usability measures, security checks, labelled synthetic data for anomaly metrics and expected outcomes for the compliance-readiness matrix. The method also protects privacy, limits claims and keeps rule violations separate from statistical anomalies. The next chapter will present the system design, implementation and results produced through this methodology.

# References

Chandola, V., Banerjee, A., & Kumar, V. (2009). Anomaly detection: A survey. ACM Computing Surveys, 41(3), Article 15. <https://doi.org/10.1145/1541880.1541882>

GS1. (2017). GS1 Global Traceability Standard (Release 2.0). <https://ref.gs1.org/standards/global-traceability/2.0.0/>

GS1. (2022). EPCIS and CBV standard (Release 2.0). <https://ref.gs1.org/standards/epcis/2.0.0/>

International Organization for Standardization. (2017). ISO/IEC/IEEE 12207:2017 systems and software engineering: Software life cycle processes. <https://committee.iso.org/sites/jtc1sc7/home/projects/flagship-standards/isoiecieee-122072017.html>

International Organization for Standardization. (2023). ISO/IEC 25010:2023 systems and software engineering: Systems and software Quality Requirements and Evaluation (SQuaRE): Product quality model. <https://www.iso.org/standard/78176.html>

Liu, F. T., Ting, K. M., & Zhou, Z.-H. (2008). Isolation Forest. In 2008 Eighth IEEE International Conference on Data Mining (pp. 413-422). IEEE. <https://doi.org/10.1109/ICDM.2008.17>

OWASP Foundation. (2021). OWASP Application Security Verification Standard 4.0.3. <https://owasp.org/www-project-application-security-verification-standard/>

Pharmacy and Poisons Board. (2025). Standards for authentication and traceability of health products and technologies. <https://web.pharmacyboardkenya.org/download/standards-for-authentication-and-traceability-of-health-products-and-technologies/>

Republic of Kenya. (2019). Data Protection Act, No. 24 of 2019. Kenya Law. <https://new.kenyalaw.org/akn/ke/act/2019/24/eng@2019-11-15>
