/**
 * Silindirik boru sistemleri için ısı transferi, sıcaklık profili ve optimum yalıtım motoru.
 * Python `src/yalitim_hesaplama/thermal.py` ve `materials.py` modüllerinin birebir JS karşılığı.
 */

export const ABSOLUTE_ZERO_C = -273.15;
export const MAX_SYSTEM_EFFICIENCY_OR_COP = 10.0;

export const STANDARD_COMMERCIAL_MM = [
  0, 20, 25, 30, 40, 50, 60, 70, 80, 90, 100, 120, 140, 150, 160, 180, 200,
  220, 240, 250, 260, 280, 300, 320, 350, 360, 400, 450, 500,
];

export const INSULATION_MATERIALS = [
  { id: "custom", nameTr: "Özel Değer (Manuel)", nameEn: "Custom (Manual)", k: 0, cost: 0, minTemp: -273.15, maxTemp: 2000 },
  { id: "rockwool", nameTr: "Taş Yünü (Rockwool)", nameEn: "Rockwool", k: 0.040, cost: 3500, minTemp: -50, maxTemp: 650 },
  { id: "glasswool", nameTr: "Cam Yünü (Glass Wool)", nameEn: "Glass Wool", k: 0.038, cost: 2800, minTemp: -50, maxTemp: 450 },
  { id: "pur", nameTr: "Poliüretan Köpük (PUR)", nameEn: "Polyurethane Foam (PUR)", k: 0.025, cost: 5200, minTemp: -180, maxTemp: 110 },
  { id: "rubber", nameTr: "Elastomerik Kauçuk", nameEn: "Elastomeric Rubber", k: 0.036, cost: 4600, minTemp: -50, maxTemp: 105 },
  { id: "calsil", nameTr: "Kalsiyum Silikat", nameEn: "Calcium Silicate", k: 0.055, cost: 6500, minTemp: 0, maxTemp: 650 },
];

export const DEFAULT_SCENARIO = {
  innerDiameterMm: "100",
  outerDiameterMm: "114.3",
  pipeLengthM: "50",
  innerTempC: "150",
  outerTempC: "20",
  innerConvection: "1200",
  outerConvection: "12",
  pipeConductivity: "45",
  layer1Conductivity: "0.040",
  layer1UnitCost: "3500",
  layer2Conductivity: "0.036",
  layer2UnitCost: "4600",
  energyUnitPrice: "3.20",
  annualOperatingHours: "6000",
  projectLifetimeYears: "5",
  discountRatePercent: "10",
  systemEfficiency: "0.85",
  tempSafetyMarginC: "10",
};

const THOUSANDS_DOT_RE = /^[+-]?[1-9]\d{0,2}(\.\d{3})+$/;

export function parseUserNumber(raw, fieldName, lang = "tr") {
  const tr = lang === "tr";
  const cleaned = String(raw ?? "").trim().replace(/\s+/g, "");
  if (!cleaned) {
    throw new Error(tr ? `${fieldName} boş bırakılamaz.` : `${fieldName} cannot be empty.`);
  }
  if (cleaned.includes(".") && cleaned.includes(",")) {
    throw new Error(
      tr
        ? `${fieldName} için binlik ayırıcı kullanmayınız. Örneğin 1200 için '1200', ondalık için '12.5' veya '12,5' yazınız.`
        : `Do not use thousands separators for ${fieldName}. Write '1200' for 1200, and '12.5' or '12,5' for decimals.`
    );
  }
  if (THOUSANDS_DOT_RE.test(cleaned)) {
    throw new Error(
      tr
        ? `${fieldName} için '${cleaned}' binlik ayırıcı gibi görünüyor. Lütfen binlik nokta kullanmadan yazınız (ör. 3500); ondalık ise virgül kullanınız (ör. 3,5).`
        : `'${cleaned}' for ${fieldName} looks like a thousands separator. Please omit thousands dots (e.g. 3500) or use a comma for decimals (e.g. 3,5).`
    );
  }
  const normalized = cleaned.replace(",", ".");
  const val = Number(normalized);
  if (!Number.isFinite(val)) {
    throw new Error(
      tr
        ? `${fieldName} geçerli ve sonlu bir sayı olmalıdır.`
        : `${fieldName} must be a valid finite number.`
    );
  }
  return val;
}

