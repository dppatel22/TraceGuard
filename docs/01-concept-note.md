**Project Concept Note Daksh Patel 669069**

APT 4900, Stanley Githinji

# 1. Project Title

***TraceGuard: A Web-Based, GS1-Aligned Traceability and Compliance-Readiness Platform for Small and Mid-Size Pharmaceutical Manufacturers and Distributors in Kenya***

# 2. Problem Statement

Kenya's Pharmacy and Poisons Board (PPB), transitioning into the Kenya Health Products and Technologies Authority (KHPTA), is implementing a national pharmaceutical traceability framework that requires GS1 DataMatrix codes on saleable units and GS1-128 codes on logistics units. The framework is being rolled out in three phases over roughly a decade: basic batch-level visibility and a central repository, unique-item-level serialization, and eventually universal serialization supported by regulatory analytics.

This framework defines what data the national system will eventually require. It does not provide manufacturers and distributors with the internal tools needed to generate, capture, and prepare that data in the first place. Large multinational manufacturers already operate enterprise resource planning (ERP) and serialization systems that make this manageable. Small and mid-size Kenyan manufacturers and distributors face the same compliance obligations without comparable internal systems, and without dedicated tooling they have no structured way to generate standards-aligned codes, record custody hand-offs, or reconcile movements as national requirements phase in.

The core problem this project addresses is therefore not the absence of a national framework, but the absence of accessible, enterprise-side tooling that helps small and mid-size manufacturers and distributors prepare for and manage the data that framework will require: generating standards-aligned codes, tracking chain-of-custody, reconciling supply chain movements, and measuring progress against each compliance phase. TraceGuard is designed to fill that internal gap, not to compete with or replace the national traceability system PPB/KHPTA is building.

# 3. Justification

This project matters because it targets a segment of the pharmaceutical supply chain that carries the same compliance exposure as larger manufacturers, without comparable internal tooling to manage it. Providing accessible traceability and reconciliation tooling supports safer medicine distribution, gives smaller companies a concrete path toward national compliance milestones, and reduces the operational risk of undetected diversion or record-keeping gaps.

The World Health Organization estimates that approximately 1 in 10 medical products (about 10.5 percent) circulating in low- and middle-income countries are substandard or falsified (WHO, 2017), underscoring the public health stakes of weak supply-chain visibility in markets such as Kenya's. Prior efforts, such as an SMS-based consumer verification pilot developed with the University of Nairobi and PPB, show that this problem space is recognized nationally, though rollout has remained limited to select products, leaving smaller manufacturers and distributors comparatively underserved.

This project supports the following Sustainable Development Goals (SDGs):

- SDG 3 (Good Health and Well-Being): reducing the risk of counterfeit or diverted medicine reaching patients through improved traceability and structured recall support.

- SDG 9 (Industry, Innovation and Infrastructure): providing digital infrastructure that enables smaller manufacturers and distributors to participate credibly in a modernizing regulatory system.

- SDG 12 (Responsible Consumption and Production): reducing pharmaceutical waste and diversion through expiry-aware reconciliation of quantities across the supply chain.

The project also aligns with the African Union's Agenda 2063:

- Aspiration 1: a prosperous Africa based on inclusive growth and sustainable development, through technology-driven improvements to health-sector supply chains.

- Aspiration 6: a people-centred Africa, by protecting patients from counterfeit and diverted medicines and by extending compliance capability to smaller, locally-owned businesses rather than only large multinational players.

In terms of development pillar, this project sits primarily at the intersection of the technology and economic pillars: it is a digital infrastructure intervention (technology) that also directly affects the operational viability and regulatory standing of small and mid-size Kenyan enterprises (economic), with a clear secondary contribution to the social/health pillar through patient safety outcomes.

# 4. Technology

TraceGuard is organized around six functional pillars: Serialize, Trace, Recall, Reconcile, Detect, and Comply. Together these position TraceGuard as an enterprise-side pharmaceutical traceability and compliance-readiness platform: a system that prepares, validates, manages, and analyses traceability data for smaller industry participants, designed for future interoperability with Kenya's wider national regulatory traceability ecosystem rather than as a national repository or a consumer-facing counterfeit-verification system.

## 4.1 Serialize

A batch and serialization management module creates batches and generates GS1 standards-aligned identifiers: GS1 DataMatrix symbols for saleable units and GS1-128 symbols for logistics units, built using correct GS1 Application Identifier (AI) structures, for example AI 01 for GTIN, AI 17 for expiry date, AI 10 for batch or lot number, and AI 21 for serial number. TraceGuard encodes these identifiers using a company's own GS1 prefixes; it does not issue official GTINs or GS1 company prefixes, which remain the responsibility of GS1 Kenya and its member organizations.

