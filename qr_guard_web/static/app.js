const reader = new Html5Qrcode("reader");
const cameraButton = document.getElementById("cameraButton");
const fileInput = document.getElementById("fileInput");
const cameraStatus = document.getElementById("cameraStatus");
const placeholder = document.getElementById("cameraPlaceholder");
let cameraRunning = false;
let scanLocked = false;

cameraButton.addEventListener("click", async () => {
  if (cameraRunning) return stopCamera();
  try {
    await reader.start(
      { facingMode: "environment" },
      { fps: 10, qrbox: (w, h) => ({ width: Math.min(w, h) * .68, height: Math.min(w, h) * .68 }) },
      decoded => handleDecoded(decoded)
    );
    cameraRunning = true;
    placeholder.classList.add("hidden");
    cameraButton.textContent = "Stop camera";
    cameraStatus.textContent = "Scanning";
  } catch (error) {
    showError("Camera could not start. Allow camera permission or upload an image.");
  }
});

async function stopCamera() {
  if (!cameraRunning) return;
  await reader.stop();
  cameraRunning = false;
  placeholder.classList.remove("hidden");
  cameraButton.textContent = "Start camera";
  cameraStatus.textContent = "Ready";
}

fileInput.addEventListener("change", async event => {
  const file = event.target.files[0];
  if (!file) return;
  try {
    if (cameraRunning) await stopCamera();
    cameraStatus.textContent = "Decoding";
    const decoded = await reader.scanFile(file, true);
    await handleDecoded(decoded);
  } catch (error) {
    showError("No readable QR code was found in that image.");
  } finally {
    fileInput.value = "";
  }
});

async function handleDecoded(content) {
  if (scanLocked) return;
  scanLocked = true;
  showLoading();
  if (cameraRunning) await stopCamera();
  try {
    const response = await fetch("/api/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ content })
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.message || "Analysis failed");
    showResult(data);
    saveHistory(data);
  } catch (error) {
    showError(error.message || "The server could not analyze this QR code.");
  } finally {
    scanLocked = false;
    cameraStatus.textContent = "Ready";
  }
}

function showLoading() {
  document.getElementById("emptyResult").classList.add("hidden");
  document.getElementById("scanResult").classList.add("hidden");
  document.getElementById("loadingResult").classList.remove("hidden");
}

function showResult(data) {
  document.getElementById("loadingResult").classList.add("hidden");
  document.getElementById("emptyResult").classList.add("hidden");
  document.getElementById("scanResult").classList.remove("hidden");
  const panel = document.getElementById("resultPanel");
  panel.classList.remove("risk-low", "risk-high", "risk-suspicious", "risk-payment", "risk-not-detected");
  const risk = data.risk || "SUSPICIOUS";
  const notDetected = data.not_detected === true;
  panel.classList.add(notDetected ? "risk-not-detected" : risk === "LOW RISK" ? "risk-low" : risk === "HIGH RISK" ? "risk-high" : risk === "PAYMENT QR" ? "risk-payment" : "risk-suspicious");
  document.getElementById("resultIcon").textContent = notDetected ? "?" : risk === "LOW RISK" ? "✓" : risk === "HIGH RISK" ? "×" : risk === "PAYMENT QR" ? "₹" : "!";
  document.getElementById("riskTitle").textContent = notDetected ? "QR NOT DETECTED" : risk;
  const subtitle = document.getElementById("resultSubtitle");
  if (subtitle) subtitle.textContent = notDetected ? "Please scan or upload a clear QR image." : risk === "HIGH RISK" ? "Do not open this link." : risk === "LOW RISK" ? "This link looks safe, but stay alert." : risk === "PAYMENT QR" ? "Verify payment details before paying." : "Review this QR code carefully.";
  document.getElementById("decodedContent").textContent = data.content || "—";
  document.getElementById("mlScore").textContent = data.ml_score == null ? "Not applicable" : `${(data.ml_score * 100).toFixed(2)}% risk`;
  document.getElementById("dlScore").textContent = data.dl_used ? (data.dl_score == null ? "Unavailable" : `${(data.dl_score * 100).toFixed(2)}% phishing`) : "Not consulted";
  document.getElementById("decisionBasis").textContent = data.decision_basis || data.message || "Special QR handling";
  const list = document.getElementById("guidanceList");
  list.innerHTML = "";
  (data.guidance || []).forEach(item => { const li = document.createElement("li"); li.textContent = item; list.appendChild(li); });
  document.getElementById("copyButton").onclick = () => navigator.clipboard.writeText(data.content || "");
  document.getElementById("resultPanel").scrollIntoView({ behavior: "smooth", block: "nearest" });
}

function showError(message) {
  showResult({ risk: "SUSPICIOUS", not_detected: true, content: "No QR code detected", message, guidance: ["Move the QR code fully inside the camera frame.", "Try a clearer image with better lighting.", "Make sure the complete QR code is visible."] });
}

function saveHistory(data) {
  const history = JSON.parse(localStorage.getItem("qrGuardHistory") || "[]");
  history.unshift({ time: new Date().toISOString(), content: data.content, risk: data.risk });
  localStorage.setItem("qrGuardHistory", JSON.stringify(history.slice(0, 8)));
  renderHistory();
}

function renderHistory() {
  const history = JSON.parse(localStorage.getItem("qrGuardHistory") || "[]");
  const list = document.getElementById("historyList");
  if (!history.length) { list.innerHTML = '<p class="empty-history">No scans saved on this device.</p>'; return; }
  list.innerHTML = history.map(item => {
    const cls = item.risk === "LOW RISK" ? "badge-low" : item.risk === "HIGH RISK" ? "badge-high" : "badge-other";
    return `<div class="history-item"><time>${new Date(item.time).toLocaleString()}</time><code>${escapeHtml(item.content || "")}</code><span class="risk-badge ${cls}">${escapeHtml(item.risk || "Review")}</span></div>`;
  }).join("");
}

function escapeHtml(value) { const div = document.createElement("div"); div.textContent = value; return div.innerHTML; }
const clearHistory = document.getElementById("clearHistory");
if (clearHistory) clearHistory.addEventListener("click", () => { localStorage.removeItem("qrGuardHistory"); renderHistory(); });
if (document.getElementById("historyList")) renderHistory();
