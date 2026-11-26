"use strict";

const AMAZON_INDEX_PRICE_SOURCE = "index.html";
const USD_FORMATTER = new Intl.NumberFormat("en-US", {
  style: "currency",
  currency: "USD"
});

function createUsdPriceElement(text, missing = false) {
  const element = document.createElement("p");
  element.className = `product-price-usd${missing ? " product-price-usd--missing" : ""}`;
  element.textContent = text;
  element.style.margin = "0";
  element.style.color = missing ? "#94a3b8" : "#8fd3ff";
  element.style.fontWeight = missing ? "600" : "800";
  element.style.fontSize = "0.95rem";
  return element;
}

function readIndexPrices(indexDocument) {
  const prices = new Map();

  indexDocument.querySelectorAll("option[data-price][data-amazon-names]").forEach((option) => {
    const price = Number.parseFloat(option.dataset.price);
    if (!Number.isFinite(price)) {
      return;
    }

    option.dataset.amazonNames.split("|").forEach((name) => {
      const normalizedName = name.trim();
      if (normalizedName) {
        prices.set(normalizedName, price);
      }
    });
  });

  return prices;
}

function applyIndexPrices(prices, missingMessage = "USD price not registered in the configurator") {
  document.querySelectorAll(".product-card").forEach((card) => {
    if (card.querySelector(".product-price-usd")) {
      return;
    }

    const name = card.dataset.priceKey || card.querySelector(".product-name")?.textContent.trim();
    const brlPrice = card.querySelector(".product-price");
    if (!name || !brlPrice) {
      return;
    }

    const usdPrice = prices.get(name);
    const usdElement = Number.isFinite(usdPrice)
      ? createUsdPriceElement(`Configurator price: ${USD_FORMATTER.format(usdPrice)}`)
      : createUsdPriceElement(missingMessage, true);

    card.insertBefore(usdElement, brlPrice);
  });
}

async function syncAmazonPricesFromIndex() {
  try {
    const response = await fetch(AMAZON_INDEX_PRICE_SOURCE, { cache: "no-store" });
    if (!response.ok) {
      throw new Error(`Failed to load ${AMAZON_INDEX_PRICE_SOURCE}: HTTP ${response.status}`);
    }

    const html = await response.text();
    const indexDocument = new DOMParser().parseFromString(html, "text/html");
    applyIndexPrices(readIndexPrices(indexDocument));
  } catch (error) {
    console.warn("Could not sync USD configurator prices.", error);
    applyIndexPrices(new Map(), "USD price unavailable right now");
  }
}

syncAmazonPricesFromIndex();
