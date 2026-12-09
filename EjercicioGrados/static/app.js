const state = {
  model: null,
  lastBatchResults: [],
  chartPoints: [],
};

const els = {
  celsiusInput: document.getElementById("celsius-input"),
  celsiusSlider: document.getElementById("celsius-slider"),
  presetBtns: document.querySelectorAll(".preset-btn"),
  thermalBadge: document.getElementById("thermal-state-badge"),
  thermoFill: document.getElementById("thermo-fill"),
  thermoBulb: document.getElementById("thermo-bulb"),

  fAiValue: document.getElementById("f-ai-value"),
  kAiValue: document.getElementById("k-ai-value"),
  fExactValue: document.getElementById("f-exact-value"),
  kExactValue: document.getElementById("k-exact-value"),
  fErrorChip: document.getElementById("f-error-chip"),
  kErrorChip: document.getElementById("k-error-chip"),
  fNormValue: document.getElementById("f-norm-value"),
  kNormValue: document.getElementById("k-norm-value"),
  fGaugeFill: document.getElementById("f-gauge-fill"),
  kGaugeFill: document.getElementById("k-gauge-fill"),

  pipeX: document.getElementById("pipe-x"),
  pipeXNorm: document.getElementById("pipe-x-norm"),
  pipeWf: document.getElementById("pipe-wf"),
  pipeWk: document.getElementById("pipe-wk"),
  pipeOut: document.getElementById("pipe-out"),

  headerLossPill: document.getElementById("header-loss-pill"),
  headerEpochsPill: document.getElementById("header-epochs-pill"),
  chartFinalLoss: document.getElementById("chart-final-loss"),
  eqFAi: document.getElementById("eq-f-ai"),
  eqKAi: document.getElementById("eq-k-ai"),
  normStatsBox: document.getElementById("norm-stats-box"),

  lossChart: document.getElementById("loss-chart"),
  chartTooltip: document.getElementById("chart-tooltip"),

  retrainForm: document.getElementById("retrain-form"),
  trainEpochs: document.getElementById("train-epochs"),
  trainLr: document.getElementById("train-lr"),
  retrainBtn: document.getElementById("retrain-btn"),
  resetTrainBtn: document.getElementById("reset-train-btn"),

  batchTextarea: document.getElementById("batch-textarea"),
  runBatchBtn: document.getElementById("run-batch-btn"),
  downloadCsvBtn: document.getElementById("download-csv-btn"),
  batchTbody: document.getElementById("batch-tbody"),
  datasetTbody: document.getElementById("dataset-tbody"),

  tabBtns: document.querySelectorAll(".tab-btn"),
  tabPanels: document.querySelectorAll(".tab-panel"),
};

function getThermalTheme(c) {
  if (c <= -50) return { label: "Criogénico", color: "#38bdf8", glow: "rgba(56, 189, 248, 0.28)" };
  if (c <= 0) return { label: "Bajo Cero", color: "#60a5fa", glow: "rgba(96, 165, 250, 0.28)" };
  if (c <= 18) return { label: "Fresco", color: "#34d399", glow: "rgba(52, 211, 153, 0.25)" };
  if (c <= 35) return { label: "Templado", color: "#fbbf24", glow: "rgba(251, 191, 36, 0.25)" };
  if (c <= 80) return { label: "Caliente", color: "#fb923c", glow: "rgba(251, 146, 60, 0.28)" };
  return { label: "Extremo", color: "#f43f5e", glow: "rgba(244, 63, 94, 0.3)" };
}

function updateThermometerVisual(c) {
  const theme = getThermalTheme(c);
  document.documentElement.style.setProperty("--thermal-accent", theme.color);
  document.documentElement.style.setProperty("--thermal-glow", theme.glow);
  els.thermalBadge.textContent = theme.label;

  // Map [-100, 180] to thermometer tube height
  const clamped = Math.max(-100, Math.min(180, c));
  const ratio = (clamped + 100) / 280;
  const maxH = 196;
  const fillH = Math.max(16, Math.round(ratio * maxH));
  const y = 234 - fillH;

  els.thermoFill.setAttribute("y", String(y));
  els.thermoFill.setAttribute("height", String(fillH));
  els.thermoBulb.setAttribute("fill", theme.color);
}

function formatNum(value, decimals = 2) {
  return Number(value).toFixed(decimals);
}

