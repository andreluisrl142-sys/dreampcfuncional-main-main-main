import ast
import csv
import io
import re
import sqlite3
import unicodedata
from pathlib import Path

from budgeting import (
    allocation_profile,
    allocation_ranges,
    budget_brl_equivalent,
    budget_tier as classify_budget_tier,
    detect_budget,
)
from pricing import (
    BRAZIL_RETAIL_FACTOR,
    USD_TO_BRL_RATE,
    format_currency,
    usd_to_brl_retail,
)
from power import estimate_build_power, recommended_psu_watts
from frontend_prices import apply_frontend_price, load_frontend_prices
from amazon_ram_products import AMAZON_PSU_PRODUCTS, AMAZON_RAM_PRODUCTS, find_amazon_offer


BASE_DIR = Path(__file__).resolve().parent
SQL_DIR = BASE_DIR.parent / "BANCO_DE_DADOS_"
DB_PATH = BASE_DIR / "catalogo_local.db"
FRONTEND_INDEX_PATH = BASE_DIR.parent / "FRONT_END" / "index.html"


TABLE_ALIASES = {
    "processadores_amd_am4": "cpus_amd",
    "processadores_intel": "cpus_intel",
    "placas_video_nvidia": "gpus_nvidia",
    "placas_video_amd": "gpus_amd",
    "placas_mae_am4": "motherboards_am4",
    "placas_mae_am5": "motherboards_am5",
    "placas_mae_lga": "motherboards_lga",
    "memoria_ram": "ram",
    "ssd": "ssd",
    "coolers": "coolers",
    "fontes_recomendadas": "psu",
    "processors": "cpus",
    "gpus": "gpus",
}


CATEGORY_TABLES = {
    "CPU": ["cpus"],
    "Placa-Mae": ["motherboards"],
    "RAM": ["ram"],
    "GPU": ["gpus"],
    "Armazenamento": ["ssd"],
    "Cooler": ["coolers"],
    "Fonte": ["psu"],
}


CSV_TABLE_NAMES = {
    "Cpu-Cooler": "coolers",
    "Cpu": "cpus",
    "HeadPhones": "headphones",
    "KeyBoard": "keyboards",
    "Monitor": "monitors",
    "Motherboard": "motherboards",
    "Mouse": "mice",
    "Power-supply": "psu",
    "RAM": "ram",
    "Speakers": "speakers",
    "Thermal-Paste": "thermal_paste",
    "VideoCard": "gpus",
    "WebCam": "webcams",
    "ssd": "ssd",
}


TEXT_COLUMNS = {
    "code",
    "name",
    "vendor",
    "socket",
    "chipset",
    "type",
    "ram_type",
    "perfil_consumo",
    "observacao",
}
INTEGER_HINTS = {"id", "power_watts", "score", "capacity_gb", "ram_speed_mhz", "wattage"}
REAL_HINTS = {"price", "pcie_gen"}

QUERY_ALIASES = {
    "ruzen": "ryzen",
    "rizen": "ryzen",
    "rtx 5060 8gb": "rtx 5060",
    "i5 15600kf": "i5 14600k",
    "15600kf": "14600k",
    "z760": "z790 b760",
    "1tb": "1 tb",
    "pcie4": "pcie 4.0",
    "pcie 4": "pcie 4.0",
    "watercooler": "water cooler",
    "water cooler 360": "water cooler 360mm",
    "1 slot": "1,16",
    "um slot": "1,16",
    "single channel": "1,16",
    "sem dual": "1,16",
    "1x16": "1,16",
    "1 x 16": "1,16",
    "2x8": "2,8",
    "2 x 8": "2,8",
    "16 gb": "16gb 16 gb",
    "3200mhz": "3200",
}


def _sqlite_type(column_name, sample_value):
    if column_name in TEXT_COLUMNS or isinstance(sample_value, str):
        return "TEXT"
    if column_name in INTEGER_HINTS or isinstance(sample_value, int):
        return "INTEGER"
    if column_name in REAL_HINTS or isinstance(sample_value, float):
        return "REAL"
    return "TEXT"


def _normalize_user_message(user_message):
    normalized_text = unicodedata.normalize("NFKD", user_message.lower())
    normalized_text = "".join(char for char in normalized_text if not unicodedata.combining(char))
    normalized = f" {normalized_text} "
    for source, target in QUERY_ALIASES.items():
        normalized = normalized.replace(f" {source} ", f" {target} ")
    return " ".join(normalized.split())


def _contains_any(normalized_message, phrases):
    return any(phrase in normalized_message for phrase in phrases)


def _has_owned_gpu(normalized_message):
    ownership_phrases = (
        "ja tenho",
        "ja possuo",
        "ja possuo a",
        "ja tenho a",
        "ja tenho uma",
        "ja tenho gpu",
        "ja tenho placa de video",
        "ja possuo gpu",
        "vou aproveitar minha gpu",
        "vou usar minha gpu",
        "sem gpu",
        "ja possuo uma 4070",
        "ja tenho uma 4070",
        "4070 ti que ja tenho",
        "4070 ti que eu ja tenho",
        "4070 ti ja",
    )
    return _contains_any(normalized_message, ownership_phrases)


def _has_high_end_gpu(normalized_message):
    high_end_gpus = (
        "rtx 4070 ti",
        "rtx 4070 super",
        "rtx 4080",
        "rtx 4090",
        "rtx 5070",
        "rtx 5070 ti",
        "rtx 5080",
        "rtx 5090",
        "rx 7900 xt",
        "rx 7900 xtx",
    )
    return _contains_any(normalized_message, high_end_gpus)


def _extract_budget_brl(user_message):
    budget = detect_budget(user_message)
    if not budget or budget["currency"] != "BRL":
        return None
    return budget["amount"]


def _budget_tier(user_message):
    normalized_message = _normalize_user_message(user_message)
    budget = detect_budget(user_message)
    budget_brl = budget_brl_equivalent(budget)
    tier = classify_budget_tier(budget)

    if _has_owned_gpu(normalized_message):
        if _has_high_end_gpu(normalized_message) and budget_brl and budget_brl >= 3500:
            tier = "performance"
        elif tier == "entry":
            tier = "balanced"

    return tier, budget_brl


def _score_value(item, key):
    value = item.get(key)
    return value if isinstance(value, (int, float)) else 0


MOTHERBOARD_NVME_SUPPORT = {
    "z890": 5,
    "b860": 5,
    "h810": 4,
    "z790": 5,
    "z690": 4,
    "b760": 4,
    "b660": 4,
    "h770": 4,
    "h610": 3,
    "x870e": 5,
    "x870": 5,
    "x670e": 5,
    "x670": 5,
    "b850": 5,
    "b650e": 5,
    "b650": 5,
    "a620": 4,
    "x570": 4,
    "b550": 4,
    "x470": 3,
    "b450": 3,
    "a520": 3,
}


def _has_price(item):
    price = (item or {}).get("price")
    return isinstance(price, (int, float)) and price > 0


def _chipset_key(item):
    text = f"{(item or {}).get('chipset', '')} {(item or {}).get('name', '')}".lower()
    for chipset in sorted(MOTHERBOARD_NVME_SUPPORT, key=len, reverse=True):
        if chipset in text:
            return chipset
    return None


def _motherboard_nvme_gen(motherboard):
    return MOTHERBOARD_NVME_SUPPORT.get(_chipset_key(motherboard))


def _requested_chipset(normalized_message):
    for chipset in sorted(MOTHERBOARD_NVME_SUPPORT, key=len, reverse=True):
        if re.search(rf"\b{re.escape(chipset)}\b", normalized_message):
            return chipset
    return None


def _infer_socket_from_name(name):
    normalized_name = str(name or "").lower()
    if "threadripper" in normalized_name:
        if any(token in normalized_name for token in ("39", "3960", "3970", "3990")):
            return "sTRX4"
        if any(token in normalized_name for token in ("19", "29", "2920", "2950", "2970", "2990")):
            return "TR4"
        return "TR4"

    if "core ultra" in normalized_name:
        return "LGA1851"

    if "ryzen" in normalized_name:
        if any(token in normalized_name for token in ("7500", "7600", "7700", "7800", "7900", "7950", "8400", "8500", "8600", "8700", "9600", "9700", "9800", "9900", "9950")):
            return "AM5"
        return "AM4"

    if any(token in normalized_name for token in ("i3-12", "i5-12", "i7-12", "i9-12", "i3-13", "i5-13", "i7-13", "i9-13", "i3-14", "i5-14", "i7-14", "i9-14", "i3-121", "i5-124", "i5-126", "i7-127", "i9-129", "i3-131", "i5-134", "i5-136", "i7-137", "i9-139", "i3-141", "i5-144", "i5-146", "i7-147", "i9-149")):
        return "LGA1700"
    if any(token in normalized_name for token in ("i3-10", "i5-10", "i7-10", "i9-10", "i3-11", "i5-11", "i7-11", "i9-11")):
        return "LGA1200"
    if any(token in normalized_name for token in ("i3-8", "i5-8", "i7-8", "i9-8", "i3-9", "i5-9", "i7-9", "i9-9")):
        return "LGA1151"

    return None