export function validateParameters(p, requireSecondLayer = false, lang = "tr") {
  const tr = lang === "tr";
  if (p.innerDiameterMm <= 0 || p.outerDiameterMm <= 0 || p.pipeLengthM <= 0) {
    throw new Error(tr ? "Çap ve uzunluk değerleri sıfırdan büyük olmalıdır." : "Diameter and length values must be greater than zero.");
  }
  if (p.outerDiameterMm <= p.innerDiameterMm) {
    throw new Error(tr ? "Boru dış çapı, boru iç çapından büyük olmalıdır." : "Pipe outer diameter must be greater than inner diameter.");
  }
  if (p.innerTempC < ABSOLUTE_ZERO_C || p.outerTempC < ABSOLUTE_ZERO_C) {
    throw new Error(tr ? "Sıcaklık değerleri mutlak sıfırdan (-273.15 °C) düşük olamaz." : "Temperature values cannot be below absolute zero (-273.15 °C).");
  }
  if (
    p.innerConvection <= 0 ||
    p.outerConvection <= 0 ||
    p.pipeConductivity <= 0 ||
    p.layer1Conductivity <= 0
  ) {
    throw new Error(tr ? "Isı iletim ve taşınım katsayıları sıfırdan büyük olmalıdır." : "Conductivity and convection coefficients must be greater than zero.");
  }
  if (p.layer1UnitCost < 0 || p.energyUnitPrice < 0) {
    throw new Error(tr ? "Maliyet ve enerji fiyatı değerleri negatif olamaz." : "Cost and energy price values cannot be negative.");
  }
  if (p.annualOperatingHours <= 0 || p.annualOperatingHours > 8760) {
    throw new Error(tr ? "Yıllık çalışma süresi 0 ile 8760 saat arasında olmalıdır." : "Annual operating hours must be between 0 and 8760.");
  }
  if (p.projectLifetimeYears <= 0) {
    throw new Error(tr ? "Proje ömrü sıfırdan büyük olmalıdır." : "Project lifetime must be greater than zero.");
  }
  if (p.discountRatePercent < 0) {
    throw new Error(tr ? "Reel iskonto oranı negatif olamaz." : "Real discount rate cannot be negative.");
  }
  if ((p.tempSafetyMarginC ?? 0) < 0) {
    throw new Error(tr ? "Sıcaklık güvenlik payı negatif olamaz." : "Temperature safety margin cannot be negative.");
  }
  if (p.systemEfficiency <= 0) {
    throw new Error(tr ? "Sistem verimi / COP sıfırdan büyük olmalıdır." : "System efficiency / COP must be greater than zero.");
  }
  if (p.systemEfficiency > MAX_SYSTEM_EFFICIENCY_OR_COP) {
    throw new Error(
      tr
        ? `Sistem verimi / COP değeri ${MAX_SYSTEM_EFFICIENCY_OR_COP} üstünde olamaz. Kazan verimini yüzde (ör. 85) yerine ondalık (ör. 0.85) giriniz.`
        : `System efficiency / COP cannot exceed ${MAX_SYSTEM_EFFICIENCY_OR_COP}. Enter boiler efficiency as a decimal (e.g. 0.85) instead of percentage (e.g. 85).`
    );
  }
  if (requireSecondLayer) {
    if (!Number.isFinite(p.layer2Conductivity) || !Number.isFinite(p.layer2UnitCost)) {
      throw new Error(tr ? "2. katman ısı iletkenliği ve birim maliyeti girilmelidir." : "Layer 2 conductivity and unit cost must be provided.");
    }
    if (p.layer2Conductivity <= 0) {
      throw new Error(tr ? "2. katman ısı iletkenliği sıfırdan büyük olmalıdır." : "Layer 2 conductivity must be greater than zero.");
    }
    if (p.layer2UnitCost < 0) {
      throw new Error(tr ? "2. katman birim maliyeti negatif olamaz." : "Layer 2 unit cost cannot be negative.");
    }
  }
}