## 4.2 Trace

A chain-of-custody module records every hand-off between manufacturer, distributor, and pharmacy roles, with timestamps, quantities, and responsible parties. A comprehensive application audit trail records who created, viewed, or modified each record, what changed, and when. Custody events that serve as compliance evidence, such as dispatch and receipt confirmations, are treated as append-only once recorded, with corrections handled through supplementary reversal entries rather than edits to the original record.

## 4.3 Recall

Recall functionality supports both forward traceability, identifying every downstream party that received units from a given batch, and backward traceability, identifying the origin of a given product or batch. Both directions are presented as a visual supply-chain and custody graph, so a compliance officer can inspect the full distribution path in either direction.

## 4.4 Reconcile

A deterministic reconciliation and compliance rules engine flags objectively invalid events, independent of any statistical model. Rules include: dispatched quantity exceeding recorded available quantity, receipt events with no matching dispatch, invalid event sequences such as a sale recorded before its corresponding receipt, duplicate serialization identifiers, missing required traceability fields, and movement of stock recorded as expired.

## 4.5 Detect

A separate machine-learning behavioural anomaly engine, using a scikit-learn Isolation Forest model, identifies technically valid but statistically unusual patterns that the rules engine would not catch: abnormal transaction quantities, unusual transaction frequency, abnormal turnover velocity, unusual timing patterns, and unusual trading relationships between parties. The model is trained and evaluated on synthetic transaction data generated with deliberately injected, labeled anomalies, with precision, recall, and F1 score reported against those labels.

## 4.6 Comply

A compliance-readiness dashboard is presented as a transparent requirement and rules matrix, mapped directly to the relevant PPB/KHPTA rollout phases, showing exactly which requirements a company currently satisfies and which remain outstanding for each phase, rather than reducing readiness to a single arbitrary percentage.

These six pillars are implemented on a common stack: a React frontend providing role-based dashboards and the custody graph visualization; a FastAPI (Python) backend handling authentication, serialization, custody events, the rules engine, and compliance-matrix logic; PostgreSQL for relational storage of batches, parties, custody events, audit records, and anomaly flags; a Python-based synthetic data generator (pandas, numpy, Faker) producing labeled training and evaluation data for the Detect pillar; and a scheduled or triggered batch job running the Isolation Forest model.

Access control is organized around realistic organizational roles rather than a single generic user type: Organisation Admin, Compliance Officer, Warehouse/Operations Officer, Quality Officer, and Auditor (read-only). External trading partners, the manufacturers, distributors, and pharmacies a company deals with, are represented as records within the system so that custody and recall logic can reference them, without necessarily requiring each external party to hold a user account.

A GS1/EPCIS-like export for interoperability with the national system, offline-first support for low-connectivity environments, and a companion mobile app are identified as future work beyond the current project scope.

# 5. Target Organization/Context

This project targets small and mid-size pharmaceutical manufacturers and distributors operating in Kenya: enterprises subject to the same PPB/KHPTA traceability requirements as large manufacturers, but without comparable enterprise ERP or serialization systems already in place. As a concrete implementation context for this capstone, the system is designed and demonstrated around a hypothetical mid-size Kenyan pharmaceutical distributor supplying a network of independent and small-chain retail pharmacies in the Nairobi area, a profile representative of the underserved segment this project targets, distinct from the large public-sector commodity chains already served by government systems such as KEMSA's National Logistics Management System.

# 6. Expected Impact

Rather than claiming unproven efficiency gains, this project defines its expected outcomes as measurable objectives to be evaluated on completion. These include: demonstrating that a small or mid-size manufacturer or distributor can generate GS1 standards-aligned codes and record chain-of-custody events end to end; evaluating recall-query performance by measuring the time required to compute forward and backward traceability from the custody graph for a given batch; evaluating the deterministic rules engine's coverage against the defined set of invalid-event conditions; evaluating the Isolation Forest behavioural model's precision, recall, and F1 score against labeled synthetic anomalies; and evaluating the accuracy of the compliance-readiness matrix in correctly identifying satisfied versus outstanding requirements for a given PPB/KHPTA phase.

More broadly, TraceGuard is intended to position enterprise-side traceability and compliance-readiness tooling as an accessible alternative to enterprise-scale serialization infrastructure for smaller industry participants, narrowing the gap between where Kenya's national traceability framework is heading and where smaller manufacturers and distributors currently stand, while remaining explicitly designed for future interoperability with that national system rather than as a substitute for it.