def _infer_gpu_score(name):
    normalized_name = str(name or "").lower()
    scores = (
        ("rtx 5090", 550),
        ("rtx 5060 ti", 235),
        ("rtx 5060", 195),
        ("rtx 4090", 540),
        ("rtx 4080", 330),
        ("rtx 4070", 220),
        ("rtx 4060 ti", 200),
        ("rtx 4060", 120),
        ("rtx 3090", 190),
        ("rtx 3080 ti", 175),
        ("rtx 3080", 160),
        ("rtx 3070 ti", 128),
        ("rtx 3070", 119),
        ("rtx 3060 ti", 125),
        ("rtx 3060", 125),
        ("rtx 3050", 70),
        ("gtx 1660", 75),
        ("gtx 1650", 55),
        ("gtx 1080 ti", 155),
        ("gtx 1080", 120),
        ("gtx 1070", 110),
        ("gtx 1060", 85),
        ("gt 1030", 28),
        ("gt 710", 8),
        ("rx 7900 xtx", 550),
        ("rx 7900 xt", 520),
        ("rx 7800 xt", 460),
        ("rx 7700 xt", 400),
        ("rx 7600 xt", 300),
        ("rx 7600", 260),
        ("rx 6950 xt", 500),
        ("rx 6800 xt", 430),
        ("rx 6800", 400),
        ("rx 6750 xt", 380),
        ("rx 6700 xt", 360),
        ("rx 6700", 330),
        ("rx 6650 xt", 310),
        ("rx 6600 xt", 260),
        ("rx 6600", 240),
        ("rx 6500 xt", 120),
        ("rx 6400", 90),
    )
    for model, score in scores:
        if model in normalized_name:
            return score
    return 0


def _infer_gpu_generation(name):
    normalized_name = str(name or "").lower()
    patterns = (
        (r"\brtx\s*50\d{2}\b", "RTX 50"),
        (r"\brtx\s*40\d{2}\b", "RTX 40"),
        (r"\brtx\s*30\d{2}\b", "RTX 30"),
        (r"\brtx\s*20\d{2}\b", "RTX 20"),
        (r"\bgtx\s*16\d{2}\b", "GTX 16"),
        (r"\bgtx\s*10\d{2}\b", "GTX 10"),
        (r"\bgt\s*10\d{2}\b", "GT 10"),
        (r"\bgt\s*7\d{2}\b", "GT 700"),
        (r"\brx\s*9\d{3}\b", "RX 9000"),
        (r"\brx\s*7\d{3}\b", "RX 7000"),
        (r"\brx\s*6\d{3}\b", "RX 6000"),
        (r"\brx\s*5\d{3}\b", "RX 5000"),
    )
    for pattern, generation in patterns:
        if re.search(pattern, normalized_name):
            return generation
    return None


def _infer_gpu_tier(name, score):
    normalized_name = str(name or "").lower()
    if re.search(r"\b(gt\s*710|gt\s*730|gt\s*1030)\b", normalized_name):
        return "display_basico"
    if not score:
        return "desconhecido"
    if score < 80:
        return "display_basico"
    if score < 180:
        return "entrada_gamer"
    if score < 340:
        return "1080p_medio"
    if score < 480:
        return "1440p"
    return "entusiasta_4k"


def _gpu_tier_bonus(gpu_tier, budget_tier):
    preferences = {
        "entry": {
            "display_basico": -500,
            "entrada_gamer": 80,
            "1080p_medio": 120,
            "1440p": -80,
            "entusiasta_4k": -420,
            "desconhecido": -120,
        },
        "balanced": {
            "display_basico": -520,
            "entrada_gamer": 35,
            "1080p_medio": 120,
            "1440p": 80,
            "entusiasta_4k": -260,
            "desconhecido": -100,
        },
        "performance": {
            "display_basico": -540,
            "entrada_gamer": -80,
            "1080p_medio": 50,
            "1440p": 120,
            "entusiasta_4k": 90,
            "desconhecido": -80,
        },
    }
    return preferences[budget_tier].get(gpu_tier or "desconhecido", -100)


def _parse_pair_value(value):
    if value is None:
        return []
    if isinstance(value, (int, float)):
        return [value]
    parsed = []
    for part in str(value).replace("x", ",").split(","):
        part = part.strip()
        if not part:
            continue
        if re.fullmatch(r"-?\d+", part):
            parsed.append(int(part))
        elif re.fullmatch(r"-?\d+\.\d+", part):
            parsed.append(float(part))
        else:
            parsed.append(part)
    return parsed


def _tokenize(text):
    return [token for token in re.findall(r"[a-zA-Z0-9]+", text.lower()) if len(token) >= 2]


def _mentions_specific_cpu(normalized_message):
    return bool(re.search(r"\b(ryzen|core|i[3579]|xeon|threadripper)\b", normalized_message))


def _requested_cpu_brand(normalized_message):
    if re.search(r"\b(?:ryzen|threadripper)\b", normalized_message):
        return "amd"
    if re.search(r"\b(?:intel|core\s+ultra|core\s+i[3579]|i[3579][ -]?\d)\b", normalized_message):
        return "intel"
    if re.search(r"\b(?:processador|cpu)\b.{0,24}\bamd\b|\bamd\b.{0,24}\b(?:processador|cpu)\b", normalized_message):
        return "amd"
    if "amd" in normalized_message and _wants_integrated_graphics(normalized_message):
        return "amd"
    return None


def _requested_cpu_model(normalized_message):
    patterns = (
        r"\bryzen\s*[3579]\s*\d{4}(?:x3d|gt|xt|x|g|f)?\b",
        r"\b(?:core\s+)?i[3579][ -]?\d{4,5}(?:ks|kf|k|f|t)?\b",
        r"\bcore\s+ultra\s*[579]\s*\d{3}(?:k|kf|f)?\b",
    )
    for pattern in patterns:
        match = re.search(pattern, normalized_message)
        if match:
            return re.sub(r"[^a-z0-9]", "", match.group(0))
    return None


def _cpu_brand(item):
    name = str((item or {}).get("name") or "").lower()
    if "amd" in name or "ryzen" in name or "threadripper" in name:
        return "amd"
    if "intel" in name or "core" in name or re.search(r"\bi[3579]-?\d", name):
        return "intel"
    return None


def _cpu_matches_requested_model(item, requested_model):
    identity = re.sub(r"[^a-z0-9]", "", str((item or {}).get("name") or "").lower())
    return bool(requested_model and requested_model in identity)


def _is_ryzen_5000_cpu(cpu):
    name = str((cpu or {}).get("name") or "").lower()
    return bool(re.search(r"\bryzen\s+[3579]\s+5[5-9]\d{2}(?:x3d|gt|xt|x|g)?\b", name))


def _mentions_specific_gpu(normalized_message):
    return bool(re.search(
        r"\b(rtx|gtx|geforce|nvidia|radeon|rx\s*\d|gt\s*\d|(?:20|30|40|50)[5-9]0(?:\s*ti)?)\b",
        normalized_message,
    ))


def _wants_nvidia_gpu(normalized_message):
    return bool(re.search(r"\b(rtx|gtx|geforce|nvidia)\b", normalized_message))


def _wants_amd_gpu(normalized_message):
    return bool(
        re.search(r"\b(?:radeon|rx\s*\d)\b", normalized_message)
        or re.search(r"\b(?:gpu|placa\s+de\s+video)\b.{0,20}\bamd\b|\bamd\b.{0,20}\b(?:gpu|placa\s+de\s+video)\b", normalized_message)
    )


def _gpu_identity(item):
    return f"{item.get('chipset', '')} {item.get('name', '')}".lower()


def _gpu_memory_gb(item):
    memory = item.get("memory")
    return memory if isinstance(memory, (int, float)) else 0


def _is_budget_nvidia_gpu(item, budget_brl=None):
    identity = _gpu_identity(item)
    memory = _gpu_memory_gb(item)

    if re.search(r"\brtx\s*\d{4}\s*ti\b", identity):
        return False
    if re.search(r"\brtx\s*(2070|2080|3070|3080|3090|4070|4080|4090|5070|5080|5090)\b", identity):
        return False
    if re.search(r"\brtx\s*(3050|3060|4060|5060)\b(?!\s*ti)", identity):
        if budget_brl and budget_brl <= 5500 and memory and memory != 8:
            return False
        return True
    return False


def _is_budget_amd_gpu(item):
    identity = _gpu_identity(item)
    return bool(re.search(r"\brx\s*(6600|7600|7600\s*xt)\b", identity))


def _mentions_specific_motherboard(normalized_message):
    return bool(re.search(r"\b(b450|b550|b650|x570|x670|a520|a620|h610|b660|b760|z690|z790|h81|b85|z97|lga|am4|am5)\b", normalized_message))


def _category_pool(conn, category):
    candidates = []
    for table_name in CATEGORY_TABLES[category]:
        candidates.extend(_fetch_rows(conn, table_name))
    return candidates


def _is_generic_gaming_request(normalized_message):
    gaming_terms = (
        "pc gamer",
        "gamer",
        "jogar",
        "jogo",
        "full hd",
        "1080p",
        "fps",
        "build",
        "biuld",
        "gaming pc",
        "monte",
        "monto",
        "montar",
        "montagem",
    )
    return _contains_any(normalized_message, gaming_terms)


def _is_legacy_cpu(item):
    name = str(item.get("name", "")).lower()
    architecture = str(item.get("microarchitecture", "")).lower()
    legacy_tokens = (
        "i7-3770",
        "i5-3570",
        "i7-2600",
        "i5-2500",
        "fx-",
        "athlon",
        "phenom",
    )
    legacy_architectures = {"sandy bridge", "ivy bridge", "haswell", "bulldozer", "piledriver"}
    return any(token in name for token in legacy_tokens) or architecture in legacy_architectures


def _is_hedt_cpu(item):
    name = str(item.get("name", "")).lower()
    socket = str(item.get("socket", "")).lower()
    return "threadripper" in name or socket in {"tr4", "strx4", "trx4"}


