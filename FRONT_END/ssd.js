const motherboardSupport = {
  x570: { nvme: 4, sata: true },
  a520: { nvme: 3, sata: true },
  x470: { nvme: 3, sata: true },
  b450: { nvme: 3, sata: true },
  b550: { nvme: 4, sata: true },
  b650: { nvme: 5, sata: true },
  B650EX: { nvme: 5, sata: true },
  x670: { nvme: 5, sata: true },
  x670e: { nvme: 5, sata: true },
  a620: { nvme: 4, sata: true },
  x870e: { nvme: 5, sata: true },
  x870: { nvme: 5, sata: true },
  b850: { nvme: 5, sata: true },
  z790: { nvme: 5, sata: true },
  z690: { nvme: 4, sata: true },
  b760: { nvme: 4, sata: true },
  b660: { nvme: 4, sata: true },
  h770: { nvme: 4, sata: true },
  h610: { nvme: 3, sata: true },
  z590: { nvme: 4, sata: true },
  z490: { nvme: 3, sata: true },
  b560: { nvme: 4, sata: true },
  h570: { nvme: 3, sata: true },
  b460: { nvme: 3, sata: true },
  h410: { nvme: 3, sata: true },
  h110: { nvme: 3, sata: true },
  b250: { nvme: 3, sata: true },
  h270: { nvme: 3, sata: true },
  b360: { nvme: 3, sata: true },
  z390: { nvme: 3, sata: true }
};

function byId(id) {
  return document.getElementById(id);
}

function setResult(statusClass, title, message) {
  const compat = byId("ssd-compat");
  const compatMsg = byId("ssd-compat-msg");

  compat.className = statusClass;
  compat.textContent = title;
  compatMsg.textContent = message;
}

function verificarCompatibilidadeSSD() {
  const motherboardSelect = byId("motherboardSelect");
  const ssdSelect = byId("ssdSelect");

  if (!motherboardSelect || !ssdSelect) return;

  const motherboard = motherboardSelect.value;
  const ssdOption = ssdSelect.selectedOptions[0];
  // Number("") vira 0, que e o codigo de SSD SATA. Por isso o campo vazio
  // precisa ser tratado antes da conversao.
  const rawGen = ssdSelect.value ? ssdOption?.dataset.gen : undefined;
  const ssdGen = rawGen === undefined || rawGen === "" ? NaN : Number(rawGen);

  if (!motherboard || Number.isNaN(ssdGen)) {
    setResult("", "\u2014", "Select a motherboard and an SSD.");
    return;
  }

  const support = motherboardSupport[motherboard];
  if (!support) {
    setResult("warn", "Check manually", "I could not find this motherboard in the compatibility table.");
    return;
  }

  if (ssdGen === 0) {
    setResult("ok", "Compatible", "SATA SSD works normally on this motherboard.");
    return;
  }

  if (support.nvme >= ssdGen) {
    setResult("ok", "Compatible", `NVMe PCIe ${ssdGen}.0 SSD can operate at the expected speed on this motherboard.`);
    return;
  }

  if (support.nvme > 0 && support.nvme < ssdGen) {
    setResult("warn", "Compatible with limitation", `The PCIe ${ssdGen}.0 SSD works, but it will be limited to PCIe ${support.nvme}.0 on this motherboard.`);
    return;
  }

  setResult("bad", "Not compatible", "This motherboard has no listed NVMe support for this SSD.");
}

document.addEventListener("DOMContentLoaded", () => {
  const motherboardSelect = byId("motherboardSelect");
  const ssdSelect = byId("ssdSelect");

  if (!motherboardSelect || !ssdSelect) return;

  motherboardSelect.addEventListener("change", verificarCompatibilidadeSSD);
  ssdSelect.addEventListener("change", verificarCompatibilidadeSSD);
  verificarCompatibilidadeSSD();
});
