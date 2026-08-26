import re
import threading
import time
import unicodedata
from html.parser import HTMLParser
from urllib.parse import urlparse

import requests


ALLOWED_HOSTS = {"www.intel.com.br", "intel.com.br"}
CACHE_TTL_SECONDS = 24 * 60 * 60
INTEL_PRODUCTS = {
    "i5-14600k": "https://www.intel.com.br/content/www/br/pt/products/sku/236799/intel-core-i5-processor-14600k-24m-cache-up-to-5-30-ghz/specifications.html",
    "i7-14700k": "https://www.intel.com.br/content/www/br/pt/products/sku/236783/intel-core-i7-processor-14700k-33m-cache-up-to-5-60-ghz/specifications.html",
    "i9-14900k": "https://www.intel.com.br/content/www/br/pt/products/sku/236773/intel-core-i9-processor-14900k-36m-cache-up-to-6-ghz/specifications.html",
}
OFFICIAL_SNAPSHOTS = {
    "i5-14600k": {
        "cores": "14", "threads": "20", "max_turbo": "5.3 ghz",
        "cache": "24 mb intel smart cache", "base_power": "125 w",
        "max_turbo_power": "181 w", "socket": "fclga1700",
        "memory": "ddr5 5600 mt/s; ddr4 3200 mt/s",
    },
}


class _TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        value = " ".join(data.split())
        if value:
            self.parts.append(value)


_cache = {}
_cache_lock = threading.Lock()


def _normalize(text):
    value = unicodedata.normalize("NFKD", str(text or "").lower())
    return "".join(char for char in value if not unicodedata.combining(char))


def detect_intel_model(message, catalog_bundle=None):
    candidates = [str(message or "")]
    cpu_items = (catalog_bundle or {}).get("CPU") or []
    candidates.extend(str(item.get("name") or "") for item in cpu_items[:1])
    joined = _normalize(" ".join(candidates))
    match = re.search(r"\bi([3579])[- ]?(\d{4,5})(k|kf|f|ks|t)?\b", joined)
    if not match:
        return None
    suffix = match.group(3) or ""
    return f"i{match.group(1)}-{match.group(2)}{suffix}"


def _extract_value(text, labels, value_pattern):
    for label in labels:
        match = re.search(rf"{label}\s+({value_pattern})", text, flags=re.IGNORECASE)
        if match:
            return match.group(1).strip()
    return None


def parse_intel_specifications(html_text):
    parser = _TextExtractor()
    parser.feed(html_text)
    text = " ".join(parser.parts)
    normalized = _normalize(text)

    specs = {
        "cores": _extract_value(normalized, ("numero de nucleos",), r"\d+"),
        "threads": _extract_value(normalized, ("total de threads",), r"\d+"),
        "max_turbo": _extract_value(normalized, ("frequencia turbo max", "frequencia turbo maxima"), r"[\d.,]+\s*ghz"),
        "cache": _extract_value(normalized, ("cache",), r"[\d.,]+\s*mb(?:\s+intel smart cache)?"),
        "base_power": _extract_value(normalized, ("potencia basica do processador",), r"\d+\s*w"),
        "max_turbo_power": _extract_value(normalized, ("energia turbo maxima", "potencia turbo maxima"), r"\d+\s*w"),
        "socket": _extract_value(normalized, ("soquetes suportados", "sockets suportados"), r"f?clga\d+"),
    }
    memory_match = re.search(r"tipos de memoria\s+(up to ddr5\s+\d+\s*mt/s\s+up to ddr4\s+\d+\s*mt/s)", normalized)
    if memory_match:
        specs["memory"] = memory_match.group(1)
    return {key: value for key, value in specs.items() if value}


def fetch_intel_specifications(message, catalog_bundle=None, timeout=5):
    model = detect_intel_model(message, catalog_bundle)
    url = INTEL_PRODUCTS.get(model)
    if not model or not url:
        return None

    now = time.time()
    with _cache_lock:
        cached = _cache.get(model)
        if cached and now - cached["cached_at"] < CACHE_TTL_SECONDS:
            return dict(cached["result"])

    retrieval = "live"
    try:
        response = requests.get(url, timeout=timeout, headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.7",
        })
        response.raise_for_status()
        final_host = (urlparse(response.url).hostname or "").lower()
        if final_host not in ALLOWED_HOSTS:
            raise ValueError("Redirecionamento recusado: dominio fora da lista Intel permitida.")
        specs = parse_intel_specifications(response.text)
    except requests.RequestException:
        specs = dict(OFFICIAL_SNAPSHOTS.get(model) or {})
        retrieval = "official_snapshot"
    if not specs:
        return None
    result = {
        "model": model,
        "source": "Intel Product Specifications",
        "url": url,
        "retrieval": retrieval,
        "specifications": specs,
    }
    with _cache_lock:
        _cache[model] = {"cached_at": now, "result": result}
    return dict(result)


def summarize_intel_context(result):
    if not result:
        return "Fonte Intel ARK: nenhuma especificacao oficial foi recuperada nesta consulta."
    lines = [
        "ESPECIFICACOES OFICIAIS RECUPERADAS DA INTEL:",
        "Use somente os campos abaixo. Nao complete campos ausentes por inferencia.",
        f"Modelo: {result['model']}",
    ]
    labels = {
        "cores": "Nucleos", "threads": "Threads", "max_turbo": "Turbo maximo",
        "cache": "Cache", "base_power": "Potencia basica", "max_turbo_power": "Potencia turbo maxima",
        "socket": "Socket", "memory": "Memoria",
    }
    for key, value in result["specifications"].items():
        lines.append(f"{labels.get(key, key)}: {value}")
    lines.append(f"Fonte oficial: {result['url']}")
    return "\n".join(lines)
