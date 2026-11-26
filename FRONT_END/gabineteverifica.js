const gabinetes = [
  {
    nome: "Mid Tower Aquarium Case",
    tamanho: "Mid-Tower",
    estilo: "Aquario",
    maxComprimentoGPU: 400,
    maxAlturaGPU: 175,
    maxEspessuraGPU: 75
  },
  {
    nome: "Mid Tower Mesh Case",
    tamanho: "Mid-Tower",
    estilo: "Mesh",
    maxComprimentoGPU: 360,
    maxAlturaGPU: 165,
    maxEspessuraGPU: 70
  },
  {
    nome: "Mini Tower Mesh",
    tamanho: "Mini-Tower",
    estilo: "Mesh",
    maxComprimentoGPU: 300,
    maxAlturaGPU: 145,
    maxEspessuraGPU: 60
  },
  {
    nome: "Slim Case",
    tamanho: "Slim",
    estilo: "Compacto",
    maxComprimentoGPU: 250,
    maxAlturaGPU: 120,
    maxEspessuraGPU: 45
  },
  {
    nome: "Full Tower Gaming Case",
    tamanho: "Full-Tower",
    estilo: "Mesh",
    maxComprimentoGPU: 490,
    maxAlturaGPU: 195,
    maxEspessuraGPU: 95
  },
  {
    nome: "XL Aquarium Case (Dual Chamber)",
    tamanho: "Mid/Full-Tower XL",
    estilo: "Aquario",
    maxComprimentoGPU: 460,
    maxAlturaGPU: 190,
    maxEspessuraGPU: 90
  },
  {
    nome: "Enthusiast Super Tower Case",
    tamanho: "Super-Tower",
    estilo: "Modular",
    maxComprimentoGPU: 550,
    maxAlturaGPU: 210,
    maxEspessuraGPU: 110
  },
  {
    nome: "Mini-ITX Performance Case",
    tamanho: "Mini-ITX",
    estilo: "Sandwich",
    maxComprimentoGPU: 335,
    maxAlturaGPU: 140,
    maxEspessuraGPU: 65
  }
];

function verificarGPU(placa, gabinete) {
  const problemas = [];

  if (placa.comprimento > gabinete.maxComprimentoGPU) {
    problemas.push(
      `Incompatible length: GPU ${placa.comprimento}mm / case ${gabinete.maxComprimentoGPU}mm`
    );
  }

  if (placa.altura > gabinete.maxAlturaGPU) {
    problemas.push(
      `Incompatible height: GPU ${placa.altura}mm / case ${gabinete.maxAlturaGPU}mm`
    );
  }

  if (placa.espessura > gabinete.maxEspessuraGPU) {
    problemas.push(
      `Incompatible thickness: GPU ${placa.espessura}mm / case ${gabinete.maxEspessuraGPU}mm`
    );
  }

  if (problemas.length === 0) {
    return {
      compativel: true,
      mensagem: "GPU compatible with the case"
    };
  }

  return {
    compativel: false,
    mensagem: "GPU incompatible",
    problemas
  };
}