def _is_cpu_allowed_for_gaming_budget(item, budget_brl, normalized_message):
    if not _is_generic_gaming_request(normalized_message):
        return True

    name = str((item or {}).get("name") or "").lower()
    cores = _score_value(item, "cores")
    if _is_legacy_cpu(item) or _is_hedt_cpu(item) or not _has_price(item):
        return False

    if budget_brl is None:
        return cores <= 8 and not re.search(r"\b(?:ryzen\s*9|core\s*i9|i9-)\b", name)

    if budget_brl <= 4000:
        return bool(
            re.search(r"\b(?:core\s+)?i3[- ]?\d", name)
            or re.search(r"\bryzen\s*5\s*(?:4500|5500)\b", name)
        )

    if budget_brl < 7000:
        return bool(
            re.search(r"\bryzen\s*5\s*(?:5600|7600)(?:x|g|gt)?\b", name)
            or re.search(r"\b(?:core\s+)?i5[- ]?(?:12400|13400|14400)f?\b", name)
        )

    return bool(re.search(r"\b(?:ryzen\s*[57]|core\s*i[57]|i[57]-)\b", name))


def _wants_integrated_graphics(normalized_message):
    return bool(
        re.search(r"\b(?:video|grafico)s?\s+integrad[oa]s?\b", normalized_message)
        or re.search(
            r"\bprocessador\b.{0,40}\b(?:com|tenha|possua)\b.{0,20}\b(?:gpu|placa\s+de\s+video|graficos?)\b",
            normalized_message,
        )
    )


def _integrated_graphics_rank(item):
    graphics = str((item or {}).get("graphics") or "").lower()
    if not graphics:
        return 0
    if "arc" in graphics or "intel xe" in graphics:
        return 3
    if "radeon 780m" in graphics or "radeon 760m" in graphics:
        return 3
    if "radeon" in graphics or "vega" in graphics:
        return 2
    return 1


def _is_gpu_allowed_for_budget(item, tier, budget_brl=None):
    gpu_tier = item.get("gpu_tier") or _infer_gpu_tier(
        f"{item.get('chipset', '')} {item.get('name', '')}",
        _score_value(item, "score"),
    )
    price = _score_value(item, "price")
    identity = _gpu_identity(item)

    if budget_brl and not _has_price(item):
        return False
    if budget_brl and budget_brl <= 5500:
        if _is_budget_nvidia_gpu(item, budget_brl) or _is_budget_amd_gpu(item):
            return True
        else:
            return False
    if gpu_tier == "display_basico":
        return False
    if tier == "entry" and gpu_tier in {"1440p", "entusiasta_4k"}:
        return False
    if tier == "entry" and price and price > 430:
        return False
    if tier == "balanced" and gpu_tier == "entusiasta_4k":
        return False
    if tier == "balanced" and not budget_brl and price and price > 450:
        return False
    if budget_brl and price:
        ratio = 0.50
        if price * float(USD_TO_BRL_RATE) > budget_brl * ratio:
            return False
    return True


def _gpu_matches_requested_brand(item, normalized_message):
    identity = _gpu_identity(item)
    if re.search(r"\bgtx\b", normalized_message):
        return "gtx" in identity
    if re.search(r"\brtx\b", normalized_message):
        return "rtx" in identity
    if _wants_nvidia_gpu(normalized_message):
        return any(token in identity for token in ("rtx", "geforce", "nvidia"))
    if _wants_amd_gpu(normalized_message):
        return any(token in identity for token in ("radeon", "rx "))
    return True


def _amazon_offer_for_catalog_item(item, category):
    if not item:
        return None
    name = str(item.get("name") or item.get("chipset") or "")
    if category == "CPU":
        name = name.replace("Core ", "Intel Core ")
    if category == "GPU" and item.get("memory"):
        name = f"{name} {item['memory']} GB"
    elif category == "Placa-Mae":
        chipset = _chipset_key(item)
        if chipset:
            name = f"{name} {chipset.upper()}"
    elif category == "RAM":
        if item.get("capacity_gb"):
            name = f"{name} {item['capacity_gb']} GB"
        if item.get("ram_type"):
            name = f"{name} {item['ram_type']}"
        if item.get("ram_speed_mhz"):
            name = f"{name} {item['ram_speed_mhz']}MHz"
    elif category == "Armazenamento":
        capacity = item.get("capacity_gb")
        if capacity:
            name = f"{name} {'1 TB' if capacity == 1000 else f'{capacity} GB'}"
        if item.get("pcie_gen"):
            name = f"{name} PCIe {item['pcie_gen']}"
    return find_amazon_offer(name, category)


def _rank_candidates(items, category, tier, normalized_message):
    items = list(items)
    priced_items = [item for item in items if _has_price(item)]
    if priced_items:
        items = priced_items
    tokens = set(_tokenize(normalized_message))

    def score(item):
        has_price = _has_price(item)
        price = _score_value(item, "price")
        missing_price_penalty = 300 if not has_price else 0
        perf = _score_value(item, "score")
        cores = _score_value(item, "cores")
        wattage = _score_value(item, "wattage")
        capacity = _score_value(item, "capacity_gb")
        pcie = _score_value(item, "pcie_gen")
        ram_speed = _score_value(item, "ram_speed_mhz")
        power = _score_value(item, "power_watts")
        name = str(item.get("name", "")).lower()
        chipset = str(item.get("chipset", "")).lower()
        platform_text = f"{chipset} {name}"
        ram_type = str(item.get("ram_type", "")).lower()
        item_tokens = set(_tokenize(name + " " + chipset + " " + ram_type))
        text_bonus = sum(10 for token in tokens if token in item_tokens)

        if category == "CPU":
            integrated_bonus = 260 * _integrated_graphics_rank(item) if _wants_integrated_graphics(normalized_message) else 0
            tier_bonus = {
                "entry": perf * 1.1 - price * 1.4 - power * 0.4 - max(0, cores - 10) * 25 - missing_price_penalty,
                "balanced": perf * 1.6 - price * 0.7 - power * 0.25 - max(0, cores - 16) * 15 - missing_price_penalty * 0.6,
                "performance": perf * 2.2 - price * 0.35 - power * 0.12 - missing_price_penalty * 0.3,
            }[tier] + integrated_bonus
        elif category == "GPU":
            gpu_tier = item.get("gpu_tier") or _infer_gpu_tier(f"{chipset} {name}", perf)
            generation_bonus = 0
            if tier == "entry" and item.get("gpu_generation") in {"RTX 30", "RTX 40", "RX 6000", "RX 7000"}:
                generation_bonus = 35
            elif tier == "balanced" and item.get("gpu_generation") in {"RTX 40", "RTX 50", "RX 7000", "RX 9000"}:
                generation_bonus = 35
            elif tier == "performance" and item.get("gpu_generation") in {"RTX 40", "RTX 50", "RX 7000", "RX 9000"}:
                generation_bonus = 45

            low_end_penalty = 220 if perf and perf < 50 else 0
            tier_fit = _gpu_tier_bonus(gpu_tier, tier)
            tier_bonus = {
                "entry": perf * 2.4 - price * 0.75 - power * 0.05 - low_end_penalty - max(0, price - 330) * 1.2 - missing_price_penalty,
                "balanced": perf * 2.8 - price * 0.38 - power * 0.04 - low_end_penalty * 0.5 - max(0, price - 520) * 0.5 - missing_price_penalty * 0.6,
                "performance": perf * 3.2 - price * 0.16 - power * 0.03 - missing_price_penalty * 0.3,
            }[tier]
            tier_bonus += tier_fit + generation_bonus
        elif category == "Placa-Mae":
            chipset_bonus = 0
            if tier == "performance" and any(value in platform_text for value in ("z790", "x670", "x670e")):
                chipset_bonus += 80
            if tier == "balanced" and any(value in platform_text for value in ("b760", "b650", "z690", "b550")):
                chipset_bonus += 50
            if tier == "balanced" and any(value in platform_text for value in ("h610", "a520", "a620")):
                chipset_bonus -= 45
            if tier == "entry" and any(value in platform_text for value in ("b450", "b550", "h610", "a620")):
                chipset_bonus += 40
            tier_bonus = chipset_bonus - price * 0.1 - missing_price_penalty * 0.5
        elif category == "RAM":
            ddr5_bonus = 30 if ram_type == "ddr5" else 0
            capacity_bonus = capacity * 2
            tier_bonus = capacity_bonus + ram_speed * 0.01 + ddr5_bonus - price * 0.08 - missing_price_penalty * 0.5
        elif category == "Armazenamento":
            tier_bonus = capacity * 0.08 + pcie * 12 - price * 0.08 - missing_price_penalty * 0.5
        elif category == "Cooler":
            radiator = _score_value(item, "radiator_size_mm")
            water_bonus = 40 if "water" in name else 0
            tier_bonus = radiator * 0.4 + water_bonus - price * 0.06 - missing_price_penalty * 0.5
        elif category == "Fonte":
            tier_bonus = -abs(wattage - (650 if tier == "performance" else 550 if tier == "balanced" else 500))
        else:
            tier_bonus = perf - price * 0.1

        return tier_bonus + text_bonus

    return sorted(items, key=score, reverse=True)


def _pick_first(items):
    return items[0] if items else None


