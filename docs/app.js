import {
  DEFAULT_SCENARIO,
  INSULATION_MATERIALS,
  optimizeDoubleLayer,
  optimizeSingleLayer,
  parseUserNumber,
  runSensitivityAnalysis,
} from "./thermal.js";

const I18N = {
  tr: {
    appTitle: "Optimum Yalıtım Kalınlığı Hesaplama",
    appSubtitle:
      "Silindirik boru sistemleri için bugünkü değer (PWF), verim/COP ve duyarlılık analizli yalıtım optimizasyonu",
    pipeCardTitle: "Boru ve Çevre Parametreleri",
    innerDiameterMm: "Boru iç çapı (mm):",
    outerDiameterMm: "Boru dış çapı (mm):",
    pipeLengthM: "Boru uzunluğu (m):",
    innerTempC: "İç akışkan sıcaklığı (°C):",
    outerTempC: "Dış ortam sıcaklığı (°C):",
    innerConvection: "İç taşınım katsayısı hᵢ (W/m²K):",
    outerConvection: "Dış taşınım katsayısı hₒ (W/m²K):",
    pipeConductivity: "Boru ısı iletkenliği k (W/mK):",
    insCardTitle: "Yalıtım ve Ekonomi Parametreleri",
    material1: "1. katman hazır malzeme:",
    layer1Conductivity: "1. katman ısı iletkenliği (W/mK):",
    layer1UnitCost: "1. katman birim maliyeti (TL/m³):",
    useSecondLayer: "Opsiyonel 2. yalıtım katmanı kullan",
    material2: "2. katman hazır malzeme:",
    layer2Conductivity: "2. katman ısı iletkenliği (W/mK):",
    layer2UnitCost: "2. katman birim maliyeti (TL/m³):",
    energyUnitPrice: "Enerji birim fiyatı (TL/kWh):",
    annualOperatingHours: "Yıllık çalışma süresi (saat/yıl):",
    projectLifetimeYears: "Proje / yalıtım ömrü (yıl):",
    discountRatePercent: "Reel iskonto oranı (%):",
    systemEfficiency: "Sistem verimi (η) / COP:",
    tempSafetyMarginC: "Sıcaklık güvenlik payı (°C):",
    btnCalc: "HESAPLA",
    btnExample: "Örnek Senaryo",
    btnCsv: "CSV Dışa Aktar",
    btnClear: "Temizle",
    kpiOptimum: "Optimum Kalınlık",
    kpiCommercial: "Ticari Öneri",
    kpiSavings: "Yıllık Tasarruf",
    kpiPayback: "Geri Ödeme Süresi*",
    chartCardTitle: "Kalınlık – Maliyet Eğrisi",
    thermalDetailsTitle: "Isıl ve Ekonomik Detaylar",
    sensTitle: "Duyarlılık Analizi (±%20)",
    colScenario: "Senaryo",
    colPrice: "TL/kWh",
    colOpt: "Optimum",
    colTotal: "Toplam (BD)",
    colPayback: "Geri Ödeme",
    warningsTitle: "Uyarılar",
    footnote:
      "* Yatırım maliyeti yalnızca yalıtım malzemesi hacmini kapsar (işçilik ve kaplama hariçtir). Tüm hesaplamalar tarayıcınızda yerel olarak yapılır.",
    noSavings: "Tasarruf yok",
    years: "yıl",
    months: "ay",
    heatLoss: "Isı kaybı (sıcak hat)",
    heatGain: "Isı kazancı (soğuk hat)",
    barePipe: "Yalıtımsız",
    annualEnergyCost: "Yıllık enerji maliyeti",
    lifetimeEnergyCost: "Enerji bugünkü değeri",
    investmentCost: "Yalıtım yatırım maliyeti*",
    totalCost: "Toplam maliyet (bugünkü değer)",
    criticalRadius: "Kritik yalıtım yarıçapı",
    interfaceTemp: "Katmanlar arası sıcaklık",
    outerSurfTemp: "Dış yüzey sıcaklığı",
    chartPlaceholder: "Hesaplama sonrası kalınlık–maliyet eğrisi burada görüntülenecektir.",
    chartClippedNote: "Not: Çıplak boru maliyeti yüksek olduğundan Y ekseni optimum bölgeye odaklanmıştır.",
    chartXAxis: "Toplam Yalıtım Kalınlığı (cm)",
    legendTotal: "Toplam",
    legendEnergy: "Enerji",
    legendInvest: "Yatırım",
    layer1Short: "1. Katman",
    layer2Short: "2. Katman",
    csvNoData: "Dışa aktarmak için önce bir hesaplama yapınız.",
  },
  en: {
    appTitle: "Optimum Pipe Insulation Thickness Calculator",
    appSubtitle:
      "Present-value (PWF), efficiency/COP, and sensitivity-aware thermal insulation optimizer for cylindrical pipes",
    pipeCardTitle: "Pipe & Ambient Parameters",
    innerDiameterMm: "Pipe inner diameter (mm):",
    outerDiameterMm: "Pipe outer diameter (mm):",
    pipeLengthM: "Pipe length (m):",
    innerTempC: "Inner fluid temperature (°C):",
    outerTempC: "Ambient temperature (°C):",
    innerConvection: "Inner convection coeff. hᵢ (W/m²K):",
    outerConvection: "Outer convection coeff. hₒ (W/m²K):",
    pipeConductivity: "Pipe conductivity k (W/mK):",
    insCardTitle: "Insulation & Economic Parameters",
    material1: "Layer 1 preset material:",
    layer1Conductivity: "Layer 1 conductivity (W/mK):",
    layer1UnitCost: "Layer 1 unit cost (TL/m³):",
    useSecondLayer: "Use optional 2nd insulation layer",
    material2: "Layer 2 preset material:",
    layer2Conductivity: "Layer 2 conductivity (W/mK):",
    layer2UnitCost: "Layer 2 unit cost (TL/m³):",
    energyUnitPrice: "Energy unit price (TL/kWh):",
    annualOperatingHours: "Annual operating hours (h/yr):",
    projectLifetimeYears: "Project / insulation lifetime (yr):",
    discountRatePercent: "Real discount rate (%):",
    systemEfficiency: "System efficiency (η) / COP:",
    tempSafetyMarginC: "Temp. safety margin (°C):",
    btnCalc: "CALCULATE",
    btnExample: "Load Example",
    btnCsv: "Export CSV",
    btnClear: "Clear",
    kpiOptimum: "Optimum Thickness",
    kpiCommercial: "Commercial Spec",
    kpiSavings: "Annual Savings",
    kpiPayback: "Simple Payback*",
    chartCardTitle: "Thickness – Cost Curve",
    thermalDetailsTitle: "Thermal & Economic Breakdown",
    sensTitle: "Sensitivity Analysis (±20%)",
    colScenario: "Scenario",
    colPrice: "TL/kWh",
    colOpt: "Optimum",
    colTotal: "Total (PV)",
    colPayback: "Payback",
    warningsTitle: "Warnings",
    footnote:
      "* Investment cost covers insulation material volume only (labor and cladding excluded). All calculations run locally in your browser.",
    noSavings: "No savings",
    years: "yr",
    months: "mo",
    heatLoss: "Heat loss (hot pipe)",
    heatGain: "Heat gain (cold pipe)",
    barePipe: "Bare pipe",
    annualEnergyCost: "Annual energy cost",
    lifetimeEnergyCost: "Lifetime energy PV",
    investmentCost: "Insulation investment*",
    totalCost: "Total lifetime cost (PV)",
    criticalRadius: "Critical insulation radius",
    interfaceTemp: "Inter-layer interface temp",
    outerSurfTemp: "Outer surface temperature",
    chartPlaceholder: "The thickness–cost curve will appear here after calculation.",
    chartClippedNote: "Note: Y-axis is focused near the optimum region because bare-pipe cost is much higher.",
    chartXAxis: "Total Insulation Thickness (cm)",
    legendTotal: "Total",
    legendEnergy: "Energy",
    legendInvest: "Investment",
    layer1Short: "Layer 1",
    layer2Short: "Layer 2",
    csvNoData: "Please run a calculation before exporting CSV.",
  },
};

