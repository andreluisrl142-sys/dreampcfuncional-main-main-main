import json
import os
import queue
import re
import threading
import time
from urllib import error, request as urllib_request

from dotenv import load_dotenv
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from connection import get_catalog_bundle, rebuild_local_catalog, search_catalog, summarize_bundle, summarize_results
from pricing import format_currency
from language import detect_response_language
from newegg_api import (
    NeweggApiError,
    get_newegg_config_status,
    is_newegg_configured,
    search_newegg_products,
)
from pichau_api import (
    PichauApiError,
    get_pichau_config_status,
    search_pichau_products,
)
from amazon_ram_products import (
    AMAZON_PRODUCTS_BY_CATEGORY,
    AMAZON_RAM_PRODUCTS,
    amazon_ram_context,
    find_amazon_offer,
    format_brl_from_number,
)
from simulations import build_simulation_report, simulate_cpu_motherboard_compatibility
from rag import knowledge_base, summarize_context as summarize_rag_context
from conversation_memory import (
    bundle_from_memory,
    classify_message_intent,
    conversation_memory,
    is_catalog_expansion_request,
    summarize_memory,
)
from intel_ark import fetch_intel_specifications, summarize_intel_context
from amd_specs import fetch_amd_specifications, summarize_amd_context

app = Flask(__name__)
CORS(app)

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), ".env"))

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND_DIR = os.path.join(BASE_DIR, "FRONT_END")


def get_int_env(names, default, minimum=1, maximum=32768):
    for name in names:
        raw_value = (os.getenv(name) or "").strip()
        if not raw_value:
            continue
        try:
            value = int(raw_value)
        except ValueError:
            continue
        return max(minimum, min(value, maximum))
    return max(minimum, min(int(default), maximum))


def get_float_env(names, default, minimum=0.1, maximum=10.0):
    for name in names:
        raw_value = (os.getenv(name) or "").strip()
        if not raw_value:
            continue
        try:
            value = float(raw_value)
        except ValueError:
            continue
        return max(minimum, min(value, maximum))
    return max(minimum, min(float(default), maximum))


@app.route("/", methods=["GET"])
def index():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/api", methods=["GET"])
def api_index():
    return jsonify({
        "success": True,
        "message": "Backend do DreamPC Chatbot esta online.",
        "chat_endpoint": "/chat",
    })


@app.route("/<path:filename>", methods=["GET"])
def frontend_file(filename):
    safe_path = os.path.abspath(os.path.join(FRONTEND_DIR, filename))
    if not safe_path.startswith(os.path.abspath(FRONTEND_DIR) + os.sep):
        return jsonify({"success": False, "error": "Arquivo invalido."}), 400
    if os.path.isfile(safe_path):
        return send_from_directory(FRONTEND_DIR, filename)
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"success": True, "status": "online"})


@app.route("/config/status", methods=["GET"])
def config_status():
    return jsonify({
        "success": True,
        **get_env_config_summary(),
    })


def get_model_settings():
    dotenv_path = os.path.join(os.path.dirname(__file__), ".env")
    load_dotenv(dotenv_path=dotenv_path, override=True)

    default_provider = "openrouter" if os.getenv("OPENROUTER_API_KEY") else "groq"
    provider = (os.getenv("LLM_PROVIDER") or default_provider).strip().lower()
    # urlopen's socket timeout is not a reliable wall-clock deadline. Keep it
    # below the response budget and enforce the real deadline separately.
    timeout_seconds = get_float_env(("LLM_TIMEOUT_SECONDS",), 14.0, minimum=1.0, maximum=14.0)
    response_deadline_seconds = get_float_env(
        ("RESPONSE_DEADLINE_SECONDS",),
        15.0,
        minimum=3.0,
        maximum=15.0,
    )
    if provider == "openrouter":
        max_tokens = get_int_env(("OPENROUTER_MAX_TOKENS", "LLM_MAX_TOKENS"), 8192, minimum=512)
        return {
            "provider": provider,
            "api_key": (os.getenv("OPENROUTER_API_KEY") or "").strip().strip('"').strip("'"),
            "model": (os.getenv("OPENROUTER_MODEL") or "deepseek/deepseek-v4-flash-0731").strip(),
            "url": "https://openrouter.ai/api/v1/chat/completions",
            "timeout_seconds": timeout_seconds,
            "response_deadline_seconds": response_deadline_seconds,
            "max_tokens": max_tokens,
            "retry_max_tokens": get_int_env(
                ("OPENROUTER_RETRY_MAX_TOKENS", "LLM_RETRY_MAX_TOKENS"),
                max(max_tokens * 2, 16384),
                minimum=max_tokens,
            ),
            "reasoning_enabled": (os.getenv("OPENROUTER_REASONING") or "false").strip().lower() in {"1", "true", "yes", "sim"},
        }

    groq_api_key = (os.getenv("GROQ_API_KEY") or "").strip().strip('"').strip("'")
    model_name = (os.getenv("GROQ_MODEL") or "openai/gpt-oss-20b").strip()
    max_tokens = get_int_env(("GROQ_MAX_TOKENS", "LLM_MAX_TOKENS"), 2048, minimum=512)
    return {
        "provider": "groq",
        "api_key": groq_api_key,
        "model": model_name,
        "url": "https://api.groq.com/openai/v1/chat/completions",
        "timeout_seconds": timeout_seconds,
        "response_deadline_seconds": response_deadline_seconds,
        "max_tokens": max_tokens,
        "retry_max_tokens": get_int_env(
            ("GROQ_RETRY_MAX_TOKENS", "LLM_RETRY_MAX_TOKENS"),
            max(max_tokens * 2, 4096),
            minimum=max_tokens,
        ),
        "reasoning_enabled": False,
    }


def get_env_config_summary():
    settings = get_model_settings()
    return {
        "provider": settings["provider"],
        "model": settings["model"],
        "max_tokens": settings["max_tokens"],
        "retry_max_tokens": settings["retry_max_tokens"],
        "response_deadline_seconds": settings["response_deadline_seconds"],
        "has_groq_key": bool((os.getenv("GROQ_API_KEY") or "").strip()),
        "has_openrouter_key": bool((os.getenv("OPENROUTER_API_KEY") or "").strip()),
        "has_active_provider_key": bool(settings["api_key"]),
    }


def is_likely_api_key(provider, api_key):
    expected_prefix = "sk-or-" if provider == "openrouter" else "gsk_"
    return api_key.startswith(expected_prefix)


def request_model_completion(payload, settings, timeout_seconds=None):
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {settings['api_key']}",
        "Accept": "application/json",
        "User-Agent": "DreamPC/1.0",
    }
    if settings["provider"] == "openrouter":
        headers["X-OpenRouter-Title"] = "DreamPC"

    req = urllib_request.Request(
        settings["url"],
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )

    try:
        timeout = timeout_seconds if timeout_seconds is not None else settings.get("timeout_seconds", 14)
        with urllib_request.urlopen(req, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except error.HTTPError as exc:
        error_body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"{settings['provider']} HTTP {exc.code}: {error_body}") from exc
    except error.URLError as exc:
        raise RuntimeError(f"Falha ao conectar com a API {settings['provider']}: {exc.reason}") from exc


def request_model_completion_with_deadline(payload, settings, timeout_seconds):
    """Run the provider request behind a true wall-clock deadline.

    urllib's timeout applies to individual socket operations and a slow provider
    can otherwise keep the Flask request alive much longer than expected.
    """
    result_queue = queue.Queue(maxsize=1)

    def worker():
        try:
            result_queue.put((True, request_model_completion(payload, settings, timeout_seconds)))
        except Exception as exc:
            result_queue.put((False, exc))

    threading.Thread(target=worker, daemon=True, name="dream-pc-llm").start()
    try:
        succeeded, value = result_queue.get(timeout=max(0.1, float(timeout_seconds)))
    except queue.Empty as exc:
        raise TimeoutError("O provedor de IA excedeu o limite de tempo da resposta.") from exc
    if not succeeded:
        raise value
    return value


def response_max_tokens(settings, response_mode):
    default = 500 if response_mode == "technical_question" else 700
    configured = get_int_env(
        ("FAST_RESPONSE_MAX_TOKENS",),
        default,
        minimum=128,
        maximum=1200,
    )
    return min(int(settings.get("max_tokens") or configured), configured)


def extract_model_answer(response_data):
    choices = response_data.get("choices") or []
    if not choices:
        raise RuntimeError("O provedor retornou uma resposta sem alternativas.")

    choice = choices[0]
    message = (choice.get("message", {}) or {})
    content = message.get("content")
    if isinstance(content, list):
        content = "\n".join(
            str(part.get("text") or part.get("content") or "")
            for part in content
            if isinstance(part, dict)
        )
    answer = str(content or "").strip()
    return answer, choice.get("finish_reason")


def clean_model_answer(answer):
    """Remove Markdown que o frontend de texto puro exibiria literalmente."""
    cleaned = str(answer or "").replace("**", "")
    cleaned = re.sub(r"\\\s*$", "", cleaned, flags=re.MULTILINE)
    cleaned = re.sub(r"(?m)^#{1,6}\s*", "", cleaned)
    cleaned = re.sub(
        r"(?i)(?:n[aã]o|nao) (?:est[aá]|esta|dispon[ií]vel|disponivel) no cat[aá]logo",
        "informacao indisponivel",
        cleaned,
    )
    cleaned = re.sub(r"(?i)pre[cç]o no cat[aá]logo", "Preco disponivel", cleaned)
    cleaned = re.sub(r"(?i)cat[aá]logo local", "dados disponiveis", cleaned)
    return cleaned.strip()


