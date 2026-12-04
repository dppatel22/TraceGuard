# Chapter One: Introduction

## Project Title

A Web-Based GS1-Aligned Traceability Platform for Enhancing Pharmaceutical Supply Chain Compliance in Kenya

## 1.0 Introduction

Pharmaceutical supply-chain traceability is increasingly important for ensuring the authenticity, accountability, and safe distribution of medicines. As pharmaceutical products move through manufacturers, distributors, wholesalers, and pharmacies, weaknesses in identification and record keeping can reduce supply-chain visibility and complicate regulatory compliance. Governments and regulatory bodies have therefore increasingly adopted digital traceability frameworks based on standardized product identification. Kenya is similarly transitioning toward GS1-aligned pharmaceutical traceability requirements. This project proposes the design and development of a web-based, GS1-aligned traceability platform intended to support small and mid-size pharmaceutical manufacturers and distributors in managing internal traceability data and improving readiness for emerging national compliance requirements.

## 1.1 Background of the Study

### A. Global and Technological Context

The global pharmaceutical trade depends on multi-tier supply chains that typically pass through manufacturers, distributors, wholesalers, and pharmacies before reaching patients. As these chains have grown longer and more complex, they have also become more exposed to counterfeiting, substandard products, and diversion into unlicensed channels. The World Health Organization estimates that approximately 1 in 10 medical products (about 10.5 percent) circulating in low- and middle-income countries are substandard or falsified (WHO, 2017), a figure that underscores the scale of the underlying problem. In response, regulators in an increasing number of countries have adopted GS1-based traceability requirements, which assign unique, machine-readable identifiers to saleable units and logistics units so that products can be tracked as they move through the supply chain. This raises the underlying technological question this project engages with: why is pharmaceutical supply chain traceability an important problem today, for companies of every size, not only for large multinational manufacturers.

### B. Digital Traceability and Compliance Technology in Pharmaceutical Supply Chains

Digital traceability platforms extend beyond simply printing a barcode. Such platforms can generate standards-aligned identifiers for batches and units, record chain-of-custody events digitally as products move between parties, reconcile recorded movements against expected patterns, and apply statistical or machine-learning techniques to flag behavioural patterns that may indicate anomalous or irregular activity warranting further investigation, even where no individual record is invalid on its own.

An important distinction underlies this project. Traditional, manual, or purely periodic compliance approaches, such as scheduled audits or paper-based record reconciliation, tend to detect problems only after they have already occurred, or only at the point of a scheduled review. A digital platform that combines deterministic reconciliation rules with a behavioural anomaly detection model can maintain a continuously updated, auditable record and can surface deviations closer to the point at which they occur. This distinction becomes important later in the problem statement, where it is used to explain why existing approaches available to small and mid-size Kenyan manufacturers and distributors may fall short in this respect.

### C. Developed Country Context

#### 1. United States

The United States' Drug Supply Chain Security Act (DSCSA), enacted in 2013, set a ten-year path toward an interoperable, electronic, unit-level (package-level) tracing system for prescription drugs, moving on from the lot-level traceability that applied between 2015 and 2023. Following a stabilization period that ended on November 27, 2024, the Food and Drug Administration adopted a phased enforcement schedule running through 2026: manufacturers and repackagers from May 27, 2025, wholesale distributors from August 27, 2025, large dispensers with 26 or more employees from November 27, 2025, and small dispensers with fewer than 26 employees from November 27, 2026. The United States' experience therefore demonstrates that even in a large, well-resourced market, smaller supply chain participants require additional time and support to reach full interoperable, electronic tracing, a pattern that closely parallels the gap this project addresses for small and mid-size Kenyan manufacturers and distributors.

#### 2. Germany (European Union)

