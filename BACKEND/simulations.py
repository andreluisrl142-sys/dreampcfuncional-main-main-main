from itertools import product
import re

from budgeting import allocation_profile, allocation_ranges
from language import detect_response_language
from pricing import (
    BRAZIL_RETAIL_FACTOR,
    USD_TO_BRL_RATE,
    format_currency,
    usd_to_brl_retail,
)
from power import estimate_build_power, infer_gpu_power_watts, recommended_psu_watts
from amazon_ram_products import find_amazon_offer


RESOLUTION_DEMAND = {
    "1080p": 1.0,
    "1440p": 1.35,
    "4k": 2.5,
}

MOTHERBOARD_NVME_SUPPORT = {
    "h810": 4,
    "x570": 4,
    "a520": 3,
    "x470": 3,
    "b450": 3,
    "b550": 4,
    "b650": 5,
    "b650ex": 5,
    "x670": 5,
    "x670e": 5,
    "a620": 4,
    "x870e": 5,
    "x870": 5,
    "b850": 5,
    "z790": 5,
    "z690": 4,
    "b760": 4,
    "b660": 4,
    "h770": 4,
    "h610": 3,
    "z590": 4,
    "z490": 3,
    "b560": 4,
    "h570": 3,
    "b460": 3,
    "h410": 3,
    "h110": 3,
    "b250": 3,
    "h270": 3,
    "b360": 3,
    "z390": 3,
}

DISPLAY_CATEGORIES = ("CPU", "GPU", "RAM", "Armazenamento", "Placa-Mae", "Cooler", "Fonte")
BUILD_CATEGORIES = ("CPU", "Placa-Mae", "RAM", "GPU", "Armazenamento", "Cooler", "Fonte")


def _first_item(bundle, category):
    items = bundle.get(category) or []
    return items[0] if items else None


def _items(bundle, category):
    return bundle.get(category) or []


def _item_at(bundle, category, index):
    items = _items(bundle, category)
    if not items:
        return None
    return items[index] if index < len(items) else items[0]


def _value(item, key, default=None):
    if not item:
        return default
    value = item.get(key)
    return default if value is None else value


def _text(item, *keys):
    values = []
    for key in keys:
        value = _value(item, key, "")
        if value:
            values.append(str(value))
    return " ".join(values).lower()


def _chipset_key(motherboard):
    text = _text(motherboard, "chipset", "name")
    for chipset in sorted(MOTHERBOARD_NVME_SUPPORT, key=len, reverse=True):
        if chipset in text:
            return chipset
    return None


def _preferred_ram_types(motherboard):
    socket = str(_value(motherboard, "socket", "")).upper()
    text = _text(motherboard, "name", "chipset", "ram_type", "type")
    explicit_ram_type = str(_value(motherboard, "ram_type", "")).upper()

    if explicit_ram_type in {"DDR4", "DDR5"}:
        return {explicit_ram_type}
    if re.search(r"\bD5\b", text.upper()):
        return {"DDR5"}
    if re.search(r"\bD4\b", text.upper()):
        return {"DDR4"}
    if "DDR5" in text.upper() and "DDR4" in text.upper():
        return {"DDR4", "DDR5"}
    if "DDR5" in text.upper():
        return {"DDR5"}
    if "DDR4" in text.upper():
        return {"DDR4"}
    if socket == "AM5":
        return {"DDR5"}
    if socket == "AM4":
        return {"DDR4"}
    if socket == "LGA1700":
        return set()
    if socket == "LGA1851":
        return {"DDR5"}
    return set()


def _infer_cpu_socket(cpu):
    explicit_socket = str(_value(cpu, "socket", "")).upper()
    if explicit_socket:
        return explicit_socket

    name = _text(cpu, "name", "code")
    if "threadripper" in name:
        if any(token in name for token in ("39", "3960", "3970", "3990")):
            return "sTRX4"
        if any(token in name for token in ("19", "29", "2920", "2950", "2970", "2990")):
            return "TR4"
        return "TR4"

    if "ryzen" in name:
        if any(token in name for token in ("7500", "7600", "7700", "7800", "7900", "7950", "8400", "8500", "8600", "8700", "9600", "9700", "9800", "9900", "9950")):
            return "AM5"
        return "AM4"

    if any(token in name for token in ("i3-12", "i5-12", "i7-12", "i9-12", "i3-13", "i5-13", "i7-13", "i9-13", "i3-14", "i5-14", "i7-14", "i9-14", "i3-121", "i5-124", "i5-126", "i7-127", "i9-129", "i3-131", "i5-134", "i5-136", "i7-137", "i9-139", "i3-141", "i5-144", "i5-146", "i7-147", "i9-149")):
        return "LGA1700"
    if any(token in name for token in ("i3-10", "i5-10", "i7-10", "i9-10", "i3-11", "i5-11", "i7-11", "i9-11")):
        return "LGA1200"
    if any(token in name for token in ("i3-8", "i5-8", "i7-8", "i9-8", "i3-9", "i5-9", "i7-9", "i9-9")):
        return "LGA1151"

    return ""