function renderPrediction(pred) {
  els.fAiValue.textContent = formatNum(pred.fahrenheit_ai, 2);
  els.kAiValue.textContent = formatNum(pred.kelvin_ai, 2);
  els.fExactValue.textContent = `${formatNum(pred.fahrenheit_exact, 2)} °F`;
  els.kExactValue.textContent = `${formatNum(pred.kelvin_exact, 2)} K`;

  const errF = pred.error_fahrenheit;
  const errK = pred.error_kelvin;
  els.fErrorChip.textContent = `Δ ${errF < 0.0001 ? "0.0000" : errF.toFixed(4)} °F`;
  els.kErrorChip.textContent = `Δ ${errK < 0.0001 ? "0.0000" : errK.toFixed(4)} K`;
  els.fErrorChip.classList.toggle("warn", errF > 0.05);
  els.kErrorChip.classList.toggle("warn", errK > 0.05);

  els.fNormValue.textContent = `norm: ${pred.output_norm[0].toFixed(4)}`;
  els.kNormValue.textContent = `norm: ${pred.output_norm[1].toFixed(4)}`;

  const fPct = Math.max(4, Math.min(100, ((pred.fahrenheit_ai + 150) / 550) * 100));
  const kPct = Math.max(4, Math.min(100, (pred.kelvin_ai / 550) * 100));
  els.fGaugeFill.style.width = `${fPct}%`;
  els.kGaugeFill.style.width = `${kPct}%`;

  els.pipeX.textContent = `${formatNum(pred.celsius, 2)} °C`;
  els.pipeXNorm.textContent = pred.celsius_norm.toFixed(4);
  els.pipeOut.textContent = `${formatNum(pred.fahrenheit_ai, 2)} °F / ${formatNum(pred.kelvin_ai, 2)} K`;
}

let predictTimer = null;
async function requestPrediction(celsiusValue) {
  const num = Number(celsiusValue);
  if (Number.isNaN(num)) return;
  const bounded = Math.max(-273.15, Math.min(100000, num));

  updateThermometerVisual(bounded);
  els.presetBtns.forEach((btn) => {
    btn.classList.toggle("active", Math.abs(Number(btn.dataset.temp) - bounded) < 0.001);
  });

  try {
    const res = await fetch("/api/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ celsius: bounded }),
    });
    if (!res.ok) return;
    const data = await res.json();
    renderPrediction(data);
  } catch (err) {
    console.error("Prediction error:", err);
  }
}

function schedulePrediction(val) {
  clearTimeout(predictTimer);
  predictTimer = setTimeout(() => requestPrediction(val), 40);
}

function renderModelMetadata(meta) {
  state.model = meta;
  const lossStr = meta.final_loss < 1e-6 ? meta.final_loss.toExponential(2) : meta.final_loss.toFixed(6);

  els.headerLossPill.textContent = `MSE: ${lossStr}`;
  els.headerEpochsPill.textContent = `Épocas: ${meta.epochs}`;
  els.chartFinalLoss.textContent = `Loss final: ${lossStr}`;

  const w = meta.parameters.normalized_weights;
  els.pipeWf.textContent = `W₁: ${w.w_fahrenheit.toFixed(4)} | b₁: ${w.b_fahrenheit.toFixed(4)}`;
  els.pipeWk.textContent = `W₂: ${w.w_kelvin.toFixed(4)} | b₂: ${w.b_kelvin.toFixed(4)}`;

  const eqF = meta.parameters.learned_equations.fahrenheit;
  const eqK = meta.parameters.learned_equations.kelvin;
  els.eqFAi.textContent = `IA:   ${eqF.slope.toFixed(4)}·C + ${eqF.intercept.toFixed(4)}`;
  els.eqKAi.textContent = `IA:   ${eqK.slope.toFixed(4)}·C + ${eqK.intercept.toFixed(4)}`;

  const ns = meta.parameters.normalization_stats;
  els.normStatsBox.textContent = `μc: ${ns.media_c.toFixed(2)} · σc: ${ns.std_c.toFixed(2)} · Muestras: ${meta.training_samples}`;

  // Dataset table
  els.datasetTbody.innerHTML = meta.dataset
    .map(
      (row, idx) => `
      <tr data-celsius="${row.celsius}">
        <td>${idx + 1}</td>
        <td>${row.celsius.toFixed(1)} °C</td>
        <td>${row.fahrenheit.toFixed(2)} °F</td>
        <td>${row.kelvin.toFixed(2)} K</td>
      </tr>`
    )
    .join("");

  els.datasetTbody.querySelectorAll("tr").forEach((tr) => {
    tr.addEventListener("click", () => {
      const val = Number(tr.dataset.celsius);
      setTemperature(val);
      window.scrollTo({ top: 0, behavior: "smooth" });
    });
  });

  drawLossChart(meta.loss_curve);
}

