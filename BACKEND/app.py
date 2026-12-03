import hmac
import json
import os
import queue
import re
import threading
import time
import unicodedata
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
from power import recommended_psu_watts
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
# Recusa corpos de requisicao acima de 64 KB (HTTP 413).
app.config["MAX_CONTENT_LENGTH"] = 64 * 1024

# Limite de caracteres de uma mensagem do chat ou da simulacao.
MAX_MESSAGE_CHARS = 2000

# CORS so para o dominio oficial e para o servidor local. O site e servido
# pelo proprio Flask, entao o navegador nao precisa de CORS para funcionar;
# isto so impede que paginas de outros dominios usem a API (e a chave de IA).
DEFAULT_ALLOWED_ORIGINS = (
    "https://www.mydreampc.com.br,https://mydreampc.com.br,"
    "http://127.0.0.1:5000,http://localhost:5000"
)
ALLOWED_ORIGINS = [
    origin.strip()
    for origin in (os.getenv("ALLOWED_ORIGINS") or DEFAULT_ALLOWED_ORIGINS).split(",")
    if origin.strip()
]
# Paginas abertas no proprio computador em qualquer porta (ex.: Live Server
# do VS Code em 127.0.0.1:5500) tambem podem chamar a API local.
LOCAL_ORIGIN_PATTERN = r"^http://(localhost|127\.0\.0\.1)(:\d+)?$"
CORS(app, origins=[*ALLOWED_ORIGINS, LOCAL_ORIGIN_PATTERN])


@app.after_request
def add_security_headers(response):
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Content-Security-Policy", "frame-ancestors 'none'")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    return response


def read_json_object():
    """Retorna o corpo JSON como dicionario, ou None se nao for um objeto JSON."""
    dados = request.get_json(silent=True)
    return dados if isinstance(dados, dict) else None


def read_user_message(dados):
    """Valida o campo mensagem/message. Retorna (mensagem, erro)."""
    raw = dados.get("mensagem", dados.get("message"))
    if raw is None:
        raw = ""
    if not isinstance(raw, str):
        return None, "O campo 'mensagem' precisa ser um texto."
    mensagem = raw.strip()
    if not mensagem:
        return None, "Nenhuma mensagem foi enviada."
    if len(mensagem) > MAX_MESSAGE_CHARS:
        return None, f"A mensagem pode ter no maximo {MAX_MESSAGE_CHARS} caracteres."
    return mensagem, None


def read_conversation_id(dados):
    value = dados.get("conversation_id")
    return value.strip()[:128] if isinstance(value, str) else ""