function tempWithinLimits(tA, tB, minT, maxT, safetyMarginC = 0) {
  const low = Math.min(tA, tB);
  const high = Math.max(tA, tB);
  if (minT != null && low < minT + safetyMarginC) return false;
  if (maxT != null && high > maxT - safetyMarginC) return false;
  return true;
}

export function presentWorthFactor(lifetimeYears, discountRatePercent = 0) {
  if (discountRatePercent === 0) return lifetimeYears;
  const r = discountRatePercent / 100.0;
  return (1.0 - Math.pow(1.0 + r, -lifetimeYears)) / r;
}

export function nearestCommercialThicknessMm(thicknessMm, lang = "tr") {
  if (thicknessMm <= 0) {
    return { mm: 0, text: lang === "tr" ? "0 mm (Yalıtım gerekmiyor)" : "0 mm (No insulation needed)" };
  }
  let nearest = STANDARD_COMMERCIAL_MM[1];
  let bestDiff = Math.abs(nearest - thicknessMm);
  for (let i = 2; i < STANDARD_COMMERCIAL_MM.length; i++) {
    const std = STANDARD_COMMERCIAL_MM[i];
    const diff = Math.abs(std - thicknessMm);
    if (diff < bestDiff) {
      bestDiff = diff;
      nearest = std;
    }
  }
  if (nearest <= 100) return { mm: nearest, text: `${nearest} mm` };
  if (nearest % 100 === 0) return { mm: nearest, text: `${nearest} mm (${nearest / 100} × 100 mm)` };
  if (nearest % 80 === 0) return { mm: nearest, text: `${nearest} mm (${nearest / 80} × 80 mm)` };
  if (nearest % 50 === 0) return { mm: nearest, text: `${nearest} mm (${nearest / 50} × 50 mm)` };
  return { mm: nearest, text: `${nearest} mm (100 + ${nearest - 100} mm)` };
}

function singleLayerResistances(rIn, rOut, rInsOut, hIn, hOut, kPipe, k1, L) {
  const twoPiL = 2.0 * Math.PI * L;
  const rInConv = 1.0 / (hIn * twoPiL * rIn);
  const rPipe = Math.log(rOut / rIn) / (twoPiL * kPipe);
  const rL1 = rInsOut > rOut ? Math.log(rInsOut / rOut) / (twoPiL * k1) : 0.0;
  const rOutConv = 1.0 / (hOut * twoPiL * rInsOut);
  return [rInConv, rPipe, rL1, rOutConv];
}

function doubleLayerResistances(rIn, rOut, rL1Out, rL2Out, hIn, hOut, kPipe, k1, k2, L) {
  const twoPiL = 2.0 * Math.PI * L;
  const rInConv = 1.0 / (hIn * twoPiL * rIn);
  const rPipe = Math.log(rOut / rIn) / (twoPiL * kPipe);
  const rL1 = rL1Out > rOut ? Math.log(rL1Out / rOut) / (twoPiL * k1) : 0.0;
  const rL2 = rL2Out > rL1Out ? Math.log(rL2Out / rL1Out) / (twoPiL * k2) : 0.0;
  const rOutConv = 1.0 / (hOut * twoPiL * rL2Out);
  return [rInConv, rPipe, rL1, rL2, rOutConv];
}

function calcAnnualEnergyCost(qW, hours, price, eff) {
  return ((qW / eff) * hours / 1000.0) * price;
}

