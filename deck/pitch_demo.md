# ASHOKA-108 — Pitch Deck
**Road Safety Hackathon 2027 — Theme 3: Emergency Care that Saved Crash Victims**

---

## Slide 1: Title & Hook
* **ASHOKA-108:** Zero-App Bystander Triage & Capability-Aware Hospital Router
* **Core Promise:** Right injury $\rightarrow$ Right trauma capability $\rightarrow$ Live vitals pre-alert $\rightarrow$ Faster Golden Hour care.

---

## Slide 2: The Golden Hour Gap
* Crash survival drops sharply when victims miss specialized care during the first **60 minutes**.
* **Current bottlenecks:**
  * Bystanders under panic don't have a specialized app installed.
  * Nearest hospital $\neq$ capable hospital (missing neuro ICU, CT, blood bank, or trauma team).
  * ER teams often learn vitals severity only on arrival, delaying resuscitation, **e-DAR**, and **PM-RAHAT** cashless pre-authorization.

---

## Slide 3: How ASHOKA-108 Works (End-to-End Flow)
1. **Zero-App Bystander Triage (`POST /api/triage`):** Quick browser check (GPS, consciousness, bleeding, breathing, crash mechanism) $\rightarrow$ classifies `RED` / `YELLOW` / `GREEN` and maps required clinical capabilities.
2. **Capability-Aware Hospital Routing:** Scores hospitals on capability match, trauma readiness, ICU bed availability, PM-RAHAT empanelment, and distance-adjusted ETA.
3. **In-Transit Vitals & ER Pre-Alert (`POST /api/vitals`):** Streams `HR`, `SBP`, `SpO2`, and `GCS`, flags Shock Index ($\text{HR} / \text{SBP} \ge 1.0$), and triggers resuscitation-bay/blood alerts.

---

## Slide 4: Live System Architecture
* **Frontend (`frontend/`):** Mobile-first triage console, preset crash scenarios, hospital match cards, and live vitals simulator.
* **Backend (`backend/app.py`):** FastAPI + Pydantic routing & telemetry engine with automated scenario tests (`backend/test_cases.py`).
* **Datasets (`data/`):** Capability-tagged hospital registry (`hospitals.json`) and realistic crash/vitals test cases (`sample_cases.json`).

---

## Slide 5: e-DAR & PM-RAHAT Alignment
* **e-DAR Pre-Alert:** Captures incident coordinates, crash mechanism, and severity immediately so crash reporting starts early rather than as an afterthought.
* **PM-RAHAT Cashless Readiness:** Flags eligible `RED`/`YELLOW` trauma cases and checks hospital empanelment status up front to reduce treatment hesitation.

---

## Slide 6: Impact, Scalability & Next Steps
* **Impact:** Cuts secondary transfers to under-equipped hospitals and gives ER teams advance warning of hemorrhagic/neuro deterioration.
* **Scalability:** JSON registry maps cleanly to state trauma grids, highway corridors (such as NH-544), and 108 dispatch workflows.
* **Next up:** Finalize presentation slides/PDF and demo walkthrough ahead of submission.