def simulate_cpu_motherboard_compatibility(cpu, motherboard):
    if not cpu or not motherboard:
        return None

    cpu_socket = _infer_cpu_socket(cpu)
    motherboard_socket = str(_value(motherboard, "socket", "")).upper()
    if not cpu_socket or not motherboard_socket:
        return {
            "status": "verificar manualmente",
            "message": "Faltam dados de socket para validar CPU e placa-mae com seguranca.",
        }

    if cpu_socket == motherboard_socket:
        cpu_name = _text(cpu, "name")
        chipset = _chipset_key(motherboard)
        is_intel_i5_14th = bool(re.search(r"\b(?:intel\s+)?core\s+i5[- ]?14\d{3}[a-z]*\b", cpu_name))
        if is_intel_i5_14th and chipset == "h610":
            return {
                "status": "verificar manualmente",
                "message": (
                    "O socket LGA1700 e coerente, mas isso nao confirma a adequacao termica do VRM. "
                    "Para usar um Core i5 de 14a geracao em H610, confirme no modelo exato o suporte de BIOS, "
                    "a presenca de dissipacao no VRM, os limites de potencia e testes de temperatura sob carga. "
                    "Uma H610 nao e automaticamente inadequada, mas tambem nao deve ser aprovada apenas pelo socket."
                ),
            }
        is_ryzen_5000 = bool(re.search(r"\bryzen\s+[3579]\s+5[5-9]\d{2}(?:x3d|gt|xt|x|g)?\b", cpu_name))
        if is_ryzen_5000 and chipset == "b450":
            return {
                "status": "compativel com limitacao",
                "message": (
                    "O socket AM4 e compativel, mas placas B450 foram lancadas antes dos Ryzen 5000. "
                    "E obrigatorio confirmar a lista de CPUs e a versao minima de BIOS do modelo exato; "
                    "se a BIOS for antiga, atualize-a antes de instalar o processador, ou o PC pode nao iniciar."
                ),
            }
        if is_ryzen_5000 and chipset == "b550":
            return {
                "status": "compativel",
                "message": (
                    "Ryzen 5000 e B550 usam AM4 e formam uma plataforma adequada. "
                    "Ainda assim, confirme na lista oficial do fabricante se o modelo exato reconhece esta CPU "
                    "e qual e a versao minima de BIOS."
                ),
            }
        return {
            "status": "compativel",
            "message": f"CPU e placa-mae usam o mesmo socket ({cpu_socket}).",
        }

    return {
        "status": "nao compativel",
        "message": f"CPU usa socket {cpu_socket}, mas a placa-mae usa {motherboard_socket}. Essa combinacao nao deve ser recomendada.",
    }


def detect_resolution(user_message):
    text = (user_message or "").lower()
    if "4k" in text or "2160" in text:
        return "4k"
    if "1440" in text or "2k" in text or "qhd" in text:
        return "1440p"
    return "1080p"


def simulate_ssd_compatibility(motherboard, storage):
    if not motherboard or not storage:
        return None

    ssd_gen = _value(storage, "pcie_gen")
    if ssd_gen is None:
        return {
            "status": "verificar manualmente",
            "message": "O armazenamento selecionado nao informa geracao PCIe suficiente para simular compatibilidade.",
        }

    chipset = _chipset_key(motherboard)
    supported_gen = MOTHERBOARD_NVME_SUPPORT.get(chipset)
    if supported_gen is None:
        return {
            "status": "verificar manualmente",
            "message": "Nao ha tabela de suporte NVMe para esta placa-mae/chipset.",
        }

    ssd_gen_label = f"{float(ssd_gen):.1f}"
    supported_gen_label = f"{float(supported_gen):.1f}"
    if float(ssd_gen) <= float(supported_gen):
        return {
            "status": "compativel",
            "message": f"SSD NVMe PCIe {ssd_gen_label} opera dentro do suporte PCIe {supported_gen_label} da placa-mae.",
        }

    return {
        "status": "compativel com limitacao",
        "message": f"SSD PCIe {ssd_gen_label} funciona, mas fica limitado ao suporte PCIe {supported_gen_label} da placa-mae.",
    }


def simulate_ram_compatibility(motherboard, ram):
    if not motherboard or not ram:
        return None

    ram_type = str(_value(ram, "ram_type", "")).upper()
    supported_types = _preferred_ram_types(motherboard)
    if not ram_type or not supported_types:
        return {
            "status": "verificar manualmente",
            "message": "Faltam dados de tipo de memoria para simular compatibilidade com seguranca.",
        }

    if ram_type in supported_types:
        return {
            "status": "compativel",
            "message": f"Memoria {ram_type} e coerente com a plataforma desta placa-mae.",
        }

    return {
        "status": "nao compativel",
        "message": f"Memoria {ram_type} nao combina com a plataforma esperada ({' ou '.join(sorted(supported_types))}).",
    }


