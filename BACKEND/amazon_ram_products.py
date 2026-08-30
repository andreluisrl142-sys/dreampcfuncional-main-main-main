import re
import unicodedata


AMAZON_RAM_PRODUCTS = [
    {
        "name": "8 GB DDR4 3200",
        "price_brl": 400,
        "url": "https://link.amazon/B026lVCWg",
        "note": "Recomendado usar dual channel 2x8 GB.",
    },
    {
        "name": "16 GB RAM 3200",
        "price_brl": 797,
        "url": "https://link.amazon/B04to5G1b",
    },
    {
        "name": "8 GB DDR5",
        "price_brl": 1000,
        "url": "https://link.amazon/B04q44OM2",
    },
    {
        "name": "16 GB DDR5 5200",
        "price_brl": 1500,
        "url": "https://link.amazon/B00N7suhR",
    },
    {
        "name": "2x16 32 GB DDR4 3200",
        "price_brl": 1500,
        "url": "https://link.amazon/B0dXPvCAl",
    },
    {
        "name": "1x32 GB DDR5",
        "price_brl": 3500,
        "url": "https://link.amazon/B0eHqsFjG",
    },
    {
        "name": "64 GB DDR4 3200",
        "price_brl": 5900,
        "url": "https://link.amazon/B0f9rANIy",
    },
    {
        "name": "64 GB DDR5 6000",
        "price_brl": 7700,
        "url": "https://link.amazon/B0evXTciA",
    },
    {
        "name": "128 GB DDR5 5600",
        "price_brl": 20000,
        "url": "https://link.amazon/B0iEDZqQT",
    },
]

AMAZON_COOLER_PRODUCTS = [
    {"name": "Water cooler 240mm", "price_brl": 350, "url": "https://link.amazon/B05nC0QeV"},
    {"name": "Water cooler 280mm", "price_brl": 411, "url": "https://link.amazon/B04T08CI5"},
    {"name": "Water cooler 360mm", "price_brl": 460, "url": "https://link.amazon/B0iJM8wm7"},
    {"name": "Air cooler", "price_brl": 110, "url": "https://link.amazon/B0ctaUzGu"},
]

AMAZON_PSU_PRODUCTS = [
    {"name": "Fonte 500W MSI", "price_brl": 300, "url": "https://link.amazon/B0aagvcz2"},
    {"name": "Fonte 550W Corsair", "price_brl": 340, "url": "https://link.amazon/B02VhdOFu"},
    {"name": "Fonte 600W", "price_brl": 350, "url": "https://link.amazon/B05cCh7sg"},
    {"name": "Fonte 650W Cooler Master", "price_brl": 330, "url": "https://link.amazon/B09CF2sla"},
    {"name": "Fonte 750W MSI", "price_brl": 630, "url": "https://link.amazon/B05NTBJua"},
    {"name": "Fonte 850W MSI", "price_brl": 750, "url": "https://link.amazon/B04fUqSfK"},
    {"name": "Fonte 1000W", "price_brl": 822, "url": "https://link.amazon/B0hooYVtk"},
    {"name": "Fonte 1200W Corsair", "price_brl": 1600, "url": "https://link.amazon/B0fbEp4g6"},
]

AMAZON_SSD_PRODUCTS = [
    {"name": "SSD 512 GB PCIe 3.0", "price_brl": 660, "url": "https://link.amazon/B0a9nVvsz"},
    {"name": "SSD 1 TB PCIe 3.0", "price_brl": 950, "url": "https://link.amazon/B09JB5s1E"},
    {"name": "SSD 512 GB PCIe 4.0", "price_brl": 700, "url": "https://link.amazon/B011ddLXq"},
    {"name": "SSD 1 TB PCIe 4.0", "price_brl": 1080, "url": "https://link.amazon/B0hznHYvW"},
    {"name": "SSD 2 TB PCIe 4.0", "price_brl": 2041, "url": "https://link.amazon/B0jaSBJYU"},
    {"name": "SSD 4 TB PCIe 4.0", "price_brl": 3900, "url": "https://link.amazon/B02XIZtWH"},
    {"name": "SSD 8 TB PCIe 4.0", "price_brl": 9400, "url": "https://link.amazon/B0gkjXz1t"},
    {"name": "SSD 1 TB PCIe 5.0", "price_brl": 1200, "url": "https://link.amazon/B0d8J20eu"},
    {"name": "SSD 2 TB PCIe 5.0", "price_brl": 2200, "url": "https://link.amazon/B076xv2l9"},
    {"name": "SSD 4 TB PCIe 5.0", "price_brl": 4700, "url": "https://link.amazon/B057VdCPh"},
    {"name": "SSD 8 TB PCIe 5.0", "price_brl": 9500, "url": "https://link.amazon/B081ouqEV"},
]

