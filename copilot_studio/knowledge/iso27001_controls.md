# ISO/IEC 27001:2022 - Annex A (all 93 controls) and management system clauses

Review status: control list written from general knowledge of the standard. Verify against the licensed standard before use on a client engagement. Assessment cues are for desk review of vendor documents.

## Management system (clauses 4 to 10)
- Cl.4 Context, interested parties, ISMS scope. Cue: is the certificate scope covering the service in use?
- Cl.5 Leadership, policy, roles. Cl.6 Risk assessment and treatment, Statement of Applicability (SoA), objectives. Cl.7 Resources, competence, awareness, documented information. Cl.8 Operation, risk assessment and treatment executed. Cl.9 Monitoring, internal audit, management review. Cl.10 Nonconformity, corrective action, continual improvement.
- Cue: certificate validity and scope, SoA version and date, last surveillance audit (annual), open major nonconformities.

## A.5 Organizational controls (37)
A.5.1 Policies for information security | A.5.2 Information security roles and responsibilities | A.5.3 Segregation of duties | A.5.4 Management responsibilities | A.5.5 Contact with authorities | A.5.6 Contact with special interest groups | A.5.7 Threat intelligence | A.5.8 Information security in project management | A.5.9 Inventory of information and other associated assets | A.5.10 Acceptable use of information and other associated assets | A.5.11 Return of assets | A.5.12 Classification of information | A.5.13 Labelling of information | A.5.14 Information transfer | A.5.15 Access control | A.5.16 Identity management | A.5.17 Authentication information | A.5.18 Access rights | A.5.19 Information security in supplier relationships | A.5.20 Addressing information security within supplier agreements | A.5.21 Managing information security in the ICT supply chain | A.5.22 Monitoring, review and change management of supplier services | A.5.23 Information security for use of cloud services | A.5.24 Information security incident management planning and preparation | A.5.25 Assessment and decision on information security events | A.5.26 Response to information security incidents | A.5.27 Learning from information security incidents | A.5.28 Collection of evidence | A.5.29 Information security during disruption | A.5.30 ICT readiness for business continuity | A.5.31 Legal, statutory, regulatory and contractual requirements | A.5.32 Intellectual property rights | A.5.33 Protection of records | A.5.34 Privacy and protection of PII | A.5.35 Independent review of information security | A.5.36 Compliance with policies, rules and standards for information security | A.5.37 Documented operating procedures

## A.6 People controls (8)
A.6.1 Screening | A.6.2 Terms and conditions of employment | A.6.3 Information security awareness, education and training | A.6.4 Disciplinary process | A.6.5 Responsibilities after termination or change of employment | A.6.6 Confidentiality or non-disclosure agreements | A.6.7 Remote working | A.6.8 Information security event reporting

## A.7 Physical controls (14)
A.7.1 Physical security perimeters | A.7.2 Physical entry | A.7.3 Securing offices, rooms and facilities | A.7.4 Physical security monitoring | A.7.5 Protecting against physical and environmental threats | A.7.6 Working in secure areas | A.7.7 Clear desk and clear screen | A.7.8 Equipment siting and protection | A.7.9 Security of assets off-premises | A.7.10 Storage media | A.7.11 Supporting utilities | A.7.12 Cabling security | A.7.13 Equipment maintenance | A.7.14 Secure disposal or re-use of equipment

## A.8 Technological controls (34)
A.8.1 User endpoint devices | A.8.2 Privileged access rights | A.8.3 Information access restriction | A.8.4 Access to source code | A.8.5 Secure authentication | A.8.6 Capacity management | A.8.7 Protection against malware | A.8.8 Management of technical vulnerabilities | A.8.9 Configuration management | A.8.10 Information deletion | A.8.11 Data masking | A.8.12 Data leakage prevention | A.8.13 Information backup | A.8.14 Redundancy of information processing facilities | A.8.15 Logging | A.8.16 Monitoring activities | A.8.17 Clock synchronization | A.8.18 Use of privileged utility programs | A.8.19 Installation of software on operational systems | A.8.20 Networks security | A.8.21 Security of network services | A.8.22 Segregation of networks | A.8.23 Web filtering | A.8.24 Use of cryptography | A.8.25 Secure development life cycle | A.8.26 Application security requirements | A.8.27 Secure system architecture and engineering principles | A.8.28 Secure coding | A.8.29 Security testing in development and acceptance | A.8.30 Outsourced development | A.8.31 Separation of development, test and production environments | A.8.32 Change management | A.8.33 Test information | A.8.34 Protection of information systems during audit testing

## How to assess
Do not create a Gap row for every control that lacks evidence. A desk review of a few documents cannot evidence 93 controls, and a long list of "no evidence" rows hides the findings that matter.
1. Priority controls: A.5.15 to A.5.23, A.5.24 to A.5.30, A.5.34, A.8.2, A.8.5, A.8.7, A.8.8, A.8.13, A.8.15, A.8.16, A.8.20 to A.8.24, A.8.25 to A.8.32, plus clauses 4 and 9. Give each its own row with the real status. No evidence on a priority control: Gap, "No evidence provided."
2. Other controls: if a valid certificate whose scope covers the service, or a SOC 2 / ISAE report covering the area, exists, group them in one Compliant or Partial row per theme (A.5, A.6, A.7, A.8) and cite it. If neither exists, use ONE grouped row per theme, status Partial, severity Low, evidence "Not evidenced in the provided documents: <list of IDs>", recommendation "Request the Statement of Applicability and the evidence listed."
3. Not relevant to the service (for example A.7 physical controls for a pure SaaS vendor that relies on a carved-out datacenter): Not Applicable with the reason, and note the dependency under the Subcontracting Chain.
4. Any control with contradicting evidence gets its own row regardless of tier.

## Key questions
1. Is the ISO 27001 certificate valid, issued by an accredited body, and does its scope include the service, locations and platform the client uses? Which SoA version applies?
2. When was the last surveillance audit? Are there open major nonconformities?
3. Is there a documented information security policy approved by management?
4. How are privileged accounts managed and reviewed? Is MFA enforced?
5. What is the patch cadence for critical vulnerabilities, and is there evidence of it?
6. Is encryption used at rest and in transit, and how are keys managed?
7. Is penetration testing performed by an independent party? Is a summary available?
8. Is there a tested incident response procedure and a customer notification timeline?
9. Are backups taken and restored in tests? RTO and RPO?
10. How are subprocessors and sub-suppliers selected, contracted, monitored and audited?