def simulate_bottleneck(cpu, gpu, resolution="1080p"):
    if not cpu or not gpu:
        return None

    cpu_score = _value(cpu, "score")
    gpu_score = _value(gpu, "score")
    if not isinstance(cpu_score, (int, float)) or not isinstance(gpu_score, (int, float)):
        return {
            "status": "verificar manualmente",
            "message": "CPU ou GPU nao possui score suficiente para calcular gargalo.",
        }

    demand = RESOLUTION_DEMAND.get(resolution, 1.0)
    gpu_effective = gpu_score / demand
    ratio = cpu_score / gpu_effective if gpu_effective else 0

    if ratio < 0.65:
        status = "possivel limitacao da CPU"
        primary = "CPU"
        message = (
            f"Em {resolution}, a CPU pode limitar altas taxas de quadros em alguns jogos. "
            "O impacto real depende do jogo; nao ha percentual confiavel sem benchmark."
        )
    elif ratio > 1.6:
        status = "limitado principalmente pela GPU"
        primary = "GPU"
        message = (
            f"Em {resolution}, a CPU tem margem para esta GPU; o desempenho tende a ser limitado primeiro pela placa de video. "
            "Nao ha indicio para atribuir um percentual fixo de gargalo."
        )
    else:
        status = "equilibrado"
        primary = "None"
        message = f"A combinacao e equilibrada para {resolution}; gargalo nao deve ser expresso como percentual fixo."

    return {
        "status": status,
        "primary": primary,
        "percent": None,
        "resolution": resolution,
        "message": message,
    }


def estimate_power_watts(cpu, gpu, motherboard=None, ram=None, storage=None, cooler=None):
    return estimate_build_power(cpu, gpu, motherboard, ram, storage, cooler)


def simulate_psu_compatibility(cpu, gpu, motherboard, ram, storage, cooler, psu):
    if not psu:
        return None

    estimated_power = estimate_power_watts(cpu, gpu, motherboard, ram, storage, cooler)
    recommended = recommended_psu_watts(estimated_power)
    if re.search(r"\brtx\s*5060\b", _text(gpu, "name", "chipset")):
        recommended = max(recommended, 550)
    psu_watts = _value(psu, "wattage")

    if not isinstance(psu_watts, (int, float)):
        return {
            "status": "verificar manualmente",
            "estimated_power_watts": estimated_power,
            "recommended_watts": recommended,
            "message": f"Consumo estimado de {estimated_power}W, mas a fonte nao informa potencia suficiente para validar.",
        }

    if psu_watts >= recommended:
        return {
            "status": "compativel",
            "estimated_power_watts": estimated_power,
            "recommended_watts": recommended,
            "message": f"Consumo estimado de {estimated_power}W; fonte de {psu_watts}W fica acima da margem recomendada de {recommended}W.",
        }

    return {
        "status": "nao recomendado",
        "estimated_power_watts": estimated_power,
        "recommended_watts": recommended,
        "message": f"Consumo estimado de {estimated_power}W pede cerca de {recommended}W com margem; fonte de {psu_watts}W pode ficar apertada.",
    }


def _price_value(item):
    value = _value(item, "price")
    return value if isinstance(value, (int, float)) and value > 0 else None


def _build_total_usd(parts):
    selected_items = [parts.get(category) for category in DISPLAY_CATEGORIES if parts.get(category)]
    prices = [_price_value(item) for item in selected_items]
    if any(price is None for price in prices):
        return None
    return round(sum(prices), 2)


def _part_name(item):
    return str(_value(item, "name", "Nao disponivel"))


def _part_market_price(category, item, currency, amazon_offer=None):
    if not item:
        return None, None
    if currency == "BRL" and amazon_offer and amazon_offer.get("price_brl") is not None:
        return float(amazon_offer["price_brl"]), "varejo_brl"
    price_usd = _price_value(item)
    if price_usd is None:
        return None, None
    if currency == "USD":
        return price_usd, "catalogo_usd"
    return float(usd_to_brl_retail(price_usd)), "estimativa_brl_fator_brasil"


def _part_price_text(value, currency, source=None):
    if value is None:
        return "Nao disponivel"
    formatted = format_currency(value, currency)
    if source == "estimativa_brl_fator_brasil":
        return f"{formatted} (estimativa de varejo BR)"
    return formatted


def _amazon_lookup_name(display_name, category, item):
    bits = [display_name]
    if category == "RAM":
        if _value(item, "capacity_gb"):
            bits.append(f"{_value(item, 'capacity_gb')} GB")
        if _value(item, "ram_type"):
            bits.append(str(_value(item, "ram_type")))
        if _value(item, "ram_speed_mhz"):
            bits.append(f"{_value(item, 'ram_speed_mhz')}MHz")
    elif category == "Armazenamento":
        capacity = _value(item, "capacity_gb")
        if capacity:
            bits.append("1 TB" if capacity == 1000 else f"{capacity} GB")
        if _value(item, "pcie_gen"):
            bits.append(f"PCIe {_value(item, 'pcie_gen')}")
    elif category == "Placa-Mae":
        chipset = _chipset_key(item)
        if chipset:
            bits.append(chipset.upper())
    return " ".join(str(bit) for bit in bits if bit)