AMAZON_MOTHERBOARD_AMD_PRODUCTS = [
    {"name": "A520 Plus", "price_brl": 500, "url": "https://link.amazon/B0h9xW4na"},
    {"name": "A520M", "price_brl": 400, "url": "https://link.amazon/B0athCiuT"},
    {"name": "B450M", "price_brl": 465, "url": "https://link.amazon/B0gb2BmSV"},
    {"name": "B550", "price_brl": 660, "url": "https://link.amazon/B05ZNQ8MT"},
    {"name": "B650", "price_brl": 1370, "url": "https://link.amazon/B008duRD1"},
    {"name": "X670", "price_brl": 1600, "url": "https://link.amazon/B0iGaW6Hm"},
    {"name": "X670E", "price_brl": 2500, "url": "https://link.amazon/B068GdloN"},
    {"name": "A620", "price_brl": 600, "url": "https://link.amazon/B0j8BJfZy"},
    {"name": "X870", "price_brl": 1800, "url": "https://link.amazon/B01saDYjO"},
    {"name": "X870E", "price_brl": 2420, "url": "https://link.amazon/B08BkDNtq"},
    {"name": "B850", "price_brl": 1300, "url": "https://link.amazon/B01Wzoyjp"},
]

AMAZON_MOTHERBOARD_INTEL_PRODUCTS = [
    {"name": "Z790", "price_brl": 2500, "url": "https://link.amazon/B0bghWEUH"},
    {"name": "Z690", "price_brl": 1900, "url": "https://link.amazon/B09AWfWEm"},
    {"name": "B760", "price_brl": 1100, "url": "https://link.amazon/B0aJYM4ag"},
    {"name": "B660", "price_brl": 1300, "url": "https://link.amazon/B0bU2owSH"},
    {"name": "H610", "price_brl": 600, "url": "https://link.amazon/B01lHw95t"},
    {"name": "Z590", "price_brl": 1600, "url": "https://link.amazon/B0i3rU4cN"},
    {"name": "Z490", "price_brl": 1400, "url": "https://link.amazon/B01dXyNal"},
]

