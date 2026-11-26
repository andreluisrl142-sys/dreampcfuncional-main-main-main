const ids = {
  gpu: "gpu-select",
  cpu: "cpu-select",
  mobo: "mobo-select",
  ram: "ram-select",
  storage: "storage-select",
  cooler: "cooler-select",
  casePc: "case-select",
  game: "game-select"
};

const gameProfiles = {
  valorant: { label: "VALORANT", multiplier: 2.05 },
  gta_v: { label: "GTA V", multiplier: 1.08 },
  cyberpunk: { label: "Cyberpunk 2077", multiplier: 0.58 },
  war_thunder: { label: "War Thunder", multiplier: 1.28 },
  fortnite: { label: "Fortnite", multiplier: 0.95 },
  league_of_legends: { label: "League of Legends", multiplier: 2.2 },
  overwatch_2: { label: "Overwatch 2", multiplier: 1.35 },
  pubg: { label: "PUBG", multiplier: 0.82 }
};

window.filtrarPlataforma = function filtrarPlataforma() {};

function byId(id) {
  return document.getElementById(id);
}

function selData(id) {
  const el = byId(id);
  const opt = el && el.selectedOptions ? el.selectedOptions[0] : null;
  if (!opt) return {};

  return {
    ...opt.dataset,
    value: opt.value || "",
    label: opt.textContent || ""
  };
}

function toNumber(value) {
  return Number(value || 0);
}

function sum(values) {
  return values.reduce((acc, value) => acc + value, 0);
}

function getMoboPlatform(option) {
  const socket = option.dataset.socket || "";
  if (socket.startsWith("AM")) return "amd";
  if (socket.startsWith("LGA")) return "intel";
  return "all";
}

function cloneOption(option) {
  return option.cloneNode(true);
}

// Tipo de memoria aceito por cada socket de placa-mae.
// LGA1700 tem placas DDR4 e DDR5, por isso aceita os dois e mostra um aviso.
const RAM_TYPES_BY_SOCKET = {
  AM4: ["DDR4"],
  AM5: ["DDR5"],
  LGA1151: ["DDR4"],
  LGA1200: ["DDR4"],
  LGA1700: ["DDR4", "DDR5"]
};

const PSU_HEADROOM_MIN = 30;
const PSU_HEADROOM_MAX = 35;

function computeRecommendedPSU(breakdown, headroomPercent = PSU_HEADROOM_MAX) {
  const totalPeak = sum(Object.values(breakdown));
  const headroom = Math.max(0.3, Math.min(0.35, (headroomPercent || PSU_HEADROOM_MAX) / 100));
  let raw = totalPeak * (1 + headroom);

  if (totalPeak < 300) raw = Math.max(raw, 450);
  if (totalPeak >= 300 && totalPeak < 500) raw = Math.max(raw, 550);
  if (totalPeak >= 500 && totalPeak < 700) raw = Math.max(raw, 650);
  if (totalPeak >= 700) raw = Math.max(raw, 850);
  if (totalPeak >= 250) raw = Math.max(raw, 600);

  const sizes = [450, 500, 550, 600, 650, 700, 750, 850, 1000, 1200];
  for (const size of sizes) {
    if (raw <= size) return size;
  }
  return Math.ceil(raw / 100) * 100;
}

function estimateFPS(cpuScore, gpuScore, ramScore) {
  if (!cpuScore || !gpuScore) return 0;
  const fpsBase = gpuScore * 0.7 + cpuScore * 0.2 + ramScore * 0.1;
  return Math.round(fpsBase * 1.2);
}

function inferGpuScore(gpu) {
  const explicitScore = toNumber(gpu.score);
  if (explicitScore) return explicitScore;

  const text = `${gpu.value || ""} ${gpu.label || ""}`.toLowerCase();
  const scores = [
    ["rtx 5090", 550],
    ["rtx 4090", 540],
    ["rtx 4080", 330],
    ["rtx 4070", 220],
    ["rtx 4060 ti", 200],
    ["rtx 4060", 120],
    ["rtx 3090", 190],
    ["rtx 3080 ti", 175],
    ["rtx 3080", 160],
    ["rtx 3070 ti", 128],
    ["rtx 3070", 119],
    ["rtx 3060 ti", 125],
    ["rtx 3060", 125],
    ["rtx 3050", 155],
    ["gtx 1080 ti", 155],
    ["gtx 1080", 120],
    ["gtx 1070", 110],
    ["gtx 1060", 85],
    ["gtx 1050 ti", 55],
    ["gtx 1050", 45],
    ["rx 7900 xtx", 550],
    ["rx 7900 xt", 550],
    ["rx 7800 xt", 460],
    ["rx 7700 xt", 400],
    ["rx 7600 xt", 300],
    ["rx 7600", 300],
    ["rx 6950 xt", 500],
    ["rx 6800 xt", 430],
    ["rx 6750 xt", 380],
    ["rx 6700", 390],
    ["rx 6650 xt", 310],
    ["rx 6600", 190],
    ["rx 6500 xt", 180],
    ["rx 6400", 156],
    ["rx 5700 xt", 160],
    ["rx 5600", 170],
    ["rx 5500 xt", 150]
  ];

  const match = scores.find(([model]) => text.includes(model));
  return match ? match[1] : 0;
}

