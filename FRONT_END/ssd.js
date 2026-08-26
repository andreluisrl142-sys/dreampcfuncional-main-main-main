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
  const ssdGen = Number(ssdOption?.dataset.gen || "");

  if (!motherboard || Number.isNaN(ssdGen)) {
    setResult("", "\u2014", "Selecione uma placa-m\u00e3e e um SSD.");
    return;
  }

  const support = motherboardSupport[motherboard];
  if (!support) {
    setResult("warn", "Verifique manualmente", "N\u00e3o encontrei dados dessa placa-m\u00e3e na tabela de compatibilidade.");
    return;
  }

  if (ssdGen === 0) {
    setResult("ok", "Compat\u00edvel", "SSD SATA funciona normalmente nessa placa-m\u00e3e.");
    return;
  }

  if (support.nvme >= ssdGen) {
    setResult("ok", "Compat\u00edvel", `SSD NVMe PCIe ${ssdGen}.0 pode operar na velocidade esperada dessa placa-m\u00e3e.`);
    return;
  }

  if (support.nvme > 0 && support.nvme < ssdGen) {
    setResult("warn", "Compat\u00edvel com limita\u00e7\u00e3o", `O SSD PCIe ${ssdGen}.0 funciona, mas ficar\u00e1 limitado a PCIe ${support.nvme}.0 nessa placa-m\u00e3e.`);
    return;
  }

  setResult("bad", "N\u00e3o compat\u00edvel", "Essa placa-m\u00e3e n\u00e3o possui suporte NVMe listado para esse SSD.");
}

document.addEventListener("DOMContentLoaded", () => {
  const motherboardSelect = byId("motherboardSelect");
  const ssdSelect = byId("ssdSelect");

  if (!motherboardSelect || !ssdSelect) return;

  motherboardSelect.addEventListener("change", verificarCompatibilidadeSSD);
  ssdSelect.addEventListener("change", verificarCompatibilidadeSSD);
  verificarCompatibilidadeSSD();
});
