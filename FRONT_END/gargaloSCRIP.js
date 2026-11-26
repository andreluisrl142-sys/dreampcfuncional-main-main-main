const CPUS = [
  { name: "Ryzen 5 5500 (90)", score: 90, key: "r5_5500" },
  { name: "Ryzen 5 5600 (110)", score: 110, key: "r5_5600" },
  { name: "Ryzen 5 5600X (105)", score: 105, key: "r5_5600x" },
  { name: "Ryzen 5 5600X3D (140)", score: 140, key: "r5_5600x3d" },
  { name: "Ryzen 5 5600G (100)", score: 100, key: "r5_5600g" },
  { name: "Ryzen 5 5600GT (120)", score: 120, key: "r5_5600gt" },
  { name: "Ryzen 7 5700 (130)", score: 130, key: "r7_5700" },
  { name: "Ryzen 7 5700X (140)", score: 140, key: "r7_5700x" },
  { name: "Ryzen 7 5700X3D (160)", score: 160, key: "r7_5700x3d" },
  { name: "Ryzen 7 5700G (110)", score: 110, key: "r7_5700g" },
  { name: "Ryzen 7 5800X (165)", score: 165, key: "r7_5800x" },
  { name: "Ryzen 7 5800X3D (180)", score: 180, key: "r7_5800x3d" },
  { name: "Ryzen 9 5900 (185)", score: 185, key: "r9_5900" },
  { name: "Ryzen 9 5900X (215)", score: 215, key: "r9_5900x" },
  { name: "Ryzen 9 5950X (260)", score: 260, key: "r9_5950x" },
  { name: "Ryzen 7 7700 (170)", score: 170, key: "r7_7700" },
  { name: "Ryzen 7 7700X (300)", score: 300, key: "r7_7700x" },
  { name: "Ryzen 7 7800X3D (280)", score: 280, key: "r7_7800x3d" },
  { name: "Ryzen 7 9800X (280)", score: 280, key: "r7_9800x" },
  { name: "Ryzen 9 9900 (420)", score: 420, key: "r9_9900" },
  { name: "Ryzen 9 9900X (420)", score: 420, key: "r9_9900x" },
  { name: "Ryzen 9 9950X (450)", score: 450, key: "r9_9950x" },
  { name: "Ryzen 9 9950X3D (495)", score: 495, key: "r9_9950x3d" },
  { name: "Core i7-14700K (200)", score: 200, key: "i7_14700k" },
  { name: "Core i7-11700KF (220)", score: 220, key: "i7_11700kf" },
  { name: "Core i7-11700 (190)", score: 190, key: "i7_11700" },
  { name: "Core i7-10700KF (200)", score: 200, key: "i7_10700kf" },
  { name: "Core i7-13700K (280)", score: 280, key: "i7_13700k" },
  { name: "Core i7-13700F (260)", score: 260, key: "i7_13700f" },
  { name: "Core i7-12700K (220)", score: 220, key: "i7_12700k" },
  { name: "Core i7-12700F (195)", score: 195, key: "i7_12700f" },
  { name: "Core i7-10700 (170)", score: 170, key: "i7_10700" },
  { name: "Core i7-10700F (165)", score: 165, key: "i7_10700f" },
  { name: "Core i7-9700K (195)", score: 195, key: "i7_9700k" },
  { name: "Core i7-9700F (185)", score: 185, key: "i7_9700f" },
  { name: "Core i7-9700 (175)", score: 175, key: "i7_9700" },
  { name: "Core i7-8700K (160)", score: 160, key: "i7_8700k" },
  { name: "Core i7-8700 (150)", score: 150, key: "i7_8700" },
  { name: "Core i5-14600K (300)", score: 220, key: "i5_14600k" },
  { name: "Core i5-14400F (250)", score: 150, key: "i5_14400f" },
  { name: "Core i5-13600K (250)", score: 250, key: "i5_13600k" },
  { name: "Core i5-13400F (140)", score: 140, key: "i5_13400f" },
  { name: "Core i5-12600K (180)", score: 180, key: "i5_12600k" },
  { name: "Core i5-12400F (120)", score: 120, key: "i5_12400f" },
  { name: "Core i5-11600K (150)", score: 150, key: "i5_11600k" },
  { name: "Core i5-11600KF (150)", score: 150, key: "i5_11600kf" },
  { name: "Core i5-11400F (110)", score: 110, key: "i5_11400f" },
  { name: "Core i5-11400 (110)", score: 110, key: "i5_11400" },
  { name: "Core i5-10600K (120)", score: 120, key: "i5_10600k" },
  { name: "Core i5-10400F (90)", score: 90, key: "i5_10400f" },
  { name: "Core i5-10400 (90)", score: 90, key: "i5_10400" },
  { name: "Core i5-9600K (135)", score: 135, key: "i5_9600k" },
  { name: "Core i5-9600KF (140)", score: 140, key: "i5_9600kf" },
  { name: "Core i5-8600 (115)", score: 115, key: "i5_8600" },
  { name: "Core i5-8500 (110)", score: 110, key: "i5_8500" },
  { name: "Core i5-8400 (100)", score: 100, key: "i5_8400" },
  { name: "Core i9-14900K (550)", score: 380, key: "i9_14900k" },
  { name: "Core i9-14900KF (500)", score: 380, key: "i9_14900kf" },
  { name: "Core i9-13900K (500)", score: 360, key: "i9_13900k" },
  { name: "Core i9-12900K (320)", score: 320, key: "i9_12900k" },
  { name: "Core i9-12900F (300)", score: 300, key: "i9_12900f" },
  { name: "Core i9-11900K (250)", score: 250, key: "i9_11900k" },
  { name: "Core i9-11900F (230)", score: 230, key: "i9_11900f" },
  { name: "Core i9-10900K (220)", score: 220, key: "i9_10900k" },
  { name: "Core i9-10900F (200)", score: 200, key: "i9_10900f" },
  { name: "Core i9-9900KS (240)", score: 240, key: "i9_9900ks" },
  { name: "Core i9-9900KF (235)", score: 235, key: "i9_9900kf" },
  { name: "Core i9-9900K (230)", score: 230, key: "i9_9900k" },
  { name: "Core i9-9900 (210)", score: 210, key: "i9_9900" },
  { name: "Custom (enter below)", score: null, key: "custom_cpu" }
];