function inferGpuDimensions(gpu) {
  if (!gpu.value) return null;

  const text = `${gpu.value || ""} ${gpu.label || ""}`.toLowerCase();
  const explicitDimensions = {
    rtx1050: [145, 112, 40],
    rtx1050ti: [145, 112, 40],
    rtx1060: [250, 112, 40],
    rtx1070: [267, 112, 40],
    rtx1070ti: [267, 112, 40],
    rtx1080: [267, 112, 40],
    rtx1080ti: [267, 112, 40],
    rtx2060: [229, 113, 40],
    rtx2060super: [229, 113, 40],
    rtx2070: [229, 113, 40],
    rtx2070super: [267, 113, 45],
    rtx2080: [267, 115, 50],
    rtx2080super: [267, 115, 50],
    rtx2080ti: [267, 115, 50],
    rtx3050_6gb: [230, 120, 45],
    rtx3050_8gb: [240, 120, 45],
    rtx3060_8: [242, 120, 45],
    rtx3060_12: [242, 120, 45],
    rtx3060ti: [242, 120, 45],
    rtx3070: [267, 120, 50],
    rtx3070ti: [267, 120, 55],
    rtx3080_10: [285, 130, 60],
    rtx3080ti: [285, 130, 60],
    rtx3090: [313, 138, 61],
    rtx4060: [240, 120, 45],
    rtx4060ti: [245, 120, 45],
    rtx4070super: [267, 120, 50],
    rtx4070ti: [305, 138, 65],
    rtx4080_16gb: [310, 140, 70],
    rtx4080super: [310, 140, 70],
    rtx4090: [360, 150, 75],
    rtx5060_8gb: [240, 120, 45],
    rtx5060ti_8gb: [260, 125, 50],
    rtx5060ti_16gb: [270, 125, 55],
    rtx5070ti_12gb: [300, 135, 60],
    rtx5070ti_16gb: [320, 140, 65],
    rtx5080: [340, 150, 70],
    rtx5090: [360, 160, 80],
    rx9060xt: [280, 130, 55],
    rx9070xt: [330, 135, 60],
    rx6500xt: [190, 110, 40],
    rx6600: [240, 120, 45],
    rx6650xt: [270, 130, 50],
    rx6700: [267, 130, 50],
    rx6750xt: [295, 135, 55],
    rx6800xt: [300, 135, 60],
    rx6950xt: [320, 140, 65],
    rx7600xt: [280, 130, 55],
    rx7700xt: [300, 135, 60],
    rx7800xt: [320, 140, 65],
    rx7900xt: [330, 140, 70],
    rx7900xtx: [340, 145, 70],
    rx6400: [170, 110, 38],
    rx5700xt: [270, 120, 50],
    rx5600xt: [240, 120, 45],
    rx5500xt: [230, 120, 45]
  };
  const key = (gpu.value || "").toLowerCase();
  const dimensions = explicitDimensions[key];

  if (dimensions) {
    return {
      comprimento: dimensions[0],
      altura: dimensions[1],
      espessura: dimensions[2]
    };
  }

  const power = toNumber(gpu.power);
  if (power >= 450 || text.includes("5090")) return { comprimento: 360, altura: 160, espessura: 80 };
  if (power >= 320 || text.includes("4090") || text.includes("7900")) return { comprimento: 340, altura: 145, espessura: 70 };
  if (power >= 220) return { comprimento: 305, altura: 135, espessura: 60 };
  if (power >= 150) return { comprimento: 260, altura: 125, espessura: 50 };
  return { comprimento: 220, altura: 115, espessura: 45 };
}

