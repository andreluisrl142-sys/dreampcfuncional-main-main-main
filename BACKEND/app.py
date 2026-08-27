import json
import os
import re
from urllib import error, request as urllib_request

from dotenv import load_dotenv
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from connection import get_catalog_bundle, rebuild_local_catalog, search_catalog, summarize_bundle, summarize_results
from pricing import format_brl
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
from simulations import build_simulation_report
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
    timeout_seconds = int((os.getenv("LLM_TIMEOUT_SECONDS") or "10").strip())
    if provider == "openrouter":
        return {
            "provider": provider,
            "api_key": (os.getenv("OPENROUTER_API_KEY") or "").strip().strip('"').strip("'"),
            "model": (os.getenv("OPENROUTER_MODEL") or "deepseek/deepseek-v4-flash-0731").strip(),
            "url": "https://openrouter.ai/api/v1/chat/completions",
            "timeout_seconds": timeout_seconds,
            "reasoning_enabled": (os.getenv("OPENROUTER_REASONING") or "false").strip().lower() in {"1", "true", "yes", "sim"},
        }

    groq_api_key = (os.getenv("GROQ_API_KEY") or "").strip().strip('"').strip("'")
    model_name = (os.getenv("GROQ_MODEL") or "openai/gpt-oss-20b").strip()
    return {
        "provider": "groq",
        "api_key": groq_api_key,
        "model": model_name,
        "url": "https://api.groq.com/openai/v1/chat/completions",
        "timeout_seconds": timeout_seconds,
        "reasoning_enabled": False,
    }


def get_env_config_summary():
    settings = get_model_settings()
    return {
        "provider": settings["provider"],
        "model": settings["model"],
        "has_groq_key": bool((os.getenv("GROQ_API_KEY") or "").strip()),
        "has_openrouter_key": bool((os.getenv("OPENROUTER_API_KEY") or "").strip()),
        "has_active_provider_key": bool(settings["api_key"]),
    }


def is_likely_api_key(provider, api_key):
    expected_prefix = "sk-or-" if provider == "openrouter" else "gsk_"
    return api_key.startswith(expected_prefix)


def request_model_completion(payload, settings):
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
        with urllib_request.urlopen(req, timeout=settings.get("timeout_seconds", 20)) as response:
            return json.loads(response.read().decode("utf-8"))
    except error.HTTPError as exc:
        error_body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"{settings['provider']} HTTP {exc.code}: {error_body}") from exc
    except error.URLError as exc:
        raise RuntimeError(f"Falha ao conectar com a API {settings['provider']}: {exc.reason}") from exc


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