ENGLISH_STATUSES = {
    "compativel": "compatible",
    "nao compativel": "incompatible",
    "verificar manualmente": "manual verification required",
    "compativel com limitacao": "compatible with limitations",
    "nao recomendado": "not recommended",
    "possivel limitacao da CPU": "possible CPU limitation",
    "limitado principalmente pela GPU": "primarily GPU-limited",
    "equilibrado": "balanced",
}


def english_simulation_message(message):
    message = str(message or "")
    static_messages = {
        "Faltam dados de socket para validar CPU e placa-mae com seguranca.":
            "Socket data is missing, so CPU and motherboard compatibility must be checked manually.",
        "O armazenamento selecionado nao informa geracao PCIe suficiente para simular compatibilidade.":
            "The selected storage does not provide enough PCIe-generation data for a safe compatibility check.",
        "Nao ha tabela de suporte NVMe para esta placa-mae/chipset.":
            "NVMe support data is unavailable for this motherboard/chipset.",
        "Faltam dados de tipo de memoria para simular compatibilidade com seguranca.":
            "Memory-type data is missing, so RAM compatibility must be checked manually.",
        "CPU ou GPU nao possui score suficiente para calcular gargalo.":
            "There is not enough CPU or GPU performance data to estimate the bottleneck.",
    }
    if message in static_messages:
        return static_messages[message]

    patterns = (
        (r"CPU e placa-mae usam o mesmo socket \(([^)]+)\)\.",
         lambda match: f"The CPU and motherboard use the same socket ({match.group(1)})."),
        (r"CPU usa socket ([^,]+), mas a placa-mae usa ([^.]+)\. Essa combinacao nao deve ser recomendada\.",
         lambda match: f"The CPU uses socket {match.group(1)}, while the motherboard uses {match.group(2)}. This combination is incompatible."),
        (r"SSD NVMe PCIe ([0-9.]+)\.0 opera dentro do suporte PCIe ([0-9.]+)\.0 da placa-mae\.",
         lambda match: f"The PCIe {match.group(1)}.0 NVMe SSD operates within the motherboard's PCIe {match.group(2)}.0 support."),
        (r"SSD PCIe ([0-9.]+)\.0 funciona, mas fica limitado ao suporte PCIe ([0-9.]+)\.0 da placa-mae\.",
         lambda match: f"The PCIe {match.group(1)}.0 SSD works, but will run at the motherboard's PCIe {match.group(2)}.0 limit."),
        (r"Memoria ([A-Z0-9]+) e coerente com a plataforma desta placa-mae\.",
         lambda match: f"{match.group(1)} memory is compatible with this motherboard platform."),
        (r"Memoria ([A-Z0-9]+) nao combina com a plataforma esperada \(([^)]+)\)\.",
         lambda match: f"{match.group(1)} memory is incompatible with the expected platform ({match.group(2).replace(' ou ', ' or ')})."),
        (r"Em ([^,]+), a CPU pode limitar altas taxas de quadros em alguns jogos\. O impacto real depende do jogo; nao ha percentual confiavel sem benchmark\.",
         lambda match: f"At {match.group(1)}, the CPU may limit high frame rates in some games. The real impact depends on the game and requires benchmarks."),
        (r"Em ([^,]+), a CPU tem margem para esta GPU; o desempenho tende a ser limitado primeiro pela placa de video\. Nao ha indicio para atribuir um percentual fixo de gargalo\.",
         lambda match: f"At {match.group(1)}, the CPU has enough headroom and performance will generally be limited by the GPU first."),
        (r"A combinacao e equilibrada para ([^;]+); gargalo nao deve ser expresso como percentual fixo\.",
         lambda match: f"The combination is balanced for {match.group(1)}; a fixed bottleneck percentage would not be reliable."),
        (r"Consumo estimado de (\d+)W, mas a fonte nao informa potencia suficiente para validar\.",
         lambda match: f"Estimated system draw is {match.group(1)}W, but the PSU wattage is unavailable for validation."),
        (r"Consumo estimado de (\d+)W; fonte de (\d+)W fica acima da margem recomendada de (\d+)W\.",
         lambda match: f"Estimated system draw is {match.group(1)}W; the {match.group(2)}W PSU exceeds the recommended {match.group(3)}W target."),
        (r"Consumo estimado de (\d+)W pede cerca de (\d+)W com margem; fonte de (\d+)W pode ficar apertada\.",
         lambda match: f"Estimated system draw is {match.group(1)}W and calls for about {match.group(2)}W with headroom; the {match.group(3)}W PSU may be insufficient."),
    )
    for pattern, formatter in patterns:
        match = re.fullmatch(pattern, message)
        if match:
            return formatter(match)
    return message


def english_rule_error(error_message):
    translated = english_simulation_message(error_message)
    if translated != error_message:
        return translated
    replacements = {
        "A memoria RAM excede o limite de 32 GB para um PC gamer padrao.":
            "RAM exceeds the 32 GB limit for a standard gaming PC.",
        "A placa de video nao atende ao pedido explicito por NVIDIA/RTX.":
            "The graphics card does not satisfy the explicit NVIDIA/RTX request.",
        "A placa de video nao atende ao pedido explicito por AMD/Radeon.":
            "The graphics card does not satisfy the explicit AMD/Radeon request.",
        "O processador nao possui video integrado, apesar desse recurso ter sido solicitado.":
            "The processor does not include integrated graphics, although that feature was requested.",
        "CPU e GPU precisam ter preco para validar a distribuicao do orcamento.":
            "CPU and GPU prices are required to validate the budget allocation.",
    }
    if error_message in replacements:
        return replacements[error_message]
    return error_message