Under the European Union's Falsified Medicines Directive (Directive 2011/62/EU), prescription medicines have, since February 9, 2019, been required to carry a unique identifier encoded in a 2D DataMatrix barcode and a visible anti-tampering device. Germany implemented this requirement through securPharm, a national repository system linked to the European Medicines Verification System (EMVS) hub, which follows an end-to-end model in which verification happens primarily at the pharmacy point of dispensing rather than at every intermediate hand-off. Germany's experience therefore demonstrates that even a mature regional verification system concentrates primarily on confirming authenticity at the point of dispensing, leaving considerable responsibility for internal custody tracking across manufacturers, distributors, and intermediate parties to each company's own systems, again pointing to the internal tooling gap this project addresses.

#### 3. South Korea

South Korea's Korea Pharmaceutical Information Service (KPIS) has coordinated a national pharmaceutical serialization and reporting system since 2013, requiring a 2D DataMatrix or GS1-128 code containing the Global Trade Item Number, lot number, and expiry date. A unique serial number requirement was phased in from 2015, reaching full coverage of all pharmaceutical products by 2016, with manufacturers, importers, and wholesalers required to report serial numbers to KPIS at the time of shipment. South Korea therefore demonstrates that national serialization requirements depend not only on a central reporting infrastructure but also on the ability of individual manufacturers and distributors to capture, manage, and transmit standardized traceability data internally.

### D. African Context

#### 1. South Africa

The South African Health Products Regulatory Authority (SAHPRA) published a Traceability Guideline and Implementation Roadmap in 2025, setting out a phased transition from batch-level to unit-level serialization. Phase 1 (2025 to 2029) focuses on GTIN-14, expiry date, and batch number identification, while Phase 2 (2027 to 2031) introduces unique serial numbers to achieve full unit-level serialization. The roadmap also requires Global Location Numbers for supply chain locations and real-time data capture at supply chain touchpoints. South Africa's phased roadmap therefore demonstrates that even a more resourced, neighboring African regulator anticipates a multi-year transition, during which manufacturers and distributors of every size must build the internal capacity to generate and manage standardized identifiers, reinforcing the relevance of this challenge to Kenya's own framework.

#### 2. Nigeria

Nigeria's National Agency for Food and Drug Administration and Control (NAFDAC) introduced the Mobile Authentication Service (MAS) around 2010, a consumer-facing system in which a scratch panel reveals a unique code that can be sent by SMS to confirm a product's authenticity. Documented assessments of MAS have identified challenges with reactivation and consistent coverage across products, and NAFDAC has since introduced additional tools, including a digital verification platform, alongside a five-year Traceability Implementation Plan under its Pharmaceutical Traceability Strategy aimed at improving supply chain visibility. Nigeria's experience therefore demonstrates that consumer-facing verification systems, without accompanying enterprise-side tooling to prepare and manage the underlying data, can be difficult to sustain and scale, a lesson directly relevant to Kenya's own earlier SMS-based verification pilot.

### E. Kenyan Context

Kenya's pharmaceutical sector has historically been regulated by the Pharmacy and Poisons Board (PPB). Kenya's National Assembly passed the Kenya Drugs Authority Bill in November 2024, initiating a legislative process toward establishing a successor authority, the Kenya Health Products and Technologies Authority (KHPTA). At the time of writing, the operational transition between PPB and KHPTA appears to be ongoing, and the precise institutional and legal status should be confirmed against official Kenya Gazette notices or PPB/KHPTA communications closer to submission. Media reports in 2026 indicated that the Ministry of Health had directed pharmaceutical manufacturers, importers, distributors, wholesalers, pharmacies, and chemists to comply with GS1 Global Standards for product identification, serialization, authentication, and traceability, with reporting expected through a National Logistics Management Information System and a National Track and Trace System; this directive should likewise be verified against official Ministry of Health or KHPTA publications prior to final submission. Separately, PPB has reportedly been piloting a regional Pharmaceuticals Authentication and Traceability Program (PATP) with Uganda's National Drug Authority, using the NABP Pulse platform. Enforcement activity has continued, with 2026 reports of the closure of unlicensed pharmacies, arrests connected to illegal distribution, and the flagging of falsified product batches found circulating in the Kenyan market. A 2016 survey by Kenya's National Quality Control Laboratories and PPB estimated that approximately 30 percent of drugs sampled in the Kenyan market were counterfeit; while now dated, this locally grounded figure indicates the scale of the problem the national framework is responding to.