def _amazon_offer_for_part(category, item):
    if not item:
        return None
    return find_amazon_offer(_amazon_lookup_name(_part_name(item), category, item), category)


def _amazon_known_total_brl(parts):
    total = 0
    offers = {}
    for category in DISPLAY_CATEGORIES:
        offer = _amazon_offer_for_part(category, parts.get(category))
        if offer:
            offers[category] = offer
            if offer.get("price_brl") is not None:
                total += offer["price_brl"]
    return total or None, offers


def _estimate_gpu_power(gpu):
    return infer_gpu_power_watts(gpu)


def _build_candidate(catalog_bundle, index):
    return {
        "CPU": _item_at(catalog_bundle, "CPU", index),
        "Placa-Mae": _item_at(catalog_bundle, "Placa-Mae", index),
        "RAM": _item_at(catalog_bundle, "RAM", index),
        "GPU": _item_at(catalog_bundle, "GPU", index),
        "Armazenamento": _item_at(catalog_bundle, "Armazenamento", index),
        "Cooler": _item_at(catalog_bundle, "Cooler", index),
        "Fonte": _item_at(catalog_bundle, "Fonte", index),
    }


def _build_candidate_from_items(catalog_bundle, selected_items):
    return {category: selected_items.get(category) for category in BUILD_CATEGORIES}


def _safe_part_details(item):
    if not item:
        return {}
    allowed_keys = (
        "name",
        "socket",
        "ram_type",
        "ram_speed_mhz",
        "capacity_gb",
        "module_count",
        "module_capacity_gb",
        "pcie_gen",
        "memory",
        "wattage",
        "graphics",
    )
    return {
        key: item[key]
        for key in allowed_keys
        if item.get(key) is not None
    }


def _candidate_pool(catalog_bundle, category):
    items = _items(catalog_bundle, category)
    return items if items else [None]


def _simulate_build(parts, resolution):
    cpu = parts.get("CPU")
    motherboard = parts.get("Placa-Mae")
    ram = parts.get("RAM")
    storage = parts.get("Armazenamento")
    gpu = parts.get("GPU")
    cooler = parts.get("Cooler")
    psu = parts.get("Fonte")

    return {
        "cpu_motherboard": simulate_cpu_motherboard_compatibility(cpu, motherboard),
        "ram": simulate_ram_compatibility(motherboard, ram),
        "ssd": simulate_ssd_compatibility(motherboard, storage),
        "psu": simulate_psu_compatibility(cpu, gpu, motherboard, ram, storage, cooler, psu),
        "bottleneck": simulate_bottleneck(cpu, gpu, resolution),
    }


def _build_status(simulations):
    bad_statuses = {"nao compativel", "nao recomendado"}
    warning_statuses = {"compativel com limitacao", "gargalo relevante", "verificar manualmente"}
    statuses = {result.get("status") for result in simulations.values() if result}
    if statuses & bad_statuses:
        return "nao recomendado"
    if statuses & warning_statuses:
        return "com ressalvas"
    return "recomendado"


def _build_quality_score(parts, simulations):
    weights = {
        "GPU": 4.0,
        "CPU": 2.0,
        "RAM": 0.5,
        "Armazenamento": 0.25,
        "Placa-Mae": 0.2,
        "Fonte": 0.15,
    }
    score = 0.0
    for category, weight in weights.items():
        item_score = _value(parts.get(category), "score", 0)
        if isinstance(item_score, (int, float)):
            score += item_score * weight

    gpu_memory = _value(parts.get("GPU"), "memory", 0)
    if isinstance(gpu_memory, (int, float)):
        score += gpu_memory * 12

    if not parts.get("GPU"):
        integrated = str(_value(parts.get("CPU"), "graphics", "")).lower()
        if "arc" in integrated or "intel xe" in integrated or "radeon 780m" in integrated or "radeon 760m" in integrated:
            score += 3000
        elif "radeon" in integrated or "vega" in integrated:
            score += 2000
        elif integrated:
            score += 1000

    statuses = {result.get("status") for result in simulations.values() if result}
    if statuses & {"nao compativel", "nao recomendado"}:
        score -= 100000
    if statuses & {"compativel com limitacao", "verificar manualmente"}:
        score -= 250
    return score


