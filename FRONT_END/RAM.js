const placasMae = [
  { nome: "X470", tipo: "DDR4", maxFreq: 3600 },
  { nome: "X570", tipo: "DDR4", maxFreq: 3600},
  {nome: "X870", tipo:"DDR5", maxFreq: 5200},
  {nome: "A520", tipo:"DDR4", maxFreq: 3200},
  {nome: "A620", tipo:"DDR5", maxFreq: 5200},
  {nome: "B450", tipo:"DDR4", maxFreq: 3600},
  {nome: "B550", tipo:"DDR4", maxFreq: 3600},
  {nome: "B650EX", tipo:"DDR5", maxFreq: 6000},
  {nome: "B670EX", tipo:"DDR5", maxFreq: 6000},
  { nome: "Z790", tipo: "DDR5 / DDR4", maxFreq: 7800 },
  { nome: "Z690", tipo: "DDR5 / DDR4", maxFreq: 6800 }, 
  { nome: "Z590", tipo: "DDR4", maxFreq: 5333 },        
  { nome: "Z490", tipo: "DDR4", maxFreq: 4800 },       
  { nome: "Z390", tipo: "DDR4", maxFreq: 4500 },
  { nome: "B760", tipo: "DDR5 / DDR4", maxFreq: 7200 }, 
  { nome: "B660", tipo: "DDR5 / DDR4", maxFreq: 6200 }, 
  { nome: "B560", tipo: "DDR4", maxFreq: 5000 },        
  { nome: "B460", tipo: "DDR4", maxFreq: 2933 },        
  { nome: "B360", tipo: "DDR4", maxFreq: 2666 },        
  { nome: "B250", tipo: "DDR4", maxFreq: 2400 },
  { nome: "H770", tipo: "DDR5 / DDR4", maxFreq: 7000 }, 
  { nome: "H610", tipo: "DDR5 / DDR4", maxFreq: 5600 }, 
  { nome: "H570", tipo: "DDR4", maxFreq: 4800 },       
  { nome: "H410", tipo: "DDR4", maxFreq: 2933 },        
  { nome: "H270", tipo: "DDR4", maxFreq: 2400 },       
  { nome: "H110", tipo: "DDR4", maxFreq: 2133 },

];

const memorias = [
  { nome: "DDR4 2133 MHz", tipo: "DDR4", freq: 2133, cl: 15 },
  { nome: "DDR4 2400 MHz", tipo: "DDR4", freq: 2400, cl: 15 },
  { nome: "DDR4 2666 MHz", tipo: "DDR4", freq: 2666, cl: 16 },
  { nome: "DDR4 3000 MHz", tipo: "DDR4", freq: 3000, cl: 16 },
  { nome: "DDR4 3200 MHz", tipo: "DDR4", freq: 3200, cl: 16 },
  { nome: "DDR4 3600 MHz", tipo: "DDR4", freq: 3600, cl: 18 },
  { nome: "DDR4 4000 MHz", tipo: "DDR4", freq: 4000, cl: 19 },
  { nome: "DDR4 4400 MHz", tipo: "DDR4", freq: 4400, cl: 19 },
  { nome: "DDR5 4800 MHz", tipo: "DDR5", freq: 4800, cl: 40 },
  { nome: "DDR5 5200 MHz", tipo: "DDR5", freq: 5200, cl: 40 },
  { nome: "DDR5 5600 MHz", tipo: "DDR5", freq: 5600, cl: 36 },
  { nome: "DDR5 6000 MHz", tipo: "DDR5", freq: 6000, cl: 30 },
  { nome: "DDR5 6400 MHz", tipo: "DDR5", freq: 6400, cl: 32 },
  { nome: "DDR5 7200 MHz", tipo: "DDR5", freq: 7200, cl: 34 },
  { nome: "DDR5 8000 MHz", tipo: "DDR5", freq: 8000, cl: 38 },
];

const mbSelect = document.getElementById("mbSelect");
const ramSelect = document.getElementById("ramSelect");

function formatarMemoria(ram) {
  if (ram.nome) return ram.nome;

  const tipo = ram.tipo || "Unknown type";
  const frequencia = ram.freq ? `${ram.freq} MHz` : "frequency not provided";

  return `${tipo} ${frequencia}`.trim();
}

function placaSuportaRam(placaMae, ram) {
  if (!placaMae?.tipo || !ram?.tipo) return false;

  const tiposSuportados = placaMae.tipo
    .split("/")
    .map((tipo) => tipo.trim().toUpperCase());

  return tiposSuportados.includes(ram.tipo.toUpperCase());
}

function formatarFrequencia(valor) {
  return Number.isFinite(Number(valor)) ? `${valor} MHz` : "Not provided";
}

function calcularLatencia(ram) {
  if (!Number.isFinite(Number(ram.cl)) || !Number.isFinite(Number(ram.freq)) || Number(ram.freq) <= 0) {
    return "Not provided";
  }

  return `${(ram.cl * 2000 / ram.freq).toFixed(2)} ns`;
}

placasMae.forEach((m, i) => {
  mbSelect.innerHTML += `<option value="${i}">${m.nome}</option>`;
});

memorias.forEach((r, i) => {
  ramSelect.innerHTML += `<option value="${i}">${formatarMemoria(r)}</option>`;
});

function verificar() {
  const res = document.getElementById("resultado");
  const resMsg = document.getElementById("resultadoMensagem");
  const det = document.getElementById("detalhes");

  if (mbSelect.value === "" || ramSelect.value === "") {
    res.className = "";
    res.innerText = "\u2014";
    resMsg.innerText = "Select a motherboard and RAM memory.";
    det.innerHTML = "No details available.";
    return;
  }

  const mb = placasMae[mbSelect.value];
  const ram = memorias[ramSelect.value];

  if (!placaSuportaRam(mb, ram)) {
    res.className = "vermelho";
    res.innerText = "Not compatible";
    resMsg.innerText = "The memory types are different.";
    det.innerHTML = `Different memory type (${mb.tipo} x ${ram.tipo}).`;
    return;
  }

  if (ram.freq <= mb.maxFreq) {
    res.className = "verde";
    res.innerText = "Compatible";
    resMsg.innerText = "The memory can operate within the motherboard specification.";
  } else {
    res.className = "amarelo";
    res.innerText = "Compatible with downclock";
    resMsg.innerText = "The memory works, but the frequency will be adjusted automatically.";
  }

  const latencia = calcularLatencia(ram);

  det.innerHTML = `
<b>Technical details</b><br><br>
<b>Type:</b> ${ram.tipo}<br><br>
<b>Speed:</b><br>
Memory: ${formatarFrequencia(ram.freq)}<br>
Motherboard: up to ${formatarFrequencia(mb.maxFreq)}<br>
${ram.freq > mb.maxFreq ? "The speed will be adjusted automatically." : "It will run at the ideal speed."}
<br><br>
<b>Real latency:</b> ${latencia}<br><br>
<b>Configuration:</b><br>
Use two matching sticks for better performance (dual-channel).
`;
}

function toggleDetalhes() {
  const detalhes = document.getElementById("detalhes");
  detalhes.style.display = detalhes.style.display === "block" ? "none" : "block";
}