AMAZON_GPU_NVIDIA_PRODUCTS = [
    {"name": "NVIDIA RTX 1050 Ti 4 GB", "price_brl": 1210, "url": "https://link.amazon/B0dAfzN96"},
    {"name": "NVIDIA RTX 1060 6 GB", "price_brl": 1200, "url": "https://link.amazon/B0bHO83sH"},
    {"name": "NVIDIA RTX 1070", "price_brl": 6000, "url": "https://link.amazon/B05QpsRe6"},
    {"name": "NVIDIA RTX 1070 Ti", "price_brl": 5500, "url": "https://link.amazon/B0472mN21"},
    {"name": "NVIDIA RTX 1080", "price_brl": 3700, "url": "https://link.amazon/B0jdR59Km"},
    {"name": "NVIDIA RTX 2060", "price_brl": 2030, "url": "https://link.amazon/B0gTAnWGg"},
    {"name": "NVIDIA RTX 2060 Super", "price_brl": 2300, "url": "https://link.amazon/B0hMNI6R1"},
    {"name": "NVIDIA RTX 3050 6 GB", "price_brl": 1400, "url": "https://link.amazon/B01CDNmrf"},
    {"name": "NVIDIA RTX 3050 8 GB", "price_brl": 1700, "url": "https://link.amazon/B0bdyDYsi"},
    {"name": "NVIDIA RTX 3060", "price_brl": 2100, "url": "https://link.amazon/B00iWLpuq"},
    {"name": "NVIDIA RTX 3060 12 GB", "price_brl": 2500, "url": "https://link.amazon/B05clJcgj"},
    {"name": "NVIDIA RTX 3060 Ti 8 GB", "price_brl": 2500, "url": "https://link.amazon/B07n4F7Mc"},
    {"name": "NVIDIA RTX 3070 Ti 8 GB", "price_brl": None, "url": "https://link.amazon/B04oiGPUw"},
    {"name": "NVIDIA RTX 3080 10 GB", "price_brl": 4300, "url": "https://link.amazon/B0dRFzTPb"},
    {"name": "NVIDIA RTX 3090 24 GB", "price_brl": 20000, "url": "https://link.amazon/B0ankWQ6y"},
    {"name": "NVIDIA RTX 4060 8 GB", "price_brl": 3400, "url": "https://link.amazon/B07ySttoy"},
    {"name": "NVIDIA RTX 4060 Ti", "price_brl": 4000, "url": "https://link.amazon/B0bqtU8WN"},
    {"name": "NVIDIA RTX 4070 Ti", "price_brl": 12500, "url": "https://link.amazon/B07HjGBGn"},
    {"name": "NVIDIA RTX 5060 8 GB", "price_brl": 2800, "url": "https://link.amazon/B01b5Zlf9"},
    {"name": "NVIDIA RTX 5060 Ti 8 GB", "price_brl": 2900, "url": "https://link.amazon/B07A07MI5"},
    {"name": "NVIDIA RTX 5060 Ti 16 GB", "price_brl": 4100, "url": "https://link.amazon/B06pakUXU"},
    {"name": "NVIDIA RTX 5070 12 GB", "price_brl": 5000, "url": "https://link.amazon/B01TAKVXD"},
    {"name": "NVIDIA RTX 5070 Ti 16 GB", "price_brl": 8500, "url": "https://link.amazon/B0dOJBpmg"},
    {"name": "NVIDIA RTX 5080 16 GB", "price_brl": 11000, "url": "https://link.amazon/B07IO5MA5"},
    {"name": "NVIDIA RTX 5090", "price_brl": 30000, "url": "https://link.amazon/B0dZ647bb"},
]

AMAZON_GPU_AMD_PRODUCTS = [
    {"name": "AMD RX 5500", "price_brl": 1800, "url": "https://link.amazon/B0bmLTcPz"},
    {"name": "AMD RX 5600", "price_brl": 1400, "url": "https://link.amazon/B0i9fBXkw"},
    {"name": "AMD RX 5700", "price_brl": 2200, "url": "https://link.amazon/B0fVLPuED"},
    {"name": "AMD RX 6500 4 GB", "price_brl": 1700, "url": "https://link.amazon/B030r6r3F"},
    {"name": "AMD RX 6600", "price_brl": 2200, "url": "https://link.amazon/B0iIlhGHj"},
    {"name": "AMD RX 6650", "price_brl": 35000, "url": "https://link.amazon/B041Z3XAd"},
    {"name": "AMD RX 6800", "price_brl": 4800, "url": "https://link.amazon/B00aTqYyJ"},
    {"name": "AMD RX 6950", "price_brl": 6300, "url": "https://link.amazon/B05MpowxH"},
    {"name": "AMD RX 7600", "price_brl": 2300, "url": "https://link.amazon/B03PKZV53"},
    {"name": "AMD RX 7700 XT", "price_brl": 5600, "url": "https://link.amazon/B02ZqGgvz"},
    {"name": "AMD RX 7800", "price_brl": 8900, "url": "https://link.amazon/B04SvMwce"},
    {"name": "AMD RX 7900", "price_brl": 7900, "url": "https://link.amazon/B08v3Clzp"},
    {"name": "AMD RX 9060 XT 16 GB", "price_brl": 3400, "url": "https://link.amazon/B05cLxnwC"},
    {"name": "AMD RX 9070 16 GB", "price_brl": 4400, "url": "https://link.amazon/B04MEy02M"},
]