function getSelectedCaseLimits(casePc) {
  if (!casePc.value) return null;

  return {
    nome: casePc.label,
    maxComprimentoGPU: toNumber(casePc.maxComprimentoGpu),
    maxAlturaGPU: toNumber(casePc.maxAlturaGpu),
    maxEspessuraGPU: toNumber(casePc.maxEspessuraGpu)
  };
}

function verificarGPU(placa, gabinete) {
  const problemas = [];

  if (placa.comprimento > gabinete.maxComprimentoGPU) {
    problemas.push(`GPU length ${placa.comprimento}mm / case ${gabinete.maxComprimentoGPU}mm`);
  }

  if (placa.altura > gabinete.maxAlturaGPU) {
    problemas.push(`GPU height ${placa.altura}mm / case ${gabinete.maxAlturaGPU}mm`);
  }

  if (placa.espessura > gabinete.maxEspessuraGPU) {
    problemas.push(`GPU thickness ${placa.espessura}mm / case ${gabinete.maxEspessuraGPU}mm`);
  }

  return {
    compativel: problemas.length === 0,
    problemas
  };
}

function estimateGameFPS(cpuScore, gpuScore, ramScore, gameKey) {
  const baseFPS = estimateFPS(cpuScore, gpuScore, ramScore);
  const profile = gameProfiles[gameKey] || gameProfiles.valorant;

  if (!baseFPS) return 0;
  return Math.max(1, Math.round(baseFPS * profile.multiplier));
}

function getGameFPSList(cpuScore, gpuScore, ramScore) {
  return Object.entries(gameProfiles).map(([key, profile]) => ({
    key,
    label: profile.label,
    fps: estimateGameFPS(cpuScore, gpuScore, ramScore, key)
  }));
}

function createCharts() {
  const consumptionCanvas = byId("consumptionChart");
  const fpsCanvas = byId("fpsChart");

  if (!consumptionCanvas || !fpsCanvas || typeof Chart === "undefined") {
    return { consumptionChart: null, fpsChart: null };
  }

  const consumptionChart = new Chart(consumptionCanvas.getContext("2d"), {
    type: "bar",
    data: {
      labels: ["CPU", "GPU", "RAM", "Storage", "Cooler", "Other"],
      datasets: [{
        label: "W",
        data: [0, 0, 0, 0, 0, 0],
        backgroundColor: "rgba(79, 195, 247, 0.65)"
      }]
    },
    options: {
      plugins: { legend: { display: false } },
      scales: {
        y: { beginAtZero: true, ticks: { color: "#cbd5e1" } },
        x: { ticks: { color: "#cbd5e1" } }
      }
    }
  });

  const fpsChart = new Chart(fpsCanvas.getContext("2d"), {
    type: "bar",
    data: {
      labels: Object.values(gameProfiles).map((profile) => profile.label),
      datasets: [{
        label: "FPS (1080p)",
        data: Object.keys(gameProfiles).map(() => 0),
        backgroundColor: [
          "rgba(96, 165, 250, 0.85)",
          "rgba(59, 130, 246, 0.45)",
          "rgba(14, 165, 233, 0.45)",
          "rgba(37, 99, 235, 0.55)",
          "rgba(56, 189, 248, 0.55)",
          "rgba(99, 102, 241, 0.5)",
          "rgba(34, 197, 94, 0.45)",
          "rgba(245, 158, 11, 0.45)"
        ]
      }]
    },
    options: {
      plugins: { legend: { display: false } },
      scales: {
        y: { beginAtZero: true, ticks: { color: "#cbd5e1" } },
        x: { ticks: { color: "#cbd5e1" } }
      }
    }
  });

  return { consumptionChart, fpsChart };
}

function readBreakdown() {
  const cpu = selData(ids.cpu);
  const gpu = selData(ids.gpu);
  const ram = selData(ids.ram);
  const storage = selData(ids.storage);
  const cooler = selData(ids.cooler);
  const mobo = selData(ids.mobo);
  const casePc = selData(ids.casePc);

  const breakdown = {
    cpu: toNumber(cpu.power),
    gpu: toNumber(gpu.power),
    ram: toNumber(ram.power),
    storage: toNumber(storage.power),
    cooler: toNumber(cooler.power),
    other: toNumber(casePc.power) + toNumber(mobo.power)
  };

  const priceList = [
    cpu.price,
    gpu.price,
    ram.price,
    storage.price,
    cooler.price,
    mobo.price,
    casePc.price
  ].map(toNumber);

  return { breakdown, priceList, raw: { cpu, gpu, ram, storage, cooler, mobo, casePc } };
}