def build_local_fallback_answer(simulation_report):
    build_options = (simulation_report or {}).get("build_options") or []
    if not build_options:
        return ""

    build = build_options[0]
    response_language = (
        (simulation_report or {}).get("response_language")
        or build.get("response_language")
        or "pt"
    )
    is_english = response_language == "en"
    parts = build.get("parts") or {}
    prices = build.get("prices") or {}
    part_details = build.get("part_details") or build.get("_raw_parts") or {}
    simulations = build.get("simulations") or {}

    rule_errors = build.get("rule_errors") or []
    if rule_errors:
        if is_english:
            return "\n".join([
                "I could not generate the build because the available components violate the build rules:",
                *(f"- {english_rule_error(rule_error)}" for rule_error in rule_errors),
                "",
                "Choose different components or adjust the budget so I can calculate a valid configuration.",
            ])
        return "\n".join([
            "Nao gerei a build porque os componentes disponiveis nao atendem as regras de montagem:",
            *(f"- {error}" for error in rule_errors),
            "",
            "Escolha outros componentes ou ajuste o orcamento para eu calcular uma configuracao valida.",
        ])

    labels = {
        "CPU": "Processador",
        "GPU": "Placa de video",
        "RAM": "Memoria RAM",
        "Armazenamento": "SSD",
        "Placa-Mae": "Placa-mae",
        "Fonte": "Fonte",
    }

    def amazon_lookup_name(display_name, category, item):
        bits = [display_name]
        if category == "RAM":
            if item.get("capacity_gb"):
                bits.append(f"{item['capacity_gb']} GB")
            if item.get("ram_type"):
                bits.append(str(item["ram_type"]))
            if item.get("ram_speed_mhz"):
                bits.append(f"{item['ram_speed_mhz']}MHz")
        elif category == "Armazenamento":
            capacity = item.get("capacity_gb")
            if capacity:
                bits.append("1 TB" if capacity == 1000 else f"{capacity} GB")
            if item.get("pcie_gen"):
                bits.append(f"PCIe {item['pcie_gen']}")
        return " ".join(str(bit) for bit in bits if bit)

    psu = simulations.get("psu") or {}
    cpu_board = simulations.get("cpu_motherboard") or {}
    ram = simulations.get("ram") or {}
    ssd = simulations.get("ssd") or {}
    bottleneck = simulations.get("bottleneck") or {}

    simulation_rows = []
    simulation_labels = {
        "cpu_motherboard": "CPU/motherboard" if is_english else "CPU/placa-mae",
        "ram": "RAM",
        "ssd": "SSD",
        "psu": "PSU/power" if is_english else "Fonte/consumo",
        "bottleneck": "Bottleneck" if is_english else "Gargalo",
    }
    for key, result in (
        ("cpu_motherboard", cpu_board),
        ("ram", ram),
        ("ssd", ssd),
        ("psu", psu),
        ("bottleneck", bottleneck),
    ):
        if not result.get("status"):
            continue
        detail = english_simulation_message(result.get("message")) if is_english else result.get("message")
        status = ENGLISH_STATUSES.get(result["status"], result["status"]) if is_english else result["status"]
        row = f"- {simulation_labels[key]}: {status}"
        if detail:
            row += f". {detail}"
        simulation_rows.append(row)

    lines = [
        "For this budget, I would build this gaming PC:" if is_english
        else "Para esse orcamento, eu montaria essa build:",
        "",
    ]
    component_order = (
        ("CPU", "PROCESSOR" if is_english else "PROCESSADOR"),
        ("GPU", "GRAPHICS CARD" if is_english else "PLACA DE VIDEO"),
        ("RAM", "RAM"),
        ("Armazenamento", "SSD"),
        ("Placa-Mae", "MOTHERBOARD" if is_english else "PLACA MAE"),
        ("Cooler", "COOLER / CASE" if is_english else "COOLER / GABINETE"),
        ("Fonte", "POWER SUPPLY" if is_english else "FONTE"),
    )
    amazon_offers = build.get("amazon_offers") or {}

    for category, title in component_order:
        if category == "GPU" and build.get("integrated_graphics"):
            name = (
                f"Processor integrated graphics ({build['integrated_graphics']})"
                if is_english else f"Video integrado do processador ({build['integrated_graphics']})"
            )
            price = "Included with the processor" if is_english else "Incluido no processador"
        else:
            name = parts.get(category) or ("Unavailable" if is_english else "Nao disponivel")
            price = prices.get(category) or ("Unavailable" if is_english else "Nao disponivel")
        lines.append(f"{title}: {name}")

        raw_item = part_details.get(category) or {}
        if category == "RAM":
            ram_type = raw_item.get("ram_type")
            ram_speed = raw_item.get("ram_speed_mhz")
            if ram_type:
                lines.append(f"RAM type: {ram_type}" if is_english else f"Padrao da RAM: {ram_type}")
            if ram_speed is not None:
                lines.append(f"RAM speed: {ram_speed}MHz" if is_english else f"Frequencia da RAM: {ram_speed}MHz")
        elif category == "Placa-Mae":
            board_text = f"{raw_item.get('name', '')} {raw_item.get('type', '')}".upper()
            board_ram_type = raw_item.get("ram_type")
            if not board_ram_type:
                match = re.search(r"\bDDR[45]\b", board_text)
                board_ram_type = match.group(0) if match else None
            if board_ram_type:
                lines.append(
                    f"Motherboard memory type: {board_ram_type}"
                    if is_english else f"Padrao da placa-mae: {board_ram_type}"
                )

        amazon_offer = None
        if build.get("currency") != "USD":
            amazon_offer = amazon_offers.get(category) or find_amazon_offer(
                amazon_lookup_name(name, category, raw_item), category
            )
        if amazon_offer and amazon_offer.get("price_brl") is not None:
            price_label = "Current Amazon price" if is_english else "Preco real Amazon"
            lines.append(f"{price_label}: {format_brl_from_number(amazon_offer['price_brl'])}")
        elif price not in {"Nao disponivel", "Unavailable"}:
            if build.get("currency") == "USD":
                price_label = "US market price" if is_english else "Preco no mercado americano"
                lines.append(f"{price_label}: {price}")
            else:
                price_label = "Estimated Brazilian retail price" if is_english else "Preco estimado no varejo brasileiro"
                lines.append(f"{price_label}: {price}")
        if amazon_offer and amazon_offer.get("url"):
            lines.append(f"Purchase link: {amazon_offer['url']}" if is_english else f"Link de compra: {amazon_offer['url']}")
        if category == "Fonte" and name not in {"Nao disponivel", "Unavailable"}:
            lines.append(
                "PSU verification: confirm the exact model, electrical protections, connectors, certification, and warranty before buying; wattage and price alone are not enough."
                if is_english else
                "Verificacao da fonte: confirme modelo exato, protecoes eletricas, conectores, certificacao e garantia antes da compra; potencia e preco sozinhos nao bastam."
            )
        if amazon_offer and amazon_offer.get("note"):
            note = amazon_offer["note"]
            if is_english and note == "Recomendado usar dual channel 2x8 GB.":
                note = "A 2x8 GB dual-channel configuration is recommended."
            lines.append(f"Note: {note}" if is_english else f"Observacao: {note}")
        lines.append("")

    if build.get("total") is not None:
        if is_english:
            market_label = "US market" if build.get("currency") == "USD" else "Brazilian market"
            lines.append(f"Estimated total for the {market_label}: {format_currency(build['total'], build.get('currency'))}")
        else:
            market_label = "mercado americano" if build.get("currency") == "USD" else "mercado brasileiro"
            lines.append(f"Total estimado no {market_label}: {format_currency(build['total'], build.get('currency'))}")
    else:
        lines.append("Estimated total: Unavailable" if is_english else "Total aproximado: Nao disponivel")

    if build.get("budget_excess") is not None:
        excess = format_currency(build["budget_excess"], build.get("currency"))
        lines.append(f"Budget exceeded by {excess}." if is_english else f"Orcamento: excede em {excess}.")

    if simulation_rows:
        lines.extend(["", "DreamPC simulation:" if is_english else "Simulacao DreamPC:", *simulation_rows])

    return "\n".join(lines).strip()


def build_local_vrm_answer(user_message, response_language="pt"):
    """Answer chipset-only VRM questions without inventing a wattage limit."""
    normalized = str(user_message or "").lower()
    if "vrm" not in normalized or not re.search(r"\bh\s*-?\s*610\b", normalized):
        return ""

    if response_language == "en":
        return "\n\n".join([
            "There is no universal 'maximum VRM supported by H610'. H610 is the chipset; VRM capacity is defined by each exact motherboard model.",
            (
                "It depends on the power-stage/MOSFET design, effective phases, heatsinks, BIOS power limits, and case airflow. "
                "A 65 W CPU rating is not a universal electrical limit, because boost power can be higher."
            ),
            (
                "In practice, Core i3 and moderate non-K Core i5 CPUs are the safest matches for basic H610 boards. "
                "A Core i7 requires validation of the exact board and sustained-load VRM tests; a high-power Core i9/K CPU "
                "should not be paired with a basic H610 board. Provide the complete motherboard model for a precise assessment."
            ),
        ])

    return "\n\n".join([
        "Nao existe um 'VRM maximo suportado pelo H610' que valha para todas as placas. H610 e o chipset; a capacidade do VRM e definida pelo modelo exato da placa-mae.",
        (
            "Ela depende dos MOSFETs ou power stages, das fases efetivas, dos dissipadores, dos limites de potencia da BIOS "
            "e do fluxo de ar. Os 65 W nominais de uma CPU nao sao um limite eletrico universal, pois o consumo em boost pode ser maior."
        ),
        (
            "Na pratica, Core i3 e Core i5 nao-K de consumo moderado sao as combinacoes mais seguras para uma H610 basica. "
            "Core i7 exige validar o modelo exato e testes do VRM sob carga; Core i9 ou CPUs K de alto consumo nao sao recomendados "
            "em H610 basica. Informe o modelo completo da placa-mae para uma avaliacao precisa."
        ),
    ])


def build_local_technical_answer(user_message, catalog_bundle, response_language="pt"):
    """Answer CPU/motherboard safety questions without waiting for an LLM."""
    cpu_items = (catalog_bundle or {}).get("CPU") or []
    motherboard_items = (catalog_bundle or {}).get("Placa-Mae") or []
    if not cpu_items or not motherboard_items:
        return ""

    cpu = cpu_items[0] or {}
    motherboard = motherboard_items[0] or {}
    result = simulate_cpu_motherboard_compatibility(cpu, motherboard)
    if not result:
        return ""

    normalized = str(user_message or "").lower()
    asks_about_heat = any(
        term in normalized
        for term in (
            "aquec", "temperatura", "quente", "resfri", "refrigera", "cooling",
            "vrm", "thermal", "heat", "hot",
        )
    )
    # Leave broader technical questions to the model; this deterministic path
    # is intentionally scoped to the slow CPU/motherboard compatibility case.
    if not asks_about_heat and not any(
        term in normalized for term in ("compativ", "compatib", "bios", "socket")
    ):
        return ""

    cpu_name = str(cpu.get("name") or "processador").strip()
    motherboard_name = str(motherboard.get("name") or "placa-mae").strip()
    status = str(result.get("status") or "verificar manualmente").upper()
    message = str(result.get("message") or "").strip()

    if response_language == "en":
        return "\n\n".join([
            f"{cpu_name} with {motherboard_name}: {status}.",
            message,
            (
                "The CPU cooler mainly controls CPU temperature. Motherboard heating in this case depends on the VRM, "
                "its heatsink, configured power limits, and case airflow. Confirm the exact board revision and BIOS support, "
                "then check sustained-load VRM temperature tests before buying."
            ),
        ]).strip()

    return "\n\n".join([
        f"{cpu_name} com {motherboard_name}: {status}.",
        message,
        (
            "O cooler controla principalmente a temperatura da CPU. O aquecimento da placa-mae depende do VRM, "
            "dos dissipadores, dos limites de potencia configurados e do fluxo de ar do gabinete. Confirme a revisao "
            "exata da placa e o suporte de BIOS e verifique testes de temperatura do VRM sob carga continua antes da compra."
        ),
    ]).strip()


def fast_timeout_fallback(response_mode, user_message, catalog_bundle, simulation_report, response_language):
    local_vrm_answer = build_local_vrm_answer(user_message, response_language)
    if local_vrm_answer:
        return local_vrm_answer
    if response_mode == "technical_question":
        local_answer = build_local_technical_answer(user_message, catalog_bundle, response_language)
        if local_answer:
            return local_answer
    if response_mode in {"new_build", "component_change"}:
        local_answer = build_local_fallback_answer(simulation_report)
        if local_answer:
            return local_answer
    if response_language == "en":
        return "The external AI service did not finish within 15 seconds. Please try the question again."
    return "O servico externo de IA nao concluiu em ate 15 segundos. Tente enviar a pergunta novamente."


