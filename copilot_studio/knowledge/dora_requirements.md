# DORA - Digital Operational Resilience Act (Regulation (EU) 2022/2554)

Review status: written from general knowledge. Verify article numbers and the technical standards (RTS/ITS) against the regulation text before use on a client engagement. DORA applies since 17 January 2025.

## Scope and how to use this file
- Applies to financial entities (credit institutions, payment and e-money institutions, investment firms, insurers, crypto-asset service providers, and others) and, through Chapter V Section II, to ICT third-party service providers designated as critical (CTPPs).
- If the assessed entity is a financial entity (usually the client): assess it against Chapters II to V as its own obligations.
- If the assessed entity is an ICT third-party provider (vendor or subcontractor): assess whether it enables the client to meet its obligations: security and resilience capabilities, incident support, testing cooperation, contract content (Art.30), subcontracting transparency, exit support. Flag possible CTPP status.
- Proportionality (Art.4) and the simplified framework for small entities (Art.16) can reduce depth; state when you apply it and why.

## Chapter II: ICT risk management (Art.5 to 16)
- DORA-5 Governance: management body defines, approves and oversees the ICT risk framework, is accountable, keeps ICT knowledge up to date, defines roles and an ICT third-party risk strategy and policy.
- DORA-6 ICT risk management framework: documented, reviewed at least yearly, strategy, objectives, digital resilience strategy, ICT risk tolerance.
- DORA-7 ICT systems, protocols and tools: up-to-date, reliable, sufficient capacity.
- DORA-8 Identification: inventory of ICT assets and information assets, business functions mapped to assets and dependencies, ICT third-party dependencies identified, risk assessment on each major change.
- DORA-9 Protection and prevention: security policies, network security, access control, strong authentication, cryptography, change management, patch management.
- DORA-10 Detection: anomaly detection mechanisms, multiple layers of control, alert thresholds.
- DORA-11 Response and recovery: ICT business continuity policy, response and recovery plans, tested at least yearly.
- DORA-12 Backup policies, restoration and recovery: backups, recovery methods, redundant ICT capacity, restoration tests.
- DORA-13 Learning and evolving: post-incident reviews, lessons learned, security awareness and digital resilience training.
- DORA-14 Communication: crisis communication plans, responsible disclosure.
- DORA-15/16 Harmonisation via RTS; simplified framework for small and non-interconnected entities.

## Chapter III: ICT-related incident management, classification and reporting (Art.17 to 23)
- DORA-17 Incident management process: detection, logging, escalation, root cause, response.
- DORA-18 Classification of incidents and significant cyber threats (clients affected, duration, geographical spread, data losses, criticality of services, economic impact).
- DORA-19 Reporting of major incidents to the competent authority: initial notification within 4 hours after classification as major and no later than 24 hours after becoming aware; intermediate report within 72 hours after the initial notification; final report within one month. Clients affected must be informed without undue delay. Voluntary notification of significant cyber threats is possible.
- DORA-20 to 22 Harmonised reporting templates, centralisation, supervisory feedback.
- DORA-23 Payment-related operational or security incidents for credit, payment and e-money institutions: reporting follows DORA; PSD2 incident reporting is replaced by DORA.
- Vendor cue: does the vendor notify the client fast enough (hours, not days) for the client to meet the 4h/24h deadline? Is there a 24x7 contact?

## Chapter IV: Digital operational resilience testing (Art.24 to 27)
- DORA-24 Testing programme, risk-based, at least yearly for critical ICT systems.
- DORA-25 Tests: vulnerability assessments and scans, open source analyses, network security assessments, gap analyses, physical security reviews, questionnaires and scanning software, source code reviews where feasible, scenario-based tests, compatibility testing, performance testing, end-to-end testing, penetration testing.
- DORA-26 Threat-led penetration testing (TLPT) at least every three years for entities selected by authorities; participation of critical ICT providers in scope.
- DORA-27 Requirements for testers (independent, reputable, certified, insured).

