import json
import time
from pathlib import Path
from urllib import error, request

BASE_URL = "http://127.0.0.1:8000"
SAMPLE_CASES_PATH = Path(__file__).resolve().parent.parent / "data" / "sample_cases.json"


def send_json(method: str, path: str, payload: dict | None = None) -> tuple[int, dict]:
    url = f"{BASE_URL}{path}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {"Content-Type": "application/json"} if payload is not None else {}

    for attempt in range(3):
        req = request.Request(url, data=data, headers=headers, method=method)
        try:
            with request.urlopen(req, timeout=10) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except error.HTTPError as exc:
            body = exc.read().decode("utf-8")
            return exc.code, {"error": body}
        except (error.URLError, ConnectionResetError, OSError):
            if attempt == 2:
                raise
            time.sleep(0.25)


def run_tests():
    status, health = send_json("GET", "/health")
    assert status == 200 and health.get("status") == "ok", f"Health failed: {health}"
    print("[PASS] GET /health")

    status, hospitals_resp = send_json("GET", "/api/hospitals")
    hospitals = hospitals_resp.get("hospitals", [])
    assert status == 200 and len(hospitals) >= 3, f"Hospitals failed: {hospitals_resp}"
    print(f"[PASS] GET /api/hospitals ({len(hospitals)} facilities loaded)")

    with SAMPLE_CASES_PATH.open("r", encoding="utf-8") as f:
        cases = json.load(f)

    for case in cases:
        triage_status, triage_out = send_json("POST", "/api/triage", case["triage_input"])
        assert triage_status == 200, f"Triage failed for {case['case_id']}: {triage_out}"
        top_hosp = triage_out["recommended_hospitals"][0]
        print(
            f"[PASS] {case['case_id']} -> severity={triage_out['severity']}, "
            f"top={top_hosp['name']} (ETA {top_hosp['eta_mins']}m, match={top_hosp['capability_match_score']}%)"
        )

        for vitals in case["vitals_sequence"]:
            v_status, v_out = send_json("POST", "/api/vitals", vitals)
            assert v_status == 200, f"Vitals failed for {case['case_id']}: {v_out}"
            print(
                f"       vitals -> shock_index={v_out['shock_index']}, "
                f"alert={v_out['deterioration_alert']}, action={v_out['er_action']}"
            )


if __name__ == "__main__":
    run_tests()