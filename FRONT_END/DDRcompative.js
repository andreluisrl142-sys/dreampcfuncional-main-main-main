// Verificador automatico de memoria RAM (DDR4 / DDR5).
// Usado pela tela inicial (indexJAVASCRIPT.js): roda sozinho sempre que o
// usuario escolhe a memoria, a placa-mae ou o processador.

// Tipo de memoria aceito por cada socket.
// LGA1700 tem placas DDR4 e placas DDR5: depende do modelo da placa.
const RAM_TYPES_BY_SOCKET = {
  AM4: ["DDR4"],
  AM5: ["DDR5"],
  LGA1151: ["DDR4"],
  LGA1200: ["DDR4"],
  LGA1700: ["DDR4", "DDR5"]
};

/**
 * Confere se a memoria funciona na plataforma escolhida.
 *
 * @param {string} ramType  Tipo da memoria, ex.: "DDR4" (vem de data-ram-type).
 * @param {string} socket   Socket da placa-mae (ou do processador, se a placa
 *                          ainda nao foi escolhida), ex.: "AM4".
 * @returns {{status: "waiting"|"ok"|"warn"|"error", title: string, details: string}}
 */
function verificarDDR(ramType, socket) {
  if (!ramType) {
    return { status: "waiting", title: "Waiting for selection", details: "Select a RAM kit to check the memory type." };
  }
  if (!socket) {
    return { status: "waiting", title: "Waiting for selection", details: "Select a motherboard or CPU to check the memory type." };
  }

  const supported = RAM_TYPES_BY_SOCKET[socket];
  if (!supported) {
    return { status: "warn", title: "Check manually", details: `No memory rule registered for ${socket}.` };
  }

  if (!supported.includes(ramType)) {
    return {
      status: "error",
      title: "Incompatible",
      details: `${socket} platforms use ${supported.join(" or ")}, not ${ramType}. The module does not fit in the slot.`
    };
  }

  if (supported.length > 1) {
    return {
      status: "warn",
      title: "Depends on the motherboard",
      details: `${socket} boards exist in DDR4 and DDR5 versions. Confirm that your board model uses ${ramType}.`
    };
  }

  return { status: "ok", title: "Compatible", details: `${ramType} works on ${socket}.` };
}

// Permite testar o arquivo no Node (testes automatizados) sem afetar o navegador.
if (typeof module !== "undefined" && module.exports) {
  module.exports = { RAM_TYPES_BY_SOCKET, verificarDDR };
}
