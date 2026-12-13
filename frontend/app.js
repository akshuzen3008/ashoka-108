const API_BASE = "http://127.0.0.1:8000";

async function checkApiHealth() {
  const badge = document.getElementById("api-status");
  try {
    const res = await fetch(`${API_BASE}/health`);
    if (res.ok) {
      badge.textContent = "API: Online (:8000)";
      badge.className = "badge badge-green";
    } else {
      throw new Error("Non-200");
    }
  } catch {
    badge.textContent = "API: Offline";
    badge.className = "badge badge-red";
  }
}

function loadPreset(level) {
  if (level === "red") {
    document.getElementById("lat").value = 11.0221;
    document.getElementById("lng").value = 76.9895;
    document.getElementById("conscious").value = "false";
    document.getElementById("bleeding").value = "severe";
    document.getElementById("breathing").value = "labored";
    document.getElementById("mechanism").value = "high_speed_collision_no_helmet";
    document.getElementById("incident-id").value = "INC-108-901";
    document.getElementById("hr").value = 138;
    document.getElementById("sbp").value = 78;
    document.getElementById("spo2").value = 87;
    document.getElementById("gcs").value = 6;
  } else if (level === "yellow") {
    document.getElementById("lat").value = 11.0110;
    document.getElementById("lng").value = 76.9710;
    document.getElementById("conscious").value = "true";
    document.getElementById("bleeding").value = "moderate";
    document.getElementById("breathing").value = "normal";
    document.getElementById("mechanism").value = "vehicle_collision_limb_trauma";
    document.getElementById("incident-id").value = "INC-108-902";
    document.getElementById("hr").value = 102;
    document.getElementById("sbp").value = 112;
    document.getElementById("spo2").value = 96;
    document.getElementById("gcs").value = 14;
  } else {
    document.getElementById("lat").value = 11.0150;
    document.getElementById("lng").value = 76.9650;
    document.getElementById("conscious").value = "true";
    document.getElementById("bleeding").value = "none";
    document.getElementById("breathing").value = "normal";
    document.getElementById("mechanism").value = "low_speed_impact";
    document.getElementById("incident-id").value = "INC-108-903";
    document.getElementById("hr").value = 82;
    document.getElementById("sbp").value = 122;
    document.getElementById("spo2").value = 99;
    document.getElementById("gcs").value = 15;
  }
}

function severityBadgeClass(sev) {
  if (sev === "RED") return "badge badge-red";
  if (sev === "YELLOW") return "badge badge-yellow";
  return "badge badge-green";
}

document.getElementById("triage-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const payload = {
    lat: parseFloat(document.getElementById("lat").value),
    lng: parseFloat(document.getElementById("lng").value),
    conscious: document.getElementById("conscious").value === "true",
    bleeding: document.getElementById("bleeding").value,
    breathing: document.getElementById("breathing").value,
    mechanism: document.getElementById("mechanism").value.trim(),
  };

  const outEl = document.getElementById("triage-result");
  outEl.className = "output-box";
  outEl.innerHTML = "Routing crash scene...";

  try {
    const res = await fetch(`${API_BASE}/api/triage`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Triage request failed");

    document.getElementById("incident-id").value = data.incident_id;

    const capsHtml = data.required_capabilities
      .map((c) => `<span class="chip">${c}</span>`)
      .join(" ");

    const hospHtml = data.recommended_hospitals
      .map(
        (h, idx) => `
        <div class="hospital-card">
          <strong>#${idx + 1} ${h.name}</strong> (${h.level})<br/>
          <span class="hint">
            ETA: <strong>${h.eta_mins} mins</strong> (${h.distance_km} km) &bull;
            Capability Match: <strong>${h.capability_match_score}%</strong> &bull;
            ICU Beds: <strong>${h.available_icu_beds}</strong> &bull;
            Score: <strong>${h.routing_score}</strong>
          </span><br/>
          <span class="hint">
            PM-RAHAT: ${h.pm_rahat_empanelled ? "Empanelled" : "No"} &bull;
            e-DAR Node: ${h.edar_node_active ? "Active" : "Inactive"}
          </span>
        </div>
      `
      )
      .join("");

    outEl.innerHTML = `
      <div class="meta-strip">
        <span class="${severityBadgeClass(data.severity)}">SEVERITY: ${data.severity}</span>
        <span class="chip">Incident: <strong>${data.incident_id}</strong></span>
        <span class="chip">e-DAR: <strong>${data.edar_integration.edar_incident_id}</strong> (${data.edar_integration.status})</span>
        <span class="chip">PM-RAHAT: <strong>${data.pm_rahat_integration.pre_auth_status}</strong></span>
      </div>
      <div><strong class="hint">Required Capabilities:</strong> ${capsHtml}</div>
      ${hospHtml}
    `;
  } catch (err) {
    outEl.innerHTML = `<span class="badge badge-red">Error: ${err.message}</span>`;
  }
});

document.getElementById("vitals-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const payload = {
    incident_id: document.getElementById("incident-id").value.trim(),
    hr: parseInt(document.getElementById("hr").value, 10),
    sbp: parseInt(document.getElementById("sbp").value, 10),
    spo2: parseInt(document.getElementById("spo2").value, 10),
    gcs: parseInt(document.getElementById("gcs").value, 10),
  };

  const outEl = document.getElementById("vitals-result");
  outEl.className = "output-box";

  try {
    const res = await fetch(`${API_BASE}/api/vitals`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Vitals request failed");

    const alertBadge = data.deterioration_alert
      ? `<span class="badge badge-red">DETERIORATION ALERT</span>`
      : `<span class="badge badge-green">STABLE TRANSIT</span>`;

    const alertsList = data.alerts.length
      ? `<div class="hint" style="margin-top:6px;">Alerts: <strong>${data.alerts.join(", ")}</strong></div>`
      : "";

    outEl.innerHTML = `
      <div class="meta-strip">
        ${alertBadge}
        <span class="chip">Shock Index: <strong>${data.shock_index}</strong></span>
      </div>
      <div><strong>ER Action:</strong> ${data.er_action}</div>
      ${alertsList}
    `;
  } catch (err) {
    outEl.innerHTML = `<span class="badge badge-red">Error: ${err.message}</span>`;
  }
});

checkApiHealth();