export function optimizeSingleLayer(p, { maxThicknessMm = 500, stepMm = 1, lang = "tr" } = {}) {
  validateParameters(p, false, lang);
  const tr = lang === "tr";
  const rIn = p.innerDiameterMm / 2000.0;
  const rOut = p.outerDiameterMm / 2000.0;
  const pwf = presentWorthFactor(p.projectLifetimeYears, p.discountRatePercent);
  const deltaT = p.innerTempC - p.outerTempC;

  const bareParts = singleLayerResistances(
    rIn, rOut, rOut, p.innerConvection, p.outerConvection,
    p.pipeConductivity, p.layer1Conductivity, p.pipeLengthM
  );
  const bareRes = bareParts[0] + bareParts[1] + bareParts[2] + bareParts[3];
  const bareQ = Math.abs(deltaT) / bareRes;
  const bareAnnualCost = calcAnnualEnergyCost(bareQ, p.annualOperatingHours, p.energyUnitPrice, p.systemEfficiency);

  let bestTotal = Infinity;
  let bestMm = 0;
  let bestQ = bareQ;
  let bestAnnual = bareAnnualCost;
  let bestLifetimeEnergy = bareAnnualCost * pwf;
  let bestInv = 0;
  let bestOuterTemp = p.outerTempC + deltaT * (bareParts[3] / bareRes);
  let rejectedForTemp = false;
  const curve = [];

  for (let mm = 0; mm <= maxThicknessMm; mm += stepMm) {
    const rInsOut = rOut + mm / 1000.0;
    const [rIc, rPipe, rL1, rOc] = singleLayerResistances(
      rIn, rOut, rInsOut, p.innerConvection, p.outerConvection,
      p.pipeConductivity, p.layer1Conductivity, p.pipeLengthM
    );
    const res = rIc + rPipe + rL1 + rOc;
    const tPipeOut = p.innerTempC - deltaT * ((rIc + rPipe) / res);
    const tOuterSurf = p.outerTempC + deltaT * (rOc / res);

    const margin = p.tempSafetyMarginC ?? 0;
    if (mm > 0 && !tempWithinLimits(tPipeOut, tOuterSurf, p.layer1MinTempC, p.layer1MaxTempC, margin)) {
      rejectedForTemp = true;
      continue;
    }

    const qW = Math.abs(deltaT) / res;
    const annualCost = calcAnnualEnergyCost(qW, p.annualOperatingHours, p.energyUnitPrice, p.systemEfficiency);
    const lifetimeEnergy = annualCost * pwf;
    const invCost = Math.PI * (rInsOut * rInsOut - rOut * rOut) * p.pipeLengthM * p.layer1UnitCost;
    const total = lifetimeEnergy + invCost;

    curve.push({ thicknessMm: mm, energyCost: lifetimeEnergy, investmentCost: invCost, totalCost: total });

    if (total < bestTotal) {
      bestTotal = total;
      bestMm = mm;
      bestQ = qW;
      bestAnnual = annualCost;
      bestLifetimeEnergy = lifetimeEnergy;
      bestInv = invCost;
      bestOuterTemp = tOuterSurf;
    }
  }

  const hitUpper = bestMm >= maxThicknessMm;
  const materialUnsuitable = rejectedForTemp && bestMm === 0 && curve.length === 1;
  const warnings = [];
  if (materialUnsuitable) {
    warnings.push(
      tr
        ? "1. katman malzemesi bu çalışma sıcaklığına dayanmadığı için hiçbir pozitif kalınlık uygulanamadı."
        : "Layer 1 material cannot withstand this operating temperature; no positive thickness could be applied."
    );
  }
  if (hitUpper) {
    warnings.push(
      tr
        ? `Optimum kalınlık arama üst sınırına (${maxThicknessMm} mm) dayandı; gerçek optimum daha kalın olabilir.`
        : `Optimum thickness hit the search upper bound (${maxThicknessMm} mm); true optimum may be thicker.`
    );
  }
  if (p.innerTempC < p.outerTempC) {
    warnings.push(
      tr
        ? "Soğuk hat tespit edildi: Bu model yalnızca ekonomik optimizasyon yapar; yoğuşma kontrolü ayrıca yapılmalıdır."
        : "Cold line detected: this model performs economic optimization only; surface condensation checks must be done separately."
    );
  }

  let comm;
  const margin = p.tempSafetyMarginC ?? 0;
  if (materialUnsuitable) {
    comm = {
      mm: 0,
      text: tr
        ? "Uygun değil (bu malzeme bu sıcaklığa dayanmıyor)"
        : "Unsuitable (material cannot withstand this temperature)",
    };
  } else {
    comm = nearestCommercialThicknessMm(bestMm, lang);
    if (comm.mm > 0) {
      const checkSingle = (candMm) => {
        const [rIc, rPipe, rL1, rOc] = singleLayerResistances(
          rIn, rOut, rOut + candMm / 1000.0, p.innerConvection, p.outerConvection,
          p.pipeConductivity, p.layer1Conductivity, p.pipeLengthM
        );
        const res = rIc + rPipe + rL1 + rOc;
        const tPipeOut = p.innerTempC - deltaT * ((rIc + rPipe) / res);
        const tOuterSurf = p.outerTempC + deltaT * (rOc / res);
        return tempWithinLimits(tPipeOut, tOuterSurf, p.layer1MinTempC, p.layer1MaxTempC, margin);
      };
      if (!checkSingle(comm.mm)) {
        for (const cand of STANDARD_COMMERCIAL_MM) {
          if (cand <= comm.mm) continue;
          if (checkSingle(cand)) {
            comm = nearestCommercialThicknessMm(cand, lang);
            warnings.push(
              tr
                ? `Ticari kalınlık yuvarlaması sıcaklık sınırını aştığı için bir üst standart kalınlığa (${comm.mm} mm) çıkarıldı.`
                : `Commercial rounding exceeded temperature limit; stepped up to next standard thickness (${comm.mm} mm).`
            );
            break;
          }
        }
      }
    }
  }
  const annualSavings = bareAnnualCost - bestAnnual;
  const savingsPercent = bareAnnualCost > 0 ? (annualSavings / bareAnnualCost) * 100.0 : 0.0;
  const paybackYears = bestInv <= 0 ? 0.0 : annualSavings <= 0 ? null : bestInv / annualSavings;

  return {
    layer1ThicknessM: bestMm / 1000.0,
    layer2ThicknessM: 0,
    totalThicknessM: bestMm / 1000.0,
    heatTransferW: bestQ,
    bareHeatTransferW: bareQ,
    annualEnergyCost: bestAnnual,
    bareAnnualEnergyCost: bareAnnualCost,
    annualSavings,
    savingsPercent,
    paybackYears,
    lifetimeEnergyCost: bestLifetimeEnergy,
    investmentCost: bestInv,
    totalCost: bestTotal,
    criticalRadiusM: p.layer1Conductivity / p.outerConvection,
    projectLifetimeYears: p.projectLifetimeYears,
    pwf,
    recommendedLayer1CommercialMm: comm.mm,
    recommendedLayer2CommercialMm: 0,
    commercialRecommendationText: comm.text,
    interfaceTempC: null,
    outerSurfaceTempC: bestOuterTemp,
    hitUpperBound: hitUpper,
    warnings,
    costCurve: curve,
  };
}