Kenya's existing compliance approaches appear to have relied primarily on centrally coordinated pilots, licensing enforcement, and, for some products, consumer-facing SMS verification, rather than on internal enterprise tooling held by manufacturers and distributors themselves. As GS1-aligned requirements take effect for industry participants of every size, including small and mid-size manufacturers and distributors, a gap may emerge between what these companies are required to report and the internal tools available to them to do so. However, there appears to be limited evidence of accessible enterprise-side traceability tooling specifically designed around the compliance needs and resource constraints of small and mid-size Kenyan pharmaceutical manufacturers and distributors. This creates a need to investigate whether a web-based platform can give smaller Kenyan manufacturers and distributors the internal capability to prepare for, and manage compliance with, the national framework.

### F. Background Synthesis

Globally, pharmaceutical supply chains face a well-documented risk of counterfeit and substandard products, and regulators have responded with GS1-based traceability requirements. Developed countries such as the United States, Germany, and South Korea have implemented mature, phased serialization and reporting systems, yet even these systems reveal that smaller supply chain participants require additional time and support to reach full compliance. African countries such as South Africa and Nigeria show a similar regional pattern of phased national frameworks and consumer-facing verification pilots, without dedicated internal tooling for smaller manufacturers and distributors. Kenya's own PPB/KHPTA framework and its emerging GS1 requirements follow this same pattern, extending compliance obligations to industry participants regardless of size. This suggests that small and mid-size Kenyan manufacturers and distributors may need to comply with national requirements without comparable enterprise-side tooling to that of larger companies. The proposed project addresses this gap directly, providing an accessible, web-based platform through which these companies can generate standards-aligned identifiers, track custody, reconcile movements, and manage their own compliance readiness.

## 1.2 Problem Statement

Kenya's national traceability framework increasingly requires pharmaceutical manufacturers, importers, distributors, and pharmacies of every size to generate GS1-aligned identifiers and report through national platforms. Large multinational manufacturers already operate enterprise resource planning and serialization systems that make this manageable, whereas small and mid-size Kenyan manufacturers and distributors face similar obligations without comparable internal systems. This is likely to result in inconsistent code generation, incomplete or delayed compliance reporting, and difficulty keeping pace with the national framework's phased requirements.

Even where custody records exist, for organizations without dedicated enterprise traceability systems, systematically reconciling supply-chain movements and identifying unusual transaction patterns may be difficult. Basic reconciliation checks, such as verifying that dispatched quantities do not exceed received quantities, or that custody events follow a valid sequence, require dedicated tooling to apply consistently. Beyond these objectively checkable conditions, technically valid but statistically unusual patterns, such as abnormal transaction velocity or unusual trading relationships, that may warrant further investigation are difficult to identify without dedicated analytical tooling. This can result in undetected reconciliation errors, slower and less confident recall response, and reduced ability to demonstrate compliance readiness to regulators.

Although Kenya's national traceability framework establishes GS1-based requirements for pharmaceutical manufacturers and distributors of every size, small and mid-size companies may lack internal tooling to generate standards-aligned identifiers, track custody, reconcile movements, or identify anomalous transaction patterns that may warrant further investigation, potentially resulting in inconsistent compliance readiness and slower recall response. Existing approaches are limited because enterprise resource planning and serialization systems are designed and priced for large multinational manufacturers, and consumer-facing verification pilots address point-of-sale authentication rather than internal supply chain management. Therefore, this project proposes a web-based, GS1-aligned traceability and compliance-readiness platform, combining standards-aligned serialization, custody tracking, deterministic reconciliation, behavioural anomaly detection, and a transparent compliance-readiness matrix, to address the identified gap for small and mid-size Kenyan pharmaceutical manufacturers and distributors.

