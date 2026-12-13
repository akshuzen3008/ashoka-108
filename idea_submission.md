# ASHOKA-108: Zero-App Bystander Triage & Capability-Aware Hospital Router

**Track:** Road Safety Hackathon 2027 — Theme 3: Emergency Care that Saved Crash Victims

## 1. Problem Statement
Road crash survival depends heavily on rapid triage and reaching a facility equipped for the **exact injury profile** within the **Golden Hour** (first 60 minutes). In practice, bystanders often lack a dedicated app under stress, ambulances can get routed to nearby centers missing neuro/trauma ICU beds or CT/OT readiness, and hospital trauma teams receive sparse pre-arrival context—slowing resuscitation, crash documentation (**e-DAR**), and cashless emergency care initiation (**PM-RAHAT**).

## 2. Proposed Solution (ASHOKA-108)
ASHOKA-108 connects three links in one emergency pipeline:
1. **Zero-App Bystander Triage (`POST /api/triage`):** A mobile-first browser workflow requiring no app download. Bystanders capture crash coordinates and answer quick binary/choice checks (consciousness, bleeding severity, breathing status, and crash mechanism) to classify severity (`RED`, `YELLOW`, `GREEN`) and determine required clinical capabilities (`neuro_icu`, `ct_scan`, `ortho_ot`, `blood_bank`, `ventilator_icu`).
2. **Capability-Aware Hospital Router:** Ranks nearby hospitals not merely by straight-line distance, but by capability match score, trauma team readiness, available ICU beds, PM-RAHAT empanelment, and distance-adjusted ETA—while dispatching an **e-DAR** incident pre-alert and **PM-RAHAT** cashless eligibility flag.
3. **In-Transit Vitals Telemetry & ER Pre-Alert (`POST /api/vitals`):** Streams heart rate (`HR`), systolic blood pressure (`SBP`), `SpO2`, and `GCS` during transit, computes **Shock Index** ($\text{HR} / \text{SBP}$), and triggers immediate resuscitation-bay/blood-bank pre-alerts on deterioration.

## 3. System Architecture & Team Split
* **Backend, Datasets & Documentation (`backend/`, `data/`, `idea_submission.md`, `README.md`):** FastAPI service, capability scoring engine, vitals deterioration monitor, hospital registry, and sample crash scenarios.
* **Frontend, Pitch Deck & Demo (`frontend/`, `deck/`, `demo/`):** Mobile-first bystander triage UI, ambulance vitals simulator, ER pre-alert view, presentation deck, and walkthrough video.

## 4. Expected Impact & Scalability
* **Faster Right-Hospital Routing:** Prevents secondary transfers caused by sending severe head/polytrauma cases to under-equipped facilities.
* **Earlier Resuscitation Readiness:** Gives trauma teams live vitals and Shock Index warnings before ambulance arrival.
* **Seamless Regulatory & Cashless Alignment:** Structures incident telemetry around e-DAR pre-alerts and PM-RAHAT cashless care workflows, designed to scale across highway corridors and district hospital networks.