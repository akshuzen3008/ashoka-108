import json
import math
import uuid
from pathlib import Path
from typing import List

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

BASE_DIR = Path(__file__).resolve().parent.parent
HOSPITALS_PATH = BASE_DIR / "data" / "hospitals.json"

app = FastAPI(
    title="ASHOKA-108 Emergency Triage & Capability Router",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TriageRequest(BaseModel):
    lat: float
    lng: float
    conscious: bool
    bleeding: str = Field(..., pattern="^(none|moderate|severe)$")
    breathing: str = Field(..., pattern="^(normal|labored|absent)$")
    mechanism: str


class VitalsRequest(BaseModel):
    incident_id: str
    hr: int = Field(..., ge=20, le=250)
    sbp: int = Field(..., ge=40, le=260)
    spo2: int = Field(..., ge=40, le=100)
    gcs: int = Field(..., ge=3, le=15)


def load_hospitals() -> List[dict]:
    with HOSPITALS_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lng2 - lng1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def evaluate_triage(req: TriageRequest) -> tuple[str, List[str], bool]:
    required_caps: List[str] = []
    severity = "GREEN"

    if (
        not req.conscious
        or req.breathing in ("labored", "absent")
        or req.bleeding == "severe"
        or "head" in req.mechanism.lower()
        or "no_helmet" in req.mechanism.lower()
    ):
        severity = "RED"
        required_caps.extend(["neuro_icu", "ct_scan", "blood_bank", "ventilator_icu"])
    elif (
        req.bleeding == "moderate"
        or "limb" in req.mechanism.lower()
        or "collision" in req.mechanism.lower()
    ):
        severity = "YELLOW"
        required_caps.extend(["ct_scan", "ortho_ot", "blood_bank"])
    else:
        severity = "GREEN"
        required_caps.append("stabilization")

    deduped_caps = list(dict.fromkeys(required_caps))
    pm_rahat_eligible = severity in ("RED", "YELLOW")
    return severity, deduped_caps, pm_rahat_eligible


def rank_hospitals(req: TriageRequest, severity: str, required_caps: List[str]) -> List[dict]:
    hospitals = load_hospitals()
    ranked = []

    for h in hospitals:
        caps = set(h.get("capabilities", []))
        matched_count = sum(1 for c in required_caps if c in caps)
        cap_ratio = matched_count / max(len(required_caps), 1)

        dist_km = haversine_km(req.lat, req.lng, h["lat"], h["lng"])
        eta_mins = max(4, round(h.get("base_eta_mins", 10) + dist_km * 1.4))

        score = round(
            cap_ratio * 60.0
            + (20.0 if h.get("trauma_team_ready") else 0.0)
            + (10.0 if h.get("pm_rahat_empanelled") else 0.0)
            + min(h.get("available_icu_beds", 0), 5) * 2.0
            - eta_mins * 0.8,
            2,
        )

        if severity == "RED" and h.get("available_icu_beds", 0) == 0:
            score -= 35.0

        ranked.append(
            {
                "id": h["id"],
                "name": h["name"],
                "level": h["level"],
                "distance_km": round(dist_km, 2),
                "eta_mins": eta_mins,
                "capability_match_score": round(cap_ratio * 100, 1),
                "routing_score": score,
                "matched_capabilities": [c for c in required_caps if c in caps],
                "missing_capabilities": [c for c in required_caps if c not in caps],
                "available_icu_beds": h.get("available_icu_beds", 0),
                "trauma_team_ready": h.get("trauma_team_ready", False),
                "pm_rahat_empanelled": h.get("pm_rahat_empanelled", False),
                "edar_node_active": h.get("edar_node_active", False),
            }
        )

    ranked.sort(key=lambda item: item["routing_score"], reverse=True)
    return ranked[:3]


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "ASHOKA-108"}


@app.get("/api/hospitals")
def get_hospitals():
    return {"hospitals": load_hospitals()}


@app.post("/api/triage")
def create_triage(req: TriageRequest):
    severity, required_caps, pm_rahat_eligible = evaluate_triage(req)
    top_hospitals = rank_hospitals(req, severity, required_caps)
    if not top_hospitals:
        raise HTTPException(status_code=404, detail="No hospitals available")

    incident_id = f"ASH-{uuid.uuid4().hex[:8].upper()}"
    edar_id = f"EDAR-TN-{uuid.uuid4().hex[:6].upper()}"
    primary_hospital = top_hospitals[0]

    return {
        "incident_id": incident_id,
        "severity": severity,
        "required_capabilities": required_caps,
        "recommended_hospitals": top_hospitals,
        "edar_integration": {
            "edar_incident_id": edar_id,
            "status": "PRE_ALERT_DISPATCHED",
            "coordinates": {"lat": req.lat, "lng": req.lng},
            "mechanism": req.mechanism,
        },
        "pm_rahat_integration": {
            "cashless_eligible": pm_rahat_eligible,
            "target_hospital_empanelled": primary_hospital["pm_rahat_empanelled"],
            "pre_auth_status": "AUTO_INITIATED" if pm_rahat_eligible else "STANDARD_BILLING",
            "golden_hour_window_mins": 60,
        },
    }


@app.post("/api/vitals")
def ingest_vitals(req: VitalsRequest):
    shock_index = round(req.hr / max(req.sbp, 1), 2)
    deteriorating = (
        shock_index >= 1.0
        or req.sbp < 90
        or req.spo2 < 92
        or req.gcs <= 8
    )

    alerts = []
    if shock_index >= 1.0:
        alerts.append("ELEVATED_SHOCK_INDEX_HEMORRHAGE_RISK")
    if req.sbp < 90:
        alerts.append("HYPOTENSION_ALERT")
    if req.spo2 < 92:
        alerts.append("HYPOXIA_OXYGEN_ALERT")
    if req.gcs <= 8:
        alerts.append("SEVERE_NEURO_CONSCIOUSNESS_ALERT")

    return {
        "incident_id": req.incident_id,
        "vitals": {
            "hr": req.hr,
            "sbp": req.sbp,
            "spo2": req.spo2,
            "gcs": req.gcs,
        },
        "shock_index": shock_index,
        "deterioration_alert": deteriorating,
        "alerts": alerts,
        "er_action": (
            "ACTIVATE_RESUSCITATION_BAY_AND_BLOOD_READY"
            if deteriorating
            else "CONTINUE_IN_TRANSIT_MONITORING"
        ),
    }