def _candidate_builds(catalog_bundle, resolution, currency="BRL"):
    seen_signatures = set()
    pools = [_candidate_pool(catalog_bundle, category) for category in BUILD_CATEGORIES]
    requested_ram_capacity = (catalog_bundle.get("_meta") or {}).get("requested_ram_capacity")
    if requested_ram_capacity:
        ram_index = BUILD_CATEGORIES.index("RAM")
        requested_ram_pool = [
            item for item in pools[ram_index]
            if _value(item, "capacity_gb") == requested_ram_capacity
        ]
        if requested_ram_pool:
            pools[ram_index] = requested_ram_pool

    for combination in product(*pools):
        selected_items = dict(zip(BUILD_CATEGORIES, combination))
        parts = _build_candidate_from_items(catalog_bundle, selected_items)
        signature = tuple(_part_name(parts.get(category)) for category in DISPLAY_CATEGORIES)
        if signature in seen_signatures:
            continue
        seen_signatures.add(signature)

        build_simulations = _simulate_build(parts, resolution)
        total_usd = _build_total_usd(parts)
        amazon_known_total_brl, amazon_offers = _amazon_known_total_brl(parts)
        effective_prices = {}
        price_sources = {}
        for category in DISPLAY_CATEGORIES:
            item = parts.get(category)
            if not item:
                continue
            value, source = _part_market_price(
                category,
                item,
                currency,
                amazon_offers.get(category),
            )
            effective_prices[category] = value
            price_sources[category] = source
        priced_values = list(effective_prices.values())
        total = round(sum(priced_values), 2) if priced_values and all(value is not None for value in priced_values) else None
        yield {
            "label": "Build 1",
            "status": _build_status(build_simulations),
            "parts": {category: _part_name(item) for category, item in parts.items()},
            "part_details": {category: _safe_part_details(item) for category, item in parts.items()},
            "prices": {
                category: _part_price_text(effective_prices.get(category), currency, price_sources.get(category))
                for category in parts
            },
            "effective_prices": effective_prices,
            "price_sources": price_sources,
            "amazon_known_total_brl": amazon_known_total_brl,
            "amazon_offers": amazon_offers,
            "total_usd": total_usd,
            "total_brl": total if currency == "BRL" else None,
            "total": total,
            "currency": currency,
            "simulations": build_simulations,
            "_raw_parts": parts,
        }


def _budget_adjusted_quality(build, budget_amount, user_message, currency="BRL", profile="standard"):
    score = build["_quality_score"]
    raw_parts = build.get("_raw_parts") or {}
    normalized_message = (user_message or "").lower()

    if budget_amount and _is_gaming_build_request(user_message):
        total = build.get("total")
        if total is not None and total > budget_amount:
            score -= (total - budget_amount) * (5 if currency == "BRL" else 25)

        for category, (minimum, maximum) in allocation_ranges(profile).items():
            price = (build.get("effective_prices") or {}).get(category)
            if price is None:
                continue
            ratio = price / budget_amount
            if ratio < minimum:
                score -= (minimum - ratio) * 40000
            elif ratio > maximum:
                score -= (ratio - maximum) * 40000
            else:
                score += 250

    budget_brl_equivalent = budget_amount if currency == "BRL" else budget_amount * float(USD_TO_BRL_RATE) if budget_amount else None
    if budget_brl_equivalent and budget_brl_equivalent <= 5000:
        requested_large_ram = bool(re.search(r"\b(32|64|96|128)\s*gb\b", normalized_message))
        ram_capacity = _value(raw_parts.get("RAM"), "capacity_gb", 0)
        if not requested_large_ram and isinstance(ram_capacity, (int, float)) and ram_capacity > 16:
            score -= 220 + (ram_capacity - 16) * 6

        gpu = raw_parts.get("GPU") or {}
        gpu_name = _text(gpu, "name", "chipset")
        requested_xt = "7600 xt" in normalized_message
        requested_amd = "radeon" in normalized_message or re.search(r"\brx\s*\d", normalized_message)
        if not requested_xt and not requested_amd and "7600 xt" in gpu_name:
            score -= 300
        if not requested_amd and "rx 7600" in gpu_name and "7600 xt" not in gpu_name:
            score += 120
        if not requested_amd and "rx 6600" in gpu_name:
            score += 80

    return score


def _has_critical_prices(build):
    raw_parts = build.get("_raw_parts") or {}
    return all(_price_value(raw_parts.get(category)) is not None for category in ("CPU", "GPU"))