const GPUS = [
  { name: "NVIDIA RTX 1050 (45)", score: 45, key: "rtx1050" },
  { name: "NVIDIA RTX 1050 Ti (55)", score: 55, key: "rtx1050ti" },
  { name: "NVIDIA RTX 1060 (85)", score: 85, key: "rtx1060" },
  { name: "NVIDIA RTX 1070 (110)", score: 110, key: "rtx1070" },
  { name: "NVIDIA RTX 1070 Ti (115)", score: 115, key: "rtx1070ti" },
  { name: "NVIDIA RTX 1080 (120)", score: 120, key: "rtx1080" },
  { name: "NVIDIA RTX 1080 Ti (155)", score: 155, key: "rtx1080ti" },
  { name: "NVIDIA RTX 2060 (91)", score: 91, key: "rtx2060" },
  { name: "NVIDIA RTX 2060 Super (105)", score: 105, key: "rtx2060super" },
  { name: "NVIDIA RTX 2070 (175)", score: 175, key: "rtx2070" },
  { name: "NVIDIA RTX 2070 Super (135)", score: 135, key: "rtx2070super" },
  { name: "NVIDIA RTX 2080 (120)", score: 120, key: "rtx2080" },
  { name: "NVIDIA RTX 2080 Super (145)", score: 145, key: "rtx2080super" },
  { name: "NVIDIA RTX 2080 Ti (165)", score: 165, key: "rtx2080ti" },
  { name: "NVIDIA RTX 3050 (70)", score: 70, key: "rtx3050" },
  { name: "NVIDIA RTX 3060 (125)", score: 125, key: "rtx3060" },
  { name: "NVIDIA RTX 3060 Ti (125)", score: 125, key: "rtx3060ti" },
  { name: "NVIDIA RTX 3070 (119)", score: 119, key: "rtx3070" },
  { name: "NVIDIA RTX 3070 Ti (128)", score: 128, key: "rtx3070ti" },
  { name: "NVIDIA RTX 3080 (160)", score: 160, key: "rtx3080" },
  { name: "NVIDIA RTX 3080 Ti (175)", score: 175, key: "rtx3080ti" },
  { name: "NVIDIA RTX 3090 (190)", score: 190, key: "rtx3090" },
  { name: "NVIDIA RTX 4060 (120)", score: 120, key: "rtx4060" },
  { name: "NVIDIA RTX 4060 Ti (200)", score: 200, key: "rtx4060ti" },
  { name: "NVIDIA RTX 4070 Super (220)", score: 220, key: "rtx4070super" },
  { name: "NVIDIA RTX 4070 Ti (220)", score: 220, key: "rtx4070ti" },
  { name: "NVIDIA RTX 4080 (320)", score: 320, key: "rtx4080_16gb" },
  { name: "NVIDIA RTX 4080 Super (330)", score: 330, key: "rtx4080super" },
  { name: "NVIDIA RTX 4090 (540)", score: 540, key: "rtx4090" },
  { name: "NVIDIA RTX 5060 (320)", score: 150, key: "rtx5060" },
  { name: "NVIDIA RTX 5070 (250)", score: 250, key: "rtx5070" },
  { name: "NVIDIA RTX 5080 (320)", score: 320, key: "rtx5080" },
  { name: "NVIDIA RTX 5090 (550)", score: 145, key: "rtx5090" },
  { name: "AMD RX 9060 XT (180)", score: 180, key: "rx9060xt" },
  { name: "AMD RX 9070 XT (175)", score: 175, key: "rx9070xt" },
  { name: "AMD RX 6500 XT (180)", score: 180, key: "rx6500xt" },
  { name: "AMD RX 6650 XT (310)", score: 310, key: "rx6650xt" },
  { name: "AMD RX 6700 (390)", score: 390, key: "rx6700" },
  { name: "AMD RX 6750 XT (380)", score: 380, key: "rx6750xt" },
  { name: "AMD RX 6800 XT (430)", score: 430, key: "rx6800xt" },
  { name: "AMD RX 6950 XT (500)", score: 500, key: "rx6950xt" },
  { name: "AMD RX 7600 XT (300)", score: 300, key: "rx7600xt" },
  { name: "AMD RX 7700 XT (400)", score: 400, key: "rx7700xt" },
  { name: "AMD RX 7800 XT (582)", score: 582, key: "rx7800xt" },
  { name: "AMD RX 7900 XT (550)", score: 550, key: "rx7900xt" },
  { name: "AMD RX 7900 XTX (600)", score: 600, key: "rx7900xtx" },
  { name: "AMD RX 6400 (156)", score: 156, key: "rx6400" },
  { name: "AMD RX 5700 XT (160)", score: 160, key: "rx5700xt" },
  { name: "AMD RX 5600 XT (170)", score: 170, key: "rx5600xt" },
  { name: "AMD RX 5500 XT (150)", score: 150, key: "rx5500xt" },
  { name: "Custom (enter below)", score: null, key: "custom_gpu" }
];