AMAZON_CPU_AMD_PRODUCTS = [
    {"name": "Ryzen 5 5500", "price_brl": 530, "url": "https://link.amazon/B02FLkqLk"},
    {"name": "Ryzen 5 5600", "price_brl": 1100, "url": "https://link.amazon/B04dNHALe"},
    {"name": "Ryzen 5 5600X", "price_brl": 1000, "url": "https://link.amazon/B06IFux6M"},
    {"name": "Ryzen 5 5600G", "price_brl": 1900, "url": "https://link.amazon/B07t00oux"},
    {"name": "Ryzen 5 5600GT", "price_brl": 900, "url": "https://link.amazon/B06ZrMgqC"},
    {"name": "Ryzen 5 5600X3D", "price_brl": 1500, "url": "https://link.amazon/B0hc7CgJY"},
    {"name": "Ryzen 7 5700", "price_brl": 950, "url": "https://link.amazon/B0c5pL1mz"},
    {"name": "Ryzen 7 7500X", "price_brl": 1200, "url": "https://link.amazon/B07uk19S6"},
    {"name": "Ryzen 7 7500G", "price_brl": 1200, "url": "https://link.amazon/B0gYUGZVV"},
    {"name": "Ryzen 7 7700", "price_brl": 1600, "url": "https://link.amazon/B091Y1Vey"},
    {"name": "Ryzen 7 7800X3D", "price_brl": 2800, "url": "https://link.amazon/B0egnrkEK"},
    {"name": "Ryzen 7 9700X", "price_brl": 1600, "url": "https://link.amazon/B00ErB3Qf"},
    {"name": "Ryzen 9 9900X", "price_brl": 2200, "url": "https://link.amazon/B02x4FPVF"},
    {"name": "Ryzen 9 9950X", "price_brl": 3300, "url": "https://link.amazon/B06AsFXDu"},
    {"name": "Ryzen 9 9900X3D", "price_brl": 3000, "url": "https://link.amazon/B0dNPQIiU"},
]

AMAZON_CPU_INTEL_PRODUCTS = [
    {"name": "Intel Core i7-14700K", "price_brl": 2300, "url": "https://link.amazon/B0fwRDPVA"},
    {"name": "Intel Core i7-12700", "price_brl": 2700, "url": "https://link.amazon/B0fybZ2E2"},
    {"name": "Intel Core i7-11700KF", "price_brl": 4200, "url": "https://link.amazon/B034sXsjo"},
    {"name": "Intel Core i7-10700KF", "price_brl": 3600, "url": "https://link.amazon/B04F7aGtT"},
    {"name": "Intel Core i7-9700K", "price_brl": 2700, "url": "https://link.amazon/B09zXVkVi"},
    {"name": "Intel Core i5-14400F", "price_brl": 1800, "url": "https://link.amazon/B05lwq9ra"},
    {"name": "Intel Core i5-13600K", "price_brl": 3500, "url": "https://link.amazon/B09QbKYly"},
    {"name": "Intel Core i5-12600K", "price_brl": 2200, "url": "https://link.amazon/B0c4Rf0cG"},
    {"name": "Intel Core i5-12400", "price_brl": 1500, "url": "https://link.amazon/B02xnlTzD"},
    {"name": "Intel Core i5-11600K", "price_brl": 1900, "url": "https://link.amazon/B05M2uIJf"},
    {"name": "Intel Core i5-10400F", "price_brl": 900, "url": "https://link.amazon/B06ZQWIY4"},
    {"name": "Intel Core i9-14900KF", "price_brl": 3000, "url": "https://link.amazon/B03Co1Isa"},
    {"name": "Intel Core i9-13900F", "price_brl": 3300, "url": "https://link.amazon/B09Lh4FJA"},
    {"name": "Intel Core i9-12900", "price_brl": 3000, "url": "https://link.amazon/B07Wu9URC"},
]

AMAZON_PRODUCTS_BY_CATEGORY = {
    "Memoria RAM": AMAZON_RAM_PRODUCTS,
    "Cooler": AMAZON_COOLER_PRODUCTS,
    "Fonte": AMAZON_PSU_PRODUCTS,
    "SSD": AMAZON_SSD_PRODUCTS,
    "Placa Mae AMD": AMAZON_MOTHERBOARD_AMD_PRODUCTS,
    "Placa Mae Intel": AMAZON_MOTHERBOARD_INTEL_PRODUCTS,
    "Placa de Video NVIDIA": AMAZON_GPU_NVIDIA_PRODUCTS,
    "Placa de Video AMD RX": AMAZON_GPU_AMD_PRODUCTS,
    "Processador AMD": AMAZON_CPU_AMD_PRODUCTS,
    "Processador Intel": AMAZON_CPU_INTEL_PRODUCTS,
}