def _pick_cpu(conn, matched, tier, normalized_message, budget_brl=None, market="BR"):
    requested_brand = _requested_cpu_brand(normalized_message)
    requested_model = _requested_cpu_model(normalized_message)
    candidates = [item for item in matched if item.get("_table") in CATEGORY_TABLES["CPU"]] if _mentions_specific_cpu(normalized_message) else []
    if requested_brand or requested_model or not candidates:
        candidates = _category_pool(conn, "CPU")
    if _wants_integrated_graphics(normalized_message):
        # A busca textual pode trazer apenas um modelo genericamente relacionado.
        # Para iGPU, compare todo o catalogo e deixe a forca grafica participar do ranking.
        candidates = _category_pool(conn, "CPU")
        integrated = [item for item in candidates if str(item.get("graphics") or "").strip()]
        if not integrated:
            integrated = [
                item for item in _category_pool(conn, "CPU")
                if str(item.get("graphics") or "").strip()
            ]
        if integrated:
            candidates = integrated
    if requested_brand:
        same_brand = [item for item in candidates if _cpu_brand(item) == requested_brand]
        if same_brand:
            candidates = same_brand
    if requested_model:
        exact_model = [item for item in candidates if _cpu_matches_requested_model(item, requested_model)]
        if exact_model:
            candidates = exact_model
    budget_fit = [
        item for item in candidates
        if _is_cpu_allowed_for_gaming_budget(item, budget_brl, normalized_message)
    ]
    if budget_fit:
        candidates = budget_fit
    if _is_generic_gaming_request(normalized_message):
        filtered = [
            item for item in candidates
            if not _is_legacy_cpu(item)
            and not _is_hedt_cpu(item)
            and _has_price(item)
        ]
        if tier == "balanced":
            balanced = [item for item in filtered if _score_value(item, "price") <= 300 and _score_value(item, "cores") <= 16]
            filtered = balanced or filtered
        if budget_brl and market == "BR":
            amazon_cpu = [
                item for item in filtered
                if (offer := _amazon_offer_for_catalog_item(item, "CPU"))
                and offer.get("price_brl") is not None
                and offer["price_brl"] <= budget_brl * 0.25
            ]
            if amazon_cpu:
                filtered = amazon_cpu
        if filtered:
            candidates = filtered
    ranked = _rank_candidates(candidates, "CPU", tier, normalized_message)
    return _pick_first(ranked)


def _pick_gpu(conn, matched, tier, normalized_message, budget_brl=None, market="BR"):
    candidates = [item for item in matched if item.get("_table") in CATEGORY_TABLES["GPU"]] if _mentions_specific_gpu(normalized_message) else []
    requested_model = re.search(r"\b((?:20|30|40|50)[5-9]0)(\s*ti)?\b", normalized_message)
    if requested_model:
        model_number = requested_model.group(1)
        wants_ti = bool(requested_model.group(2))
        exact_candidates = []
        for item in _category_pool(conn, "GPU"):
            identity = f"{item.get('name', '')} {item.get('chipset', '')}".lower()
            if not re.search(rf"\b{re.escape(model_number)}\b", identity):
                continue
            has_ti = bool(re.search(rf"\b{re.escape(model_number)}\s*ti\b", identity))
            if has_ti == wants_ti:
                exact_candidates.append(item)
        if exact_candidates:
            candidates = exact_candidates
    if not candidates:
        candidates = _category_pool(conn, "GPU")
    if (_wants_nvidia_gpu(normalized_message) or _wants_amd_gpu(normalized_message)) and not requested_model:
        candidates = _category_pool(conn, "GPU")
    requested_brand = [item for item in candidates if _gpu_matches_requested_brand(item, normalized_message)]
    if (_wants_nvidia_gpu(normalized_message) or _wants_amd_gpu(normalized_message)) and requested_brand:
        candidates = requested_brand
    priced = [item for item in candidates if _has_price(item)]
    if priced:
        candidates = priced
    if _is_generic_gaming_request(normalized_message):
        pool = _category_pool(conn, "GPU") if budget_brl and budget_brl <= 5500 else candidates
        filtered = [
            item for item in pool
            if _is_gpu_allowed_for_budget(item, tier, budget_brl)
            and _gpu_matches_requested_brand(item, normalized_message)
        ]
        if budget_brl and budget_brl <= 5000 and not (_wants_nvidia_gpu(normalized_message) or _wants_amd_gpu(normalized_message)):
            value_1080p = [
                item for item in filtered
                if _score_value(item, "score") <= 270
                and _score_value(item, "price") <= 300
            ]
            if value_1080p:
                filtered = value_1080p
        if budget_brl and market == "BR" and not (_wants_nvidia_gpu(normalized_message) or _wants_amd_gpu(normalized_message)):
            amazon_balanced = [
                item for item in filtered
                if (offer := _amazon_offer_for_catalog_item(item, "GPU"))
                and offer.get("price_brl") is not None
                and offer["price_brl"] <= budget_brl * 0.50
            ]
            if amazon_balanced:
                filtered = amazon_balanced
        if filtered:
            candidates = filtered
    ranked = _rank_candidates(candidates, "GPU", tier, normalized_message)
    return _pick_first(ranked)


def _pick_motherboard(conn, matched, cpu, tier, normalized_message, budget_brl=None, market="BR"):
    candidates = [item for item in matched if item.get("_table") in CATEGORY_TABLES["Placa-Mae"]] if _mentions_specific_motherboard(normalized_message) else []
    if not candidates:
        candidates = _category_pool(conn, "Placa-Mae")

    if cpu and cpu.get("socket"):
        compatible = [item for item in candidates if item.get("socket") == cpu.get("socket")]
        if not compatible:
            return None
        candidates = compatible

    requested_chipset = _requested_chipset(normalized_message)
    if requested_chipset:
        same_chipset = [item for item in candidates if _chipset_key(item) == requested_chipset]
        if not same_chipset:
            same_chipset = [
                item for item in _category_pool(conn, "Placa-Mae")
                if item.get("socket") == (cpu or {}).get("socket")
                and _chipset_key(item) == requested_chipset
            ]
        if same_chipset:
            candidates = same_chipset

    if not requested_chipset and _is_ryzen_5000_cpu(cpu):
        preferred_b550 = [item for item in candidates if _chipset_key(item) == "b550"]
        four_slot_b550 = [item for item in preferred_b550 if _score_value(item, "memory_slots") >= 4]
        if four_slot_b550 or preferred_b550:
            candidates = four_slot_b550 or preferred_b550

    if budget_brl and not requested_chipset:
        practical_chipsets = [item for item in candidates if _chipset_key(item) in {"b760", "b660", "b650", "b550", "a620", "a520"}]
        if practical_chipsets:
            candidates = practical_chipsets

        if market == "BR":
            amazon_practical = [
                item for item in candidates
                if (offer := _amazon_offer_for_catalog_item(item, "Placa-Mae"))
                and offer.get("price_brl") is not None
                and offer["price_brl"] <= budget_brl * 0.22
            ]
            if amazon_practical:
                candidates = amazon_practical

        wants_ddr5 = bool(re.search(r"\bddr\s*5\b|\bddr5\b", normalized_message))
        wants_ddr4 = bool(re.search(r"\bddr\s*4\b|\bddr4\b", normalized_message))
        if cpu and cpu.get("socket") == "LGA1700" and not wants_ddr5:
            ddr4_boards = [item for item in candidates if item.get("ram_type") == "DDR4" or "DDR4" in str(item.get("name", "")).upper()]
            if ddr4_boards and not wants_ddr5:
                candidates = ddr4_boards
        elif wants_ddr4:
            ddr4_boards = [item for item in candidates if item.get("ram_type") == "DDR4" or "DDR4" in str(item.get("name", "")).upper()]
            if ddr4_boards:
                candidates = ddr4_boards

    ranked = _rank_candidates(candidates, "Placa-Mae", tier, normalized_message)
    return _pick_first(ranked)