const FIELD_IDS = [
  "innerDiameterMm",
  "outerDiameterMm",
  "pipeLengthM",
  "innerTempC",
  "outerTempC",
  "innerConvection",
  "outerConvection",
  "pipeConductivity",
  "layer1Conductivity",
  "layer1UnitCost",
  "layer2Conductivity",
  "layer2UnitCost",
  "energyUnitPrice",
  "annualOperatingHours",
  "projectLifetimeYears",
  "discountRatePercent",
  "systemEfficiency",
  "tempSafetyMarginC",
];

let currentLang = "tr";
let lastResult = null;
let lastChartState = null;

const $ = (id) => document.getElementById(id);

function fmtNum(val, decimals = 2) {
  return new Intl.NumberFormat(currentLang === "tr" ? "tr-TR" : "en-US", {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  }).format(val);
}

function populateMaterialSelects() {
  const prev1 = $("material1").selectedIndex >= 0 ? $("material1").selectedIndex : 0;
  const prev2 = $("material2").selectedIndex >= 0 ? $("material2").selectedIndex : 0;
  for (const selId of ["material1", "material2"]) {
    const sel = $(selId);
    sel.innerHTML = "";
    INSULATION_MATERIALS.forEach((m, idx) => {
      const opt = document.createElement("option");
      opt.value = String(idx);
      opt.textContent = currentLang === "tr" ? m.nameTr : m.nameEn;
      sel.appendChild(opt);
    });
  }
  $("material1").selectedIndex = prev1;
  $("material2").selectedIndex = prev2;
}