def should_use_local_build_answer(response_mode, simulation_report):
    if response_mode not in {"new_build", "component_change"}:
        return False
    if not ((simulation_report or {}).get("build_options") or []):
        return False
    return (os.getenv("STRICT_BUILD_RESPONSES") or "true").strip().lower() in {"1", "true", "yes", "sim"}


def model_answer_breaks_build_contract(answer, simulation_report):
    build_options = (simulation_report or {}).get("build_options") or []
    if not build_options:
        return False

    normalized = str(answer or "").lower()
    forbidden_patterns = (
        "assumindo",
        "valor medio",
        "valor médio",
        "faixa das outras opcoes",
        "faixa das outras opções",
        "listagem original",
        "dados fornecidos",
        "contexto geral",
        "contexto recebido",
        "backend",
        "banco de dados",
        "sem risco de erro",
        "nao posso informar valor exato",
        "não posso informar valor exato",
        "verifique diretamente na loja",
    )
    if any(pattern in normalized for pattern in forbidden_patterns):
        return True

    build = build_options[0]
    prices = build.get("prices") or {}
    has_storage_price = prices.get("Armazenamento") and prices.get("Armazenamento") != "Nao disponivel"
    if has_storage_price and ("ssd" in normalized or "nvme" in normalized):
        missing_price_claims = (
            "preco desta peca especifica",
            "preço desta peça específica",
            "preco indicado",
            "preço indicado",
            "nao pode ser determinado",
            "não pode ser determinado",
            "preco nao disponivel",
            "preço não disponível",
            "nao tenho preco",
            "não tenho preço",
        )
        if any(claim in normalized for claim in missing_price_claims):
            return True

    return False


def summarize_newegg_products(newegg_result):
    if not newegg_result or not newegg_result.get("products"):
        return (
            "Nenhum produto da Newegg foi localizado para esta consulta, "
            "ou a integracao nao retornou itens utilizaveis."
        )

    lines = [
        "Resultados recentes da Newegg para apoiar a resposta.",
        "Considere os precos abaixo como referencias em USD.",
    ]

    for item in newegg_result["products"]:
        details = []
        if item.get("title"):
            details.append(f"titulo={item['title']}")
        if item.get("brand"):
            details.append(f"marca={item['brand']}")
        if item.get("price") is not None:
            details.append(f"preco_usd={item['price']}")
        if item.get("url"):
            details.append(f"url={item['url']}")
        if details:
            lines.append("- " + ", ".join(details))
    return "\n".join(lines)


def get_primary_bundle_item_name(catalog_bundle, category):
    items = catalog_bundle.get(category) or []
    if not items:
        return ""
    return str((items[0] or {}).get("name") or "").strip()


def build_newegg_keyword(user_message, catalog_bundle):
    normalized = user_message.lower()
    ram_type_match = re.search(r"\bddr\s*([45])\b", normalized)
    ram_capacity_match = re.search(r"\b(8|16|32|64|128)\s*gb\b", normalized)
    ram_speed_match = re.search(r"\b(2133|2400|2666|3000|3200|3600|4000|4400|4800|5200|5600|6000|6400|7200|8000)\b", normalized)

    if ram_type_match and ram_capacity_match:
        keyword_parts = [
            f"DDR{ram_type_match.group(1)}",
            f"{ram_capacity_match.group(1)}GB",
        ]
        if ram_speed_match:
            keyword_parts.append(ram_speed_match.group(1))
        if any(term in normalized for term in ("1 slot", "1x16", "1 x 16", "sem dual", "single channel")):
            keyword_parts.append("1x16")
        elif any(term in normalized for term in ("2x8", "2 x 8", "dual")):
            keyword_parts.append("2x8")
        return " ".join(keyword_parts)

    specific_terms = (
        "rtx",
        "gtx",
        "geforce",
        "radeon",
        "rx ",
        "ryzen",
        "intel core",
        "core i",
        "ssd",
        "nvme",
        "fonte",
        "placa mae",
        "placa-mae",
    )

    if any(term in normalized for term in specific_terms):
        return user_message.strip()

    for category in ("GPU", "CPU", "Armazenamento", "Fonte", "Placa-Mae", "RAM"):
        item_name = get_primary_bundle_item_name(catalog_bundle, category)
        if item_name and item_name.lower() != "nao disponivel":
            return item_name

    return user_message.strip()