const cpuSelect = document.getElementById("cpuSelect");
const gpuSelect = document.getElementById("gpuSelect");
const customInputs = document.getElementById("customInputs");
const calcButton = document.getElementById("btnCalc");

function appendPlaceholder(select, text) {
  const option = document.createElement("option");
  option.value = "";
  option.textContent = text;
  option.disabled = true;
  option.selected = true;
  select.appendChild(option);
}

appendPlaceholder(cpuSelect, "Choose a CPU");
appendPlaceholder(gpuSelect, "Choose a GPU");

CPUS.forEach((cpu) => {
  const option = document.createElement("option");
  option.value = cpu.key;
  option.textContent = cpu.name;
  cpuSelect.appendChild(option);
});

GPUS.forEach((gpu) => {
  const option = document.createElement("option");
  option.value = gpu.key;
  option.textContent = gpu.name;
  gpuSelect.appendChild(option);
});

function appendCustomInputs() {
  const cpuCustom = document.createElement("input");
  cpuCustom.type = "number";
  cpuCustom.id = "cpuCustomScore";
  cpuCustom.placeholder = "CPU score custom";

  const gpuCustom = document.createElement("input");
  gpuCustom.type = "number";
  gpuCustom.id = "gpuCustomScore";
  gpuCustom.placeholder = "GPU score custom";

  customInputs.appendChild(cpuCustom);
  customInputs.appendChild(gpuCustom);
}

appendCustomInputs();

function latencyNs(cas, freqMHz) {
  return (cas / freqMHz) * 2000;
}

function ramScore(cas, freq) {
  return 100 / latencyNs(cas, freq);
}

function adjustCpuByRam(cpuScore, cas, freq, idealCAS = 16, idealFreq = 3200, sens = 0.12) {
  const real = ramScore(cas, freq);
  const ideal = ramScore(idealCAS, idealFreq);
  let eff = real / ideal;

  if (eff > 1) eff = 1;
  if (eff < 0) eff = 0;

  const loss = sens * (1 - eff);
  return cpuScore * (1 - loss);
}