function applyLanguage(lang) {
  currentLang = lang;
  document.documentElement.lang = lang;
  document.querySelectorAll(".lang-btn").forEach((b) => {
    b.classList.toggle("active", b.dataset.lang === lang);
  });
  document.querySelectorAll("[data-i18n]").forEach((el) => {
    const key = el.dataset.i18n;
    if (I18N[lang][key]) el.textContent = I18N[lang][key];
  });
  populateMaterialSelects();
  const hasError = $("errorBanner").classList.contains("visible");
  if (lastResult || hasError) {
    calculate({ scrollToResults: false });
  } else {
    drawPlaceholder();
  }
}

function applyMaterial(layer) {
  const sel = $(layer === 1 ? "material1" : "material2");
  const idx = sel.selectedIndex;
  if (idx <= 0) return;
  const mat = INSULATION_MATERIALS[idx];
  if (layer === 1) {
    $("layer1Conductivity").value = mat.k.toFixed(3);
    $("layer1UnitCost").value = String(mat.cost);
  } else {
    $("layer2Conductivity").value = mat.k.toFixed(3);
    $("layer2UnitCost").value = String(mat.cost);
  }
}

function updateSecondLayerState() {
  const enabled = $("useSecondLayer").checked;
  $("material2").disabled = !enabled;
  $("layer2Conductivity").disabled = !enabled;
  $("layer2UnitCost").disabled = !enabled;
}

function showError(msg) {
  const el = $("errorBanner");
  if (!msg) {
    el.textContent = "";
    el.classList.remove("visible");
  } else {
    el.textContent = msg;
    el.classList.add("visible");
  }
}

function resetResultsDisplay() {
  lastResult = null;
  lastChartState = null;
  $("kpiOptimumVal").textContent = "—";
  $("kpiOptimumSub").textContent = "—";
  $("kpiCommVal").textContent = "—";
  $("kpiCommSub").textContent = "—";
  $("kpiSavingsVal").textContent = "—";
  $("kpiSavingsSub").textContent = "—";
  $("kpiPaybackVal").textContent = "—";
  $("kpiPaybackSub").textContent = "—";
  $("chartTitle").textContent = I18N[currentLang].chartCardTitle;
  $("chartNote").textContent = "";
  $("chartNote").classList.remove("visible");
  $("chartTooltip").style.display = "none";
  $("detailList").innerHTML = "";
  $("sensBody").innerHTML = "";
  $("warningsBox").classList.remove("visible");
  drawPlaceholder();
}

function loadExample() {
  showError("");
  for (const key of FIELD_IDS) {
    $(key).value = DEFAULT_SCENARIO[key];
  }
  $("material1").selectedIndex = 1;
  $("material2").selectedIndex = 0;
  $("useSecondLayer").checked = false;
  updateSecondLayerState();
  calculate({ scrollToResults: false });
}