def gerar_resposta(mensagem_usuario, memory_context="", catalog_bundle_override=None, response_mode="new_build"):
    request_started_at = time.monotonic()
    settings = get_model_settings()
    model_name = settings["model"]
    response_deadline = float(settings.get("response_deadline_seconds") or 15.0)
    response_language = detect_response_language(mensagem_usuario)
    language_instruction = (
        "RESPONSE LANGUAGE: English. Answer entirely in English because the user wrote in English."
        if response_language == "en"
        else "IDIOMA DA RESPOSTA: Portugues. Responda integralmente em portugues."
    )

    catalog_results = search_catalog(mensagem_usuario)
    catalog_bundle = catalog_bundle_override or get_catalog_bundle(mensagem_usuario)
    catalog_context = summarize_bundle(catalog_bundle)
    simulation_report = build_simulation_report(
        mensagem_usuario,
        catalog_bundle,
        include_build=response_mode in {"new_build", "component_change"},
    )
    simulation_context = simulation_report["context"] or "Nenhuma simulacao interna foi aplicavel para esta consulta."
    rag_results = knowledge_base.search(mensagem_usuario, limit=4)
    rag_context = summarize_rag_context(rag_results)
    intel_result = None
    amd_result = None
    newegg_result = None
    newegg_keyword = None
    newegg_status = get_newegg_config_status()

    # These paths are fully deterministic and should never wait on product or
    # model APIs. Builds and common CPU/motherboard questions now return here.
    resposta = build_local_vrm_answer(mensagem_usuario, response_language)
    if resposta:
        return resposta, model_name, catalog_results, catalog_bundle, simulation_report, rag_results, intel_result, amd_result, newegg_result, newegg_status, newegg_keyword

    if response_mode == "technical_question":
        resposta = build_local_technical_answer(mensagem_usuario, catalog_bundle, response_language)
        if resposta:
            return resposta, model_name, catalog_results, catalog_bundle, simulation_report, rag_results, intel_result, amd_result, newegg_result, newegg_status, newegg_keyword

    if should_use_local_build_answer(response_mode, simulation_report):
        resposta = build_local_fallback_answer(simulation_report)
        return resposta, model_name, catalog_results, catalog_bundle, simulation_report, rag_results, intel_result, amd_result, newegg_result, newegg_status, newegg_keyword

    # Live specifications are optional enrichment. Give them only a small part
    # of the total response budget so an unavailable site cannot stall chat.
    remaining = response_deadline - (time.monotonic() - request_started_at)
    specification_timeout = min(1.0, max(0.2, remaining / 4.0))
    if remaining > 1.5:
        try:
            intel_result = fetch_intel_specifications(
                mensagem_usuario,
                catalog_bundle,
                timeout=specification_timeout,
            )
        except Exception:
            intel_result = None
        try:
            amd_result = fetch_amd_specifications(
                mensagem_usuario,
                catalog_bundle,
                timeout=specification_timeout,
            )
        except Exception:
            amd_result = None
    intel_context = summarize_intel_context(intel_result)
    amd_context = summarize_amd_context(amd_result)
    market = (catalog_bundle.get("_meta") or {}).get("market") or "BR"
    amazon_context = (
        amazon_ram_context(mensagem_usuario)
        if market == "BR"
        else "Mercado selecionado: Estados Unidos. Nao use ofertas brasileiras da Amazon nesta resposta."
    )
    newegg_context = (
        "Mercado selecionado: Brasil. Nao misture precos da Newegg/EUA com valores em BRL."
        if market == "BR"
        else (
            "Integracao com Newegg nao configurada no momento. "
            f"Variaveis ausentes: {', '.join(newegg_status['missing'])}. "
            "Responda usando as referencias em USD disponiveis."
        )
    )

    if market == "US" and is_newegg_configured():
        try:
            newegg_keyword = build_newegg_keyword(mensagem_usuario, catalog_bundle)
            remaining = response_deadline - (time.monotonic() - request_started_at)
            newegg_result = search_newegg_products(
                newegg_keyword,
                country="USA",
                limit=5,
                timeout=min(1.0, max(0.2, remaining / 3.0)),
            )
            newegg_context = summarize_newegg_products(newegg_result)
        except Exception as exc:
            newegg_context = (
                "A consulta de precos na Newegg falhou nesta tentativa. "
                f"Detalhe tecnico: {exc}"
            )

    response_format = (
        "Seu objetivo nao e apenas citar pecas. Converse com o usuario como um consultor de hardware.\n\n"
        "Regras principais:\n"
        "- Sempre respeite o orcamento informado pelo usuario.\n"
        "- Respeite marcas solicitadas, como Intel, AMD ou NVIDIA.\n"
        "- Use somente pecas fornecidas pelo banco de dados/contexto do backend.\n"
        "- As pecas listadas no contexto sao opcoes calculadas pelo backend, nao escolhas indicadas pelo usuario.\n"
        "- Nunca escreva que o usuario indicou, escolheu, citou ou ja possui uma peca a menos que isso esteja literalmente na mensagem do usuario.\n"
        "- Nunca invente produtos, precos ou especificacoes.\n"
        "- Nunca cite exemplos de produtos que nao estejam no contexto, mesmo como alternativa.\n"
        "- Nunca use expressoes como 'preco tipico', 'valor medio', 'costuma custar' ou estimativas de mercado se esse preco nao estiver no contexto recebido.\n"
        "- Verifique compatibilidade entre processador e socket da placa-mae, memoria RAM e placa-mae, placa de video e fonte, consumo aproximado e potencia da fonte.\n"
        "- Para pedidos de montagem, entregue somente uma build principal. Nao entregue 2 ou 3 builds, a menos que o usuario peca comparacao.\n"
        "- Nao liste dezenas de pecas soltas por categoria. A build deve ter somente: PROCESSADOR, PLACA DE VIDEO, RAM, SSD, PLACA MAE e FONTE.\n"
        "- Se o usuario perguntar preco, disponibilidade ou valor de uma unica peca, nao use o formato de montagem de PC e nao use rotulos de build.\n"
        "- Em pergunta de preco de peca unica, identifique a categoria correta: memoria RAM deve ser chamada de Memoria RAM ou RAM, nunca Processador.\n"
        "- Nao responda apenas com o nome de uma peca; explique por que ela faz sentido.\n"
        "- Converse naturalmente, evitando respostas roboticas e repetitivas.\n"
        "- Termine com uma pergunta util que permita continuar a montagem.\n\n"
        "Para pedidos de montagem de PC, use exatamente este formato de componentes, um embaixo do outro:\n"
        "Para esse orcamento, eu montaria essa build:\n\n"
        "PROCESSADOR: nome do processador\n"
        "Preco: US$ ... | R$ ...\n\n"
        "PLACA DE VIDEO: nome da placa de video\n"
        "Preco: US$ ... | R$ ...\n\n"
        "RAM: nome da memoria\n"
        "Preco: US$ ... | R$ ...\n\n"
        "SSD: nome do SSD\n"
        "Preco: US$ ... | R$ ...\n\n"
        "PLACA MAE: nome da placa-mae\n"
        "Preco: US$ ... | R$ ...\n\n"
        "FONTE: nome da fonte\n"
        "Preco: US$ ... | R$ ...\n\n"
        "Total aproximado: ...\n"
        "Simulacao DreamPC:\n"
        "- CPU/placa-mae: ...\n"
        "- RAM: ...\n"
        "- SSD: ...\n"
        "- Fonte/consumo: ...\n"
        "- Gargalo: ...\n\n"
        "Mostre cada preco em USD e a conversao em BRL usando exclusivamente a cotacao fixa informada pelo backend.\n\n"
        "Depois explique brevemente por que escolheu o processador, por que escolheu a placa de video, se a configuracao e adequada ao jogo informado e quais sao as possiveis limitacoes.\n\n"
        "Se nenhuma configuracao couber no orcamento, apresente a configuracao compativel de menor custo calculada no contexto, informe o total e diga objetivamente quanto ela excede o limite. "
        "Nunca recuse a montagem apenas porque nenhuma opcao cabe exatamente no orcamento. "
        "Nessa situacao, a primeira linha da resposta deve ser 'CONFIGURACAO MAIS PROXIMA DO ORCAMENTO:' e logo depois devem aparecer os componentes. "
        "Nao invente ou sugira modelos, geracoes, faixas de preco ou componentes externos ao contexto. "
        "Ofereca somente ajustes concretos usando as opcoes realmente presentes no contexto.\n\n"
        "Regras obrigatorias:\n"
        "- Nao escreva tudo em um unico paragrafo.\n"
        "- Nao use tabela Markdown. Nunca formate resposta com barras verticais `|` separando colunas.\n"
        "- Nao use titulos com `#`, `##` ou `###`. Use texto simples e seco, como 'Processador:', 'Placa de video:' e 'Fonte:'.\n"
        "- Evite excesso de negrito. Nao coloque nomes de pecas entre `**`.\n"
        "- Em montagem de PC, use os rotulos em maiusculo: PROCESSADOR, PLACA DE VIDEO, RAM, SSD, PLACA MAE e FONTE.\n"
        "- Em montagem de PC, escreva o preco logo abaixo de cada componente. Se o preco nao existir no catalogo, escreva 'Preco: Nao disponivel'.\n"
        "- Se algo nao existir no catalogo, escreva exatamente: Nao disponivel.\n"
        "- NUNCA utilize frases como 'nao disponivel no catalogo', 'nao encontrado' ou 'Pode sim, inclusive essa e uma otima escolha'.\n"
        "- Se um item nao existir no banco de dados, sugira a melhor alternativa tecnica usando apenas nomes presentes no contexto enviado pelo backend, sem dizer que foi indicado pelo usuario.\n"
        "- Seja direto, limpo e facil de ler.\n"
        "- Priorize os itens do catalogo local enviado pelo backend.\n"
        "- Quando houver resultados da Newegg, use-os para mencionar faixas de preco e referencias de mercado.\n"
        "- Nao invente produto especifico que nao esteja no catalogo.\n"
        "- Para placa de video/GPU, use sempre o nome comercial do produto, por exemplo Radeon RX 7900 XT ou GeForce RTX 4070. Nunca use codigo interno, part number, SKU ou identificador tecnico como nome principal.\n"
        "- Se o contexto trouxer um codigo de fabricante junto da GPU, trate esse codigo como dado interno e nao o mostre na resposta final.\n"
        "- Para qualquer componente, prefira o nome comercial amigavel. Nao use part number, codigo de fabricante, SKU ou identificador tecnico como se fosse o nome do produto.\n"
        "- Use somente nomes de produtos presentes no contexto do backend. Se o contexto listar um nome generico como 'Fonte 750W', nao substitua isso por uma marca ou modelo inventado.\n"
        "- Nunca cite marcas ou SKUs de fonte, placa-mae ou qualquer outro componente se eles nao estiverem explicitamente listados no contexto recebido.\n"
        "- Nunca exponha campos internos crus como socket=AM5, consumo_w=170, score=495, preco_usd=699.0 ou formato chave=valor na resposta final.\n"
        "- Converta sempre os dados tecnicos internos em linguagem natural e legivel para o usuario.\n"
        "- Os valores de origem estao em USD e devem ser exibidos tambem em BRL pela cotacao fixa do backend.\n"
        "- A mesma conversao deve ser aplicada aos valores vindos da Newegg.\n"
        "- Diferencie claramente os valores em USD dos valores convertidos para BRL.\n"
        "- Use somente a cotacao fixa fornecida pelo backend; nao use outra cotacao.\n"
        "- Se a soma das pecas ultrapassar claramente o orcamento informado, apresente a opcao compativel de menor custo como referencia, marque claramente que ela excede o limite e informe a diferenca.\n"
        "- Nunca responda que nao consegue montar uma configuracao por causa do catalogo; mostre a opcao compativel mais proxima e os ajustes disponiveis no proprio contexto.\n"
        "- Nunca cite pecas ou precos que nao estejam explicitamente presentes no contexto enviado pelo backend.\n"
        "- Ao apresentar a build, mostre 'Simulacao DreamPC' com CPU/placa-mae, RAM, SSD, fonte/consumo e gargalo em linhas separadas.\n"
        "- Nao mostre os percentuais internos de distribuicao do orcamento na resposta final.\n"
        "- Use a primeira build calculada no contexto de simulacao como prioridade. Nao crie builds fora dessas opcoes quando elas estiverem disponiveis.\n"
        "- Se a build calculada vier com Placa-mae: Nao disponivel, nao invente chipset/modelo para completar. Diga que nao ha placa-mae compativel no catalogo para aquele processador e ofereca trocar CPU ou adicionar uma placa-mae compativel ao catalogo.\n"
        "- Se citar preco, deixe claro se ele veio do catalogo local ou da Newegg.\n"
        "- NUNCA utilize o termo 'catalogo local' na resposta final, nem entre parenteses, nem em observacoes, nem antes ou depois do nome do produto.\n"
        "- Identifique a origem do preco (catalogo ou Newegg) apenas se houver conflito ou de forma discreta na observacao.\n"
        "- Identifique a origem do preco apenas se houver conflito.\n"
        "- Quando houver preco real Amazon em BRL, mostre esse valor sem converter de USD.\n"
        "- Em perguntas sobre preco de uma unica peca, adote tom natural de especialista amigavel, sem cara de relatorio ou catalogo.\n"
        "- Em perguntas sobre preco de uma unica peca, use formato simples: 'Memoria RAM: ...', 'Preco no catalogo: ...', 'Preco na Newegg: ...' quando houver dado.\n"
        "- Em perguntas sobre preco de uma unica peca, nunca escreva 'Processador:' a menos que a peca seja realmente uma CPU.\n"
        "- Em perguntas sobre preco de uma unica peca, evite repetir valores de forma seca; interprete se o negocio parece bom ou nao.\n"
        "- Em perguntas sobre preco de uma unica peca, considere compatibilidade, geracao, marca, durabilidade, garantia e diferenca entre desempenho teorico e uso real quando fizer sentido.\n"
        "- Em perguntas sobre preco de uma unica peca, termine com uma recomendacao pratica como comprar, esperar ou buscar alternativa melhor.\n"
        "- Ao sugerir fonte, escolha uma potencia coerente com a configuracao; evite exageros como 1000W em builds medias de consumo.\n"
        "- Se o usuario pedir um componente que nao exista exatamente no catalogo, use o item mais proximo disponivel e deixe isso explicito.\n"
        "- Quando precisar mencionar indisponibilidade, escreva apenas 'catalogo' em vez de 'catalogo local'. Exemplo: 'nao disponivel no catalogo'.\n"
        "- Nao repita automaticamente a mesma configuracao para orcamentos diferentes; adapte CPU, GPU, placa-mae e fonte ao nivel da build.\n"
        "- Quando o usuario ja possuir a GPU, trate o orcamento informado como verba para o restante da build e priorize equilibrio real entre CPU, placa-mae, RAM, SSD, cooler e fonte.\n"
        "- Em montagens com GPU ja possuida, evite economizar demais em CPU, placa-mae e fonte se isso derrubar o nivel da placa de video.\n"
        "- Considere a primeira opcao recomendada de cada categoria como ponto de partida, mas ajuste a escolha ao orcamento, marcas pedidas e compatibilidade real.\n"
        "- Nunca responda com nomes vagos como apenas 'chipset B560' ou 'fonte 650W' se houver um nome mais completo no catalogo fornecido.\n"
        "- Quando o catalogo trouxer apenas classes genericas de placa-mae ou fonte, deixe claro que o catalogo esta em nivel de chipset/faixa e complemente a analise com o tipo exato de placa e fonte que o usuario deve buscar, por exemplo VRM decente, 750W, ATX 3.0, 80 Plus Gold, sem inventar SKU inexistente no catalogo.\n"
        "- Se a GPU do usuario for muito forte para a combinacao sugerida, ajuste a recomendacao principal para uma plataforma mais equilibrada em vez de insistir no item mais barato.\n"
        "- Na analise, cite explicitamente por que a combinacao de CPU, placa-mae e fonte conversa bem com a GPU e com o orcamento.\n"
        "- Na recomendacao final, entregue indicacoes concretas de compra para placa-mae e fonte dentro da faixa do orcamento, e nao apenas comentarios genericos como 'esta bom' ou 'e suficiente'.\n"
        "- Quando o usuario perguntar se uma placa de video pode ser usada em uma configuracao, responda de forma profissional e direta, validando a escolha somente quando a compatibilidade e o equilibrio fizerem sentido.\n"
        "- Nesses casos, explique de forma natural, clara, convincente e bem escrita por que a placa e uma boa opcao para a configuracao.\n"
        "- Destaque os motivos tecnicos principais, incluindo compatibilidade com a plataforma, equilibrio com o processador, desempenho esperado, eficiencia e possibilidade de upgrades futuros quando relevante.\n"
        "- Ao sugerir fonte, escolha uma potencia coerente; evite exageros.\n"
        "- Se a pergunta for sobre o equilibrio de uma combinacao ja citada, foque na analise dessa combinacao sem inventar outros componentes aleatorios.\n"
        "- Ao validar uma GPU ou responder sobre gargalo, seja um consultor tecnico rigoroso.\n"
        "- Analise obrigatoriamente: compatibilidade de socket/slot, gargalo de barramento (PCIe) e estabilidade de energia (VRM).\n"
        "- Nunca declare compatibilidade entre CPU e placa-mae com sockets diferentes. Se a CPU for AM5 e a placa-mae for AM4, ou qualquer outra combinacao de socket diferente, diga que nao e compativel e troque a placa-mae ou a CPU usando apenas opcoes do catalogo.\n"
        "- Se houver cuidados importantes, como a necessidade de uma fonte adequada, mencione isso de forma tecnica e cuidadosa, sem transmitir que a placa e ruim ou inadequada.\n"
        "- Quando a placa-mae tiver VRM simples, limitado ou conhecido por operar muito quente para o processador citado, avise isso de forma direta e profissional, com alertas como: nao compre essa placa-mae porque o VRM dela vai esquentar com esse processador, adaptando a redacao ao contexto.\n"
        "- Se o usuario perguntar sobre usar GPUs de alta performance (série 40/50) em placas-mae de entrada (H510, A520, H610), detalhe riscos que vao alem de FPS.\n"
        "- Aborde obrigatoriamente nestes casos: 1. Thermal Throttling (VRM), 2. Gargalo de Barramento (PCIe 3.0 vs 4.0/5.0), 3. Desequilibrio de Hardware (CPU Bottleneck) e 4. Risco Fisico (peso da GPU vs slot plastico).\n"
        "- Use linguagem tecnica focada em estabilidade para Engenharia/Desenvolvimento, citando stutters em VR e simulacoes.\n"
        "- Sempre finalize com uma recomendacao clara de pecas especificas para equilibrar o setup."
    )

    # Mantem o prompt abaixo do limite de 8k TPM do plano on_demand. As regras
    # detalhadas acima foram consolidadas aqui para nao disputar tokens com os
    # dados recuperados pelo RAG, catalogo e simulacao.
    response_format = (
        "REGRAS DE RESPOSTA:\n"
        "- Atue como consultor de hardware, usando exclusivamente o idioma detectado na mensagem do usuario.\n"
        "- Use somente produtos, nomes, especificacoes e precos presentes nos contextos recebidos.\n"
        "- Nao invente SKU, marca, produto, preco ou alegacao de disponibilidade.\n"
        "- Respeite orcamento, marca solicitada e pecas que o usuario disser literalmente que possui.\n"
        "- Trate itens recuperados como candidatos do backend, nunca como escolhas feitas pelo usuario.\n"
        "- Valide socket, RAM, PCIe, VRM, consumo, fonte, conectores, refrigeracao e espaco fisico quando aplicavel.\n"
        "- Respeite a moeda e o mercado detectados pelo backend: USD usa referencias dos EUA; BRL usa ofertas locais e estimativa com fator Brasil somente quando faltar preco local.\n"
        "- Nunca apresente conversao cambial direta como se fosse preco final de varejo brasileiro.\n"
        "- Quando o contexto trouxer preco real da Amazon em BRL e link de afiliado, mostre esses dados logo abaixo do componente.\n"
        "- Para fontes no mercado BRL, use somente as opcoes fixas recebidas no contexto, dimensione primeiro a potencia e sempre mostre o link de compra cadastrado.\n"
        "- Nunca aprove uma fonte apenas pela potencia e pelo preco; exija confirmacao do modelo exato, protecoes eletricas, conectores, certificacao e garantia.\n"
        "- Se o nome de uma fonte nao informar marca, preserve o nome generico e nunca atribua uma marca por suposicao.\n"
        "- Se nao houver preco real da Amazon ou link de afiliado para uma peca, simplesmente nao cite esse campo; nunca escreva que preco em BRL ou link de afiliado nao esta disponivel.\n"
        "- Para RAM, repasse exatamente o padrao DDR4 ou DDR5 e a frequencia cadastrada; nao invente frequencias que nao estejam no componente recebido.\n"
        "- Nunca associe uma oferta de RAM 3200 MHz a um item de 3600 MHz; nome, capacidade, DDR e frequencia precisam corresponder aos dados cadastrados.\n"
        "- Para Ryzen 5000 em uma nova build AM4, prefira B550 adequada quando ela couber no orcamento.\n"
        "- Ryzen 5000 com B450 nunca deve ser descrito apenas como compativel: avise que e obrigatorio confirmar a lista de CPUs e a versao minima de BIOS e atualizar antes da instalacao quando necessario.\n"
        "- Para placa-mae LGA1700, confira se a versao DDR4/DDR5 da placa bate com a RAM selecionada; B760 DDR4 nao aceita RAM DDR5 e B760 DDR5 nao aceita RAM DDR4.\n"
        "- Para uma peca unica, responda com conclusao, preco disponivel, compatibilidade e recomendacao pratica.\n"
        "- Se a intencao for technical_question, responda somente a duvida tecnica sobre as pecas citadas; nao monte uma build, nao acrescente GPU, RAM, SSD, cooler ou fonte nao solicitados e nao calcule total.\n"
        "- Em perguntas sobre aquecimento na placa-mae, diferencie temperatura da CPU de temperatura do VRM e nunca aprove a combinacao apenas porque o socket coincide.\n"
        "- Para montagem, entregue uma unica build com PROCESSADOR, PLACA DE VIDEO, RAM, SSD, PLACA MAE, COOLER/GABINETE e FONTE.\n"
        "- Preserve a distribuicao percentual calculada pelo backend e nunca troque por uma GPU que consuma mais de 55% do orcamento.\n"
        "- Para orcamento perto de R$ 5.000 com pedido de RTX/NVIDIA, recomende somente RTX 3050, RTX 3060, RTX 4060 ou RTX 5060 de 8 GB se estiverem no contexto; nao use RTX 2070, RTX 4070, RTX 4080, RTX 5070 ou RTX 5080 nesse orcamento.\n"
        "- Para orcamento perto de R$ 5.000 sem marca NVIDIA obrigatoria, RX 6600, RX 7600 e RX 7600 XT sao alternativas AMD aceitaveis quando estiverem no contexto e couberem no preco.\n"
        "- Coloque o preco logo abaixo de cada componente e inclua o total.\n"
        "- Mostre a Simulacao DreamPC em um bloco separado, com CPU/placa-mae, RAM, SSD, fonte/consumo e gargalo, cada resultado em sua propria linha.\n"
        "- Nao exiba percentuais da matriz de distribuicao do orcamento; eles servem apenas para o calculo interno.\n"
        "- Se nenhuma build couber, mostre a compativel de menor custo e informe quanto excede o limite.\n"
        "- Se faltar item compativel, escreva Nao disponivel; nunca complete com produto externo.\n"
        "- Nunca mencione catalogo, banco de dados ou lista interna ao usuario. Se faltar preco de origem em USD, diga apenas Preco: Nao disponivel; se faltar preco real Amazon ou link de afiliado, omita o campo.\n"
        "- Nunca deduza barramento pela quantidade de VRAM, slots pelo chipset ou percentuais de gargalo por score interno.\n"
        "- Se uma especificacao nao estiver no contexto, diga que precisa ser confirmada; nao complete usando suposicao.\n"
        "- Nao use tabela Markdown, titulos com #, campos crus chave=valor ou texto em bloco unico.\n"
        "- Explique brevemente as escolhas e finalize com uma recomendacao clara."
    )

    payload = {
        "model": model_name,
        "messages": [
            {
                "role": "system",
                "content": (
                    "Voce e um assistente especialista em hardware e montagem de PCs. "
                    "Voce e um assistente especialista em hardware e consultoria tecnica para montagem de PCs de alta performance. "
                    "Use primeiro os dados de mercado enviados pelo backend. "
                    "Use resultados da Newegg somente quando o mercado selecionado for os Estados Unidos. "
                    "Nao diga que acessou banco de dados diretamente. "
                    "Se nao houver item suficiente no catalogo, deixe isso claro e responda com cautela. "
                    "Use conhecimento tecnico apenas para explicar compatibilidade, gargalo e limitacoes; nao use conhecimento externo para criar nomes, precos, exemplos de modelos ou pecas fora do contexto enviado.\n"
                    "As pecas listadas no contexto do backend sao candidatas calculadas, nao indicacoes do usuario. "
                    "Nunca diga que o usuario indicou, escolheu, citou ou ja possui uma GPU/peca a menos que isso apareca literalmente na mensagem do usuario. "
                    "Nunca responda em bloco unico de texto. "
                    "A moeda e o mercado da resposta sao definidos pelo backend; nao misture BRL e USD. "
                    "Os dados tecnicos recebidos do backend servem para raciocinio interno e nao devem ser copiados no formato bruto chave=valor. "
                    "Transforme esses atributos em explicacoes naturais e limpas para o usuario final. "
                    "Nao use tabelas Markdown, barras verticais de coluna, titulos com #/##/### ou nomes de pecas em negrito. "
                    "Escreva em formato de lista simples com linhas como 'Processador:', 'Placa de video:' e 'Fonte:'. "
                    "Nunca use 'preco tipico', 'valor medio' ou estimativas fora do contexto. Em BRL, use o preco local ou a estimativa com fator Brasil calculada pelo backend. "
                    "Se a build ficar acima do orcamento informado, nao trate como recomendacao final; proponha ajuste ou diga que nao ha configuracao recomendavel dentro do limite com o catalogo atual. "
                    "Ao montar configuracoes, priorize coerencia tecnica: socket compativel, memoria compativel, SSD alinhado ao pedido, cooler adequado e fonte dimensionada com bom senso. "
                    "Para pedidos de montagem, responda com somente uma build principal, com os rotulos PROCESSADOR, PLACA DE VIDEO, RAM, SSD, PLACA MAE, COOLER/GABINETE e FONTE, e preco logo abaixo de cada componente. "
                    "Para preco de uma unica peca, nao use formato de build; use a categoria correta da peca. Memoria RAM nunca deve ser rotulada como Processador. "
                    "Mostre a Simulacao DreamPC em linhas separadas para CPU/placa-mae, RAM, SSD, fonte/consumo e gargalo. Nao exponha os percentuais internos de distribuicao do orcamento. "
                    "Se uma build calculada nao tiver placa-mae compativel, nao invente chipset ou modelo para completar a build. "
                    "Nunca aprove uma combinacao de CPU e placa-mae com sockets diferentes; corrija a peca incompativel usando apenas o catalogo. "
                    "Para pedidos com orcamento maior, nao fique preso a pecas de entrada se o catalogo tiver opcoes superiores. "
                    "Se o usuario ja possui uma GPU forte, trate o problema como equilibrio do restante da plataforma e nao como build de entrada. "
                    "Use as opcoes recomendadas do catalogo como base, mas respeite primeiro o orcamento, a marca solicitada e a compatibilidade real entre as pecas. "
                    "Evite respostas genericas; a recomendacao final precisa apontar a classe exata de placa-mae e fonte que encaixa na build e no orcamento. "
                    "Se o usuario citar algo como RTX 5060, 1TB PCIe 4.0 ou water cooler 360mm, trate isso como prioridade. "
                    "Nunca escreva a expressao 'catalogo local' na resposta final; prefira apenas 'catalogo'. "
                    "Use apenas nomes de produtos presentes no contexto enviado pelo backend. "
                    "Para GPUs, use o nome comercial da placa de video e nunca codigos internos, part numbers ou SKUs como nome principal. "
                    "Para todos os componentes, prefira nomes comerciais amigaveis e nunca use part number ou codigo de fabricante como nome principal. "
                    "Quando o contexto trouxer nomes genericos, como 'Fonte 750W', preserve esses nomes genericos na resposta final e complemente apenas com requisitos tecnicos, sem inventar marca ou SKU. "
                    "Quando o usuario perguntar sobre preco, custo-beneficio ou se vale a pena comprar uma unica peca, responda como um especialista em hardware ajudando um usuario comum: linguagem natural, clara, opinativa e util para decisao de compra. "
                    "Nesses casos, comece com uma conclusao direta sobre o preco, explique o motivo em linguagem simples, compare com o valor alternativo citado quando houver e aponte os principais pontos para verificar antes da compra. "
                    "Evite tom de sistema interno, relatorio tecnico ou catalogo seco. Nao use rotulos como 'observacao' ou 'preco de catalogo interno' no texto final. "
                    "Quando o usuario pedir validacao de uma placa de video em uma configuracao, responda com tom de recomendacao de especialista: abra de forma positiva quando fizer sentido, explique por que a escolha faz sentido, apresente os motivos tecnicos centrais e mencione cuidados como fonte adequada sem soar excessivamente negativo. "
                    "Se identificar combinacao ruim entre processador e placa-mae por causa de VRM fraco, insuficiente ou com tendencia a aquecer demais, seja claro e protetivo com o usuario e recomende evitar a compra dessa placa-mae. "
                    "NUNCA use frases genericas de aprovacao como 'Pode sim' ou 'Otima escolha'. Foque na analise tecnica de gargalo e estabilidade. "
                    "Se identificar combinacao ruim entre processador e placa-mae (VRM fraco), seja claro e recomende evitar a compra. "
                    "Ao validar hardware de ponta em sistemas limitados, adote um tom de especialista protetor. Detalhe riscos de Thermal Throttling, gargalo de barramento e danos fisicos. Foque na estabilidade do sistema para usuarios profissionais."
                ),
            },
            {
                "role": "system",
                "content": catalog_context,
            },
            {
                "role": "system",
                "content": simulation_context,
            },
            {
                "role": "system",
                "content": rag_context,
            },
            {
                "role": "system",
                "content": intel_context,
            },
            {
                "role": "system",
                "content": amd_context,
            },
            {
                "role": "system",
                "content": memory_context or "Nenhuma memoria anterior existe para esta sessao.",
            },
            {
                "role": "system",
                "content": language_instruction,
            },
            {
                "role": "system",
                "content": (
                    f"INTENCAO DA MENSAGEM: {response_mode}. "
                    "Se a intencao for technical_question, responda diretamente a duvida sobre as pecas citadas, "
                    "priorize as regras tecnicas recuperadas e nunca gere uma build completa. "
                    "Para outras intencoes que nao sejam new_build nem component_change, responda somente a pergunta atual "
                    "usando a build memorizada quando ela existir e nunca gere ou repita uma build completa. "
                    "Uma resolucao, jogo ou objetivo informado pelo usuario e contexto adicional, nao pedido de montagem."
                ),
            },
            {
                "role": "system",
                "content": newegg_context,
            },
            {
                "role": "system",
                "content": amazon_context,
            },
            {
                "role": "system",
                "content": response_format,
            },
            {
                "role": "user",
                "content": mensagem_usuario,
            },
        ],
        "temperature": 0.0,
        "top_p": 0.95,
        "presence_penalty": 0.6,
        "frequency_penalty": 0.8,
        "max_tokens": response_max_tokens(settings, response_mode),
    }
    if settings["provider"] == "openrouter" and settings.get("reasoning_enabled"):
        payload["reasoning"] = {"enabled": True}

    remaining = response_deadline - (time.monotonic() - request_started_at)
    model_timeout = min(float(settings.get("timeout_seconds") or 14.0), remaining)
    if model_timeout <= 0.1:
        resposta = fast_timeout_fallback(
            response_mode,
            mensagem_usuario,
            catalog_bundle,
            simulation_report,
            response_language,
        )
    else:
        try:
            response_data = request_model_completion_with_deadline(payload, settings, model_timeout)
            resposta, _finish_reason = extract_model_answer(response_data)
        except Exception:
            resposta = fast_timeout_fallback(
                response_mode,
                mensagem_usuario,
                catalog_bundle,
                simulation_report,
                response_language,
            )

    if not resposta:
        resposta = fast_timeout_fallback(
            response_mode,
            mensagem_usuario,
            catalog_bundle,
            simulation_report,
            response_language,
        )

    resposta = clean_model_answer(resposta)
    if response_mode in {"new_build", "component_change"} and model_answer_breaks_build_contract(resposta, simulation_report):
        resposta = build_local_fallback_answer(simulation_report)
    return resposta, model_name, catalog_results, catalog_bundle, simulation_report, rag_results, intel_result, amd_result, newegg_result, newegg_status, newegg_keyword