function ssdScore(lat) {
  return 100 / lat;
}

function adjustCpuBySSD(cpuScore, lat, idealLat = 0.1, sens = 0.08) {
  const real = ssdScore(lat);
  const ideal = ssdScore(idealLat);
  let eff = real / ideal;

  if (eff > 1) eff = 1;
  if (eff < 0) eff = 0;

  const loss = sens * (1 - eff);
  return cpuScore * (1 - loss);
}

const resolutionDemand = {
  "1080p": 1.0,
  "1440p": 1.35,
  "4k": 2.5
};

function effectiveGpuScore(gpuScore, resolution) {
  const demand = resolutionDemand[resolution] || 1;
  return gpuScore / demand;
}

function compareAndPercent(cpuAdjusted, gpuEffective) {
  if (gpuEffective < cpuAdjusted) {
    const pct = (1 - gpuEffective / cpuAdjusted) * 100;
    return { primary: "GPU", percent: Math.round(pct) };
  }

  if (cpuAdjusted < gpuEffective) {
    const pct = (1 - cpuAdjusted / gpuEffective) * 100;
    return { primary: "CPU", percent: Math.round(pct) };
  }

  return { primary: "None", percent: 0 };
}

let chart = null;

function wrapTickLabel(value, limit = 12) {
  const words = value.split(" ");
  const lines = [];
  let currentLine = "";

  words.forEach((word) => {
    const nextLine = currentLine ? `${currentLine} ${word}` : word;

    if (nextLine.length <= limit) {
      currentLine = nextLine;
      return;
    }

    if (currentLine) {
      lines.push(currentLine);
    }

    currentLine = word;
  });

  if (currentLine) {
    lines.push(currentLine);
  }

  return lines;
}