function clearAll() {
  showError("");
  for (const key of FIELD_IDS) {
    $(key).value = "";
  }
  $("material1").selectedIndex = 0;
  $("material2").selectedIndex = 0;
  $("useSecondLayer").checked = false;
  updateSecondLayerState();
  resetResultsDisplay();
}

function getSelectedMaterialLimits(selId) {
  const idx = $(selId).selectedIndex;
  if (idx <= 0) return { min: null, max: null };
  const mat = INSULATION_MATERIALS[idx];
  return { min: mat.minTemp, max: mat.maxTemp };
}

function calculate({ scrollToResults = false } = {}) {
  showError("");
  const t = I18N[currentLang];
  try {
    const doubleLayer = $("useSecondLayer").checked;
    const l1Lim = getSelectedMaterialLimits("material1");
    const l2Lim = doubleLayer ? getSelectedMaterialLimits("material2") : { min: null, max: null };

    const params = {
      innerDiameterMm: parseUserNumber($("innerDiameterMm").value, t.innerDiameterMm, currentLang),
      outerDiameterMm: parseUserNumber($("outerDiameterMm").value, t.outerDiameterMm, currentLang),
      pipeLengthM: parseUserNumber($("pipeLengthM").value, t.pipeLengthM, currentLang),
      innerTempC: parseUserNumber($("innerTempC").value, t.innerTempC, currentLang),
      outerTempC: parseUserNumber($("outerTempC").value, t.outerTempC, currentLang),
      innerConvection: parseUserNumber($("innerConvection").value, t.innerConvection, currentLang),
      outerConvection: parseUserNumber($("outerConvection").value, t.outerConvection, currentLang),
      pipeConductivity: parseUserNumber($("pipeConductivity").value, t.pipeConductivity, currentLang),
      layer1Conductivity: parseUserNumber($("layer1Conductivity").value, t.layer1Conductivity, currentLang),
      layer1UnitCost: parseUserNumber($("layer1UnitCost").value, t.layer1UnitCost, currentLang),
      energyUnitPrice: parseUserNumber($("energyUnitPrice").value, t.energyUnitPrice, currentLang),
      annualOperatingHours: parseUserNumber($("annualOperatingHours").value, t.annualOperatingHours, currentLang),
      projectLifetimeYears: parseUserNumber($("projectLifetimeYears").value, t.projectLifetimeYears, currentLang),
      discountRatePercent: parseUserNumber($("discountRatePercent").value, t.discountRatePercent, currentLang),
      systemEfficiency: parseUserNumber($("systemEfficiency").value, t.systemEfficiency, currentLang),
      layer2Conductivity: doubleLayer
        ? parseUserNumber($("layer2Conductivity").value, t.layer2Conductivity, currentLang)
        : null,
      layer2UnitCost: doubleLayer
        ? parseUserNumber($("layer2UnitCost").value, t.layer2UnitCost, currentLang)
        : null,
      layer1MinTempC: l1Lim.min,
      layer1MaxTempC: l1Lim.max,
      layer2MinTempC: l2Lim.min,
      layer2MaxTempC: l2Lim.max,
      tempSafetyMarginC: $("tempSafetyMarginC").value.trim()
        ? parseUserNumber($("tempSafetyMarginC").value, t.tempSafetyMarginC, currentLang)
        : 0,
    };

    const res = doubleLayer
      ? optimizeDoubleLayer(params, { lang: currentLang })
      : optimizeSingleLayer(params, { lang: currentLang });
    const sens = runSensitivityAnalysis(params, doubleLayer, currentLang);

    lastResult = res;
    renderResults(res, sens, doubleLayer, params);
    drawChart(res);
    if (scrollToResults && window.innerWidth <= 1060) {
      $("resultsSection").scrollIntoView({ behavior: "smooth", block: "start" });
    }
  } catch (err) {
    resetResultsDisplay();
    showError(err instanceof Error ? err.message : String(err));
  }
}