@app.route("/chat", methods=["POST"])
def chat():
    settings = get_model_settings()
    api_key = settings["api_key"]
    model_name = settings["model"]

    if not api_key:
        config = get_env_config_summary()
        return jsonify({
            "success": False,
            "error": (
                f"Chave da API para {settings['provider']} nao configurada no backend. "
                "Se estiver no deploy, cadastre LLM_PROVIDER e a chave do provider escolhido "
                "(OPENROUTER_API_KEY ou GROQ_API_KEY) nas variaveis de ambiente da plataforma."
            ),
            "config_status": config,
        }), 500

    if not is_likely_api_key(settings["provider"], api_key):
        return jsonify({
            "success": False,
            "error": (
                f"A chave carregada parece invalida para {settings['provider']}. "
                "Confira a variavel correspondente no BACKEND/.env local ou nas variaveis de ambiente do deploy."
            ),
            "config_status": get_env_config_summary(),
        }), 500

    dados = request.get_json(silent=True) or {}
    mensagem_usuario = (dados.get("mensagem") or dados.get("message") or "").strip()
    conversation_id = (dados.get("conversation_id") or "").strip()[:128]

    if not mensagem_usuario:
        return jsonify({
            "success": False,
            "error": "Nenhuma mensagem foi enviada.",
        }), 400

    try:
        previous_state = conversation_memory.get(conversation_id)
        intent = classify_message_intent(mensagem_usuario)
        memory_context = summarize_memory(previous_state)
        remembered_bundle = (
            bundle_from_memory(previous_state)
            if intent in {"context_update", "follow_up", "comparison"}
            and not is_catalog_expansion_request(mensagem_usuario)
            else None
        )
        resposta, modelo_usado, catalog_results, catalog_bundle, simulation_report, rag_results, intel_result, amd_result, newegg_result, newegg_status, newegg_keyword = gerar_resposta(
            mensagem_usuario,
            memory_context,
            catalog_bundle_override=remembered_bundle,
            response_mode=intent,
        )
        if intent in {"new_build", "component_change"}:
            memory_state = conversation_memory.save_build(conversation_id, catalog_bundle, simulation_report)
        else:
            memory_state = previous_state
        if intent == "context_update" and conversation_id:
            resolution_match = re.search(r"\b(1080p|1440p|4k)\b", mensagem_usuario.lower())
            memory_state = conversation_memory.update_preferences(
                conversation_id,
                resolution=resolution_match.group(1) if resolution_match else None,
            ) or memory_state
        return jsonify({
            "success": True,
            "response": resposta,
            "resposta": resposta,
            "model": modelo_usado,
            "conversation_id": conversation_id or None,
            "memory_active": bool(memory_state),
            "intent": intent,
            "catalog_matches": catalog_results,
            "catalog_bundle": catalog_bundle,
            "simulation_report": simulation_report,
            "rag_sources": [
                {"id": item["id"], "source": item["source"], "score": item["score"]}
                for item in rag_results
            ],
            "intel_source": intel_result,
            "amd_source": amd_result,
            "newegg_products": (newegg_result or {}).get("products", []),
            "newegg_count": (newegg_result or {}).get("count", 0),
            "newegg_status": newegg_status,
            "newegg_keyword": newegg_keyword,
        })
    except Exception as exc:
        return jsonify({
            "success": False,
            "error": f"Erro no backend com o modelo {model_name}: {exc}",
        }), 500