function renderChart(values) {
  if (typeof Chart === "undefined") {
    console.warn("Chart.js did not load; showing only the results table.");
    return;
  }
  const ctx = document.getElementById("graficoGeral").getContext("2d");
  const labels = ["Original CPU", "CPU after RAM", "CPU after SSD", "Original GPU", "Effective GPU"];

  if (chart) {
    chart.destroy();
  }

  chart = new Chart(ctx, {
    type: "bar",
    data: {
      labels,
      datasets: [{
        label: "Score",
        data: values,
        backgroundColor: [
          "rgba(59, 130, 246, 0.92)",
          "rgba(14, 165, 233, 0.92)",
          "rgba(56, 189, 248, 0.92)",
          "rgba(99, 102, 241, 0.92)",
          "rgba(129, 140, 248, 0.92)"
        ],
        borderColor: [
          "rgba(147, 197, 253, 1)",
          "rgba(125, 211, 252, 1)",
          "rgba(186, 230, 253, 1)",
          "rgba(165, 180, 252, 1)",
          "rgba(199, 210, 254, 1)"
        ],
        borderWidth: 1,
        borderRadius: 8,
        maxBarThickness: 72
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      layout: {
        padding: {
          top: 8,
          right: 8,
          bottom: 0,
          left: 8
        }
      },
      plugins: {
        legend: { display: false },
        title: {
          display: true,
          text: "Component Comparison",
          color: "#dbeafe",
          font: {
            size: 20,
            weight: "600"
          },
          padding: {
            bottom: 20
          }
        },
        tooltip: {
          titleColor: "#eff6ff",
          bodyColor: "#eff6ff",
          backgroundColor: "rgba(8, 20, 37, 0.95)",
          borderColor: "rgba(96, 165, 250, 0.35)",
          borderWidth: 1
        }
      },
      scales: {
        x: {
          ticks: {
            color: "#cbd5e1",
            maxRotation: 0,
            minRotation: 0,
            autoSkip: false,
            padding: 10,
            font: {
              size: 12
            },
            callback(value) {
              const label = this.getLabelForValue(value);
              return wrapTickLabel(label);
            }
          },
          grid: {
            display: false
          }
        },
        y: {
          beginAtZero: true,
          ticks: {
            color: "#cbd5e1",
            padding: 8
          },
          grid: {
            color: "rgba(148, 163, 184, 0.12)"
          }
        }
      }
    }
  });
}

function updateTable(rows) {
  const tbody = document.querySelector("#resultTable tbody");
  tbody.innerHTML = "";

  rows.forEach((row) => {
    const tr = document.createElement("tr");
    const td1 = document.createElement("td");
    const td2 = document.createElement("td");

    td1.textContent = row.name;
    td2.textContent = typeof row.value === "number" ? row.value.toFixed(3) : row.value;

    tr.appendChild(td1);
    tr.appendChild(td2);
    tbody.appendChild(tr);
  });
}

function setProgress(primary, percent) {
  const fill = document.getElementById("progressFill");
  const label = document.getElementById("progressLabel");

  fill.style.width = `${percent}%`;
  label.textContent = primary === "None" ? "No relevant bottleneck" : `${primary} is the bottleneck: ${percent}%`;
}

function setRecommendations(primary, percent, resolution) {
  const rec = document.getElementById("recomendacoes");

  if (primary === "None") {
    rec.textContent = `Balanced configuration for ${resolution}.`;
    return;
  }

  if (primary === "CPU") {
    rec.textContent = `The processor is limiting the system more at ${resolution}. A CPU upgrade or RAM tuning may help.`;
    return;
  }

  rec.textContent = `The graphics card is limiting the system more at ${resolution}. Lowering the resolution or upgrading the GPU is likely to bring more gains.`;
}

calcButton.addEventListener("click", () => {
  const cpuKey = cpuSelect.value;
  const gpuKey = gpuSelect.value;

  if (!cpuKey || !gpuKey) {
    alert("Select a CPU and a GPU.");
    return;
  }

  const cpuItem = CPUS.find((cpu) => cpu.key === cpuKey);
  const gpuItem = GPUS.find((gpu) => gpu.key === gpuKey);

  let cpuScore = cpuItem ? cpuItem.score : null;
  let gpuScore = gpuItem ? gpuItem.score : null;

  const cpuCustom = Number(document.getElementById("cpuCustomScore").value) || null;
  const gpuCustom = Number(document.getElementById("gpuCustomScore").value) || null;

  if (cpuScore === null && cpuCustom) cpuScore = cpuCustom;
  if (gpuScore === null && gpuCustom) gpuScore = gpuCustom;

  // Scores precisam ser numeros finitos e positivos (ex.: -10 gerava 121%).
  if (!isPositiveNumber(cpuScore) || !isPositiveNumber(gpuScore)) {
    alert("Enter valid positive scores for the custom CPU and GPU.");
    return;
  }

  // Respeita os limites min/max dos campos no proprio JavaScript,
  // e nao so no HTML (ex.: frequencia -1 era aceita).
  const numberFields = ["ramFreq", "ramCas", "ssdLat"].map((id) => document.getElementById(id));
  const invalidField = numberFields.find((field) => !isFieldInRange(field));
  if (invalidField) {
    invalidField.reportValidity();
    alert(`Invalid value in "${invalidField.labels?.[0]?.textContent || invalidField.id}". Use a value between ${invalidField.min} and ${invalidField.max}.`);
    invalidField.focus();
    return;
  }

  const ramFreq = Number(document.getElementById("ramFreq").value);
  const ramCas = Number(document.getElementById("ramCas").value);
  const ssdLat = Number(document.getElementById("ssdLat").value);
  const resolution = document.getElementById("resolution").value;

  const cpuAfterRam = adjustCpuByRam(cpuScore, ramCas, ramFreq);
  const cpuAfterSSD = adjustCpuBySSD(cpuAfterRam, ssdLat);
  const gpuEff = effectiveGpuScore(gpuScore, resolution);
  const comparison = compareAndPercent(cpuAfterSSD, gpuEff);

  setProgress(comparison.primary, comparison.percent);
  setRecommendations(comparison.primary, comparison.percent, resolution);

  // A tabela vem antes do grafico: se o Chart.js nao carregar (CDN fora do ar),
  // o resultado em texto continua aparecendo.
  updateTable([
    { name: "Original CPU", value: cpuScore },
    { name: "CPU after RAM", value: cpuAfterRam },
    { name: "CPU after SSD", value: cpuAfterSSD },
    { name: "Original GPU", value: gpuScore },
    { name: `Effective GPU (${resolution})`, value: gpuEff }
  ]);

  renderChart([cpuScore, cpuAfterRam, cpuAfterSSD, gpuScore, gpuEff]);
});

function isPositiveNumber(value) {
  return typeof value === "number" && Number.isFinite(value) && value > 0;
}

function isFieldInRange(field) {
  if (!field || field.value.trim() === "") return false;
  const value = Number(field.value);
  if (!Number.isFinite(value)) return false;
  if (field.min !== "" && value < Number(field.min)) return false;
  if (field.max !== "" && value > Number(field.max)) return false;
  return true;
}