def _pick_ram(conn, matched, motherboard, tier, normalized_message, budget_brl=None, market="BR"):
    mentions_ram = bool(re.search(r"\b(ram|memoria|ddr[2-5]|\d+\s*gb)\b", normalized_message))
    requested_capacity_match = re.search(r"\b(8|16|32|64|96|128)\s*gb\b", normalized_message)
    requested_capacity = int(requested_capacity_match.group(1)) if requested_capacity_match else None
    if market == "BR":
        candidates = _fixed_brl_ram_candidates()
    else:
        candidates = [
            item for item in matched
            if mentions_ram and item.get("_table") in CATEGORY_TABLES["RAM"]
        ]
        if not candidates:
            candidates = _fetch_rows(conn, "ram")

    if motherboard:
        motherboard_text = f"{motherboard.get('name', '')} {motherboard.get('ram_type', '')} {motherboard.get('type', '')}".upper()
        if "DDR4" in motherboard_text:
            preferred_type = "DDR4"
        elif "DDR5" in motherboard_text or motherboard.get("socket") == "AM5":
            preferred_type = "DDR5"
        else:
            preferred_type = "DDR5" if motherboard.get("socket") in {"LGA1700", "LGA1851"} else "DDR4"
        compatible = [item for item in candidates if item.get("ram_type") == preferred_type]
        if not compatible:
            compatible = [
                item for item in (_fixed_brl_ram_candidates() if market == "BR" else _fetch_rows(conn, "ram"))
                if item.get("ram_type") == preferred_type
            ]
        if compatible:
            candidates = compatible
    else:
        preferred_type = None

    if budget_brl and requested_capacity:
        priced_requested = [
            item for item in candidates
            if _score_value(item, "capacity_gb") == requested_capacity
            and isinstance(item.get("price"), (int, float))
        ]
        if not priced_requested:
            preferred_type = None
            if candidates:
                preferred_type = candidates[0].get("ram_type")
            fallback_requested = [
                item for item in (_fixed_brl_ram_candidates() if market == "BR" else _fetch_rows(conn, "ram"))
                if _score_value(item, "capacity_gb") == requested_capacity
                and isinstance(item.get("price"), (int, float))
                and (preferred_type is None or item.get("ram_type") == preferred_type)
            ]
            if fallback_requested:
                candidates = fallback_requested
        else:
            candidates = priced_requested

    capacity_limits = {
        "entry": (16, 32),
        "balanced": (16, 32),
        "performance": (16, 32),
    }
    if requested_capacity:
        exact_capacity = [
            item for item in candidates
            if _score_value(item, "capacity_gb") == requested_capacity
        ]
        if exact_capacity:
            candidates = exact_capacity
    else:
        minimum_capacity, maximum_capacity = capacity_limits[tier]
        suitable_capacity = [
            item for item in candidates
            if minimum_capacity <= _score_value(item, "capacity_gb") <= maximum_capacity
        ]
        if suitable_capacity:
            candidates = suitable_capacity

    if budget_brl and not requested_capacity:
        standard_ram = [
            item for item in candidates
            if 8 <= _score_value(item, "capacity_gb") <= 32
            and isinstance(item.get("price"), (int, float))
        ]
        if not standard_ram:
            preferred_type = (motherboard or {}).get("ram_type")
            standard_ram = [
                item for item in (_fixed_brl_ram_candidates() if market == "BR" else _fetch_rows(conn, "ram"))
                if 8 <= _score_value(item, "capacity_gb") <= 32
                and isinstance(item.get("price"), (int, float))
                and (not preferred_type or item.get("ram_type") == preferred_type)
            ]
        if standard_ram:
            candidates = standard_ram

        if market == "BR":
            amazon_ram = [
                item for item in candidates
                if (offer := _amazon_offer_for_catalog_item(item, "RAM"))
                and offer.get("price_brl") is not None
                and offer["price_brl"] <= budget_brl * 0.16
            ]
            if not amazon_ram:
                preferred_type = (motherboard or {}).get("ram_type") or preferred_type
                if not preferred_type and (motherboard or {}).get("socket") == "AM4":
                    preferred_type = "DDR4"
                elif not preferred_type and (motherboard or {}).get("socket") == "AM5":
                    preferred_type = "DDR5"
                amazon_ram = [
                    item for item in _fixed_brl_ram_candidates()
                    if 8 <= _score_value(item, "capacity_gb") <= 32
                    and item.get("ram_type") in {"DDR4", "DDR5"}
                    and (not preferred_type or item.get("ram_type") == preferred_type)
                    and (offer := _amazon_offer_for_catalog_item(item, "RAM"))
                    and offer.get("price_brl") is not None
                    and offer["price_brl"] <= budget_brl * 0.16
                ]
            if amazon_ram:
                preferred_16 = [item for item in amazon_ram if _score_value(item, "capacity_gb") == 16]
                candidates = preferred_16 or amazon_ram

    if tier in {"entry", "balanced"}:
        affordable = [
            item for item in candidates
            if isinstance(item.get("price"), (int, float)) and item["price"] <= 100
        ]
        if affordable:
            candidates = affordable

    explicit_large_capacity = bool(re.search(r"\b(32|64|96|128)\s*gb\b", normalized_message))
    explicit_ram_speed = bool(re.search(r"\b(4[0-9]{3}|5[0-9]{3}|6[0-9]{3}|7[0-9]{3}|8[0-9]{3})\s*(?:mhz)?\b", normalized_message))
    if budget_brl and budget_brl <= 8000 and not explicit_ram_speed:
        practical_speed = [
            item for item in candidates
            if (
                (item.get("ram_type") == "DDR5" and 4800 <= _score_value(item, "ram_speed_mhz") <= 6000)
                or (item.get("ram_type") == "DDR4" and 3000 <= _score_value(item, "ram_speed_mhz") <= 3600)
            )
        ]
        if practical_speed:
            candidates = practical_speed

    if budget_brl and budget_brl <= 5000 and not explicit_large_capacity:
        efficient_16gb = [
            item for item in candidates
            if _score_value(item, "capacity_gb") == 16
            and _score_value(item, "module_count") == 2
            and _score_value(item, "module_capacity_gb") == 8
            and _score_value(item, "ram_speed_mhz") >= 3000
            and isinstance(item.get("price"), (int, float))
        ]
        if not efficient_16gb:
            efficient_16gb = [
                item for item in (_fixed_brl_ram_candidates() if market == "BR" else _fetch_rows(conn, "ram"))
                if item.get("ram_type") == (motherboard or {}).get("ram_type")
                and _score_value(item, "capacity_gb") == 16
                and _score_value(item, "module_count") == 2
                and _score_value(item, "module_capacity_gb") == 8
                and _score_value(item, "ram_speed_mhz") >= 3000
                and isinstance(item.get("price"), (int, float))
            ]
        if efficient_16gb:
            candidates = efficient_16gb

    ranked = _rank_candidates(candidates, "RAM", tier, normalized_message)
    return _pick_first(ranked)


def _pick_storage(conn, matched, tier, normalized_message, motherboard=None, budget_brl=None, market="BR"):
    candidates = [item for item in matched if item.get("_table") in CATEGORY_TABLES["Armazenamento"]]
    if not candidates:
        candidates = _fetch_rows(conn, "ssd")

    supported_gen = _motherboard_nvme_gen(motherboard)
    if supported_gen is not None:
        compatible = [
            item for item in candidates
            if not item.get("pcie_gen") or _score_value(item, "pcie_gen") <= supported_gen
        ]
        if compatible:
            candidates = compatible

    explicit_capacity = bool(re.search(r"\b(500\s*gb|1\s*tb|2\s*tb|4\s*tb)\b", normalized_message))
    if not explicit_capacity:
        maximum_capacity = 1000 if tier in {"entry", "balanced"} else 2000
        suitable = [
            item for item in candidates
            if 500 <= _score_value(item, "capacity_gb") <= maximum_capacity
            and isinstance(item.get("price"), (int, float))
        ]
        if suitable:
            candidates = suitable
        if budget_brl and market == "BR":
            amazon_suitable = [
                item for item in candidates
                if (offer := _amazon_offer_for_catalog_item(item, "Armazenamento"))
                and offer.get("price_brl") is not None
                and offer["price_brl"] <= budget_brl * 0.20
            ]
            if amazon_suitable:
                candidates = amazon_suitable
    ranked = _rank_candidates(candidates, "Armazenamento", tier, normalized_message)
    return _pick_first(ranked)


def _pick_cooler(conn, matched, cpu, tier, normalized_message):
    candidates = [item for item in matched if item.get("_table") in CATEGORY_TABLES["Cooler"]]
    if not candidates:
        candidates = _fetch_rows(conn, "coolers")

    wants_360 = "360" in normalized_message or "water cooler" in normalized_message
    if wants_360:
        preferred = [item for item in candidates if _score_value(item, "radiator_size_mm") >= 360]
        if preferred:
            candidates = preferred
    elif cpu and _score_value(cpu, "power_watts") >= 125:
        preferred = [item for item in candidates if _score_value(item, "radiator_size_mm") >= 240]
        if preferred:
            candidates = preferred

    ranked = _rank_candidates(candidates, "Cooler", tier, normalized_message)
    return _pick_first(ranked)


def _required_psu_watts(total_power, normalized_message=""):
    recommended = recommended_psu_watts(total_power)
    if _is_generic_gaming_request(normalized_message):
        recommended = max(recommended, 650)
    return recommended


def _fixed_brl_ram_candidates():
    """Transforma a lista da memoria-ram.html em itens tecnicos sem inventar modelo ou frequencia."""
    retail_divisor = float(USD_TO_BRL_RATE * BRAZIL_RETAIL_FACTOR)
    candidates = []
    for product in AMAZON_RAM_PRODUCTS:
        name = product.get("name", "")
        capacity_match = re.search(r"\b(8|16|32|64|96|128)\s*GB\b", name, re.IGNORECASE)
        module_match = re.search(r"\b(\d+)\s*x\s*(\d+)\b", name, re.IGNORECASE)
        ram_type_match = re.search(r"\bDDR([45])\b", name, re.IGNORECASE)
        speed_match = re.search(r"\b([2-9]\d{3})\b", name)
        if not capacity_match or product.get("price_brl") is None or not product.get("url"):
            continue

        speed = int(speed_match.group(1)) if speed_match else None
        ram_type = f"DDR{ram_type_match.group(1)}" if ram_type_match else "DDR4" if speed and speed <= 4000 else None
        item = {
            "name": name,
            "capacity_gb": int(capacity_match.group(1)),
            "ram_type": ram_type,
            "ram_speed_mhz": speed,
            "price": round(float(product["price_brl"]) / retail_divisor, 2),
            "price_brl": product["price_brl"],
            "purchase_url": product["url"],
            "price_source": "fixed_brl_frontend",
            "_table": "ram",
        }
        if module_match:
            item["module_count"] = int(module_match.group(1))
            item["module_capacity_gb"] = int(module_match.group(2))
        if product.get("note"):
            item["observacao"] = product["note"]
        candidates.append(item)
    return candidates


def _fixed_brl_psu_candidates():
    """Converte a lista administrada no frontend em candidatos exclusivos para BRL."""
    retail_divisor = float(USD_TO_BRL_RATE * BRAZIL_RETAIL_FACTOR)
    candidates = []
    for product in AMAZON_PSU_PRODUCTS:
        wattage_match = re.search(r"\b(\d{3,4})\s*W\b", product.get("name", ""), re.IGNORECASE)
        if not wattage_match or product.get("price_brl") is None or not product.get("url"):
            continue

        name = product["name"]
        vendor = next(
            (brand for brand in ("MSI", "Corsair", "Cooler Master") if brand.lower() in name.lower()),
            None,
        )
        candidates.append({
            "name": name,
            "vendor": vendor,
            "wattage": int(wattage_match.group(1)),
            # O campo USD e apenas um equivalente interno para os validadores legados.
            # Em respostas BRL, price_brl abaixo e sempre o valor exibido.
            "price": round(float(product["price_brl"]) / retail_divisor, 2),
            "price_brl": product["price_brl"],
            "purchase_url": product["url"],
            "price_source": "fixed_brl_frontend",
            "quality_verification_required": True,
            "observacao": (
                "Confirme modelo exato, protecoes eletricas, conectores, certificacao e garantia "
                "na pagina de compra; potencia e preco nao bastam para aprovar a fonte."
            ),
            "_table": "psu",
        })
    return candidates


def _pick_psu(conn, total_power, gpu=None, normalized_message="", market="BR"):
    candidates = _fixed_brl_psu_candidates() if market == "BR" else _fetch_rows(conn, "psu")
    if not candidates:
        return None

    recommended = _required_psu_watts(total_power, normalized_message)
    viable = [
        item for item in candidates
        if _score_value(item, "wattage") >= recommended
        and isinstance(item.get("price"), (int, float))
    ]
    if viable:
        viable.sort(key=lambda item: (_score_value(item, "wattage"), item.get("name", "")))
        return viable[0]

    candidates.sort(key=lambda item: _score_value(item, "wattage"))
    return candidates[-1]