function renderResults(res, sens, doubleLayer, params) {
  const t = I18N[currentLang];
  const totMm = res.totalThicknessM * 1000;
  const totCm = res.totalThicknessM * 100;

  $("kpiOptimumVal").textContent = `${fmtNum(totCm, 1)} cm`;
  $("kpiOptimumSub").textContent = doubleLayer
    ? `${t.layer1Short}: ${Math.round(res.layer1ThicknessM * 1000)} mm + ${t.layer2Short}: ${Math.round(res.layer2ThicknessM * 1000)} mm`
    : `${Math.round(totMm)} mm`;

  const commTot = res.recommendedLayer1CommercialMm + res.recommendedLayer2CommercialMm;
  const isUnsuitable =
    commTot === 0 &&
    (res.commercialRecommendationText.startsWith("Uygun değil") ||
      res.commercialRecommendationText.startsWith("Unsuitable"));
  $("kpiCommVal").textContent = isUnsuitable ? (currentLang === "tr" ? "Uygun değil" : "Unsuitable") : `${commTot} mm`;
  $("kpiCommSub").textContent = res.commercialRecommendationText;

  $("kpiSavingsVal").textContent = `${fmtNum(res.annualSavings, 0)} TL`;
  $("kpiSavingsSub").textContent = `${currentLang === "tr" ? "%" : ""}${fmtNum(res.savingsPercent, 1)}${currentLang === "en" ? "%" : ""}`;

  if (res.paybackYears == null) {
    $("kpiPaybackVal").textContent = t.noSavings;
    $("kpiPaybackSub").textContent = "—";
  } else {
    $("kpiPaybackVal").textContent = `${fmtNum(res.paybackYears, 2)} ${t.years}`;
    $("kpiPaybackSub").textContent = `${fmtNum(res.paybackYears * 12, 1)} ${t.months}`;
  }

  $("chartTitle").textContent = `${t.chartCardTitle} (${res.projectLifetimeYears} ${t.years}, PWF=${fmtNum(res.pwf, 2)})`;

  const coldPipe = params.innerTempC < params.outerTempC;
  const details = [
    [
      coldPipe ? t.heatGain : t.heatLoss,
      `${fmtNum(res.heatTransferW, 1)} W (${t.barePipe}: ${fmtNum(res.bareHeatTransferW, 1)} W)`,
    ],
    [t.annualEnergyCost, `${fmtNum(res.annualEnergyCost, 2)} TL`],
    [`${t.lifetimeEnergyCost} (PWF=${fmtNum(res.pwf, 2)})`, `${fmtNum(res.lifetimeEnergyCost, 2)} TL`],
    [t.investmentCost, `${fmtNum(res.investmentCost, 2)} TL`],
    [t.totalCost, `${fmtNum(res.totalCost, 2)} TL`],
    [t.criticalRadius, `${fmtNum(res.criticalRadiusM * 1000, 2)} mm`],
  ];
  if (res.interfaceTempC != null) {
    details.push([t.interfaceTemp, `${fmtNum(res.interfaceTempC, 1)} °C`]);
  }
  if (res.outerSurfaceTempC != null) {
    details.push([t.outerSurfTemp, `${fmtNum(res.outerSurfaceTempC, 1)} °C`]);
  }

  $("detailList").innerHTML = details
    .map(([k, v]) => `<li><span>${k}</span><strong>${v}</strong></li>`)
    .join("");

  $("sensBody").innerHTML = sens
    .map((row) => {
      const pb = row.paybackYears != null ? `${fmtNum(row.paybackYears, 2)} ${t.years}` : "—";
      const cls = row.priceMultiplier === 1.0 ? ' class="base-row"' : "";
      return `<tr${cls}>
        <td>${row.label}</td>
        <td>${fmtNum(row.energyUnitPrice, 2)}</td>
        <td>${Math.round(row.optimumTotalMm)} mm</td>
        <td>${fmtNum(row.totalCost, 0)} TL</td>
        <td>${pb}</td>
      </tr>`;
    })
    .join("");

  if (res.warnings.length > 0) {
    $("warningsList").innerHTML = res.warnings.map((w) => `<li>${w}</li>`).join("");
    $("warningsBox").classList.add("visible");
  } else {
    $("warningsBox").classList.remove("visible");
  }
}