def build_local_fallback_answer(simulation_report):
    build_options = (simulation_report or {}).get("build_options") or []
    if not build_options:
        return ""

    build = build_options[0]
    parts = build.get("parts") or {}
    prices = build.get("prices") or {}
    part_details = build.get("part_details") or build.get("_raw_parts") or {}
    simulations = build.get("simulations") or {}

    rule_errors = build.get("rule_errors") or []
    if rule_errors:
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

    summary_parts = []
    if cpu_board.get("status"):
        summary_parts.append(f"CPU/placa-mae {cpu_board['status']}")
    if ram.get("status"):
        summary_parts.append(f"RAM {ram['status']}")
    if ssd.get("status"):
        summary_parts.append(f"SSD {ssd['status']}")
    if psu.get("estimated_power_watts") and psu.get("recommended_watts"):
        summary_parts.append(
            f"fonte adequada para consumo estimado de {psu['estimated_power_watts']}W "
            f"com recomendacao de {psu['recommended_watts']}W"
        )
    if bottleneck.get("status"):
        summary_parts.append(f"gargalo: {bottleneck['status']}")

    lines = ["Para esse orcamento, eu montaria essa build:", ""]
    component_order = (
        ("CPU", "PROCESSADOR"),
        ("GPU", "PLACA DE VIDEO"),
        ("RAM", "RAM"),
        ("Armazenamento", "SSD"),
        ("Placa-Mae", "PLACA MAE"),
        ("Fonte", "FONTE"),
    )
    amazon_total = build.get("amazon_known_total_brl")
    amazon_offers = build.get("amazon_offers") or {}

    for category, title in component_order:
        if category == "GPU" and build.get("integrated_graphics"):
            name = f"Video integrado do processador ({build['integrated_graphics']})"
            price = "Incluido no processador"
        else:
            name = parts.get(category) or "Nao disponivel"
            price = prices.get(category) or "Nao disponivel"
        lines.append(f"{title}: {name}")

        raw_item = part_details.get(category) or {}
        if category == "RAM":
            ram_type = raw_item.get("ram_type")
            ram_speed = raw_item.get("ram_speed_mhz")
            if ram_type:
                lines.append(f"Padrao da RAM: {ram_type}")
            if ram_speed is not None:
                lines.append(f"Frequencia da RAM: {ram_speed}MHz")
        elif category == "Placa-Mae":
            board_text = f"{raw_item.get('name', '')} {raw_item.get('type', '')}".upper()
            board_ram_type = raw_item.get("ram_type")
            if not board_ram_type:
                match = re.search(r"\bDDR[45]\b", board_text)
                board_ram_type = match.group(0) if match else None
            if board_ram_type:
                lines.append(f"Padrao da placa-mae: {board_ram_type}")

        amazon_offer = amazon_offers.get(category) or find_amazon_offer(amazon_lookup_name(name, category, raw_item), category)
        if amazon_offer and amazon_offer.get("price_brl") is not None:
            lines.append(f"Preco real Amazon: {format_brl_from_number(amazon_offer['price_brl'])}")
        elif price != "Nao disponivel":
            usd_price = re.sub(r"\s*\(R\$.*\)$", "", price)
            lines.append(f"Preco estimado em USD: {usd_price}")
        if amazon_offer and amazon_offer.get("url"):
            lines.append(f"Link de compra: {amazon_offer['url']}")
        if amazon_offer and amazon_offer.get("note"):
            lines.append(f"Observacao: {amazon_offer['note']}")
        lines.append("")

    if amazon_total:
        lines.append(f"Subtotal Amazon encontrado: {format_brl_from_number(amazon_total)}")
    elif build.get("total_usd") is not None:
        lines.append(f"Total estimado em USD: US$ {build['total_usd']}")
    else:
        lines.append("Total aproximado: Nao disponivel")

    if build.get("budget_excess_brl") is not None:
        lines.append(f"Orcamento: excede em R$ {build['budget_excess_brl']:.2f}.")

    if build.get("budget_rules_reason") == "integrated_graphics":
        lines.append(
            "Como esta build usa os graficos integrados do processador e nao inclui GPU dedicada, "
            "a regra de reservar 40% a 50% do orcamento para a placa de video nao se aplica."
        )
    elif build.get("budget_rules_status") == "not_applicable":
        lines.append(
            "Nao recebi um orcamento, entao montei com base no equilibrio geral. "
            "Diga um valor se quiser que eu ajuste a proporcao entre CPU e GPU."
        )

    warnings = build.get("warnings") or []
    if warnings:
        lines.append("Avisos:")
        lines.extend(f"- {warning}" for warning in warnings)

    if summary_parts:
        lines.append("Simulacao DreamPC: " + "; ".join(summary_parts) + ".")

    lines.append("")
    lines.append(
        "Essa configuracao fica bem equilibrada para Full HD e nao forca a fonte, a placa-mae ou a memoria."
    )
    if parts.get("GPU") and parts.get("CPU"):
        lines.append(
            "Quer que eu ajuste essa build para algum jogo especifico, para NVIDIA/RTX, ou para deixar mais barata?"
        )

    return "\n".join(lines).strip()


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
    settings = get_model_settings()
    model_name = settings["model"]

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
    try:
        intel_result = fetch_intel_specifications(mensagem_usuario, catalog_bundle)
    except Exception:
        intel_result = None
    intel_context = summarize_intel_context(intel_result)
    amd_result = None
    try:
        amd_result = fetch_amd_specifications(mensagem_usuario, catalog_bundle)
    except Exception:
        amd_result = None
    amd_context = summarize_amd_context(amd_result)
    newegg_result = None
    newegg_keyword = None
    newegg_status = get_newegg_config_status()
    amazon_context = amazon_ram_context(mensagem_usuario)
    newegg_context = (
        "Integracao com Newegg nao configurada no momento. "
        f"Variaveis ausentes: {', '.join(newegg_status['missing'])}. "
        "Responda usando o catalogo local e deixe claro quando os precos forem apenas do catalogo interno."
    )

    if is_newegg_configured():
        try:
            newegg_keyword = build_newegg_keyword(mensagem_usuario, catalog_bundle)
            newegg_result = search_newegg_products(newegg_keyword, country="USA", limit=5)
            newegg_context = summarize_newegg_products(newegg_result)
        except Exception as exc:
            newegg_context = (
                "A consulta de precos na Newegg falhou nesta tentativa. "
                f"Detalhe tecnico: {exc}"
            )

    if should_use_local_build_answer(response_mode, simulation_report):
        resposta = build_local_fallback_answer(simulation_report)
        return resposta, model_name, catalog_results, catalog_bundle, simulation_report, rag_results, intel_result, amd_result, newegg_result, newegg_status, newegg_keyword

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
        "Simulacao DreamPC: CPU/placa-mae ..., RAM ..., SSD ..., fonte/consumo ..., gargalo ...\n\n"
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
        "- Ao apresentar a build, inclua uma linha 'Simulacao DreamPC' citando compatibilidade CPU/placa-mae, RAM, SSD, fonte/consumo e gargalo.\n"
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
        "- Atue como consultor de hardware, em portugues natural e direto.\n"
        "- Use somente produtos, nomes, especificacoes e precos presentes nos contextos recebidos.\n"
        "- Nao invente SKU, marca, produto, preco ou alegacao de disponibilidade.\n"
        "- Respeite orcamento, marca solicitada e pecas que o usuario disser literalmente que possui.\n"
        "- Trate itens recuperados como candidatos do backend, nunca como escolhas feitas pelo usuario.\n"
        "- Valide socket, RAM, PCIe, VRM, consumo, fonte, conectores, refrigeracao e espaco fisico quando aplicavel.\n"
        "- Precos de origem estao em USD; converta para BRL somente pela cotacao fixa recebida.\n"
        "- Quando o contexto trouxer preco real da Amazon em BRL e link de afiliado, mostre esses dados logo abaixo do componente.\n"
        "- Se nao houver preco real da Amazon ou link de afiliado para uma peca, simplesmente nao cite esse campo; nunca escreva que preco em BRL ou link de afiliado nao esta disponivel.\n"
        "- Para RAM, repasse exatamente o padrao DDR4 ou DDR5 e a frequencia cadastrada; nao invente frequencias que nao estejam no componente recebido.\n"
        "- Para placa-mae LGA1700, confira se a versao DDR4/DDR5 da placa bate com a RAM selecionada; B760 DDR4 nao aceita RAM DDR5 e B760 DDR5 nao aceita RAM DDR4.\n"
        "- Para uma peca unica, responda com conclusao, preco disponivel, compatibilidade e recomendacao pratica.\n"
        "- Para montagem, entregue uma unica build com PROCESSADOR, PLACA DE VIDEO, RAM, SSD, PLACA MAE e FONTE.\n"
        "- Para orcamento perto de R$ 5.000 com pedido de RTX/NVIDIA, recomende somente RTX 3050, RTX 3060, RTX 4060 ou RTX 5060 de 8 GB se estiverem no contexto; nao use RTX 2070, RTX 4070, RTX 4080, RTX 5070 ou RTX 5080 nesse orcamento.\n"
        "- Para orcamento perto de R$ 5.000 sem marca NVIDIA obrigatoria, RX 6600, RX 7600 e RX 7600 XT sao alternativas AMD aceitaveis quando estiverem no contexto e couberem no preco.\n"
        "- Coloque o preco logo abaixo de cada componente e inclua total e uma linha Simulacao DreamPC.\n"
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
                    "Use primeiro os dados do catalogo local enviados pelo backend. "
                    "Quando houver resultados da Newegg, use-os como segunda fonte para apoiar preco e disponibilidade. "
                    "Nao diga que acessou banco de dados diretamente. "
                    "Se nao houver item suficiente no catalogo, deixe isso claro e responda com cautela. "
                    "Use conhecimento tecnico apenas para explicar compatibilidade, gargalo e limitacoes; nao use conhecimento externo para criar nomes, precos, exemplos de modelos ou pecas fora do contexto enviado.\n"
                    "As pecas listadas no contexto do backend sao candidatas calculadas, nao indicacoes do usuario. "
                    "Nunca diga que o usuario indicou, escolheu, citou ou ja possui uma GPU/peca a menos que isso apareca literalmente na mensagem do usuario. "
                    "Nunca responda em bloco unico de texto. "
                    "Todos os precos de origem estao em USD e o backend fornece a conversao para BRL usando a cotacao fixa configurada. "
                    "Os dados tecnicos recebidos do backend servem para raciocinio interno e nao devem ser copiados no formato bruto chave=valor. "
                    "Transforme esses atributos em explicacoes naturais e limpas para o usuario final. "
                    "Nao use tabelas Markdown, barras verticais de coluna, titulos com #/##/### ou nomes de pecas em negrito. "
                    "Escreva em formato de lista simples com linhas como 'Processador:', 'Placa de video:' e 'Fonte:'. "
                    "Nunca use 'preco tipico', 'valor medio' ou estimativas fora do contexto. Use apenas a conversao para BRL calculada pelo backend com a cotacao fixa configurada. "
                    "Se a build ficar acima do orcamento informado, nao trate como recomendacao final; proponha ajuste ou diga que nao ha configuracao recomendavel dentro do limite com o catalogo atual. "
                    "Ao montar configuracoes, priorize coerencia tecnica: socket compativel, memoria compativel, SSD alinhado ao pedido, cooler adequado e fonte dimensionada com bom senso. "
                    "Para pedidos de montagem, responda com somente uma build principal, com os rotulos PROCESSADOR, PLACA DE VIDEO, RAM, SSD, PLACA MAE e FONTE, e preco logo abaixo de cada componente. "
                    "Para preco de uma unica peca, nao use formato de build; use a categoria correta da peca. Memoria RAM nunca deve ser rotulada como Processador. "
                    "Use uma linha de Simulacao DreamPC com CPU/placa-mae, RAM, SSD, fonte/consumo e gargalo. "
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
                "content": (
                    f"INTENCAO DA MENSAGEM: {response_mode}. "
                    "Se a intencao nao for new_build nem component_change, responda somente a pergunta atual "
                    "usando a build memorizada e nunca gere ou repita uma build completa. "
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
        "max_tokens": 1024,
    }
    if settings["provider"] == "openrouter" and settings.get("reasoning_enabled"):
        payload["reasoning"] = {"enabled": True}

    response_data = request_model_completion(payload, settings)
    resposta, finish_reason = extract_model_answer(response_data)

    if not resposta and finish_reason == "length":
        retry_payload = dict(payload)
        retry_payload["max_tokens"] = 1024
        retry_instruction = {
            "role": "system",
            "content": "Responda de forma direta, curta e completa. Use no maximo 350 palavras.",
        }
        retry_payload["messages"] = payload["messages"][:-1] + [
            retry_instruction,
            payload["messages"][-1],
        ]
        response_data = request_model_completion(retry_payload, settings)
        resposta, finish_reason = extract_model_answer(response_data)

    if not resposta and finish_reason == "length":
        resposta = build_local_fallback_answer(simulation_report)

    if not resposta:
        raise RuntimeError(
            f"A API {settings['provider']} nao gerou texto de resposta"
            + (f" (motivo de termino: {finish_reason})." if finish_reason else ".")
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