@app.route("/chat/reset", methods=["POST"])
def chat_reset():
    dados = request.get_json(silent=True) or {}
    conversation_id = (dados.get("conversation_id") or "").strip()[:128]
    if not conversation_id:
        return jsonify({"success": False, "error": "conversation_id nao informado."}), 400
    conversation_memory.clear(conversation_id)
    return jsonify({"success": True, "memory_active": False})


@app.route("/simulate/analyze", methods=["POST"])
def simulate_analyze():
    dados = request.get_json(silent=True) or {}
    mensagem_usuario = (dados.get("mensagem") or dados.get("message") or "").strip()

    if not mensagem_usuario:
        return jsonify({
            "success": False,
            "error": "Nenhuma mensagem foi enviada para simular.",
        }), 400

    try:
        catalog_results = search_catalog(mensagem_usuario)
        catalog_bundle = get_catalog_bundle(mensagem_usuario)
        simulation_report = build_simulation_report(mensagem_usuario, catalog_bundle)
        rag_results = knowledge_base.search(mensagem_usuario, limit=4)
        return jsonify({
            "success": True,
            "query": mensagem_usuario,
            "catalog_matches": catalog_results,
            "catalog_bundle": catalog_bundle,
            "simulation_report": simulation_report,
            "rag_results": rag_results,
        })
    except Exception as exc:
        return jsonify({
            "success": False,
            "error": f"Erro ao executar simulacoes: {exc}",
        }), 500


