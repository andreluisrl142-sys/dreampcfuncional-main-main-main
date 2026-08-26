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

  const tipo = ram.tipo || "Tipo desconhecido";
  const frequencia = ram.freq ? `${ram.freq} MHz` : "frequencia nao informada";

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
  return Number.isFinite(Number(valor)) ? `${valor} MHz` : "Nao informada";
}

function calcularLatencia(ram) {
  if (!Number.isFinite(Number(ram.cl)) || !Number.isFinite(Number(ram.freq)) || Number(ram.freq) <= 0) {
    return "Nao informada";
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
    resMsg.innerText = "Selecione uma placa-m\u00e3e e uma mem\u00f3ria RAM.";
    det.innerHTML = "Nenhum detalhe dispon\u00edvel.";
    return;
  }

  const mb = placasMae[mbSelect.value];
  const ram = memorias[ramSelect.value];

  if (!placaSuportaRam(mb, ram)) {
    res.className = "vermelho";
    res.innerText = "N\u00e3o compat\u00edvel";
    resMsg.innerText = "Os tipos de mem\u00f3ria s\u00e3o diferentes.";
    det.innerHTML = `Tipo de mem\u00f3ria diferente (${mb.tipo} x ${ram.tipo}).`;
    return;
  }

  if (ram.freq <= mb.maxFreq) {
    res.className = "verde";
    res.innerText = "Compat\u00edvel";
    resMsg.innerText = "A mem\u00f3ria pode operar dentro da especifica\u00e7\u00e3o da placa-m\u00e3e.";
  } else {
    res.className = "amarelo";
    res.innerText = "Compat\u00edvel com redu\u00e7\u00e3o";
    resMsg.innerText = "A mem\u00f3ria funciona, mas com ajuste autom\u00e1tico de frequ\u00eancia.";
  }

  const latencia = calcularLatencia(ram);

  det.innerHTML = `
<b>Detalhes t\u00e9cnicos</b><br><br>
<b>Tipo:</b> ${ram.tipo}<br><br>
<b>Velocidade:</b><br>
Mem\u00f3ria: ${formatarFrequencia(ram.freq)}<br>
Placa-m\u00e3e: at\u00e9 ${formatarFrequencia(mb.maxFreq)}<br>
${ram.freq > mb.maxFreq ? "A velocidade ser\u00e1 ajustada automaticamente." : "Funcionar\u00e1 na velocidade ideal."}
<br><br>
<b>Lat\u00eancia real:</b> ${latencia}<br><br>
<b>Configura\u00e7\u00e3o:</b><br>
Use dois pentes iguais para melhor desempenho (dual-channel).
`;
}

function toggleDetalhes() {
  const detalhes = document.getElementById("detalhes");
  detalhes.style.display = detalhes.style.display === "block" ? "none" : "block";
}