function setupCanvas() {
  const canvas = $("costChart");
  const dpr = window.devicePixelRatio || 1;
  const rect = canvas.getBoundingClientRect();
  const w = Math.max(rect.width, 320);
  const h = Math.max(rect.height, 260);
  canvas.width = Math.round(w * dpr);
  canvas.height = Math.round(h * dpr);
  const ctx = canvas.getContext("2d");
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  return { ctx, w, h };
}

function drawPlaceholder() {
  const { ctx, w, h } = setupCanvas();
  ctx.fillStyle = "#ffffff";
  ctx.fillRect(0, 0, w, h);
  ctx.fillStyle = "#627d98";
  ctx.font = "13px Inter, Segoe UI, sans-serif";
  ctx.textAlign = "center";
  ctx.fillText(I18N[currentLang].chartPlaceholder, w / 2, h / 2);
}

function drawChart(res, hoverIdx = null) {
  const points = res.costCurve;
  if (!points || points.length < 2) {
    drawPlaceholder();
    return;
  }

  const t = I18N[currentLang];
  const { ctx, w, h } = setupCanvas();
  ctx.fillStyle = "#ffffff";
  ctx.fillRect(0, 0, w, h);

  const padLeft = w < 440 ? 58 : 72;
  const padRight = 18;
  const padTop = 32;
  const padBottom = 46;
  const plotW = Math.max(w - padLeft - padRight, 100);
  const plotH = Math.max(h - padTop - padBottom, 80);

  const optMm = res.totalThicknessM * 1000;
  const maxXMm = Math.max(points[points.length - 1].thicknessMm, 1);
  let viewMaxMm = Math.min(maxXMm, Math.max(optMm * 2.5, 120));
  let visible = points.filter((p) => p.thicknessMm <= viewMaxMm);
  if (visible.length < 2) {
    visible = points;
    viewMaxMm = maxXMm;
  }

  const sortedTotals = visible.map((p) => p.totalCost).sort((a, b) => a - b);
  const p90 = sortedTotals[Math.min(sortedTotals.length - 1, Math.floor(sortedTotals.length * 0.9))];
  const rawMaxY = Math.max(...visible.map((p) => p.totalCost));
  const maxY = Math.min(rawMaxY * 1.05, Math.max(p90 * 1.15, res.totalCost * 2.3, 1));
  const isClipped = rawMaxY > maxY * 1.01;

  const toX = (mm) => padLeft + (mm / viewMaxMm) * plotW;
  const toY = (val) => padTop + plotH - (val / maxY) * plotH;

  lastChartState = { visible, viewMaxMm, maxY, padLeft, padTop, plotW, plotH, toX, toY };

  const noteEl = $("chartNote");
  if (isClipped) {
    noteEl.textContent = t.chartClippedNote;
    noteEl.classList.add("visible");
  } else {
    noteEl.textContent = "";
    noteEl.classList.remove("visible");
  }

  // Grid & Y ticks
  const yTicks = 4;
  ctx.font = "11px Inter, Segoe UI, sans-serif";
  for (let i = 0; i <= yTicks; i++) {
    const frac = i / yTicks;
    const yVal = maxY * frac;
    const py = padTop + plotH - frac * plotH;
    ctx.strokeStyle = "#edf2f7";
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(padLeft, py);
    ctx.lineTo(padLeft + plotW, py);
    ctx.stroke();

    ctx.fillStyle = "#486581";
    ctx.textAlign = "right";
    ctx.fillText(fmtNum(yVal, 0), padLeft - 8, py + 4);
  }

  // X ticks
  const xTicks = 5;
  for (let i = 0; i <= xTicks; i++) {
    const frac = i / xTicks;
    const xMm = viewMaxMm * frac;
    const px = padLeft + frac * plotW;
    ctx.strokeStyle = "#f4f7fa";
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(px, padTop);
    ctx.lineTo(px, padTop + plotH);
    ctx.stroke();

    ctx.fillStyle = "#486581";
    ctx.textAlign = "center";
    ctx.fillText(fmtNum(xMm / 10, 1), px, padTop + plotH + 17);
  }

  // Axes
  ctx.strokeStyle = "#9fb3c8";
  ctx.lineWidth = 1.5;
  ctx.beginPath();
  ctx.moveTo(padLeft, padTop);
  ctx.lineTo(padLeft, padTop + plotH);
  ctx.lineTo(padLeft + plotW, padTop + plotH);
  ctx.stroke();

  // Axis labels
  ctx.fillStyle = "#334e68";
  ctx.font = "600 11px Inter, Segoe UI, sans-serif";
  ctx.textAlign = "center";
  ctx.fillText(t.chartXAxis, padLeft + plotW / 2, padTop + plotH + 36);
  ctx.textAlign = "left";
  ctx.fillText("TL", 10, padTop + plotH / 2);

  // Clipped series drawer
  function drawSeries(accessor, color, width, dash = []) {
    ctx.save();
    ctx.beginPath();
    ctx.rect(padLeft, padTop, plotW, plotH);
    ctx.clip();

    ctx.strokeStyle = color;
    ctx.lineWidth = width;
    ctx.setLineDash(dash);
    ctx.beginPath();
    visible.forEach((p, i) => {
      const px = toX(p.thicknessMm);
      const py = toY(accessor(p));
      if (i === 0) ctx.moveTo(px, py);
      else ctx.lineTo(px, py);
    });
    ctx.stroke();
    ctx.restore();
  }

  drawSeries((p) => p.energyCost, "#e67e22", 2, [5, 3]);
  drawSeries((p) => p.investmentCost, "#2ecc71", 2, [5, 3]);
  drawSeries((p) => p.totalCost, "#1f6feb", 2.8);

  // Optimum vertical marker + dot
  const optPx = toX(optMm);
  const optPy = toY(Math.min(res.totalCost, maxY));
  ctx.save();
  ctx.strokeStyle = "#d64545";
  ctx.lineWidth = 1.2;
  ctx.setLineDash([4, 4]);
  ctx.beginPath();
  ctx.moveTo(optPx, padTop);
  ctx.lineTo(optPx, padTop + plotH);
  ctx.stroke();
  ctx.restore();

  ctx.fillStyle = "#d64545";
  ctx.strokeStyle = "#ffffff";
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.arc(optPx, optPy, 5.5, 0, Math.PI * 2);
  ctx.fill();
  ctx.stroke();

  ctx.fillStyle = "#c0392b";
  ctx.font = "700 11px Inter, Segoe UI, sans-serif";
  const rightSide = optPx < padLeft + plotW * 0.65;
  ctx.textAlign = rightSide ? "left" : "right";
  ctx.fillText(
    `Optimum: ${fmtNum(optMm / 10, 1)} cm`,
    optPx + (rightSide ? 9 : -9),
    Math.max(optPy - 10, padTop + 14)
  );

  // Legend
  const legend = [
    [t.legendTotal, "#1f6feb"],
    [t.legendEnergy, "#e67e22"],
    [t.legendInvest, "#2ecc71"],
  ];
  let lx = padLeft + plotW;
  ctx.font = "600 11px Inter, Segoe UI, sans-serif";
  for (let i = legend.length - 1; i >= 0; i--) {
    const [label, color] = legend[i];
    const tw = ctx.measureText(label).width;
    ctx.fillStyle = "#334e68";
    ctx.textAlign = "right";
    ctx.fillText(label, lx, 16);
    ctx.strokeStyle = color;
    ctx.lineWidth = 2.6;
    ctx.beginPath();
    ctx.moveTo(lx - tw - 20, 12);
    ctx.lineTo(lx - tw - 6, 12);
    ctx.stroke();
    lx = lx - tw - 32;
  }

  // Hover crosshair
  if (hoverIdx != null && visible[hoverIdx]) {
    const hp = visible[hoverIdx];
    const hx = toX(hp.thicknessMm);
    const hy = toY(Math.min(hp.totalCost, maxY));
    ctx.save();
    ctx.strokeStyle = "rgba(16, 42, 67, 0.35)";
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(hx, padTop);
    ctx.lineTo(hx, padTop + plotH);
    ctx.stroke();
    ctx.fillStyle = "#1f6feb";
    ctx.beginPath();
    ctx.arc(hx, hy, 4.5, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }
}

function handleChartPointer(clientX, clientY) {
  if (!lastResult || !lastChartState) return;
  const canvas = $("costChart");
  const tooltip = $("chartTooltip");
  const rect = canvas.getBoundingClientRect();
  const mx = clientX - rect.left;
  const my = clientY - rect.top;
  const { visible, padLeft, padTop, plotW, plotH, viewMaxMm } = lastChartState;

  if (mx < padLeft || mx > padLeft + plotW || my < padTop || my > padTop + plotH) {
    tooltip.style.display = "none";
    drawChart(lastResult, null);
    return;
  }

  const targetMm = ((mx - padLeft) / plotW) * viewMaxMm;
  let bestIdx = 0;
  let bestDist = Infinity;
  for (let i = 0; i < visible.length; i++) {
    const d = Math.abs(visible[i].thicknessMm - targetMm);
    if (d < bestDist) {
      bestDist = d;
      bestIdx = i;
    }
  }

  const p = visible[bestIdx];
  const t = I18N[currentLang];
  drawChart(lastResult, bestIdx);

  tooltip.innerHTML =
    `<strong>${fmtNum(p.thicknessMm / 10, 1)} cm (${Math.round(p.thicknessMm)} mm)</strong><br>` +
    `${t.legendTotal}: ${fmtNum(p.totalCost, 0)} TL<br>` +
    `${t.legendEnergy}: ${fmtNum(p.energyCost, 0)} TL<br>` +
    `${t.legendInvest}: ${fmtNum(p.investmentCost, 0)} TL`;
  tooltip.style.display = "block";
  const left = mx > rect.width * 0.6 ? mx - tooltip.offsetWidth - 12 : mx + 12;
  tooltip.style.left = `${Math.max(8, left)}px`;
  tooltip.style.top = `${Math.max(8, my - 20)}px`;
}

function handleChartHover(ev) {
  handleChartPointer(ev.clientX, ev.clientY);
}

function handleChartTouch(ev) {
  if (!ev.touches || !ev.touches.length) return;
  const touch = ev.touches[0];
  handleChartPointer(touch.clientX, touch.clientY);
}

function exportCsv() {
  if (!lastResult || !lastResult.costCurve.length) {
    showError(I18N[currentLang].csvNoData);
    return;
  }
  const rows = [
    ["kalinlik_mm", "enerji_bugunku_deger_tl", "yatirim_maliyeti_tl", "toplam_maliyet_bugunku_deger_tl"],
    ...lastResult.costCurve.map((p) => [
      p.thicknessMm.toFixed(1),
      p.energyCost.toFixed(2),
      p.investmentCost.toFixed(2),
      p.totalCost.toFixed(2),
    ]),
  ];
  const csv = rows.map((r) => r.join(",")).join("\n");
  const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "yalitim_maliyet_egrisi.csv";
  a.click();
  URL.revokeObjectURL(url);
}

// Event bindings
document.querySelectorAll(".lang-btn").forEach((btn) => {
  btn.addEventListener("click", () => applyLanguage(btn.dataset.lang));
});
$("material1").addEventListener("change", () => applyMaterial(1));
$("material2").addEventListener("change", () => applyMaterial(2));
$("useSecondLayer").addEventListener("change", updateSecondLayerState);
$("btnCalc").addEventListener("click", () => calculate({ scrollToResults: true }));
$("btnExample").addEventListener("click", loadExample);
$("btnCsv").addEventListener("click", exportCsv);
$("btnClear").addEventListener("click", clearAll);

for (const id of FIELD_IDS) {
  $(id).addEventListener("keydown", (ev) => {
    if (ev.key === "Enter") {
      ev.preventDefault();
      calculate({ scrollToResults: true });
    }
  });
}

$("costChart").addEventListener("mousemove", handleChartHover);
$("costChart").addEventListener("mouseleave", () => {
  $("chartTooltip").style.display = "none";
  if (lastResult) drawChart(lastResult, null);
});
$("costChart").addEventListener("touchstart", handleChartTouch, { passive: true });
$("costChart").addEventListener("touchmove", handleChartTouch, { passive: true });

window.addEventListener("resize", () => {
  if (lastResult) drawChart(lastResult);
  else drawPlaceholder();
});

// Initialize
populateMaterialSelects();
loadExample();
