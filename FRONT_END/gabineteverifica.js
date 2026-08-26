const gabinetes = [
  {
    nome: "Gabinete Mid Tower Aquario",
    tamanho: "Mid-Tower",
    estilo: "Aquario",
    maxComprimentoGPU: 400,
    maxAlturaGPU: 175,
    maxEspessuraGPU: 75
  },
  {
    nome: "Gabinete Mid Tower Mesh",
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
    nome: "Gabinete Slim",
    tamanho: "Slim",
    estilo: "Compacto",
    maxComprimentoGPU: 250,
    maxAlturaGPU: 120,
    maxEspessuraGPU: 45
  },
  {
    nome: "Gabinete Full Tower Gamer",
    tamanho: "Full-Tower",
    estilo: "Mesh",
    maxComprimentoGPU: 490,
    maxAlturaGPU: 195,
    maxEspessuraGPU: 95
  },
  {
    nome: "Gabinete Aquario XL (Dual Chamber)",
    tamanho: "Mid/Full-Tower XL",
    estilo: "Aquario",
    maxComprimentoGPU: 460,
    maxAlturaGPU: 190,
    maxEspessuraGPU: 90
  },
  {
    nome: "Gabinete Super Tower Entusiasta",
    tamanho: "Super-Tower",
    estilo: "Modular",
    maxComprimentoGPU: 550,
    maxAlturaGPU: 210,
    maxEspessuraGPU: 110
  },
  {
    nome: "Gabinete Mini-ITX Performance",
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
      `Comprimento incompativel: GPU ${placa.comprimento}mm / gabinete ${gabinete.maxComprimentoGPU}mm`
    );
  }

  if (placa.altura > gabinete.maxAlturaGPU) {
    problemas.push(
      `Altura incompativel: GPU ${placa.altura}mm / gabinete ${gabinete.maxAlturaGPU}mm`
    );
  }

  if (placa.espessura > gabinete.maxEspessuraGPU) {
    problemas.push(
      `Espessura incompativel: GPU ${placa.espessura}mm / gabinete ${gabinete.maxEspessuraGPU}mm`
    );
  }

  if (problemas.length === 0) {
    return {
      compativel: true,
      mensagem: "GPU compativel com o gabinete"
    };
  }

  return {
    compativel: false,
    mensagem: "GPU incompatível",
    problemas
  };
}
