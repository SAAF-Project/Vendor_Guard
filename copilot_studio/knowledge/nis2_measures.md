# NIS2 Directive (EU) 2022/2555 - Governance, security measures and reporting

Review status: written from general knowledge. Verify against the directive text and the Dutch Cyberbeveiligingswet (CBW) before use on a client engagement.

## Scope (Art.2 to 3)
Essential and important entities in listed sectors (energy, transport, banking, financial market infrastructure, health, drinking water, waste water, digital infrastructure, ICT service management (B2B), public administration, space; and important: postal, waste, chemicals, food, manufacturing, digital providers, research). Size threshold: medium and large. Managed service providers, data centre, cloud and DNS providers are in scope. Financial entities under DORA are covered by DORA as lex specialis for ICT risk management and incident reporting.

Applicability depends on sector and size, which the documents may not show. State the assumption you make and mark it for the auditor. For Art.23 use control ID NIS2-23.

## Governance (Art.20)
- NIS2-GOV-1 Management body approves cybersecurity risk-management measures and oversees implementation.
- NIS2-GOV-2 Management body members follow training; accountable and can be held liable.

## Risk-management measures (Art.21(2)), all ten must be addressed
- 21(2)(a) Policies on risk analysis and information system security
- 21(2)(b) Incident handling
- 21(2)(c) Business continuity: backup management, disaster recovery, crisis management
- 21(2)(d) Supply chain security, including security-related aspects of relationships with direct suppliers and service providers
- 21(2)(e) Security in network and information systems acquisition, development and maintenance, including vulnerability handling and disclosure
- 21(2)(f) Policies and procedures to assess the effectiveness of cybersecurity risk-management measures
- 21(2)(g) Basic cyber hygiene practices and cybersecurity training
- 21(2)(h) Policies and procedures regarding the use of cryptography and, where appropriate, encryption
- 21(2)(i) Human resources security, access control policies and asset management
- 21(2)(j) Use of multi-factor authentication or continuous authentication solutions, secured voice, video and text communications, secured emergency communication systems

## Supply chain (Art.21(3))
When considering appropriate measures under (d), entities take into account the vulnerabilities specific to each direct supplier and service provider and the overall quality of products and cybersecurity practices of their suppliers, including secure development procedures. They also take into account results of coordinated security risk assessments of critical supply chains.
- NIS2-SC-1 Supplier inventory and criticality. NIS2-SC-2 Security requirements in contracts. NIS2-SC-3 Supplier risk assessment and monitoring. NIS2-SC-4 Supplier incident notification obligations that let the entity meet its own deadlines.

## Reporting obligations (Art.23)
- Significant incident: early warning within 24 hours of becoming aware; incident notification within 72 hours; intermediate report on request; final report within one month of the notification (progress report if ongoing).
- Significant cyber threats may be notified voluntarily or as required; recipients may need to be informed (Art.23(2)).
- A significant incident has caused or can cause severe operational disruption or financial loss, or affected others with considerable damage.

## Supervision and enforcement (Art.32 to 34)
Essential entities: ex ante and ex post supervision, fines up to EUR 10 million or 2% of worldwide turnover. Important entities: ex post supervision, up to EUR 7 million or 1.4%.

## Key questions to assess
1. Is there a management-approved cybersecurity policy, and evidence of management oversight and training (Art.20)?
2. Is each of the ten Art.21(2) measures documented and evidenced? List any missing letters (a) to (j).
3. Is the incident response plan aligned with the 24h / 72h / 1 month reporting timeline, and does the vendor notify the customer fast enough to meet it?
4. Is MFA enforced for all users and administrators?
5. Are backups, disaster recovery and crisis management tested?
6. Is there a supply chain risk assessment of direct suppliers and subcontractors?
7. Is vulnerability handling and disclosure defined, with patch timelines?
8. Is the effectiveness of measures assessed (internal audit, testing)?
