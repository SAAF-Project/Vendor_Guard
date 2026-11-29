# EU AI Act (Regulation 2024/1689)

Review status: control IDs and the Annex III summary were added from general knowledge. Verify against the regulation text and the current application dates (high-risk obligations apply from August 2026 unless amended; check for a postponement) before use on a client engagement.

## Risk classification (Art.5, Art.6, Annex III, Art.50)
Classify with reasoning from the documents. Do not assume High-risk because a system "uses AI" or because the sector is finance.
- **Prohibited AI (Art.5)**: social scoring, real-time remote biometric identification in public spaces (narrow exceptions), manipulative or exploitative techniques, emotion recognition at work or school, untargeted facial image scraping, biometric categorisation by sensitive traits, predictive policing based only on profiling.
- **High-risk AI (Art.6 and Annex III)**: safety components of regulated products, and the Annex III areas: biometrics, critical infrastructure, education and vocational training, employment and worker management, access to essential private and public services (including evaluating creditworthiness or credit score of natural persons, and risk assessment and pricing for life and health insurance), law enforcement, migration and border control, administration of justice and democratic processes.
  - Important exception: Annex III point 5(b) excludes AI systems used for the purpose of detecting financial fraud. A fraud-scoring model is therefore normally NOT high-risk on that ground alone. It can still be high-risk if it also drives credit scoring or another Annex III use. State which Annex III area, if any, applies and what evidence you used.
- **Limited risk (Art.50 transparency)**: chatbots, synthetic content generators, emotion recognition and biometric categorisation systems (disclosure duties).
- **Minimal risk**: spam filters, AI in video games (no specific obligations; voluntary codes).
- All providers and deployers: AI literacy (Art.4).

## High-risk AI system obligations (Article 9-17) - control IDs AIA-9 to AIA-17
1. **Risk management system**: continuous process throughout lifecycle (AIA-9)
2. **Data governance**: training, validation, testing data requirements; bias mitigation (AIA-10)
3. **Technical documentation**: detailed documentation before market placement (AIA-11)
4. **Record-keeping**: automatic logging of events for traceability (AIA-12)
5. **Transparency**: users informed they are interacting with AI (AIA-13)
6. **Human oversight**: design enabling effective human oversight; override capability (AIA-14)
7. **Accuracy, robustness, cybersecurity**: performance metrics documented; adversarial robustness (AIA-15)

## General-purpose AI (GPAI) obligations (Articles 51-56)
- Technical documentation for GPAI models
- Copyright compliance policy
- Systemic risk assessment for very capable models (>10^25 FLOPs)

## Further control IDs
- AIA-CLASS Risk classification with reasoning (above). AIA-4 AI literacy. AIA-17 Quality management system. AIA-26 Deployer obligations (use per instructions, human oversight, input data relevance, log retention, informing workers). AIA-27 Fundamental rights impact assessment (certain deployers, for example for credit scoring). AIA-43 Conformity assessment. AIA-49 EU database registration. AIA-50 Transparency duties for limited-risk systems. AIA-72 Post-market monitoring. AIA-73 Serious incident reporting. AIA-GPAI General-purpose AI obligations (Art.51-56), only if the entity provides a GPAI model.
- If the system is not high-risk, mark AIA-9 to AIA-17, AIA-43 and AIA-49 Not Applicable with the classification reason, and assess only AIA-CLASS, AIA-4, AIA-50 and good-practice evidence.

## Conformity assessment
- Self-assessment or third-party audit depending on risk level
- CE marking required for high-risk AI placed on EU market
- Registration in EU database for high-risk AI

## Key questions to assess
1. What is the risk classification of this AI system?
2. Is there a documented risk management system?
3. Is training data documented and bias mitigation described?
4. Is there an automatic logging / audit trail mechanism?
5. Can users identify they are interacting with AI?
6. Is there a human override / intervention mechanism?
7. Has a conformity assessment been conducted?
8. Is the system registered in the EU AI database (if high-risk)?