export function optimizeDoubleLayer(p, { maxLayerThicknessMm = 250, stepMm = 2, lang = "tr" } = {}) {
  validateParameters(p, true, lang);
  const tr = lang === "tr";
  const rIn = p.innerDiameterMm / 2000.0;
  const rOut = p.outerDiameterMm / 2000.0;
  const k1 = p.layer1Conductivity;
  const k2 = p.layer2Conductivity;
  const c1 = p.layer1UnitCost;
  const c2 = p.layer2UnitCost;
  const pwf = presentWorthFactor(p.projectLifetimeYears, p.discountRatePercent);
  const deltaT = p.innerTempC - p.outerTempC;

  const bareParts = singleLayerResistances(
    rIn, rOut, rOut, p.innerConvection, p.outerConvection,
    p.pipeConductivity, k1, p.pipeLengthM
  );
  const bareRes = bareParts[0] + bareParts[1] + bareParts[2] + bareParts[3];
  const bareQ = Math.abs(deltaT) / bareRes;
  const bareAnnualCost = calcAnnualEnergyCost(bareQ, p.annualOperatingHours, p.energyUnitPrice, p.systemEfficiency);

  let bestTotal = Infinity;
  let bestT1 = 0;
  let bestT2 = 0;
  let bestQ = bareQ;
  let bestAnnual = bareAnnualCost;
  let bestLifetimeEnergy = bareAnnualCost * pwf;
  let bestInv = 0;
  let bestInterfaceTemp = p.innerTempC - deltaT * ((bareParts[0] + bareParts[1]) / bareRes);
  let bestOuterTemp = p.outerTempC + deltaT * (bareParts[3] / bareRes);
  let rejectedForTemp = false;

  const envelope = new Map();

  function evaluate(t1Mm, t2Mm) {
    const rL1 = rOut + t1Mm / 1000.0;
    const rL2 = rL1 + t2Mm / 1000.0;
    const [rIc, rPipe, rL1Res, rL2Res, rOc] = doubleLayerResistances(
      rIn, rOut, rL1, rL2, p.innerConvection, p.outerConvection,
      p.pipeConductivity, k1, k2, p.pipeLengthM
    );
    const res = rIc + rPipe + rL1Res + rL2Res + rOc;
    const tPipeOut = p.innerTempC - deltaT * ((rIc + rPipe) / res);
    const tInt = p.innerTempC - deltaT * ((rIc + rPipe + rL1Res) / res);
    const tOut = p.outerTempC + deltaT * (rOc / res);

    const margin = p.tempSafetyMarginC ?? 0;
    if (t1Mm > 0 && !tempWithinLimits(tPipeOut, tInt, p.layer1MinTempC, p.layer1MaxTempC, margin)) {
      return { ok: false };
    }
    if (t2Mm > 0 && !tempWithinLimits(tInt, tOut, p.layer2MinTempC, p.layer2MaxTempC, margin)) {
      return { ok: false };
    }

    const qW = Math.abs(deltaT) / res;
    const annualCost = calcAnnualEnergyCost(qW, p.annualOperatingHours, p.energyUnitPrice, p.systemEfficiency);
    const lifetimeEnergy = annualCost * pwf;
    const vol1 = Math.PI * (rL1 * rL1 - rOut * rOut) * p.pipeLengthM;
    const vol2 = Math.PI * (rL2 * rL2 - rL1 * rL1) * p.pipeLengthM;
    const invCost = vol1 * c1 + vol2 * c2;
    const total = lifetimeEnergy + invCost;
    return { ok: true, total, qW, annualCost, lifetimeEnergy, invCost, tInt, tOut };
  }

  for (let t1 = 0; t1 <= maxLayerThicknessMm; t1 += stepMm) {
    for (let t2 = 0; t2 <= maxLayerThicknessMm; t2 += stepMm) {
      const ev = evaluate(t1, t2);
      if (!ev.ok) {
        rejectedForTemp = true;
        continue;
      }
      const totalMm = t1 + t2;
      const existing = envelope.get(totalMm);
      if (!existing || ev.total < existing.totalCost) {
        envelope.set(totalMm, {
          thicknessMm: totalMm,
          energyCost: ev.lifetimeEnergy,
          investmentCost: ev.invCost,
          totalCost: ev.total,
        });
      }
      if (ev.total < bestTotal) {
        bestTotal = ev.total;
        bestT1 = t1;
        bestT2 = t2;
        bestQ = ev.qW;
        bestAnnual = ev.annualCost;
        bestLifetimeEnergy = ev.lifetimeEnergy;
        bestInv = ev.invCost;
        bestInterfaceTemp = ev.tInt;
        bestOuterTemp = ev.tOut;
      }
    }
  }

  if (stepMm > 1) {
    const t1Min = Math.max(0, bestT1 - stepMm);
    const t1Max = Math.min(maxLayerThicknessMm, bestT1 + stepMm);
    const t2Min = Math.max(0, bestT2 - stepMm);
    const t2Max = Math.min(maxLayerThicknessMm, bestT2 + stepMm);
    for (let t1 = t1Min; t1 <= t1Max; t1++) {
      for (let t2 = t2Min; t2 <= t2Max; t2++) {
        const ev = evaluate(t1, t2);
        if (!ev.ok) continue;
        if (ev.total < bestTotal) {
          bestTotal = ev.total;
          bestT1 = t1;
          bestT2 = t2;
          bestQ = ev.qW;
          bestAnnual = ev.annualCost;
          bestLifetimeEnergy = ev.lifetimeEnergy;
          bestInv = ev.invCost;
          bestInterfaceTemp = ev.tInt;
          bestOuterTemp = ev.tOut;
        }
      }
    }
  }

  const hitUpper = bestT1 >= maxLayerThicknessMm || bestT2 >= maxLayerThicknessMm;
  const materialUnsuitable = rejectedForTemp && bestT1 === 0 && bestT2 === 0 && envelope.size === 1;
  const warnings = [];
  if (materialUnsuitable) {
    warnings.push(
      tr
        ? "Seçilen malzemelerin sıcaklık sınırları nedeniyle hiçbir yalıtım kombinasyonu uygulanamadı."
        : "No insulation combination could be applied due to material temperature limits."
    );
  } else if (rejectedForTemp) {
    warnings.push(
      tr
        ? "Malzeme sıcaklık sınırlarını aşan kombinasyonlar elendi (2. katman arayüz sıcaklığı kontrol edildi)."
        : "Combinations exceeding material temperature limits were filtered out (Layer 2 interface temperature checked)."
    );
  }
  if (hitUpper) {
    warnings.push(
      tr
        ? `Katman kalınlığı arama üst sınırına (${maxLayerThicknessMm} mm) dayandı; gerçek optimum daha kalın olabilir.`
        : `Layer thickness hit the search upper bound (${maxLayerThicknessMm} mm); true optimum may be thicker.`
    );
  }
  if (p.innerTempC < p.outerTempC) {
    warnings.push(
      tr
        ? "Soğuk hat tespit edildi: Bu model yalnızca ekonomik optimizasyon yapar; yoğuşma kontrolü ayrıca yapılmalıdır."
        : "Cold line detected: this model performs economic optimization only; surface condensation checks must be done separately."
    );
  }

  const curve = Array.from(envelope.keys())
    .sort((a, b) => a - b)
    .map((k) => envelope.get(k));
  const outerK = bestT2 > 0 ? k2 : k1;

  let commL1 = 0;
  let commL2 = 0;
  let commText;
  if (materialUnsuitable) {
    commText = tr
      ? "Uygun değil (seçilen malzemeler bu sıcaklığa dayanmıyor)"
      : "Unsuitable (selected materials cannot withstand this temperature)";
  } else {
    commL1 = nearestCommercialThicknessMm(bestT1, lang).mm;
    commL2 = nearestCommercialThicknessMm(bestT2, lang).mm;
    if ((commL1 > 0 || commL2 > 0) && !evaluate(commL1, commL2).ok) {
      const origL1 = commL1;
      const origL2 = commL2;
      let foundSafe = false;
      for (const candL1 of STANDARD_COMMERCIAL_MM) {
        if (candL1 <= origL1) continue;
        if (evaluate(candL1, origL2).ok) {
          commL1 = candL1;
          foundSafe = true;
          break;
        }
      }
      if (!foundSafe) {
        const lowerL2 = STANDARD_COMMERCIAL_MM.filter((m) => m < origL2).reverse();
        for (const candL2 of lowerL2) {
          for (const candL1 of STANDARD_COMMERCIAL_MM) {
            if (candL1 < origL1) continue;
            if (evaluate(candL1, candL2).ok) {
              commL1 = candL1;
              commL2 = candL2;
              foundSafe = true;
              break;
            }
          }
          if (foundSafe) break;
        }
      }
      if (foundSafe) {
        warnings.push(
          tr
            ? `Ticari yuvarlama (${origL1} + ${origL2} mm) sıcaklık sınırını aştığı için güvenli standart kalınlığa (${commL1} + ${commL2} mm) yükseltildi.`
            : `Commercial rounding (${origL1} + ${origL2} mm) exceeded temperature limit; stepped up to safe standard thickness (${commL1} + ${commL2} mm).`
        );
      }
    }
    commText = tr
      ? `1. Katman: ${commL1} mm + 2. Katman: ${commL2} mm (Toplam ${commL1 + commL2} mm)`
      : `Layer 1: ${commL1} mm + Layer 2: ${commL2} mm (Total ${commL1 + commL2} mm)`;
  }

  const annualSavings = bareAnnualCost - bestAnnual;
  const savingsPercent = bareAnnualCost > 0 ? (annualSavings / bareAnnualCost) * 100.0 : 0.0;
  const paybackYears = bestInv <= 0 ? 0.0 : annualSavings <= 0 ? null : bestInv / annualSavings;

  return {
    layer1ThicknessM: bestT1 / 1000.0,
    layer2ThicknessM: bestT2 / 1000.0,
    totalThicknessM: (bestT1 + bestT2) / 1000.0,
    heatTransferW: bestQ,
    bareHeatTransferW: bareQ,
    annualEnergyCost: bestAnnual,
    bareAnnualEnergyCost: bareAnnualCost,
    annualSavings,
    savingsPercent,
    paybackYears,
    lifetimeEnergyCost: bestLifetimeEnergy,
    investmentCost: bestInv,
    totalCost: bestTotal,
    criticalRadiusM: outerK / p.outerConvection,
    projectLifetimeYears: p.projectLifetimeYears,
    pwf,
    recommendedLayer1CommercialMm: commL1,
    recommendedLayer2CommercialMm: commL2,
    commercialRecommendationText: commText,
    interfaceTempC: bestInterfaceTemp,
    outerSurfaceTempC: bestOuterTemp,
    hitUpperBound: hitUpper,
    warnings,
    costCurve: curve,
  };
}

export function runSensitivityAnalysis(p, doubleLayer = false, lang = "tr") {
  const scenarios = lang === "tr"
    ? [
        ["Enerji -%20", 0.8],
        ["Baz Senaryo", 1.0],
        ["Enerji +%20", 1.2],
      ]
    : [
        ["Energy -20%", 0.8],
        ["Base Case", 1.0],
        ["Energy +20%", 1.2],
      ];

  return scenarios.map(([label, mult]) => {
    const shifted = { ...p, energyUnitPrice: p.energyUnitPrice * mult };
    const res = doubleLayer
      ? optimizeDoubleLayer(shifted, { lang })
      : optimizeSingleLayer(shifted, { lang });
    return {
      label,
      priceMultiplier: mult,
      energyUnitPrice: shifted.energyUnitPrice,
      optimumTotalMm: res.totalThicknessM * 1000.0,
      totalCost: res.totalCost,
      paybackYears: res.paybackYears,
    };
  });
}