def invalid_json_response():
    return jsonify({
        "success": False,
        "error": "Envie um objeto JSON, por exemplo {\"mensagem\": \"...\"}.",
    }), 400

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
    # inside the response budget and enforce the real deadline separately.
    timeout_seconds = get_float_env(("LLM_TIMEOUT_SECONDS",), 120.0, minimum=1.0, maximum=300.0)
    response_deadline_seconds = get_float_env(
        ("RESPONSE_DEADLINE_SECONDS",),
        120.0,
        minimum=3.0,
        maximum=300.0,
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
        # Sem timeout: espera o provedor responder pelo tempo que for preciso.
        open_kwargs = {"timeout": timeout_seconds} if timeout_seconds is not None else {}
        with urllib_request.urlopen(req, **open_kwargs) as response:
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
    default = 900 if response_mode == "technical_question" else 900
    configured = get_int_env(
        ("FAST_RESPONSE_MAX_TOKENS",),
        default,
        minimum=128,
        maximum=1800,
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
    cleaned = re.sub(r"(?m)^\s*\|.*\|\s*$", "", cleaned)
    cleaned = re.sub(r"(?m)^\s*\|?\s*:?-{3,}:?\s*(?:\|\s*:?-{3,}:?\s*)+\|?\s*$", "", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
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
    normalized_plain = _normalize_hardware_text(user_message)
    asks_definition = (
        "vrm" in normalized_plain
        and re.search(
            r"\b(o que e|oque e|oq e|que e|o que significa|para que serve|what is|what does)\s+(um\s+|o\s+)?vrm\b|\bvrm\s+(significa|serve|meaning)\b",
            normalized_plain,
        )
    )
    if asks_definition:
        if response_language == "en":
            return "\n\n".join([
                "VRM means Voltage Regulator Module.",
                (
                    "On a motherboard, the VRM converts the 12 V power from the PSU into the low, stable voltages the CPU needs. "
                    "It is made from parts such as MOSFETs or power stages, chokes, capacitors, and a controller."
                ),
                (
                    "A stronger VRM with good heatsinks matters more for high-power CPUs, long rendering workloads, unlocked/K processors, "
                    "and poor case airflow. For basic CPUs, a simpler VRM can be fine, but the exact motherboard model still matters."
                ),
            ])
        return "\n\n".join([
            "VRM significa Modulo Regulador de Tensao.",
            (
                "Na placa-mae, o VRM transforma os 12 V que chegam da fonte em tensoes bem menores e estaveis para alimentar o processador. "
                "Ele e formado por componentes como MOSFETs ou power stages, indutores, capacitores e controlador."
            ),
            (
                "Um VRM mais forte, com bons dissipadores, importa mais em CPUs de alto consumo, cargas longas, processadores K/desbloqueados "
                "e gabinetes com pouco fluxo de ar. Para CPUs simples, um VRM basico pode servir, mas o modelo exato da placa-mae ainda importa."
            ),
        ])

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


def build_local_cpu_for_motherboard_answer(user_message, memory_context="", response_language="pt"):
    """Answer CPU recommendation follow-ups for common entry-level chipsets."""
    normalized = _normalize_hardware_text(user_message)
    combined = _normalize_hardware_text(f"{user_message}\n{memory_context}")
    asks_cpu_choice = (
        any(term in normalized for term in ("processador", "cpu", "core"))
        and any(term in normalized for term in ("adequado", "melhor", "recomend", "qual", "escolh"))
        and any(term in normalized for term in ("placa", "placa-mae", "motherboard", "essa", "esta"))
    )
    if not asks_cpu_choice:
        return ""

    if re.search(r"\bh\s*-?\s*610\b", combined):
        if response_language == "en":
            return "\n\n".join([
                "For a basic H610 motherboard, the most appropriate CPU is usually a low-consumption non-K Core i5.",
                (
                    "Good targets are Core i5-12400F for the safest 12th-gen match, Core i5-13400F if BIOS support is confirmed, "
                    "or Core i5-14400F if the exact board has BIOS support for 14th gen and decent VRM airflow."
                ),
                (
                    "Do not describe H610 as only a 12th-gen platform: LGA1700 can cover 12th, 13th, and 14th-gen Intel Core CPUs, "
                    "but 13th/14th gen on 600-series boards depends on BIOS. Avoid K processors, Core i7/i9, and high sustained-power CPUs on basic H610."
                ),
            ])
        return "\n\n".join([
            "Para uma placa-mae H610 basica, o processador mais adequado normalmente e um Core i5 nao-K de consumo moderado.",
            (
                "Boas escolhas sao Core i5-12400F para a opcao mais tranquila de 12a geracao, Core i5-13400F se a BIOS tiver suporte, "
                "ou Core i5-14400F se o modelo exato da placa tiver BIOS para 14a geracao e airflow decente no VRM."
            ),
            (
                "Nao trate H610 como plataforma apenas de 12a geracao: LGA1700 pode atender Intel Core de 12a, 13a e 14a geracao, "
                "mas 13a/14a geracao em placas serie 600 depende de BIOS. Evite processadores K, Core i7/i9 e CPUs de alto consumo sustentado em H610 basica."
            ),
        ])

    if re.search(r"\bh\s*-?\s*810\b|\bh810m\b|\blga\s*1851\b", combined):
        if response_language == "en":
            return "\n\n".join([
                "For an entry-level H810/H810M LGA1851 board, the safest fit is a Core Ultra 5 or a moderate Core Ultra 7 non-K/F model.",
                (
                    "A Core Ultra 5 225F/245F is the more balanced choice. A Core Ultra 7 265F can be compatible, "
                    "but you should validate BIOS support, VRM cooling, and sustained-load behavior on the exact Gigabyte H810M H revision."
                ),
                "Avoid unlocked/K CPUs and Core Ultra 9-class loads on basic H810 boards.",
            ])
        return "\n\n".join([
            "Para uma H810/H810M LGA1851 de entrada, a escolha mais segura e um Core Ultra 5 ou um Core Ultra 7 nao-K/F moderado.",
            (
                "Um Core Ultra 5 225F/245F tende a ser mais equilibrado. O Core Ultra 7 265F pode ser compativel, "
                "mas vale validar BIOS, refrigeracao do VRM e comportamento em carga continua na revisao exata da Gigabyte H810M H."
            ),
            "Evite CPUs K/desbloqueadas e cargas de classe Core Ultra 9 em H810 basica.",
        ])

    return ""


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


def build_local_pcie_storage_answer(user_message, response_language="pt"):
    """Answer common PCIe/NVMe generation compatibility questions locally."""
    normalized = _normalize_hardware_text(user_message)
    mentions_storage = any(term in normalized for term in ("ssd", "nvme", "m.2", "armazenamento"))
    mentions_pcie = "pcie" in normalized or "pci-e" in normalized or "pci express" in normalized
    mentions_gen3 = bool(re.search(r"\b(?:3|3\.0|gen\s*3|geracao\s*3)\b", normalized))
    mentions_gen5 = bool(re.search(r"\b(?:5|5\.0|gen\s*5|geracao\s*5)\b", normalized))
    asks_fit = any(term in normalized for term in ("posso", "pode", "funciona", "compativ", "suporta", "colocar", "usar"))

    if not (mentions_storage and mentions_pcie and mentions_gen3 and mentions_gen5 and asks_fit):
        return ""

    if response_language == "en":
        return "\n\n".join([
            "Yes. A PCIe 3.0 NVMe SSD can be used in a PCIe 5.0 motherboard slot.",
            (
                "PCIe is backward and forward compatible: the SSD will work, but at PCIe 3.0 speed. "
                "You do not get PCIe 5.0 performance unless the SSD itself is PCIe 5.0."
            ),
            (
                "Just confirm the physical format, usually M.2 2280, and whether the slot supports NVMe PCIe SSDs. "
                "If the board has more than one M.2 slot, prefer the slot recommended in the motherboard manual."
            ),
        ])

    return "\n\n".join([
        "Sim. Voce pode colocar um SSD NVMe PCIe 3.0 em uma placa-mae com slot PCIe 5.0.",
        (
            "PCIe tem compatibilidade entre geracoes: o SSD vai funcionar, mas na velocidade do proprio SSD, ou seja, PCIe 3.0. "
            "Ele nao vira PCIe 5.0 por estar em uma placa mais nova."
        ),
        (
            "So confirme o formato fisico, normalmente M.2 2280, e se o slot M.2 da placa aceita SSD NVMe PCIe. "
            "Se a placa tiver mais de um slot M.2, use o slot recomendado no manual."
        ),
    ])


def build_chat_scope_answer(user_message, response_language="pt"):
    """Keep the chat focused on technical consulting, not full build simulation."""
    if response_language == "en":
        return "\n\n".join([
            "I can help as a technical PC-building consultant here, but I will not generate a full build with component selection, prices, totals, or shopping links in the chat.",
            "For a complete configured build, use the main DreamPC configurator. In this chat, send questions about socket compatibility, BIOS, VRM, PSU sizing, airflow, cooling, RAM standards, PCIe, bottlenecks, upgrades, or stability risks.",
        ])

    return "\n\n".join([
        "Posso te ajudar aqui como consultor tecnico de montagem de PC, mas nao vou gerar uma build completa com selecao de pecas, precos, total ou links de compra pelo chat.",
        "Para montar a configuracao completa, use o configurador principal do DreamPC. Neste chat, mande duvidas sobre socket, BIOS, VRM, fonte, airflow, refrigeracao, DDR4/DDR5, PCIe, gargalo, upgrade ou riscos de estabilidade.",
    ])


def _normalize_hardware_text(text):
    normalized = unicodedata.normalize("NFKD", str(text or "").lower())
    return "".join(char for char in normalized if not unicodedata.combining(char))


def _mentioned_rtx_4090(text):
    normalized = _normalize_hardware_text(text)
    return bool(re.search(r"\b(?:rtx\s*)?4090\b", normalized))


def _mentioned_rtx_3080(text):
    normalized = _normalize_hardware_text(text)
    return bool(re.search(r"\b(?:rtx\s*)?3080\b", normalized))


def _mentioned_i5_14400f(text):
    normalized = _normalize_hardware_text(text)
    return bool(re.search(r"\bi5[-\s]*14400f\b|\bcore\s+i5[-\s]*14400f\b", normalized))


def _mentioned_psu_watts(text):
    match = re.search(r"\b(\d{3,4})\s*w\b", _normalize_hardware_text(text))
    return int(match.group(1)) if match else None


def build_local_power_or_case_answer(user_message, memory_context="", response_language="pt"):
    """Answer common PSU/case safety questions deterministically."""
    normalized = _normalize_hardware_text(user_message)
    combined_context = f"{user_message}\n{memory_context}"
    mentions_4090 = _mentioned_rtx_4090(combined_context)
    mentions_3080 = _mentioned_rtx_3080(combined_context)
    mentions_i5_14400f = _mentioned_i5_14400f(combined_context)
    psu_watts = _mentioned_psu_watts(user_message)

    asks_psu = any(term in normalized for term in ("fonte", "psu", "aguenta", "watts", "w "))
    if mentions_4090 and psu_watts and asks_psu:
        recommended = recommended_psu_watts(450 + 150 + 70)
        if response_language == "en":
            return "\n\n".join([
                f"No. A {psu_watts} W PSU is not a safe match for an RTX 4090.",
                (
                    "The RTX 4090 alone can draw around 450 W under heavy load, and the rest of the PC still needs power. "
                    "Transient spikes, CPU boost, motherboard, RAM, SSDs, fans, and efficiency headroom make 600 W too tight."
                ),
                (
                    f"Use at least 850 W with a modest CPU, and {recommended} W is the safer target with a high-end CPU. "
                    "Prefer a high-quality ATX 3.0/3.1 unit with native 12VHPWR or 12V-2x6 cabling, and do not use SATA/Molex adapters."
                ),
            ])
        return "\n\n".join([
            f"Nao. Uma fonte de {psu_watts} W nao e uma escolha segura para uma RTX 4090.",
            (
                "A RTX 4090 sozinha pode chegar perto de 450 W em carga pesada, e o restante do PC ainda consome energia. "
                "Com picos transientes, boost do processador, placa-mae, RAM, SSDs, fans e margem de eficiencia, 600 W fica apertado demais."
            ),
            (
                f"Eu usaria no minimo 850 W com um processador moderado, e {recommended} W e a escolha mais segura com CPU high-end. "
                "Prefira uma fonte de boa qualidade ATX 3.0/3.1 com cabo 12VHPWR ou 12V-2x6 nativo, sem adaptador SATA/Molex."
            ),
        ])

    if mentions_3080 and mentions_i5_14400f and psu_watts and asks_psu:
        estimated = 320 + 65 + 70
        recommended = recommended_psu_watts(estimated)
        enough = psu_watts >= recommended
        if response_language == "en":
            if enough:
                return "\n\n".join([
                    f"Yes. A good-quality {psu_watts} W power supply is enough for an RTX 3080 with a Core i5-14400F.",
                    (
                        f"This combination is around {estimated} W estimated peak for GPU, CPU, and the rest of the system. "
                        f"With the automatic 30-35% safety margin, the recommended target is about {recommended} W, so {psu_watts} W has room."
                    ),
                    (
                        "Still verify the exact PSU model: strong +12 V capacity, PCIe power connectors for your RTX 3080, "
                        "proper protections, and decent platform quality matter as much as the wattage label."
                    ),
                ])
            return "\n\n".join([
                f"I would not recommend a {psu_watts} W power supply for an RTX 3080 with a Core i5-14400F.",
                (
                    f"The estimated peak is around {estimated} W, and with the automatic 30-35% safety margin "
                    f"the target is about {recommended} W."
                ),
                "Use a good-quality unit at or above that target, with the required PCIe power connectors.",
            ])
        if enough:
            return "\n\n".join([
                f"Sim. Uma fonte de {psu_watts} W de boa qualidade aguenta uma RTX 3080 com Core i5-14400F.",
                (
                    f"Essa combinacao fica perto de {estimated} W de pico estimado para GPU, CPU e o restante do sistema. "
                    f"Com margem automatica de seguranca de 30-35%, o alvo recomendado fica em torno de {recommended} W, entao {psu_watts} W tem folga."
                ),
                (
                    "Mesmo assim, confirme o modelo exato da fonte: capacidade forte na linha +12 V, conectores PCIe para a RTX 3080, "
                    "protecoes eletricas e qualidade da plataforma importam tanto quanto a potencia escrita na etiqueta."
                ),
            ])
        return "\n\n".join([
            f"Eu nao recomendaria uma fonte de {psu_watts} W para RTX 3080 com Core i5-14400F.",
            (
                f"O pico estimado fica perto de {estimated} W e, com margem automatica de seguranca de 30-35%, "
                f"o alvo recomendado fica em torno de {recommended} W."
            ),
            "Use uma fonte de boa qualidade nessa faixa ou acima, com os conectores PCIe exigidos pela placa.",
        ])

    asks_case_fit = any(
        term in normalized
        for term in ("cabe", "caber", "encaixa", "encaixar", "gabinete", "mini tower", "minitower")
    )
    if mentions_4090 and asks_case_fit:
        if response_language == "en":
            return "\n\n".join([
                "I would not assume an RTX 4090 fits in a mini tower without checking the exact case and exact GPU model.",
                (
                    "Many RTX 4090 cards are very long and thick, often around 3 to 4 slots. You need to confirm GPU clearance in millimeters, "
                    "available slot thickness, PSU/cable space for the 12VHPWR or 12V-2x6 connector, and front fan or radiator clearance."
                ),
                "Technical recommendation: treat it as manual validation. Send the exact case model and the exact RTX 4090 model to confirm fit.",
            ])
        return "\n\n".join([
            "Eu nao assumiria que uma RTX 4090 cabe em um gabinete mini tower sem conferir o modelo exato do gabinete e da placa.",
            (
                "Muitas RTX 4090 sao muito longas e grossas, frequentemente ocupando 3 a 4 slots. Precisa conferir o comprimento maximo de GPU em milimetros, "
                "a espessura disponivel, o espaco para o cabo 12VHPWR ou 12V-2x6 e se fans ou radiador frontal reduzem o clearance."
            ),
            "Recomendacao tecnica: trate como validacao manual. Me mande o modelo exato do gabinete e o modelo exato da RTX 4090 para confirmar.",
        ])

    return ""


def fast_timeout_fallback(response_mode, user_message, catalog_bundle, simulation_report, response_language):
    local_vrm_answer = build_local_vrm_answer(user_message, response_language)
    if local_vrm_answer:
        return local_vrm_answer
    if response_mode == "technical_question":
        local_answer = build_local_technical_answer(user_message, catalog_bundle, response_language)
        if local_answer:
            return local_answer
    if response_mode in {"new_build", "component_change"}:
        return build_chat_scope_answer(user_message, response_language)
    if response_language == "en":
        return "The external AI service could not answer this question right now. Please try again."
    return "O servico externo de IA nao conseguiu responder agora. Tente enviar a pergunta novamente."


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
    response_deadline = float(settings.get("response_deadline_seconds") or 30.0)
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
        include_build=False,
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

    resposta = build_local_power_or_case_answer(mensagem_usuario, memory_context, response_language)
    if resposta:
        return resposta, model_name, catalog_results, catalog_bundle, simulation_report, rag_results, intel_result, amd_result, newegg_result, newegg_status, newegg_keyword

    resposta = build_local_cpu_for_motherboard_answer(mensagem_usuario, memory_context, response_language)
    if resposta:
        return resposta, model_name, catalog_results, catalog_bundle, simulation_report, rag_results, intel_result, amd_result, newegg_result, newegg_status, newegg_keyword

    resposta = build_local_pcie_storage_answer(mensagem_usuario, response_language)
    if resposta:
        return resposta, model_name, catalog_results, catalog_bundle, simulation_report, rag_results, intel_result, amd_result, newegg_result, newegg_status, newegg_keyword

    if response_mode == "technical_question":
        resposta = build_local_technical_answer(mensagem_usuario, catalog_bundle, response_language)
        if resposta:
            return resposta, model_name, catalog_results, catalog_bundle, simulation_report, rag_results, intel_result, amd_result, newegg_result, newegg_status, newegg_keyword

    if response_mode == "new_build":
        resposta = build_chat_scope_answer(mensagem_usuario, response_language)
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
    amazon_context = "Modo consultor tecnico: nao use ofertas, links de compra, precos ou total de build nesta resposta."
    newegg_context = "Modo consultor tecnico: nao consulte Newegg nem trate precos no chat."

    price_integrations_enabled = False
    if price_integrations_enabled and market == "US" and is_newegg_configured():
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
    # default temperature raised slightly to reduce hallucinations while keeping some variability
    temperature = 0.2

    response_format = (
        "REGRAS DO CONSULTOR TECNICO DREAMPC:\n"
        "- Responda somente duvidas tecnicas sobre montagem, upgrade, compatibilidade, estabilidade, refrigeracao e diagnostico de PCs.\n"
        "- Nao monte build completa, nao selecione lista completa de pecas, nao calcule orcamento, nao mostre total e nao gere links de compra.\n"
        "- Se o usuario pedir uma build, preco total ou configuracao por orcamento, explique que essa funcao fica no configurador principal do DreamPC e ofereca ajuda tecnica sobre os criterios da montagem.\n"
        "- Pode analisar pecas citadas pelo usuario quanto a socket, BIOS, VRM, DDR4/DDR5, PCIe, fonte, conectores, airflow, espaco fisico, gargalo e riscos de estabilidade.\n"
        "- Use os contextos recebidos apenas como apoio tecnico. Nao exponha nomes internos como backend, banco de dados ou catalogo local.\n"
        "- Se uma especificacao essencial nao estiver clara, diga exatamente o que precisa ser confirmado no modelo/revisao da peca.\n"
        "- Nao invente preco, disponibilidade, SKU, marca ou produto. Evite tabelas Markdown e titulos com #.\n"
        "- Escreva em linguagem natural, direta e util, com uma recomendacao tecnica clara no final."
    )

    payload = {
        "model": model_name,
        "messages": [
            {
                "role": "system",
                "content": (
                    "Voce e o consultor tecnico do DreamPC para duvidas sobre montagem de computadores. "
                    "Seu escopo e explicar, diagnosticar e orientar tecnicamente sobre pecas citadas pelo usuario. "
                    "Nao atue como configurador automatico: nao gere build completa, nao calcule orcamento, nao some total e nao forneca links de compra. "
                    "Quando o usuario pedir montagem completa ou preco total, direcione para o configurador principal e ofereca ajuda com os criterios tecnicos da escolha. "
                    "Use o contexto recebido apenas para apoiar analises tecnicas e nunca exponha dados internos ao usuario."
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
                    "Responda a pergunta atual como consultoria tecnica. "
                    "Nunca gere ou repita uma build completa, mesmo se a mensagem mencionar orcamento, jogo, resolucao ou objetivo de uso. "
                    "Use esses detalhes apenas para explicar criterios tecnicos de escolha e riscos de compatibilidade."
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

    try:
        # Sem limite de tempo: aguarda a resposta completa do provedor.
        response_data = request_model_completion(payload, settings)
        resposta, _finish_reason = extract_model_answer(response_data)
    except Exception as exc:
        app.logger.warning("Falha no provedor de IA (%s): %r", settings.get("provider"), exc)
        if "HTTP 401" in str(exc):
            # Chave recusada pelo provedor: avisa o motivo real em vez da
            # mensagem generica, para facilitar o diagnostico.
            resposta = (
                f"The {settings.get('provider')} API key was rejected (HTTP 401). "
                "Create a new key and update it in BACKEND/.env or in the deploy environment variables."
                if response_language == "en"
                else f"A chave da API do {settings.get('provider')} foi recusada pelo provedor (HTTP 401). "
                "Gere uma chave nova e atualize o BACKEND/.env ou as variaveis de ambiente do deploy."
            )
        else:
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

    dados = read_json_object()
    if dados is None:
        return invalid_json_response()
    mensagem_usuario, message_error = read_user_message(dados)
    if message_error:
        return jsonify({"success": False, "error": message_error}), 400
    conversation_id = read_conversation_id(dados)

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
        memory_state = (
            conversation_memory.save_technical_context(conversation_id, mensagem_usuario)
            if conversation_id
            else previous_state
        )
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
    dados = read_json_object()
    if dados is None:
        return invalid_json_response()
    conversation_id = read_conversation_id(dados)
    if not conversation_id:
        return jsonify({"success": False, "error": "conversation_id nao informado."}), 400
    conversation_memory.clear(conversation_id)
    return jsonify({"success": True, "memory_active": False})


@app.route("/simulate/analyze", methods=["POST"])
def simulate_analyze():
    dados = read_json_object()
    if dados is None:
        return invalid_json_response()
    mensagem_usuario, message_error = read_user_message(dados)
    if message_error:
        return jsonify({"success": False, "error": message_error}), 400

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
    # Rota administrativa: so funciona com o token definido em ADMIN_TOKEN,
    # enviado no cabecalho "Authorization: Bearer <token>". Sem ADMIN_TOKEN
    # configurado, a rota fica desligada.
    admin_token = (os.getenv("ADMIN_TOKEN") or "").strip()
    if not admin_token:
        return jsonify({"success": False, "error": "Rota administrativa desativada."}), 403
    sent_token = (request.headers.get("Authorization") or "").removeprefix("Bearer ").strip()
    if not hmac.compare_digest(sent_token.encode("utf-8"), admin_token.encode("utf-8")):
        return jsonify({"success": False, "error": "Nao autorizado."}), 401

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
    # Debug so quando pedido explicitamente (FLASK_DEBUG=1); nunca por padrao.
    debug_enabled = (os.getenv("FLASK_DEBUG") or "").strip().lower() in {"1", "true", "yes", "sim"}
    app.run(host="127.0.0.1", port=5000, debug=debug_enabled)