def format_brl_from_number(value):
    if value is None:
        return "Preco nao informado"
    formatted = f"{value:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return f"R$ {formatted}"


BUILD_CATEGORY_TO_AMAZON_CATEGORIES = {
    "CPU": ("Processador AMD", "Processador Intel"),
    "GPU": ("Placa de Video NVIDIA", "Placa de Video AMD RX"),
    "RAM": ("Memoria RAM",),
    "Armazenamento": ("SSD",),
    "Placa-Mae": ("Placa Mae AMD", "Placa Mae Intel"),
    "Cooler": ("Cooler",),
    "Fonte": ("Fonte",),
}


def _normalized_tokens(value):
    text = unicodedata.normalize("NFKD", str(value or ""))
    text = "".join(character for character in text if not unicodedata.combining(character))
    text = text.lower().replace("geforce", "nvidia").replace("radeon", "amd")
    tokens = set(re.findall(r"[a-z0-9]+", text))
    tokens.update(re.findall(r"\b(\d{3,4})\s*w\b", text))
    tokens.update(re.findall(r"\b([2-9]\d{3})\s*(?:mhz|mt/s)\b", text))
    return tokens


def _model_tokens(tokens):
    has_cpu_or_gpu_model_context = bool(
        tokens & {"ryzen", "core", "intel", "rtx", "gtx", "rx", "radeon", "nvidia"}
        or any(re.fullmatch(r"i[3579]", token) for token in tokens)
    )
    if not has_cpu_or_gpu_model_context:
        return set()

    ignored = {"1", "2", "3", "4", "5", "8", "16", "32", "64", "128", "240", "280", "360"}
    model_tokens = set()
    for token in tokens:
        if token in ignored:
            continue
        if re.fullmatch(r"i[3579]", token) or re.fullmatch(r"r[3579]", token):
            model_tokens.add(token)
            continue
        match = re.fullmatch(r"(\d{4,5})(?:[a-z]+)?", token)
        if match:
            model_tokens.add(match.group(1))
    return model_tokens


def _exact_variant_tokens(tokens):
    has_cpu_or_gpu_model_context = bool(
        tokens & {"ryzen", "core", "intel", "rtx", "gtx", "rx", "radeon", "nvidia"}
        or any(re.fullmatch(r"i[3579]", token) for token in tokens)
    )
    if not has_cpu_or_gpu_model_context:
        return set()

    return {
        token
        for token in tokens
        if re.fullmatch(r"\d{4,5}[a-z]+", token)
    }


def _amazon_match_score(component_name, product_name):
    component_tokens = _normalized_tokens(component_name)
    product_tokens = _normalized_tokens(product_name)
    if not component_tokens or not product_tokens:
        return 0

    is_ram_context = bool(component_tokens & {"ram", "ddr4", "ddr5", "gb"})
    component_model_tokens = _model_tokens(component_tokens)
    product_model_tokens = _model_tokens(product_tokens)
    if not is_ram_context and component_model_tokens and not component_model_tokens <= product_model_tokens:
        return 0

    gpu_variant_tokens = {"ti", "super", "xt"}
    if component_tokens & {"rtx", "gtx", "rx", "radeon", "nvidia"}:
        gpu_model_numbers = {
            token for token in component_tokens
            if token.isdigit() and len(token) >= 3
        }
        if gpu_model_numbers and not gpu_model_numbers <= product_tokens:
            return 0
        if (component_tokens & gpu_variant_tokens) != (product_tokens & gpu_variant_tokens):
            return 0

    exact_variants = _exact_variant_tokens(component_tokens)
    if exact_variants:
        matched_exact = exact_variants & product_tokens
        if matched_exact:
            score_bonus = 30 * len(matched_exact)
        else:
            score_bonus = -25 * len(exact_variants)
    else:
        score_bonus = 0

    overlap = len(component_tokens & product_tokens)
    score = overlap * 10 + score_bonus
    if is_ram_context:
        capacity_tokens = {"8", "16", "32", "64", "128"} & component_tokens
        if capacity_tokens and not capacity_tokens & product_tokens:
            return 0
        component_speeds = {
            token for token in component_tokens
            if token.isdigit() and 2400 <= int(token) <= 9000
        }
        product_speeds = {
            token for token in product_tokens
            if token.isdigit() and 2400 <= int(token) <= 9000
        }
        if component_speeds and component_speeds != product_speeds:
            return 0
        if capacity_tokens:
            score += 12
        important_tokens = {token for token in component_tokens if token in {"ddr4", "ddr5"}}
    else:
        important_tokens = {
            token for token in component_tokens
            if token.isdigit() or token in {"rtx", "rx", "ti", "super", "xt", "ddr4", "ddr5", "pcie"}
        }
    missing_important = important_tokens - product_tokens
    score -= len(missing_important) * 8

    component_text = " ".join(sorted(component_tokens))
    product_text = " ".join(sorted(product_tokens))
    if component_text and component_text in product_text:
        score += 25

    return score