function initPage() {
  const checkBtn = byId("check-btn");
  const clearBtn = byId("clear-btn");
  const compatibilityMsg = byId("compatibility-msg");
  const compatibilityDetails = byId("compat-details");
  const gpuCaseMsg = byId("gpu-case-msg");
  const gpuCaseDetails = byId("gpu-case-details");
  const recommendedPsuEl = byId("recommended-psu");
  const psuReasonEl = byId("psu-reason");
  const totalPriceEl = byId("total-price");
  const priceBreakdownEl = byId("price-breakdown");
  const fpsEstEl = byId("fps-est");
  const fpsGameDetailEl = byId("fps-game-detail");
  const headroomInput = byId("headroom");
  const gameSelect = byId(ids.game);
  const cpuSelect = byId(ids.cpu);
  const moboSelect = byId(ids.mobo);

  if (!checkBtn || !clearBtn || !compatibilityMsg || !gpuCaseMsg || !headroomInput || !cpuSelect || !moboSelect) {
    return;
  }

  const { consumptionChart, fpsChart } = createCharts();
  const originalCpuOptions = Array.from(cpuSelect.options).map(cloneOption);
  const originalMoboOptions = Array.from(moboSelect.options).map(cloneOption);
  let activePlatformFilter = "all";

  function restoreFilteredOptions(select, options) {
    select.innerHTML = "";
    options.forEach((option) => {
      select.appendChild(cloneOption(option));
    });
  }

  function applyPlatformFilter(platform) {
    activePlatformFilter = platform || "all";

    const cpuValue = cpuSelect.value;
    const moboValue = moboSelect.value;

    const filteredCpuOptions = originalCpuOptions.filter((option, index) => {
      if (index === 0) return true;
      return activePlatformFilter === "all" || option.dataset.vendor === activePlatformFilter;
    });

    const filteredMoboOptions = originalMoboOptions.filter((option, index) => {
      if (index === 0) return true;
      return activePlatformFilter === "all" || getMoboPlatform(option) === activePlatformFilter;
    });

    restoreFilteredOptions(cpuSelect, filteredCpuOptions);
    restoreFilteredOptions(moboSelect, filteredMoboOptions);

    cpuSelect.value = Array.from(cpuSelect.options).some((option) => option.value === cpuValue) ? cpuValue : "";
    moboSelect.value = Array.from(moboSelect.options).some((option) => option.value === moboValue) ? moboValue : "";

    document.querySelectorAll("[data-platform-filter]").forEach((button) => {
      button.classList.toggle("is-active", button.dataset.platformFilter === activePlatformFilter);
    });
  }

  function updateAll() {
    const { breakdown, priceList, raw } = readBreakdown();
    const totalPeak = sum(Object.values(breakdown));

    const recommendedPSU = computeRecommendedPSU(breakdown);
    recommendedPsuEl.textContent = `${recommendedPSU} W`;
    psuReasonEl.textContent = `Estimated peak load: ${totalPeak} W - automatic headroom ${PSU_HEADROOM_MIN}-${PSU_HEADROOM_MAX}%`;

    const cpuSocket = raw.cpu.socket || "";
    const moboSocket = raw.mobo.socket || "";
    const ramType = raw.ram.ramType || "";
    const ramTypesForBoard = RAM_TYPES_BY_SOCKET[moboSocket] || [];

    if (cpuSocket && moboSocket && cpuSocket !== moboSocket) {
      compatibilityMsg.textContent = "Incompatible";
      compatibilityDetails.textContent = `CPU socket ${cpuSocket} / motherboard ${moboSocket}`;
    } else if (moboSocket && ramType && ramTypesForBoard.length && !ramTypesForBoard.includes(ramType)) {
      // Ex.: placa AM4 (X570) com memoria DDR5 era marcada como "Compatible".
      compatibilityMsg.textContent = "Incompatible";
      compatibilityDetails.textContent = `${moboSocket} motherboards use ${ramTypesForBoard.join(" or ")}, not ${ramType}.`;
    } else if (cpuSocket && moboSocket) {
      const ramNote = !ramType
        ? " Select the RAM to check the memory type too."
        : ramTypesForBoard.length > 1
          ? ` ${moboSocket} boards exist in DDR4 and DDR5 versions: confirm that your board model uses ${ramType}.`
          : ` Memory: ${ramType} OK.`;
      compatibilityMsg.textContent = "Compatible";
      compatibilityDetails.textContent = `Socket ${cpuSocket} matches.${ramNote} (Checks socket and memory type only.)`;
    } else {
      compatibilityMsg.textContent = "Waiting for selection";
      compatibilityDetails.textContent = "Select a CPU and motherboard to check the socket.";
    }

    const selectedGpuDimensions = inferGpuDimensions(raw.gpu);
    const selectedCaseLimits = getSelectedCaseLimits(raw.casePc);
    if (selectedGpuDimensions && selectedCaseLimits) {
      const gpuResult = verificarGPU(selectedGpuDimensions, selectedCaseLimits);

      if (gpuResult.compativel) {
        gpuCaseMsg.textContent = "Compatible";
        gpuCaseDetails.textContent = `GPU fits in ${selectedCaseLimits.nome}: ${selectedGpuDimensions.comprimento}x${selectedGpuDimensions.altura}x${selectedGpuDimensions.espessura}mm`;
      } else {
        gpuCaseMsg.textContent = "Incompatible";
        gpuCaseDetails.textContent = gpuResult.problemas.join(" | ");
      }
    } else {
      gpuCaseMsg.textContent = "Waiting for selection";
      gpuCaseDetails.textContent = "Select a GPU and case to check internal clearance.";
    }

    const total = sum(priceList);
    totalPriceEl.textContent = `US$ ${total}`;
    priceBreakdownEl.textContent = `${priceList.filter(Boolean).length} components selected - reference prices in US dollars, power supply not included`;

    const cpuScore = toNumber(raw.cpu.score);
    const gpuScore = inferGpuScore(raw.gpu);
    const ramScore = toNumber(raw.ram.score);
    const selectedGame = gameSelect?.value || "valorant";
    const selectedProfile = gameProfiles[selectedGame] || gameProfiles.valorant;
    const fpsList = getGameFPSList(cpuScore, gpuScore, ramScore);
    const fpsEst = estimateGameFPS(cpuScore, gpuScore, ramScore, selectedGame);
    fpsEstEl.textContent = fpsEst ? `${fpsEst} FPS` : "-";
    if (fpsGameDetailEl) {
      fpsGameDetailEl.textContent = `${selectedProfile.label} at 1080p - approximate estimate`;
    }

    if (consumptionChart) {
      consumptionChart.data.datasets[0].data = [
        breakdown.cpu,
        breakdown.gpu,
        breakdown.ram,
        breakdown.storage,
        breakdown.cooler,
        breakdown.other
      ];
      consumptionChart.update();
    }

    if (fpsChart) {
      fpsChart.data.labels = fpsList.map((item) => item.label);
      fpsChart.data.datasets[0].data = fpsList.map((item) => item.fps);
      fpsChart.update();
    }
  }

  function clearAll() {
    applyPlatformFilter("all");

    document.querySelectorAll("select").forEach((select) => {
      select.selectedIndex = 0;
    });
    if (gameSelect) {
      gameSelect.value = "valorant";
    }
    compatibilityMsg.textContent = "-";
    compatibilityDetails.textContent = "";
    gpuCaseMsg.textContent = "-";
    gpuCaseDetails.textContent = "";
    recommendedPsuEl.textContent = "-";
    psuReasonEl.textContent = "";
    totalPriceEl.textContent = "0";
    priceBreakdownEl.textContent = "";
    fpsEstEl.textContent = "-";
    if (fpsGameDetailEl) {
      fpsGameDetailEl.textContent = "Approximate estimate at 1080p";
    }

    if (consumptionChart) {
      consumptionChart.data.datasets[0].data = [0, 0, 0, 0, 0, 0];
      consumptionChart.update();
    }

    if (fpsChart) {
      fpsChart.data.datasets[0].data = Object.keys(gameProfiles).map(() => 0);
      fpsChart.update();
    }
  }

  checkBtn.addEventListener("click", updateAll);
  clearBtn.addEventListener("click", clearAll);
  document.querySelectorAll("[data-platform-filter]").forEach((button) => {
    button.addEventListener("click", () => {
      applyPlatformFilter(button.dataset.platformFilter);
    });
  });

  window.filtrarPlataforma = applyPlatformFilter;
  applyPlatformFilter("all");
}

document.addEventListener("DOMContentLoaded", initPage);