def validate_build_candidate(build, policy):
    """Valida um candidato antes que ele participe do ranking por qualidade."""
    raw_parts = build.get("_raw_parts") or {}
    simulations = build.get("simulations") or {}
    user_message = policy.get("user_message") or ""
    budget_amount = policy.get("budget_amount", policy.get("budget_brl"))
    budget_currency = policy.get("budget_currency") or "BRL"
    profile = policy.get("allocation_profile") or "standard"
    required_price_categories = policy.get("required_price_categories")
    if required_price_categories is None:
        required_price_categories = DISPLAY_CATEGORIES
    categories_with_priced_options = set(policy.get("categories_with_priced_options") or ())
    integrated_graphics_only = bool(policy.get("integrated_graphics_only"))
    errors = []
    warnings = []

    for category in required_price_categories:
        item = raw_parts.get(category)
        if item and _price_value(item) is None:
            if category in categories_with_priced_options:
                errors.append(f"{category} sem preco valido apesar de existir alternativa precificada.")
            else:
                warnings.append(f"{category} sem preco valido; e a unica opcao tecnicamente compativel disponivel.")

    for result in simulations.values():
        if not result:
            continue
        if result.get("status") in {"nao compativel", "nao recomendado"}:
            errors.append(result.get("message") or "Os componentes nao sao compativeis.")
        elif result.get("status") in {"compativel com limitacao", "verificar manualmente", "gargalo relevante"}:
            warnings.append(result.get("message") or "A configuracao exige verificacao adicional.")

    if _is_gaming_build_request(user_message):
        ram_capacity = _value(raw_parts.get("RAM"), "capacity_gb", 0)
        if isinstance(ram_capacity, (int, float)) and ram_capacity > 32:
            errors.append("A memoria RAM excede o limite de 32 GB para um PC gamer padrao.")

        normalized = user_message.lower()
        gpu_text = _text(raw_parts.get("GPU"), "name", "chipset")
        if not integrated_graphics_only and re.search(r"\b(?:nvidia|geforce|rtx|gtx)\b", normalized) and not re.search(r"\b(?:nvidia|geforce|rtx|gtx)\b", gpu_text):
            errors.append("A placa de video nao atende ao pedido explicito por NVIDIA/RTX.")
        requests_amd_gpu = bool(
            re.search(r"\b(?:radeon|rx\s*\d)\b", normalized)
            or re.search(r"\b(?:gpu|placa\s+de\s+video)\b.{0,20}\bamd\b|\bamd\b.{0,20}\b(?:gpu|placa\s+de\s+video)\b", normalized)
        )
        if not integrated_graphics_only and requests_amd_gpu and not re.search(r"\b(?:amd|radeon|rx\s*\d)\b", gpu_text):
            errors.append("A placa de video nao atende ao pedido explicito por AMD/Radeon.")

        wants_integrated = bool(
            re.search(r"\b(?:video|grafico)s?\s+integrad[oa]s?\b", normalized)
            or re.search(r"\bprocessador\b.{0,40}\b(?:com|tenha|possua)\b.{0,20}\b(?:gpu|placa\s+de\s+video|graficos?)\b", normalized)
        )
        if wants_integrated and not str(_value(raw_parts.get("CPU"), "graphics", "")).strip():
            errors.append("O processador nao possui video integrado, apesar desse recurso ter sido solicitado.")

    budget_rules_status = "applied" if budget_amount is not None and not integrated_graphics_only else "not_applicable"
    budget_rules_reason = "integrated_graphics" if integrated_graphics_only else "missing_budget" if budget_amount is None else None
    budget_allocation = {}
    if budget_amount is not None and not integrated_graphics_only and _is_gaming_build_request(user_message):
        ratio_inputs = {}
        effective_prices = build.get("effective_prices") or {}
        for category in allocation_ranges(profile):
            price = effective_prices.get(category)
            if price is None:
                offer = _amazon_offer_for_part(category, raw_parts.get(category)) if budget_currency == "BRL" else None
                price, _ = _part_market_price(category, raw_parts.get(category), budget_currency, offer)
            if price is not None:
                ratio_inputs[category] = price / budget_amount

        if "CPU" not in ratio_inputs or "GPU" not in ratio_inputs:
            errors.append("CPU e GPU precisam ter preco para validar a distribuicao do orcamento.")
        labels = {
            "CPU": "processador",
            "GPU": "placa de video",
            "Placa-Mae": "placa-mae",
            "RAM": "memoria RAM",
            "Armazenamento": "SSD",
            "Fonte": "fonte",
            "Cooler": "gabinete/cooler",
        }
        for category, (minimum, maximum) in allocation_ranges(profile).items():
            ratio = ratio_inputs.get(category)
            if ratio is None:
                continue
            status = "ideal" if minimum <= ratio <= maximum else "fora_da_faixa"
            budget_allocation[category] = {
                "ratio": round(ratio, 4),
                "minimum": minimum,
                "maximum": maximum,
                "status": status,
            }
            if status != "ideal":
                warnings.append(
                    f"A faixa de {labels[category]} ficou em {ratio * 100:.1f}% do orcamento; "
                    f"o alvo e de {minimum * 100:.0f}% a {maximum * 100:.0f}%."
                )

        gpu_ratio = ratio_inputs.get("GPU")
        if gpu_ratio is not None and gpu_ratio > 0.55:
            errors.append(
                f"A placa de video consome {gpu_ratio * 100:.1f}% do orcamento e ultrapassa o limite rigido de 55%."
            )
        cpu_ratio = ratio_inputs.get("CPU")
        cpu_minimum, cpu_maximum = allocation_ranges(profile)["CPU"]
        if cpu_ratio is not None and not cpu_minimum - 0.05 <= cpu_ratio <= cpu_maximum + 0.05:
            errors.append(
                f"O processador consome {cpu_ratio * 100:.1f}% do orcamento e deixa a plataforma desequilibrada."
            )
        motherboard_ratio = ratio_inputs.get("Placa-Mae")
        if motherboard_ratio is not None and motherboard_ratio < 0.08:
            errors.append(
                f"A placa-mae recebe apenas {motherboard_ratio * 100:.1f}% do orcamento; o minimo rigido e 8%."
            )
        psu_ratio = ratio_inputs.get("Fonte")
        if psu_ratio is not None and psu_ratio < 0.04:
            errors.append(
                f"A fonte recebe apenas {psu_ratio * 100:.1f}% do orcamento; o minimo rigido e 4%."
            )

    return {
        "eligible": not errors,
        "errors": errors,
        "warnings": warnings,
        "budget_rules_status": budget_rules_status,
        "budget_rules_reason": budget_rules_reason,
        "budget_allocation": budget_allocation,
        "allocation_profile": profile,
    }