def find_amazon_offer(component_name, build_category=None):
    categories = BUILD_CATEGORY_TO_AMAZON_CATEGORIES.get(build_category)
    if build_category is not None and categories is None:
        return None
    if not categories:
        return None

    candidates = []
    for category in categories:
        for product in AMAZON_PRODUCTS_BY_CATEGORY.get(category, []):
            score = _amazon_match_score(component_name, product.get("name"))
            if score > 0:
                candidates.append((score, product))

    if not candidates:
        return None

    score, product = max(candidates, key=lambda item: item[0])
    return product if score >= 18 else None


def amazon_ram_context(user_message):
    normalized = (user_message or "").lower()
    requested_categories = []
    if any(term in normalized for term in ("ram", "memoria", "ddr4", "ddr5")):
        requested_categories.append("Memoria RAM")
    if any(term in normalized for term in ("cooler", "water", "air cooler", "refrigeracao")):
        requested_categories.append("Cooler")
    if any(term in normalized for term in ("ssd", "nvme", "armazenamento", "pcie")):
        requested_categories.append("SSD")
    if any(term in normalized for term in ("ryzen", "processador amd", "cpu amd", "5600", "5700", "5800", "7700", "7800x3d", "9900x", "9950x")):
        requested_categories.append("Processador AMD")
    if any(term in normalized for term in ("core i", "i5", "i7", "i9", "processador intel", "cpu intel")):
        requested_categories.append("Processador Intel")
    if any(term in normalized for term in ("nvidia", "geforce", "rtx", "3070", "3080", "3090", "4060", "4070", "5060", "5070", "5080", "5090")):
        requested_categories.append("Placa de Video NVIDIA")
    if any(term in normalized for term in ("radeon", "rx ", "rx5", "rx6", "rx7", "rx9", "placa amd")):
        requested_categories.append("Placa de Video AMD RX")
    mentions_motherboard = any(term in normalized for term in ("placa mae", "placa-mae", "motherboard"))
    mentions_amd_board = "amd" in normalized or any(term in normalized for term in ("a520", "b450", "b550", "b650", "x670", "a620", "x870", "b850"))
    mentions_intel_board = "intel" in normalized or any(term in normalized for term in ("z790", "z690", "b760", "b660", "h610", "z590", "z490"))
    if mentions_amd_board or (mentions_motherboard and not mentions_intel_board):
        requested_categories.append("Placa Mae AMD")
    if mentions_intel_board or (mentions_motherboard and not mentions_amd_board):
        requested_categories.append("Placa Mae Intel")

    mentions_buying = any(term in normalized for term in ("amazon", "preco", "valor", "comprar", "link"))
    if not requested_categories and mentions_buying:
        requested_categories = list(AMAZON_PRODUCTS_BY_CATEGORY)
    if not requested_categories:
        return "Nenhum preco de produto da Amazon foi solicitado nesta mensagem."

    lines = [
        "Precos da Amazon fornecidos pelo administrador do site.",
        "Estes valores ja estao em BRL e nao precisam de conversao USD para BRL.",
        "Use estes itens quando o usuario perguntar sobre preco em BRL ou link para comprar na Amazon.",
    ]
    for category in dict.fromkeys(requested_categories):
        lines.append(f"{category}:")
        for product in AMAZON_PRODUCTS_BY_CATEGORY[category]:
            lines.append(
                "- "
                f"{product['name']} | "
                f"{format_brl_from_number(product['price_brl'])} | "
                f"{product['url']}"
            )
    return "\n".join(lines)