function drawLossChart(lossCurve) {
  const canvas = els.lossChart;
  const box = canvas.parentElement;
  const dpr = window.devicePixelRatio || 1;
  const rect = box.getBoundingClientRect();
  const width = Math.max(300, rect.width - 24);
  const height = Math.max(200, rect.height - 24);

  canvas.width = width * dpr;
  canvas.height = height * dpr;
  canvas.style.width = `${width}px`;
  canvas.style.height = `${height}px`;

  const ctx = canvas.getContext("2d");
  ctx.scale(dpr, dpr);
  ctx.clearRect(0, 0, width, height);

  if (!lossCurve || lossCurve.length === 0) return;

  const pad = { top: 18, right: 18, bottom: 32, left: 54 };
  const plotW = width - pad.left - pad.right;
  const plotH = height - pad.top - pad.bottom;

  const maxEpoch = lossCurve[lossCurve.length - 1].epoch;
  const minEpoch = lossCurve[0].epoch;
  const losses = lossCurve.map((p) => p.loss);
  const maxLoss = Math.max(...losses, 0.001);

  // Horizontal grid lines
  ctx.strokeStyle = "rgba(148, 163, 184, 0.12)";
  ctx.lineWidth = 1;
  ctx.font = "11px 'JetBrains Mono', monospace";
  ctx.fillStyle = "rgba(148, 163, 184, 0.75)";
  ctx.textAlign = "right";

  for (let i = 0; i <= 4; i++) {
    const y = pad.top + (plotH * i) / 4;
    const val = maxLoss * (1 - i / 4);
    ctx.beginPath();
    ctx.moveTo(pad.left, y);
    ctx.lineTo(width - pad.right, y);
    ctx.stroke();
    ctx.fillText(val < 0.01 ? val.toExponential(1) : val.toFixed(2), pad.left - 8, y + 4);
  }

  // X axis labels
  ctx.textAlign = "center";
  ctx.fillText(`Época ${minEpoch}`, pad.left + 20, height - 8);
  ctx.fillText(`Época ${Math.round(maxEpoch / 2)}`, pad.left + plotW / 2, height - 8);
  ctx.fillText(`Época ${maxEpoch}`, width - pad.right - 20, height - 8);

  const coords = lossCurve.map((pt) => {
    const xRatio = maxEpoch === minEpoch ? 1 : (pt.epoch - minEpoch) / (maxEpoch - minEpoch);
    const yRatio = pt.loss / maxLoss;
    return {
      x: pad.left + xRatio * plotW,
      y: pad.top + plotH * (1 - yRatio),
      epoch: pt.epoch,
      loss: pt.loss,
    };
  });
  state.chartPoints = coords;

  // Area fill
  const areaGrad = ctx.createLinearGradient(0, pad.top, 0, pad.top + plotH);
  areaGrad.addColorStop(0, "rgba(56, 189, 248, 0.35)");
  areaGrad.addColorStop(1, "rgba(99, 102, 241, 0.01)");

  ctx.beginPath();
  ctx.moveTo(coords[0].x, pad.top + plotH);
  coords.forEach((p) => ctx.lineTo(p.x, p.y));
  ctx.lineTo(coords[coords.length - 1].x, pad.top + plotH);
  ctx.closePath();
  ctx.fillStyle = areaGrad;
  ctx.fill();

  // Line stroke
  const lineGrad = ctx.createLinearGradient(pad.left, 0, width - pad.right, 0);
  lineGrad.addColorStop(0, "#38bdf8");
  lineGrad.addColorStop(1, "#818cf8");

  ctx.beginPath();
  coords.forEach((p, i) => (i === 0 ? ctx.moveTo(p.x, p.y) : ctx.lineTo(p.x, p.y)));
  ctx.strokeStyle = lineGrad;
  ctx.lineWidth = 2.5;
  ctx.lineJoin = "round";
  ctx.stroke();
}

function setupChartHover() {
  els.lossChart.addEventListener("mousemove", (e) => {
    if (!state.chartPoints.length) return;
    const rect = els.lossChart.getBoundingClientRect();
    const mx = e.clientX - rect.left;

    let nearest = state.chartPoints[0];
    let bestDist = Infinity;
    for (const pt of state.chartPoints) {
      const dist = Math.abs(pt.x - mx);
      if (dist < bestDist) {
        bestDist = dist;
        nearest = pt;
      }
    }

    const lossText = nearest.loss < 1e-5 ? nearest.loss.toExponential(3) : nearest.loss.toFixed(6);
    els.chartTooltip.hidden = false;
    els.chartTooltip.textContent = `Época ${nearest.epoch} · MSE ${lossText}`;
    els.chartTooltip.style.left = `${Math.min(rect.width - 170, Math.max(12, nearest.x - 60))}px`;
    els.chartTooltip.style.top = `${Math.max(8, nearest.y - 28)}px`;
  });

  els.lossChart.addEventListener("mouseleave", () => {
    els.chartTooltip.hidden = true;
  });
}

