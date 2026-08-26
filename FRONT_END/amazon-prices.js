const AMAZON_USD_PRICES = {
  "Z790": 190,
  "Z690": 218,
  "B760": 100,
  "B660": 229,
  "H610": 129,
  "Z590": 260,
  "Z490": 168,
  "A520 Plus": 70,
  "A520M": 70,
  "B450M": 80,
  "B550": 110,
  "B650": 120,
  "X670": 432,
  "X670E": 770,
  "A620": 130,
  "X870": 229,
  "X870E": 550,
  "B850": 210,
  "NVIDIA RTX 1050 Ti 4 GB": 339,
  "NVIDIA RTX 1060 6 GB": 299,
  "NVIDIA RTX 1070": 299,
  "NVIDIA RTX 1070 Ti": 395,
  "NVIDIA RTX 1080": 369,
  "NVIDIA RTX 2060": 599,
  "NVIDIA RTX 2060 Super": 695,
  "NVIDIA RTX 3050 6 GB": 210,
  "NVIDIA RTX 3050 8 GB": 390,
  "NVIDIA RTX 3060": 580,
  "NVIDIA RTX 3060 12 GB": 680,
  "NVIDIA RTX 3060 Ti 8 GB": 579,
  "NVIDIA RTX 3070 Ti 8 GB": 285,
  "NVIDIA RTX 3080 10 GB": 710,
  "NVIDIA RTX 3090 24 GB": 1935,
  "NVIDIA RTX 4060 8 GB": 259,
  "NVIDIA RTX 4060 Ti": 433,
  "NVIDIA RTX 4070 Ti": 1130,
  "NVIDIA RTX 5060 8 GB": 469,
  "NVIDIA RTX 5060 Ti 8 GB": 540,
  "NVIDIA RTX 5060 Ti 16 GB": 800,
  "NVIDIA RTX 5070 12 GB": 810,
  "NVIDIA RTX 5070 Ti 16 GB": 1030,
  "NVIDIA RTX 5080 16 GB": 1500,
  "NVIDIA RTX 5090": 4700,
  "AMD RX 5500": 145,
  "AMD RX 5600": 549,
  "AMD RX 5700": 455,
  "AMD RX 6500 4 GB": 214,
  "AMD RX 6600": 445,
  "AMD RX 6650": 758,
  "AMD RX 6800": 800,
  "AMD RX 6950": 1258,
  "AMD RX 7600": 665,
  "AMD RX 7700 XT": 559,
  "AMD RX 7800": 872,
  "AMD RX 7900": 930,
  "AMD RX 9060 XT 16 GB": 520,
  "AMD RX 9070 16 GB": 790,
  "Ryzen 5 5500": 90,
  "Ryzen 5 5600": 142,
  "Ryzen 5 5600X": 148,
  "Ryzen 5 5600G": 219,
  "Ryzen 5 5600GT": 179,
  "Ryzen 5 5600X3D": 178,
  "Ryzen 7 5700": 179,
  "Ryzen 7 7500X": 245,
  "Ryzen 7 7500G": 245,
  "Ryzen 7 7700": 320,
  "Ryzen 7 7800X3D": 390,
  "Ryzen 7 9700X": 340,
  "Ryzen 9 9900X": 400,
  "Ryzen 9 9950X": 550,
  "Ryzen 9 9900X3D": 612,
  "Intel Core i7-14700K": 380,
  "Intel Core i7-12700": 551,
  "Intel Core i7-11700KF": 242,
  "Intel Core i7-10700KF": 735,
  "Intel Core i7-9700K": 159,
  "Intel Core i5-14400F": 223,
  "Intel Core i5-13600K": 322,
  "Intel Core i5-12600K": 349,
  "Intel Core i5-12400": 306,
  "Intel Core i5-11600K": 210,
  "Intel Core i5-10400F": 100,
  "Intel Core i9-14900KF": 470,
  "Intel Core i9-13900F": 673,
  "Intel Core i9-12900": 449
};

document.querySelectorAll(".product-card").forEach((card) => {
  const name = card.querySelector(".product-name")?.textContent.trim();
  const brlPrice = card.querySelector(".product-price");
  const usdPrice = AMAZON_USD_PRICES[name];

  if (!name || !brlPrice || usdPrice === undefined || card.querySelector(".product-price-usd")) {
    return;
  }

  const usdElement = document.createElement("p");
  usdElement.className = "product-price-usd";
  usdElement.textContent = `${usdPrice} USD`;
  usdElement.style.margin = "0";
  usdElement.style.color = "#8fd3ff";
  usdElement.style.fontWeight = "800";
  card.insertBefore(usdElement, brlPrice);
});