def _extract_insert_columns(sql_text):
    match = re.search(
        r"INSERT\s+INTO\s+[a-zA-Z0-9_]+\s*\((.*?)\)\s*VALUES",
        sql_text,
        flags=re.IGNORECASE | re.DOTALL,
    )
    if not match:
        return []

    return [column.strip() for column in match.group(1).replace("\n", " ").split(",") if column.strip()]


def _extract_table_name(sql_text, default_name):
    match = re.search(r"INSERT\s+INTO\s+([a-zA-Z0-9_]+)", sql_text, flags=re.IGNORECASE)
    if match:
        return match.group(1).strip()

    match = re.search(r"CREATE\s+TABLE(?:\s+IF\s+NOT\s+EXISTS)?\s+([a-zA-Z0-9_]+)", sql_text, flags=re.IGNORECASE)
    if match:
        return match.group(1).strip()

    return default_name


def _extract_tuples(sql_text):
    tuples = []
    for raw_line in sql_text.splitlines():
        line = raw_line.strip()
        if not line.startswith("("):
            continue

        cleaned = line.rstrip(",;")
        try:
            tuples.append(ast.literal_eval(cleaned))
        except (ValueError, SyntaxError):
            continue

    return tuples


def _parse_csv_value(value):
    value = value.strip()
    if not value:
        return None
    if re.fullmatch(r"-?\d+", value):
        return int(value)
    if re.fullmatch(r"-?\d+\.\d+", value):
        return float(value)
    return value


def _extract_csv_rows(text):
    lines = text.splitlines()
    header_index = next(
        (
            index
            for index, line in enumerate(lines)
            if line.strip().lower().startswith("name,price,")
        ),
        None,
    )
    if header_index is None:
        return []

    reader = csv.DictReader(io.StringIO("\n".join(lines[header_index:])))
    rows = []
    for row in reader:
        if not row or not row.get("name"):
            continue
        rows.append({column: _parse_csv_value(value or "") for column, value in row.items() if column})
    return rows


def _load_rows_from_sql(sql_file):
    text = sql_file.read_text(encoding="utf-8", errors="ignore")
    table_name = _extract_table_name(text, sql_file.stem)
    columns = _extract_insert_columns(text)
    tuples = _extract_tuples(text)

    rows = []
    for values in tuples:
        if not isinstance(values, tuple) or not columns or len(values) != len(columns):
            continue
        rows.append(dict(zip(columns, values)))

    if not rows:
        rows = _extract_csv_rows(text)
        if rows:
            table_name = CSV_TABLE_NAMES.get(sql_file.stem, sql_file.stem.lower())

    return table_name, rows


def _normalize_row(table_name, row):
    normalized = dict(row)
    if "performance_score" in normalized and "score" not in normalized:
        normalized["score"] = normalized.pop("performance_score")

    if table_name == "cpus":
        if "tdp" in normalized and "power_watts" not in normalized:
            normalized["power_watts"] = normalized["tdp"]
        if "core_count" in normalized and "cores" not in normalized:
            normalized["cores"] = normalized["core_count"]
        if "socket" not in normalized or not normalized.get("socket"):
            inferred_socket = _infer_socket_from_name(normalized.get("name"))
            if inferred_socket:
                normalized["socket"] = inferred_socket
        if "score" not in normalized:
            cores = _score_value(normalized, "cores")
            boost = _score_value(normalized, "boost_clock")
            base = _score_value(normalized, "core_clock")
            clock = boost or base or 0
            normalized["score"] = round((cores * 18) + (clock * 18))

    if table_name == "gpus" and normalized.get("chipset"):
        chipset = str(normalized["chipset"]).strip()
        board_name = str(normalized.get("name") or "").strip()
        if "score" not in normalized:
            normalized["score"] = _infer_gpu_score(f"{chipset} {board_name}")
        gpu_identity = f"{chipset} {board_name}"
        normalized["gpu_generation"] = _infer_gpu_generation(gpu_identity)
        normalized["gpu_tier"] = _infer_gpu_tier(gpu_identity, _score_value(normalized, "score"))
        if board_name and chipset.lower() not in board_name.lower():
            normalized["name"] = f"{chipset} {board_name}"
        else:
            normalized["name"] = chipset or board_name

    if table_name == "ram":
        speed_parts = _parse_pair_value(normalized.get("speed"))
        module_parts = _parse_pair_value(normalized.get("modules"))

        if len(speed_parts) >= 2:
            normalized["ram_type"] = f"DDR{speed_parts[0]}"
            normalized["ram_speed_mhz"] = speed_parts[1]

        if len(module_parts) >= 2:
            module_count, module_capacity = module_parts[0], module_parts[1]
            if isinstance(module_count, (int, float)) and isinstance(module_capacity, (int, float)):
                normalized["module_count"] = int(module_count)
                normalized["module_capacity_gb"] = int(module_capacity)
                normalized["capacity_gb"] = int(module_count * module_capacity)

        if "power_watts" not in normalized and normalized.get("capacity_gb"):
            normalized["power_watts"] = max(4, round(_score_value(normalized, "capacity_gb") * 0.25))

        if "score" not in normalized:
            capacity = _score_value(normalized, "capacity_gb")
            speed = _score_value(normalized, "ram_speed_mhz")
            module_count = _score_value(normalized, "module_count")
            dual_channel_bonus = 12 if module_count >= 2 else 0
            normalized["score"] = round(capacity * 2 + speed * 0.01 + dual_channel_bonus)

    if table_name == "motherboards":
        motherboard_text = f"{normalized.get('name', '')} {normalized.get('type', '')}".upper()
        if "DDR5" in motherboard_text:
            normalized["ram_type"] = "DDR5"
        elif "DDR4" in motherboard_text:
            normalized["ram_type"] = "DDR4"
        elif re.search(r"\bD5\b", motherboard_text):
            normalized["ram_type"] = "DDR5"
        elif re.search(r"\bD4\b", motherboard_text):
            normalized["ram_type"] = "DDR4"

    if table_name == "psu" and "wattage" in normalized:
        wattage_text = f"{normalized['wattage']}W"
        if "name" not in normalized or not normalized.get("name"):
            normalized["name"] = f"Fonte {wattage_text}"
        elif wattage_text.lower() not in str(normalized["name"]).lower():
            normalized["name"] = f"{str(normalized['name']).strip()} {wattage_text}"

    return normalized


def rebuild_local_catalog():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    frontend_prices = load_frontend_prices(FRONTEND_INDEX_PATH)

    try:
        # Cria tabela de builds salvas se não existir (esta não deve ser deletada no rebuild)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS saved_builds (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT,
                conteudo TEXT,
                data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Os arquivos-fonte sao a fonte de verdade. Remove tabelas de catalogos
        # anteriores para que nenhum registro desatualizado sobreviva ao rebuild.
        old_tables = conn.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%' AND name != 'saved_builds'"
        ).fetchall()
        for (table_name,) in old_tables:
            conn.execute(f'DROP TABLE "{table_name}"')

        for sql_file in SQL_DIR.glob("*.sql"):
            original_table_name, rows = _load_rows_from_sql(sql_file)
            if not rows:
                continue

            table_name = TABLE_ALIASES.get(original_table_name, original_table_name)
            rows = [
                apply_frontend_price(table_name, _normalize_row(table_name, row), frontend_prices)
                for row in rows
            ]

            columns = list(rows[0].keys())
            column_defs = ", ".join(
                f'"{column}" {_sqlite_type(column, next((row[column] for row in rows if row.get(column) is not None), ""))}'
                for column in columns
            )

            conn.execute(f'DROP TABLE IF EXISTS "{table_name}"')
            conn.execute(f'CREATE TABLE "{table_name}" ({column_defs})')

            placeholders = ", ".join("?" for _ in columns)
            quoted_columns = ", ".join(f'"{column}"' for column in columns)
            values = [tuple(row.get(column) for column in columns) for row in rows]
            conn.executemany(
                f'INSERT INTO "{table_name}" ({quoted_columns}) VALUES ({placeholders})',
                values,
            )

        conn.commit()
    finally:
        conn.close()


def ensure_catalog_ready():
    sql_files = list(SQL_DIR.glob("*.sql"))
    should_rebuild = not DB_PATH.exists()

    if not should_rebuild:
        db_mtime = DB_PATH.stat().st_mtime
        source_files = sql_files + [Path(__file__), FRONTEND_INDEX_PATH]
        should_rebuild = any(source_file.stat().st_mtime > db_mtime for source_file in source_files)

    if should_rebuild:
        rebuild_local_catalog()


def _table_exists(conn, table_name):
    row = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name = ?",
        (table_name,),
    ).fetchone()
    return row is not None


def _fetch_rows(conn, table_name):
    if not _table_exists(conn, table_name):
        return []

    rows = [
        _normalize_row(table_name, dict(row))
        for row in conn.execute(f'SELECT * FROM "{table_name}"').fetchall()
    ]
    for row in rows:
        row["_table"] = table_name
    return rows