## Chapter V: ICT third-party risk (Art.28 to 44)
### Section I: key principles (Art.28 to 30)
- DORA-28(1) Entity remains fully responsible for compliance, even when outsourcing.
- DORA-28(2) ICT third-party risk strategy, policy on use of ICT services supporting critical or important functions, reviewed regularly.
- DORA-28(3) Register of information on all contractual arrangements for ICT services, at entity and group level, reported to the competent authority on request. Content (ITS): provider identity, services, functions supported, whether critical or important, subcontractors, locations, contract dates.
- DORA-28(4) Preliminary assessment before contracting: is a critical or important function supported, supervisory conditions met, risk assessed (including concentration risk), due diligence on the provider, conflicts of interest.
- DORA-28(5)/(6) Contract only with providers meeting appropriate information security standards; for critical or important functions, consider alternative assurance levels.
- DORA-28(7) Termination rights (provider breach, circumstances altering risk, weaknesses in ICT risk management, impediments to supervision).
- DORA-28(8) Exit strategies for ICT services supporting critical or important functions: documented, tested, include transition and alternative solutions.
- DORA-29 Preliminary assessment of ICT concentration risk, including subcontracting chains and substitutability.
- DORA-30(1)-(2) Key contractual provisions for all ICT services: (a) clear description of functions and services, including whether subcontracting of a service supporting a critical or important function is permitted and under which conditions; (b) locations (regions or countries) where services are provided and data processed, with notice of changes; (c) provisions on availability, authenticity, integrity and confidentiality of data; (d) access, recovery and return of data in an easily accessible format in case of insolvency, resolution or termination; (e) service level descriptions; (f) obligation to assist the entity at no extra cost or at a pre-determined cost when an ICT incident occurs; (g) cooperation with competent authorities; (h) termination rights and minimum notice periods; (i) participation in the entity's ICT security awareness programmes and digital operational resilience training.
- DORA-30(3) Additional provisions for services supporting critical or important functions: (a) full service level descriptions with precise quantitative and qualitative targets; (b) notice periods and reporting obligations of the provider, including notification of developments with material impact; (c) implementation and testing of business contingency plans and appropriate ICT security measures; (d) participation and full cooperation in the entity's TLPT; (e) the right to monitor performance on an ongoing basis, including unrestricted rights of access, inspection and audit, alternative assurance levels, cooperation in on-site audits and details on audit scope and frequency; (f) exit strategies with a mandatory adequate transition period.
- Subcontracting RTS (Commission Delegated Regulation (EU) 2025/532): conditions for subcontracting ICT services supporting critical or important functions: risk assessment of the chain, contractual flow-down to subcontractors, monitoring, notification of material changes with a right to object, termination rights. Verify details against the text.

### Section II: oversight of critical ICT third-party providers (Art.31 to 44)
- Designation of CTPPs by the ESAs (EBA, EIOPA, ESMA) based on systemic impact, dependency, substitutability and number of financial entities served. A Lead Overseer exercises direct oversight (information requests, inspections, recommendations, fees). CTPP status does not reduce the financial entity's own responsibility.
- Vendor cue: does the vendor serve many financial entities or provide a hard-to-substitute service, and has it established an EU legal entity if non-EU? State "may qualify as CTPP" only with a reason from the documents.

## How to assess
- Vendor or subcontractor: give each of DORA-5 and DORA-6 one row only if the documents show it matters; assess DORA-8 to DORA-14, DORA-17 to DORA-19, DORA-24 to DORA-26 as capabilities the provider shows; assess DORA-28 to DORA-30 as the contract and subcontracting position seen from the client. Combine DORA-30(2)(a) to (i) and DORA-30(3)(a) to (f) in one row each unless a sub-point has its own finding. Do not invent IDs beyond those in this file.
- Financial entity (client): assess all of Chapters II to V as its own obligations; DORA-28(3), 28(4), 28(8), 29 and 30 are usually where gaps are.
- CTPP: only say the entity "may qualify" with a reason taken from the documents; otherwise write "cannot be determined from the documents".

## Key questions to assess
1. Is there a documented ICT risk management framework approved by management and reviewed yearly (Art.5, 6)?
2. Is there an ICT asset inventory and a mapping of critical functions to assets and dependencies (Art.8)?
3. Are incidents classified and reported within the 4h / 24h, 72h and one-month timelines, and are clients notified fast enough (Art.17 to 19)?
4. Are vulnerability scans, pen tests and (where required) TLPT done and documented (Art.24 to 26)?
5. Is there a register of information with all ICT arrangements, criticality flag and subcontractors (Art.28(3))?
6. Was a preliminary assessment, including concentration risk, done for this service (Art.28(4), 29)?
7. Does the contract contain all Art.30(2) provisions, and for critical or important functions all Art.30(3) provisions (audit and access rights, exit and transition period, SLAs, contingency testing, TLPT participation)?
8. Is subcontracting of the service disclosed, conditioned and flowed down (Art.30(2)(a), subcontracting RTS)?
9. Is there a documented and tested exit strategy (Art.28(8))?
10. Could the vendor qualify as a CTPP?