def _is_gaming_build_request(user_message):
    return bool(re.search(r"\b(gamer|jogos?|gaming|fps|1080p|1440p|4k|monte|monto|montar|montagem|build|biuld)\b", (user_message or "").lower()))


def _is_recent_cpu(cpu):
    name = _text(cpu, "name")
    return bool(
        re.search(r"\b(?:i[3579]-)?1[34]\d{3}[a-z]*\b", name)
        or re.search(r"\bryzen\s+[3579]\s+(?:7|9)\d{3}[a-z]*\b", name)
    )


def _is_modern_nvidia_gpu(gpu):
    return bool(re.search(r"\b(?:geforce\s+)?rtx\s+[45]\d{3}(?:\s*ti|\s*super)?\b", _text(gpu, "name", "chipset")))


def _gaming_build_rule_errors(build, budget_brl, user_message):
    return validate_build_candidate(build, {
        "budget_amount": budget_brl,
        "budget_currency": "BRL",
        "user_message": user_message,
        "required_price_categories": (),
    })["errors"]


def _select_best_build(
    catalog_bundle,
    resolution,
    budget_amount,
    user_message="",
    budget_currency="BRL",
    profile="standard",
):
    candidates = list(_candidate_builds(catalog_bundle, resolution, budget_currency))
    if not candidates:
        parts = _build_candidate(catalog_bundle, 0)
        build_simulations = _simulate_build(parts, resolution)
        total_usd = _build_total_usd(parts)
        total = float(usd_to_brl_retail(total_usd)) if total_usd is not None and budget_currency == "BRL" else total_usd
        return {
            "label": "Build 1",
            "status": _build_status(build_simulations),
            "parts": {category: _part_name(item) for category, item in parts.items()},
            "prices": {
                category: _part_price_text(
                    _part_market_price(category, item, budget_currency)[0],
                    budget_currency,
                    _part_market_price(category, item, budget_currency)[1],
                )
                for category, item in parts.items()
            },
            "total_usd": total_usd,
            "total_brl": total if budget_currency == "BRL" else None,
            "total": total,
            "currency": budget_currency,
            "simulations": build_simulations,
        }

    categories_with_priced_options = {
        category for category in DISPLAY_CATEGORIES
        if any(_price_value(item) is not None for item in _items(catalog_bundle, category))
    }
    policy = {
        "budget_amount": budget_amount,
        "budget_currency": budget_currency,
        "allocation_profile": profile,
        "user_message": user_message,
        "required_price_categories": DISPLAY_CATEGORIES,
        "categories_with_priced_options": categories_with_priced_options,
        "integrated_graphics_only": bool((catalog_bundle.get("_meta") or {}).get("integrated_graphics_only")),
    }
    for build in candidates:
        validation = validate_build_candidate(build, policy)
        build["validation"] = validation
        build["rule_errors"] = validation["errors"]
        build["warnings"] = validation["warnings"]
        build["budget_rules_status"] = validation["budget_rules_status"]
        build["budget_rules_reason"] = validation["budget_rules_reason"]
        build["budget_allocation"] = validation["budget_allocation"]
        build["allocation_profile"] = validation["allocation_profile"]
        cpu = build.get("_raw_parts", {}).get("CPU") or {}
        if policy["integrated_graphics_only"]:
            build["integrated_graphics"] = cpu.get("graphics")
    compliant = [build for build in candidates if build["validation"]["eligible"]]
    if not compliant:
        rejected = min(candidates, key=lambda build: len(build["rule_errors"]))
        rejected["status"] = "recusada pelas regras de montagem"
        return rejected
    candidates = compliant
    for build in candidates:
        build["_quality_score"] = _build_quality_score(build["_raw_parts"], build["simulations"])
    usable = [build for build in candidates if build["status"] != "nao recomendado"]
    if not usable:
        rejected = max(candidates, key=lambda build: build["_quality_score"])
        rejected["status"] = "recusada por incompatibilidade"
        rejected.setdefault("rule_errors", []).append("Os componentes disponiveis nao formam uma configuracao compativel.")
        return rejected
    pool = usable

    if budget_amount:
        priced = [build for build in pool if build.get("total") is not None]
        within_budget = [build for build in priced if build["total"] <= budget_amount]
        if within_budget:
            return max(
                within_budget,
                key=lambda build: (
                    build["status"] == "recomendado",
                    _budget_adjusted_quality(build, budget_amount, user_message, budget_currency, profile),
                ),
            )

        if priced:
            closest = min(
                priced,
                key=lambda build: (
                    build["total"] - budget_amount,
                    -(build["status"] == "recomendado"),
                    -build["_quality_score"],
                ),
            )
            closest["status"] = "acima do orcamento"
            closest["budget_excess"] = round(closest["total"] - budget_amount, 2)
            if budget_currency == "BRL":
                closest["budget_excess_brl"] = closest["budget_excess"]
            else:
                closest["budget_excess_usd"] = closest["budget_excess"]
            return closest

    return max(
        pool,
        key=lambda build: (
            build["status"] == "recomendado",
            _budget_adjusted_quality(build, budget_amount, user_message, budget_currency, profile),
        ),
    )


