"use strict";

const fragment = location.hash.slice(1);
if (/^[0-9a-f]{64}$/.test(fragment)) {
  sessionStorage.setItem("masterlib.web.token", fragment);
  history.replaceState(null, "", "/");
}
const token = sessionStorage.getItem("masterlib.web.token");
const statusLine = document.getElementById("status");
const summary = document.getElementById("summary");
const refresh = document.getElementById("refresh");

async function loadSnapshot() {
  if (!token) {
    statusLine.textContent = "Ouvrir cette page avec le lien fourni par master web.";
    return;
  }
  refresh.disabled = true;
  try {
    const response = await fetch("/api/snapshot", {
      headers: {Authorization: "Bearer " + token},
      cache: "no-store",
      credentials: "omit"
    });
    if (!response.ok) throw new Error("État indisponible (HTTP " + response.status + ").");
    const data = await response.json();
    const snapshot = data.snapshot;
    const values = [
      ["Application", snapshot.app],
      ["Noyau", snapshot.kernel?.state],
      ["PID du noyau", snapshot.kernel?.pid],
      ["Processus actifs connus", snapshot.process_summary?.active_pid_count],
      ["Révision", data.revision],
      ["Relevé", snapshot.generated_at]
    ];
    summary.replaceChildren();
    for (const [label, value] of values) {
      const term = document.createElement("dt");
      const detail = document.createElement("dd");
      term.textContent = label;
      detail.textContent = value ?? "Indéterminé";
      summary.append(term, detail);
    }
    statusLine.textContent = "État reçu.";
  } catch (error) {
    summary.replaceChildren();
    statusLine.textContent = error.message || "Connexion indisponible.";
  } finally {
    refresh.disabled = false;
  }
}

refresh.addEventListener("click", loadSnapshot);
loadSnapshot();