def search_catalog(user_message, limit=8):
    ensure_catalog_ready()

    normalized_message = _normalize_user_message(user_message)
    tokens = [token for token in re.findall(r"[a-zA-Z0-9]+", normalized_message) if len(token) >= 2]
    budget = detect_budget(user_message)
    market = budget["market"] if budget else "BR"
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    try:
        tables = [
            row["name"]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
            ).fetchall()
        ]

        results = []
        for table_name in tables:
            if market == "BR" and table_name in {"psu", "ram"}:
                # No mercado BRL, os HTMLs administrados sao as origens permitidas.
                continue
            rows = conn.execute(f'SELECT * FROM "{table_name}"').fetchall()
            for row in rows:
                item = dict(row)
                searchable = " ".join(str(value).lower() for value in item.values() if value is not None)
                searchable_tokens = set(re.findall(r"[a-zA-Z0-9]+", searchable))
                score = sum(1 for token in tokens if token in searchable_tokens)

                if tokens and score > 0:
                    item["_table"] = table_name
                    item["_score"] = score
                    results.append(item)

        if market == "BR":
            for item in [*_fixed_brl_psu_candidates(), *_fixed_brl_ram_candidates()]:
                searchable = " ".join(str(value).lower() for value in item.values() if value is not None)
                searchable_tokens = set(re.findall(r"[a-zA-Z0-9]+", searchable))
                score = sum(1 for token in tokens if token in searchable_tokens)
                if tokens and score > 0:
                    item["_score"] = score
                    results.append(item)

        results.sort(
            key=lambda item: (
                -item["_score"],
                0 if _has_price(item) else 1,
                item.get("price", 0) if _has_price(item) else 0,
                item.get("name", ""),
            )
        )

        return results[:limit]
    finally:
        conn.close()


def get_catalog_bundle(user_message, per_category=3):
    ensure_catalog_ready()
    normalized_message = _normalize_user_message(user_message)
    matched = search_catalog(user_message, limit=12)
    budget = detect_budget(user_message)
    tier, budget_brl = _budget_tier(user_message)
    profile = allocation_profile(tier, user_message)
    requested_ram_capacity_match = re.search(r"\b(8|16|32|64|96|128)\s*gb\b", normalized_message)
    requested_ram_capacity = int(requested_ram_capacity_match.group(1)) if requested_ram_capacity_match else None
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    try:
        bundle = {category: [] for category in CATEGORY_TABLES}
        market = budget["market"] if budget else "BR"

        selected_cpu = _pick_cpu(conn, matched, tier, normalized_message, budget_brl, market)
        integrated_only = _wants_integrated_graphics(normalized_message)
        selected_gpu = None if integrated_only else _pick_gpu(conn, matched, tier, normalized_message, budget_brl, market)
        selected_motherboard = _pick_motherboard(conn, matched, selected_cpu, tier, normalized_message, budget_brl, market)
        selected_ram = _pick_ram(conn, matched, selected_motherboard, tier, normalized_message, budget_brl, market)
        selected_storage = _pick_storage(conn, matched, tier, normalized_message, selected_motherboard, budget_brl, market)
        selected_cooler = _pick_cooler(conn, matched, selected_cpu, tier, normalized_message)

        estimated_power = estimate_build_power(
            selected_cpu,
            selected_gpu,
            selected_motherboard,
            selected_ram,
            selected_storage,
            selected_cooler,
        )
        selected_psu = _pick_psu(conn, estimated_power, selected_gpu, normalized_message, market)
        required_psu_watts = _required_psu_watts(estimated_power, normalized_message)

        selected_items = {
            "CPU": selected_cpu,
            "Placa-Mae": selected_motherboard,
            "RAM": selected_ram,
            "GPU": selected_gpu,
            "Armazenamento": selected_storage,
            "Cooler": selected_cooler,
            "Fonte": selected_psu,
        }

        for category, primary_item in selected_items.items():
            if primary_item:
                bundle[category].append(primary_item)

            extra_pool = [item for item in matched if item.get("_table") in CATEGORY_TABLES[category]]
            if not extra_pool:
                for table_name in CATEGORY_TABLES[category]:
                    extra_pool.extend(_fetch_rows(conn, table_name))

            if category == "Fonte" and market == "BR":
                # Fontes alternativas tambem precisam vir da lista fixa e atender
                # a potencia calculada antes de qualquer comparacao de preco.
                extra_pool = [
                    item for item in _fixed_brl_psu_candidates()
                    if _score_value(item, "wattage") >= required_psu_watts
                ]

            if category == "RAM" and market == "BR":
                extra_pool = _fixed_brl_ram_candidates()
                if selected_motherboard and selected_motherboard.get("ram_type"):
                    compatible_ram = [
                        item for item in extra_pool
                        if item.get("ram_type") == selected_motherboard.get("ram_type")
                    ]
                    if compatible_ram:
                        extra_pool = compatible_ram
                if requested_ram_capacity:
                    exact_capacity = [
                        item for item in extra_pool
                        if _score_value(item, "capacity_gb") == requested_ram_capacity
                    ]
                    if exact_capacity:
                        extra_pool = exact_capacity
                elif budget_brl or _is_generic_gaming_request(normalized_message):
                    standard_capacity = [
                        item for item in extra_pool
                        if 16 <= _score_value(item, "capacity_gb") <= 32
                    ]
                    if standard_capacity:
                        extra_pool = standard_capacity

            if category == "GPU" and integrated_only:
                bundle[category] = []
                continue
            if category == "CPU" and integrated_only:
                extra_pool = _category_pool(conn, "CPU")
                requested_cpu_brand = _requested_cpu_brand(normalized_message)
                requested_cpu_model = _requested_cpu_model(normalized_message)
                integrated_cpus = [item for item in extra_pool if str(item.get("graphics") or "").strip()]
                if integrated_cpus:
                    extra_pool = integrated_cpus
                if requested_cpu_brand:
                    same_brand = [item for item in extra_pool if _cpu_brand(item) == requested_cpu_brand]
                    if same_brand:
                        extra_pool = same_brand
                if requested_cpu_model:
                    exact_model = [item for item in extra_pool if _cpu_matches_requested_model(item, requested_cpu_model)]
                    if exact_model:
                        extra_pool = exact_model
            elif category == "CPU":
                requested_cpu_brand = _requested_cpu_brand(normalized_message)
                requested_cpu_model = _requested_cpu_model(normalized_message)
                if requested_cpu_brand or requested_cpu_model:
                    extra_pool = _category_pool(conn, "CPU")
                if requested_cpu_brand:
                    same_brand = [item for item in extra_pool if _cpu_brand(item) == requested_cpu_brand]
                    if same_brand:
                        extra_pool = same_brand
                if requested_cpu_model:
                    exact_model = [item for item in extra_pool if _cpu_matches_requested_model(item, requested_cpu_model)]
                    if exact_model:
                        extra_pool = exact_model

            if category == "CPU":
                budget_fit = [
                    item for item in extra_pool
                    if _is_cpu_allowed_for_gaming_budget(item, budget_brl, normalized_message)
                ]
                if budget_fit:
                    extra_pool = budget_fit

            if category == "GPU" and primary_item and _mentions_specific_gpu(normalized_message):
                requested_gpu = re.search(r"\b((?:20|30|40|50)[5-9]0)(\s*ti)?\b", normalized_message)
                if requested_gpu:
                    number = requested_gpu.group(1)
                    wants_ti = bool(requested_gpu.group(2))
                    same_model = []
                    for item in extra_pool:
                        identity = f"{item.get('name', '')} {item.get('chipset', '')}".lower()
                        has_number = bool(re.search(rf"\b{re.escape(number)}\b", identity))
                        has_ti = bool(re.search(rf"\b{re.escape(number)}\s*ti\b", identity))
                        if has_number and has_ti == wants_ti:
                            same_model.append(item)
                    if same_model:
                        extra_pool = same_model

            if category == "GPU" and _is_generic_gaming_request(normalized_message):
                gpu_pool = (
                    _category_pool(conn, "GPU")
                    if budget_brl and budget_brl <= 5500
                    or _wants_nvidia_gpu(normalized_message)
                    or _wants_amd_gpu(normalized_message)
                    else extra_pool
                )
                filtered_gpu = [
                    item for item in gpu_pool
                    if _is_gpu_allowed_for_budget(item, tier, budget_brl)
                    and _gpu_matches_requested_brand(item, normalized_message)
                ]
                if filtered_gpu:
                    extra_pool = filtered_gpu

            if category == "Placa-Mae":
                requested_chipset = _requested_chipset(normalized_message)
                compatible_motherboards = [
                    item for item in _category_pool(conn, "Placa-Mae")
                    if not selected_cpu
                    or not selected_cpu.get("socket")
                    or item.get("socket") == selected_cpu.get("socket")
                ]
                if requested_chipset:
                    compatible_motherboards = [
                        item for item in compatible_motherboards
                        if _chipset_key(item) == requested_chipset
                    ]
                elif _is_ryzen_5000_cpu(selected_cpu):
                    preferred_b550 = [
                        item for item in compatible_motherboards
                        if _chipset_key(item) == "b550"
                    ]
                    four_slot_b550 = [
                        item for item in preferred_b550
                        if _score_value(item, "memory_slots") >= 4
                    ]
                    if four_slot_b550 or preferred_b550:
                        compatible_motherboards = four_slot_b550 or preferred_b550
                if selected_ram and selected_ram.get("ram_type"):
                    same_ram_type = [
                        item for item in compatible_motherboards
                        if not item.get("ram_type")
                        or item.get("ram_type") == selected_ram.get("ram_type")
                    ]
                    if same_ram_type:
                        compatible_motherboards = same_ram_type
                if compatible_motherboards:
                    extra_pool = compatible_motherboards
                if requested_chipset:
                    same_chipset = [item for item in extra_pool if _chipset_key(item) == requested_chipset]
                    if same_chipset:
                        extra_pool = same_chipset

            if category == "Armazenamento" and selected_motherboard:
                supported_gen = _motherboard_nvme_gen(selected_motherboard)
                if supported_gen is not None:
                    filtered_storage = [
                        item for item in extra_pool
                        if not item.get("pcie_gen") or _score_value(item, "pcie_gen") <= supported_gen
                    ]
                    if filtered_storage:
                        extra_pool = filtered_storage

            if category == "RAM" and requested_ram_capacity:
                requested_ram_pool = [
                    item for item in extra_pool
                    if _score_value(item, "capacity_gb") == requested_ram_capacity
                ]
                if requested_ram_pool:
                    extra_pool = requested_ram_pool

            ranked = _rank_candidates(extra_pool, category, tier, normalized_message)
            if budget and category in allocation_ranges(profile):
                minimum, maximum = allocation_ranges(profile)[category]
                midpoint = (minimum + maximum) / 2

                def budget_distance(item):
                    offer = _amazon_offer_for_catalog_item(item, category) if market == "BR" else None
                    if offer and offer.get("price_brl") is not None:
                        effective_price = float(offer["price_brl"])
                    elif _has_price(item):
                        effective_price = (
                            float(item["price"])
                            if market == "US"
                            else float(usd_to_brl_retail(item["price"]))
                        )
                    else:
                        return (2, float("inf"))
                    ratio = effective_price / float(budget["amount"])
                    if minimum <= ratio <= maximum:
                        return (0, abs(ratio - midpoint))
                    return (1, min(abs(ratio - minimum), abs(ratio - maximum)))

                ranked = sorted(ranked, key=budget_distance)
            seen_names = {item.get("name") for item in bundle[category]}
            for item in ranked:
                if item.get("name") in seen_names:
                    continue
                if category == "Placa-Mae" and selected_cpu and item.get("socket") != selected_cpu.get("socket"):
                    continue
                if category == "RAM" and selected_motherboard:
                    preferred_type = "DDR5" if selected_motherboard.get("socket") in {"AM5", "LGA1700"} else "DDR4"
                    if item.get("ram_type") != preferred_type:
                        continue
                bundle[category].append(item)
                seen_names.add(item.get("name"))
                if len(bundle[category]) >= per_category:
                    break

        bundle["_meta"] = {
            "tier": tier,
            "budget": budget["amount"] if budget else None,
            "budget_currency": budget["currency"] if budget else None,
            "market": budget["market"] if budget else None,
            "budget_brl": budget["amount"] if budget and budget["currency"] == "BRL" else None,
            "budget_usd": budget["amount"] if budget and budget["currency"] == "USD" else None,
            "budget_brl_equivalent": budget_brl,
            "budget_source_amount": budget.get("source_amount") if budget else None,
            "budget_source_currency": budget.get("source_currency") if budget else None,
            "budget_conversion": budget.get("conversion") if budget else None,
            "allocation_profile": profile,
            "owned_gpu": _has_owned_gpu(normalized_message),
            "high_end_gpu": _has_high_end_gpu(normalized_message),
            "estimated_power_watts": estimated_power,
            "recommended_psu_watts": required_psu_watts,
            "integrated_graphics_only": integrated_only,
            "requested_ram_capacity": requested_ram_capacity,
        }

        return bundle
    finally:
        conn.close()