## 1.3 Project Objectives

### 1.3.1 Overall Goal

To design and develop a web-based, GS1-aligned traceability platform that enables small and mid-size pharmaceutical manufacturers and distributors in Kenya to prepare for and manage compliance with the national pharmaceutical traceability framework.

| Title Element | Objective Element |
| --- | --- |
| Web-Based | Design and develop a web-based platform |
| GS1-Aligned | Generate and manage GS1 standards-aligned identifiers |
| Traceability | Track chain-of-custody and support recall |
| Enhancing Pharmaceutical Supply Chain Compliance | Support and evaluate compliance readiness |

### 1.3.2 System Design and Development Objectives

- Objective 1: To analyze existing pharmaceutical traceability and compliance approaches, both internationally and within Kenya, and establish their limitations for small and mid-size manufacturers and distributors.
- Objective 2: To design a web-based system architecture for GS1-aligned serialization, chain-of-custody tracking, reconciliation, and compliance-readiness assessment.
- Objective 3: To develop and implement the proposed platform, including the deterministic reconciliation rules engine and the machine-learning behavioural anomaly detection engine.
- Objective 4: To evaluate the functional performance and accuracy of the proposed platform, including the precision, recall, and F1-score of the behavioural anomaly detection engine and the correctness of the compliance-readiness assessment.

## 1.4 Project Questions

- RQ1: What are the limitations of existing pharmaceutical traceability and compliance approaches available to small and mid-size manufacturers and distributors in Kenya?
- RQ2: What system architecture can be used to design a web-based, GS1-aligned traceability and compliance-readiness platform for this market segment?
- RQ3: How can the proposed platform, including its reconciliation rules engine and behavioural anomaly detection engine, be developed and implemented?
- RQ4: To what extent does the proposed platform correctly perform chain-of-custody tracking, supply-chain reconciliation, behavioural anomaly detection, and compliance-readiness assessment based on the selected evaluation measures?

| Objective | Research Question |
| --- | --- |
| Analyze existing approaches | What are the limitations of existing approaches? |
| Design the platform architecture | What architecture can be used to design the platform? |
| Develop and implement the platform | How can the platform be developed and implemented? |
| Evaluate functional performance and accuracy | To what extent does the platform correctly perform its core functions? |

## 1.5 Scope of the Project

### Technological Scope

The project will develop a web-based application supported by a relational database and a Python-based backend. The system will implement GS1-aligned identifier generation, chain-of-custody tracking, deterministic reconciliation rules, and machine-learning-based behavioural anomaly detection. Specific frameworks, libraries, and the machine-learning model architecture are justified and specified in the methodology chapter.

### Relevant Data Elements

- Batch and serial identifiers, including GTIN, batch/lot number, expiry date, and serial number.
- Dispatch and receipt quantities and timestamps.
- Custody event sequences between manufacturer, distributor, and pharmacy roles.
- Transaction frequency and turnover velocity per trading partner.
- Expiry status of stock at the time of movement.

### Functional Scope (Six Pillars)

- Serialize: batch and serialization management with GS1 standards-aligned code generation.
- Trace: chain-of-custody tracking with a full audit trail and append-only critical events.
- Recall: forward and backward traceability with a visual custody graph.
- Reconcile: a deterministic rules engine for objectively invalid events.
- Detect: a machine-learning behavioural anomaly engine for statistically unusual patterns.
- Comply: a transparent compliance-readiness matrix mapped to PPB/KHPTA rollout phases.

### Implementation Context

The platform will be designed and evaluated within a hypothetical implementation scenario representing a mid-size pharmaceutical distributor operating in Nairobi, Kenya, and supplying independent and small-chain retail pharmacies. This scenario will provide the operational context for generating synthetic transaction data, modelling custody events, and evaluating the platform without requiring access to confidential commercial data.