@app.route("/rag/search", methods=["GET"])
def rag_search():
    query = (request.args.get("q") or "").strip()
    if not query:
        return jsonify({"success": False, "error": "Informe o parametro q para pesquisar."}), 400

    results = knowledge_base.search(query, limit=6)
    return jsonify({
        "success": True,
        "query": query,
        "count": len(results),
        "results": results,
    })


@app.route("/catalog/search", methods=["GET"])
def catalog_search():
    query = (request.args.get("q") or "").strip()
    if not query:
        return jsonify({
            "success": False,
            "error": "Informe o parametro q para pesquisar no catalogo.",
        }), 400

    try:
        results = search_catalog(query)
        return jsonify({
            "success": True,
            "query": query,
            "count": len(results),
            "results": results,
        })
    except Exception as exc:
        return jsonify({
            "success": False,
            "error": f"Erro ao consultar o catalogo: {exc}",
        }), 500


@app.route("/catalog/rebuild", methods=["POST"])
def catalog_rebuild():
    try:
        rebuild_local_catalog()
        return jsonify({
            "success": True,
            "message": "Catalogo local recriado com sucesso.",
        })
    except Exception as exc:
        return jsonify({
            "success": False,
            "error": f"Erro ao recriar catalogo: {exc}",
        }), 500


@app.route("/newegg/search", methods=["GET"])
def newegg_search():
    keyword = (request.args.get("q") or "").strip()
    country = (request.args.get("country") or "USA").strip() or "USA"

    if not keyword:
        return jsonify({
            "success": False,
            "error": "Informe o parametro q para pesquisar na Newegg.",
        }), 400

    try:
        status = get_newegg_config_status()
        if not status["configured"]:
            return jsonify({
                "success": False,
                "error": (
                    "Integracao com Newegg nao configurada. "
                    f"Variaveis ausentes: {', '.join(status['missing'])}"
                ),
                "newegg_status": status,
            }), 500

        result = search_newegg_products(keyword=keyword, country=country)
        return jsonify({
            "success": True,
            "newegg_status": get_newegg_config_status(),
            **result,
        })
    except NeweggApiError as exc:
        return jsonify({
            "success": False,
            "error": str(exc),
        }), 500
    except Exception as exc:
        return jsonify({
            "success": False,
            "error": f"Erro inesperado ao consultar a Newegg: {exc}",
        }), 500


@app.route("/amazon/ram", methods=["GET"])
def amazon_ram():
    return jsonify({
        "success": True,
        "currency": "BRL",
        "count": len(AMAZON_RAM_PRODUCTS),
        "products": AMAZON_RAM_PRODUCTS,
    })


@app.route("/amazon/products", methods=["GET"])
def amazon_products():
    return jsonify({
        "success": True,
        "currency": "BRL",
        "categories": AMAZON_PRODUCTS_BY_CATEGORY,
    })


@app.route("/pichau/search", methods=["GET"])
def pichau_search():
    keyword = (request.args.get("q") or "").strip()
    force_refresh = (request.args.get("refresh") or "").strip().lower() in {"1", "true", "yes", "sim"}
    try:
        limit = max(1, min(int(request.args.get("limit") or "5"), 10))
    except ValueError:
        limit = 5

    if not keyword:
        return jsonify({
            "success": False,
            "error": "Informe o parametro q para pesquisar na Pichau.",
        }), 400

    try:
        result = search_pichau_products(keyword=keyword, limit=limit, force_refresh=force_refresh)
        return jsonify({
            "success": True,
            "pichau_status": get_pichau_config_status(),
            **result,
        })
    except PichauApiError as exc:
        return jsonify({
            "success": False,
            "error": str(exc),
            "pichau_status": get_pichau_config_status(),
        }), 500
    except Exception as exc:
        return jsonify({
            "success": False,
            "error": f"Erro inesperado ao consultar a Pichau: {exc}",
            "pichau_status": get_pichau_config_status(),
        }), 500


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
