# ASHOKA-108

Zero-App Bystander Triage & Capability-Aware Hospital Router with In-Transit Vitals Telemetry and e-DAR / PM-RAHAT Pre-Alert Payloads for **Road Safety Hackathon 2027 (Theme 3: Emergency Care that Saved Crash Victims)**.

## Project Structure
```text
ASHOKA-108/
├── backend/
│   ├── app.py            # FastAPI server & routing/vitals engine
│   ├── requirements.txt  # Python dependencies
│   └── test_cases.py     # End-to-end API smoke & scenario tests
├── data/
│   ├── hospitals.json    # Hospital capabilities, ICU availability & PM-RAHAT/e-DAR flags
│   └── sample_cases.json # Sample crash & vitals scenarios
├── frontend/             # Mobile-first web UI (teammate)
├── deck/                 # Hackathon pitch presentation (teammate)
├── demo/                 # Demo recording & screenshots (teammate)
├── idea_submission.md    # Hackathon proposal document
└── README.md