### Stakeholders

Internal system roles are limited to Organisation Admin, Compliance Officer, Warehouse/Operations Officer, Quality Officer, and Auditor (read-only). External trading partners, the manufacturers, distributors, and pharmacies a company deals with, are represented as records within the system rather than as system users. PPB/KHPTA is treated as the regulatory context the platform is designed to remain interoperable with, rather than as a direct system stakeholder.

A GS1/EPCIS-like export for interoperability with the national system, offline-first support for low-connectivity environments, and a companion mobile app are identified as future work beyond the current project scope.

## 1.6 Limitations of the Study

| Limitation | Possible Mitigation |
| --- | --- |
| Absence of real transactional data from Kenyan pharmaceutical companies | Use a synthetic data generator producing realistic, labeled transaction data for development and evaluation |
| Limited project timeframe within a single academic semester | Scope the system around a single, clearly defined hypothetical implementation context rather than a multi-organization deployment |
| Limited access to official GS1 company prefixes and GTIN registration | Use structurally correct GS1 Application Identifier formats without claiming to issue official GTINs |
| Limited access to pharmaceutical industry stakeholders for requirements validation and usability testing | Derive system requirements from documented regulatory frameworks and literature, and clearly distinguish prototype evaluation from real-world industry validation |
| Difficulty validating the system against multiple real-world manufacturers or distributors | Conduct evaluation within a single, clearly defined hypothetical implementation context |

## 1.7 Significance of the Study

### Industry Significance

For small and mid-size pharmaceutical manufacturers and distributors, the proposed platform is intended to provide accessible internal tooling for generating standards-aligned codes, tracking chain-of-custody, and assessing compliance readiness against Kenya's national traceability framework, a capability that is not commonly available to companies of this scale.

### Regulatory Significance

Although the platform is not intended to interface directly with PPB or KHPTA systems in its current form, improved industry-side data readiness among small and mid-size manufacturers and distributors may indirectly support the broader national framework as its phased requirements take effect, given that the platform is designed with future interoperability in mind.

### Academic and Technical Significance

The project contributes a practical reference architecture that combines deterministic, rules-based reconciliation with machine-learning-based behavioural anomaly detection within a regulated supply chain domain, an approach that may be of interest to researchers and practitioners working in software engineering, applied machine learning, and regulatory technology. It also provides a foundation for future academic work on pharmaceutical supply chain analytics and compliance-readiness tooling.

### Societal and Developmental Significance

The project supports Sustainable Development Goal (SDG) 3 (health and well-being), by contributing to safer medicine distribution; SDG 9 (industry, innovation and infrastructure), by extending digital traceability capability to smaller industry participants; and SDG 12 (responsible consumption and production), by supporting more reliable reconciliation of pharmaceutical stock movements. Consistent with the project guideline's emphasis on SDG 4, the project also contributes to the student's own development of practical technical and vocational skills in web application development, applied machine learning, and regulatory domain analysis.

## 1.8 Chapter Summary

This chapter introduced the proposed project on the development of a web-based, GS1-aligned traceability platform for enhancing pharmaceutical supply chain compliance in Kenya. The background presented the relevance of pharmaceutical supply chain traceability across global, developed-country, African, and Kenyan contexts, and identified a gap facing small and mid-size manufacturers and distributors who may lack internal tooling to prepare for national compliance requirements. The problem statement identified two related limitations of existing approaches: the absence of internal tooling for standards-aligned compliance, and the difficulty of reconciling supply chain movements and identifying anomalous transaction patterns. The chapter further presented the overall goal, specific objectives, and corresponding research questions, followed by the scope, limitations, and significance of the project. The next chapter reviews existing literature, regulatory frameworks, technologies, and empirical studies related to pharmaceutical supply chain traceability, GS1 standards, reconciliation and rules-based compliance systems, and machine-learning-based anomaly detection.