def summarize_results(results):
    if not results:
        return "Nenhum item do catalogo local foi encontrado para a consulta do usuario."

    lines = []
    for item in results:
        details = []
        for key in (
            "name",
            "vendor",
            "socket",
            "chipset",
            "capacity_gb",
            "ram_type",
            "ram_speed_mhz",
            "pcie_gen",
            "power_watts",
            "score",
            "price",
            "wattage",
        ):
            value = item.get(key)
            if value is None:
                continue
            label = "price_usd" if key == "price" else key
            details.append(f"{label}={value}")

        lines.append(f"- tabela={item['_table']}; " + ", ".join(details))

    return "Itens encontrados no catalogo local:\n" + "\n".join(lines)


def summarize_bundle(bundle):
    meta = bundle.get("_meta") or {}
    market = meta.get("market") or "BR"
    if market == "US":
        pricing_summary = "Mercado selecionado: Estados Unidos. Use os precos em USD sem fator de importacao brasileiro."
    else:
        pricing_summary = (
            "Mercado selecionado: Brasil. Prefira ofertas reais em BRL; quando elas faltarem, "
            f"a estimativa usa cambio de R$ {str(USD_TO_BRL_RATE).replace('.', ',')} e fator Brasil "
            f"de {str(BRAZIL_RETAIL_FACTOR).replace('.', ',')}x."
        )
    lines = [
        "Catalogo principal por categoria.",
        pricing_summary,
        "Os atributos tecnicos abaixo servem apenas para raciocinio interno.",
        "Nao exponha campos crus no formato chave=valor na resposta final.",
        "Use apenas os itens nomeados neste contexto.",
        "Os itens abaixo sao candidatos calculados pelo backend; eles nao foram necessariamente citados, indicados ou escolhidos pelo usuario.",
        "So diga que o usuario indicou, possui ou escolheu uma peca se isso estiver literalmente na mensagem do usuario.",
        "Nao invente marcas, SKUs ou modelos que nao estejam listados abaixo.",
        "Se uma categoria vier com nome generico, como Fonte 750W, mantenha esse nome generico na resposta final.",
    ]

    context_bits = []
    if meta.get("budget") is not None:
        prefix = "US$" if meta.get("budget_currency") == "USD" else "R$"
        context_bits.append(f"orcamento detectado de aproximadamente {prefix} {meta['budget']}")
    if meta.get("owned_gpu"):
        context_bits.append("o usuario ja possui a GPU e o restante do orcamento deve ser distribuido no resto da build")
    if meta.get("high_end_gpu"):
        context_bits.append("a GPU mencionada esta em uma faixa alta e pede combinacao equilibrada")
    if meta.get("recommended_psu_watts"):
        context_bits.append(f"a fonte alvo para equilibrio desta build e de pelo menos {meta['recommended_psu_watts']}W")
    if context_bits:
        lines.append("Contexto da consulta: " + "; ".join(context_bits) + ".")
        lines.append("Use a primeira opcao de cada categoria como ponto de partida, mas troque por uma alternativa quando o orcamento, a marca solicitada ou a compatibilidade exigirem.")

    lines.append("")
    lines.append("Nomes permitidos por categoria para esta resposta:")
    for category in ("CPU", "Placa-Mae", "RAM", "GPU", "Armazenamento", "Cooler", "Fonte"):
        items = bundle.get(category) or []
        allowed_names = [str(item.get("name")).strip() for item in items if item.get("name")]
        if allowed_names:
            lines.append(f"- {category}: " + ", ".join(allowed_names))
        else:
            lines.append(f"- {category}: Nao disponivel")

    for category in ("CPU", "Placa-Mae", "RAM", "GPU", "Armazenamento", "Cooler", "Fonte"):
        lines.append("")
        lines.append(f"{category}:")
        items = bundle.get(category) or []
        if not items:
            lines.append("- Nao disponivel")
            continue

        for index, item in enumerate(items):
            parts = []
            name = item.get("name")
            vendor = item.get("vendor")
            price = item.get("price")
            fixed_brl_offer = (
                _amazon_offer_for_catalog_item(item, category)
                if market == "BR" and category == "Fonte"
                else None
            )

            prefix = "Opcao principal recomendada: " if index == 0 else "Alternativa: "
            header = prefix + (name or "Item sem nome")
            if vendor and category != "GPU" and vendor.lower() not in (name or "").lower():
                header += f" ({vendor})"
            if fixed_brl_offer and fixed_brl_offer.get("price_brl") is not None:
                header += (
                    f" - preco fixo {format_currency(fixed_brl_offer['price_brl'], 'BRL')}"
                    f" - link de compra {fixed_brl_offer['url']}"
                )
            elif _has_price(item):
                if market == "US":
                    header += f" - {format_currency(price, 'USD')}"
                else:
                    header += f" - referencia USD {format_currency(price, 'USD')} - estimativa BR {format_currency(usd_to_brl_retail(price), 'BRL')}"
            elif price is not None:
                header += " - preco indisponivel"

            if category == "CPU":
                if item.get("socket"):
                    parts.append(f"socket {item['socket']}")
                if item.get("graphics"):
                    parts.append(f"video integrado {item['graphics']}")
                else:
                    parts.append("sem video integrado")
                if item.get("power_watts") is not None:
                    parts.append(f"consumo estimado de {item['power_watts']}W")
                if item.get("score") is not None:
                    parts.append("desempenho relativo alto no catalogo" if item["score"] >= 400 else "desempenho intermediario no catalogo")
            elif category == "Placa-Mae":
                if item.get("socket"):
                    parts.append(f"socket {item['socket']}")
                if item.get("chipset"):
                    parts.append(f"chipset {item['chipset']}")
            elif category == "RAM":
                if item.get("capacity_gb") is not None:
                    parts.append(f"{item['capacity_gb']}GB")
                if item.get("module_count") is not None and item.get("module_capacity_gb") is not None:
                    parts.append(f"{item['module_count']}x{item['module_capacity_gb']}GB")
                if item.get("ram_type"):
                    parts.append(item["ram_type"])
                if item.get("ram_speed_mhz") is not None:
                    parts.append(f"{item['ram_speed_mhz']}MHz")
            elif category == "GPU":
                if item.get("power_watts") is not None:
                    parts.append(f"consumo estimado de {item['power_watts']}W")
            elif category == "Armazenamento":
                if item.get("capacity_gb") is not None:
                    parts.append(f"{item['capacity_gb']}GB")
                if item.get("pcie_gen") is not None:
                    parts.append(f"PCIe {item['pcie_gen']}")
            elif category == "Cooler":
                if item.get("radiator_size_mm") is not None:
                    parts.append(f"radiador de {item['radiator_size_mm']}mm")
            elif category == "Fonte":
                if item.get("wattage") is not None:
                    parts.append(f"{item['wattage']}W")

            if item.get("observacao"):
                parts.append(str(item["observacao"]))

            if parts:
                lines.append(f"- {header}. Detalhes tecnicos para analise: " + ", ".join(parts) + ".")
            else:
                lines.append(f"- {header}.")

    return "\n".join(lines)
