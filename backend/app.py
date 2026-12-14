import math
from typing import List, Optional
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="ASHOKA-108 Triage & Capability Router", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

HOSPITALS = [
    {
        "id": "H2",
        "name": "Sample Neuro Institute",
        "level": "Specialty Neuro Clinic",
        "lat": 11.0165,
        "lng": 76.9685,
        "capabilities": ["neuro_obs"],
        "trauma_centre": False,
        "pm_rahat": True,
        "edar_ready": True,
        "avg_speed_kmph": 35.0,
    },
    {
        "id": "H1",
        "name": "Sample Trauma Centre (Level 1)",
        "level": "Level 1 Trauma & Emergency",
        "lat": 11.0110,
        "lng": 76.9620,
        "capabilities": ["head_injury", "unconscious", "bleeding", "trauma_centre", "ct_scan", "ortho"],
        "trauma_centre": True,
        "pm_rahat": True,
        "edar_ready": True,
        "avg_speed_kmph": 34.0,
    },
    {
        "id": "H3",
        "name": "Sample District Hospital (Level 2)",
        "level": "Level 2 General & Ortho",
        "lat": 10.9960,
        "lng": 76.9650,
        "capabilities": ["fracture", "ortho", "xray", "stabilization"],
        "trauma_centre": False,
        "pm_rahat": True,
        "edar_ready": True,
        "avg_speed_kmph": 32.0,
    },
    {
        "id": "H4",
        "name": "Sample Multi-Specialty Hospital (Level 1)",
        "level": "Level 1 Multi-Specialty Trauma",
        "lat": 11.0850,
        "lng": 77.0420,
        "capabilities": ["head_injury", "unconscious", "bleeding", "fracture", "trauma_centre", "ct_scan", "ortho"],
        "trauma_centre": True,
        "pm_rahat": True,
        "edar_ready": True,
        "avg_speed_kmph": 36.0,
    },
]

DISPATCH_LOG: List[dict] = []


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return r * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def derive_capabilities(note: str, flags: List[str]) -> List[str]:
    caps = {f.strip().lower().replace(" ", "_") for f in flags if f.strip()}
    low = note.lower()
    if "head" in low or "ear" in low or "neuro" in low:
        caps.add("head_injury")
    if "unconscious" in low:
        caps.add("unconscious")
    if "bleed" in low:
        caps.add("bleeding")
    if "fracture" in low or "ortho" in low:
        caps.add("fracture")
    if "burn" in low:
        caps.add("burns")
    if "chest" in low or "torso" in low:
        caps.add("chest_torso")
    if "back" in low or "neck" in low:
        caps.add("back_neck")
    if "pediatric" in low:
        caps.add("pediatric_trauma")
    if not caps:
        caps.add("stabilization")
    return sorted(caps)


class LifeBandTelemetry(BaseModel):
    impact_g: Optional[float] = None
    tilt_deg: Optional[float] = None
    pulse_bpm: Optional[int] = None
    spo2_pct: Optional[int] = None
    source: str = "lifeband_ble"


class RoutePayload(BaseModel):
    case_id: str = "demo-1"
    mode: str = "auto_alert"
    lat: float = 11.044
    lng: float = 76.982
    note: str = "Bike hit by lorry, rider unconscious, bleeding from ear"
    flags: List[str] = ["head_injury", "unconscious", "bleeding"]
    severity: Optional[str] = None
    cancelled: bool = False
    telemetry: Optional[LifeBandTelemetry] = None


@app.get("/health")
def health():
    return {"status": "ok", "system": "ASHOKA-108"}


@app.get("/api/hospitals")
def get_hospitals():
    return {"hospitals": HOSPITALS}


@app.post("/api/route")
def route_incident(payload: RoutePayload):
    if payload.cancelled:
        return {
            "case_id": payload.case_id,
            "status": "CANCELLED",
            "detail": "Cancelled within 15-second window; no hospital alert dispatched.",
        }

    needed = derive_capabilities(payload.note, payload.flags)
    severity = payload.severity or (
        "RED" if any(k in needed for k in ["head_injury", "unconscious", "bleeding", "chest_torso"]) else "YELLOW"
    )

    ranked = []
    for h in HOSPITALS:
        dist_km = round(haversine_km(payload.lat, payload.lng, h["lat"], h["lng"]), 2)
        eta_mins = max(1, round((dist_km / h["avg_speed_kmph"]) * 60))
        has_all = all(c in h["capabilities"] for c in needed)
        has_any = any(c in h["capabilities"] for c in needed)
        ranked.append({
            **h,
            "distance_km": dist_km,
            "eta_mins": eta_mins,
            "has_all_needed_care": has_all,
            "can_treat": has_all or has_any,
        })

    ranked.sort(key=lambda x: x["distance_km"])

    skipped_nearest = []
    capable = []
    for item in ranked:
        if not item["has_all_needed_care"] and not capable:
            skipped_nearest.append({
                "id": item["id"],
                "name": item["name"],
                "distance_km": item["distance_km"],
                "reason": "Skipped nearest hospital because it lacks required trauma/injury care.",
            })
        else:
            capable.append(item)

    selected = capable[0] if capable else ranked[0]
    alternatives = capable[1:]

    sms_message = (
        f"ASHOKA-108 alert at {payload.lat:.5f}, {payload.lng:.5f}. "
        f"Patient needs: {payload.note}. "
        f"Routed to {selected['name']} (ETA {selected['eta_mins']} mins)."
    )

    result = {
        "case_id": payload.case_id,
        "mode": payload.mode,
        "severity": severity,
        "telemetry": payload.telemetry.model_dump() if payload.telemetry else None,
        "needed_capabilities": needed,
        "selected_hospital": selected,
        "skipped_nearest": skipped_nearest,
        "alternatives": alternatives,
        "sms_message": sms_message,
        "edar_prealert": {"status": "INITIATED", "coords": [payload.lat, payload.lng]},
        "pm_rahat_cashless": {"status": "ELIGIBLE_TRAUMA_FLAGGED", "empanelled": selected["pm_rahat"]},
    }
    DISPATCH_LOG.append(result)
    return result