function setTemperature(val) {
  const num = Number(val);
  if (Number.isNaN(num)) return;
  els.celsiusInput.value = String(num);
  els.celsiusSlider.value = String(Math.max(-100, Math.min(200, num)));
  requestPrediction(num);
}

async function runBatchConversion() {
  const raw = els.batchTextarea.value;
  const nums = raw
    .split(/[\s,;]+/)
    .map((s) => s.trim())
    .filter((s) => s.length > 0)
    .map(Number)
    .filter((n) => !Number.isNaN(n) && n >= -273.15 && n <= 100000);

  if (nums.length === 0) return;

  try {
    const res = await fetch("/api/predict-batch", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ values: nums }),
    });
    if (!res.ok) return;
    const data = await res.json();
    state.lastBatchResults = data.results;

    els.batchTbody.innerHTML = data.results
      .map((r) => {
        const maxErr = Math.max(r.error_fahrenheit, r.error_kelvin);
        return `
          <tr>
            <td>${r.celsius.toFixed(2)} °C</td>
            <td>${r.fahrenheit_ai.toFixed(2)} °F</td>
            <td>${r.fahrenheit_exact.toFixed(2)} °F</td>
            <td>${r.kelvin_ai.toFixed(2)} K</td>
            <td>${r.kelvin_exact.toFixed(2)} K</td>
            <td>${maxErr < 0.0001 ? "0.0000" : maxErr.toFixed(4)}</td>
          </tr>`;
      })
      .join("");
  } catch (err) {
    console.error("Batch error:", err);
  }
}

function downloadBatchCsv() {
  if (!state.lastBatchResults.length) return;
  const header = "celsius,fahrenheit_ia,fahrenheit_real,kelvin_ia,kelvin_real,error_f,error_k";
  const rows = state.lastBatchResults.map(
    (r) =>
      `${r.celsius},${r.fahrenheit_ai.toFixed(6)},${r.fahrenheit_exact.toFixed(6)},${r.kelvin_ai.toFixed(6)},${r.kelvin_exact.toFixed(6)},${r.error_fahrenheit.toFixed(6)},${r.error_kelvin.toFixed(6)}`
  );
  const blob = new Blob([[header, ...rows].join("\n")], { type: "text/csv;charset=utf-8;" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "predicciones_thermoai.csv";
  a.click();
  URL.revokeObjectURL(url);
}

async function retrainModel(epochs, lr) {
  els.retrainBtn.disabled = true;
  els.retrainBtn.textContent = "Entrenando...";
  try {
    const res = await fetch("/api/train", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ epochs, learning_rate: lr, seed: 42 }),
    });
    if (res.ok) {
      const meta = await res.json();
      renderModelMetadata(meta);
      await requestPrediction(els.celsiusInput.value);
      await runBatchConversion();
    }
  } finally {
    els.retrainBtn.disabled = false;
    els.retrainBtn.textContent = "Reentrenar Modelo IA";
  }
}

function setupEvents() {
  els.celsiusInput.addEventListener("input", (e) => {
    const val = Number(e.target.value);
    if (!Number.isNaN(val)) {
      els.celsiusSlider.value = String(Math.max(-100, Math.min(200, val)));
      schedulePrediction(val);
    }
  });

  els.celsiusSlider.addEventListener("input", (e) => {
    const val = Number(e.target.value);
    els.celsiusInput.value = String(val);
    schedulePrediction(val);
  });

  els.presetBtns.forEach((btn) => {
    btn.addEventListener("click", () => setTemperature(btn.dataset.temp));
  });

  els.tabBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      const target = btn.dataset.tab;
      els.tabBtns.forEach((b) => b.classList.toggle("active", b === btn));
      els.tabPanels.forEach((p) => p.classList.toggle("active", p.id === `tab-${target}`));
      if (target === "training" && state.model) {
        drawLossChart(state.model.loss_curve);
      }
    });
  });

  els.retrainForm.addEventListener("submit", (e) => {
    e.preventDefault();
    const epochs = Number(els.trainEpochs.value) || 1000;
    const lr = Number(els.trainLr.value) || 0.05;
    retrainModel(epochs, lr);
  });

  els.resetTrainBtn.addEventListener("click", () => {
    els.trainEpochs.value = "1000";
    els.trainLr.value = "0.05";
    retrainModel(1000, 0.05);
  });

  els.runBatchBtn.addEventListener("click", runBatchConversion);
  els.downloadCsvBtn.addEventListener("click", downloadBatchCsv);

  window.addEventListener("resize", () => {
    if (state.model) drawLossChart(state.model.loss_curve);
  });

  setupChartHover();
}

async function init() {
  setupEvents();
  const res = await fetch("/api/model");
  if (res.ok) {
    const meta = await res.json();
    renderModelMetadata(meta);
  }
  await requestPrediction(51);
  await runBatchConversion();
}

init();