def build_simulation_report(user_message, catalog_bundle, include_build=True):
    response_language = detect_response_language(user_message)
    if not include_build:
        return {"simulations": {}, "build_options": [], "context": "", "response_language": response_language}

    resolution = detect_resolution(user_message)
    meta = catalog_bundle.get("_meta") or {}
    budget_amount = meta.get("budget")
    if budget_amount is None:
        budget_amount = meta.get("budget_usd") if meta.get("budget_currency") == "USD" else meta.get("budget_brl")
    budget_currency = meta.get("budget_currency") or "BRL"
    profile = meta.get("allocation_profile") or allocation_profile(meta.get("tier"), user_message)

    selected_build = _select_best_build(
        catalog_bundle,
        resolution,
        budget_amount,
        user_message,
        budget_currency,
        profile,
    )
    selected_build["label"] = "Build 1"
    selected_build["budget"] = budget_amount
    selected_build["currency"] = budget_currency
    selected_build["market"] = meta.get("market") or ("US" if budget_currency == "USD" else "BR")
    selected_build["response_language"] = response_language
    if budget_currency == "BRL":
        selected_build["brazil_retail_factor"] = float(BRAZIL_RETAIL_FACTOR)
    if "part_details" not in selected_build and selected_build.get("_raw_parts"):
        selected_build["part_details"] = {
            category: _safe_part_details(item)
            for category, item in selected_build["_raw_parts"].items()
        }
    selected_build.pop("_quality_score", None)
    selected_build.pop("_raw_parts", None)
    selected_build.pop("validation", None)
    build_options = [selected_build]
    simulations = selected_build["simulations"]

    lines = [
        "Resultado das simulacoes internas do DreamPC.",
        "Use estes resultados como prioridade ao responder sobre compatibilidade, gargalo e equilibrio.",
        "Para pedidos de montagem, responda somente com a build calculada abaixo. Nao invente outras builds.",
        "Nao diga que executou codigo interno; explique o resultado naturalmente.",
    ]

    labels = {
        "cpu_motherboard": "Compatibilidade CPU/placa-mae",
        "ram": "Compatibilidade de RAM",
        "ssd": "Compatibilidade de SSD",
        "psu": "Fonte e consumo",
        "bottleneck": "Gargalo CPU/GPU",
    }

    has_result = False
    for key, result in simulations.items():
        if not result:
            continue
        has_result = True
        lines.append(f"- {labels[key]}: {result['status']}. {result['message']}")

    if build_options and include_build:
        has_result = True
        lines.append("")
        lines.append("Build calculada para a resposta:")
        for build in build_options[:1]:
            lines.append(f"{build['label']} ({build['status']}):")
            for category in ("CPU", "GPU", "RAM", "Armazenamento", "Placa-Mae", "Cooler", "Fonte"):
                output_name = "Placa de video" if category == "GPU" else "SSD" if category == "Armazenamento" else category
                lines.append(f"- {output_name}: {build['parts'].get(category, 'Nao disponivel')} | Preco: {build['prices'].get(category, 'Nao disponivel')}")
            if build.get("total") is not None:
                lines.append(f"- Total no mercado selecionado: {format_currency(build['total'], budget_currency)}")
                if budget_currency == "BRL":
                    lines.append(
                        f"- Precificacao BRL: ofertas locais quando disponiveis; demais itens estimados com "
                        f"US$ 1 = R$ {str(USD_TO_BRL_RATE).replace('.', ',')} e fator Brasil de "
                        f"{str(BRAZIL_RETAIL_FACTOR).replace('.', ',')}x."
                    )
            else:
                lines.append("- Total: Nao disponivel porque uma ou mais pecas nao possuem preco.")
            if build.get("budget_excess") is not None:
                lines.append(
                    f"- Orcamento: a build excede o limite informado em {format_currency(build['budget_excess'], budget_currency)}. "
                    "Apresente-a apenas como configuracao mais proxima, nao como build dentro do orcamento."
                )
            if build.get("budget_allocation"):
                lines.append(f"- Perfil de distribuicao: {build.get('allocation_profile', profile)}.")
            for key, result in build["simulations"].items():
                if result:
                    lines.append(f"- {labels[key]}: {result['status']}. {result['message']}")

    return {
        "simulations": simulations,
        "build_options": build_options,
        "context": "\n".join(lines) if has_result else "",
        "response_language": response_language,
    }
