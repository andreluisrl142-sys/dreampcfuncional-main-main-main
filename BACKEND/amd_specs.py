import re
import threading
import time
import unicodedata
from html.parser import HTMLParser
from urllib.parse import urlparse

import requests


ALLOWED_HOSTS = {"www.amd.com", "amd.com"}
CACHE_TTL_SECONDS = 24 * 60 * 60
AMD_PRODUCTS = {
    "ryzen 5 5500": "https://www.amd.com/en/products/processors/desktops/ryzen/5000-series/amd-ryzen-5-5500.html",
    "ryzen 5 5600": "https://www.amd.com/en/products/processors/desktops/ryzen/5000-series/amd-ryzen-5-5600.html",
    "ryzen 5 5600x": "https://www.amd.com/en/products/processors/desktops/ryzen/5000-series/amd-ryzen-5-5600x.html",
    "ryzen 5 5600g": "https://www.amd.com/en/products/processors/desktops/ryzen/5000-series/amd-ryzen-5-5600g.html",
    "ryzen 5 5600gt": "https://www.amd.com/en/products/processors/desktops/ryzen/5000-series/amd-ryzen-5-5600gt.html",
    "ryzen 7 5700": "https://www.amd.com/en/products/processors/desktops/ryzen/5000-series/amd-ryzen-7-5700.html",
    "ryzen 7 5700x": "https://www.amd.com/en/products/processors/desktops/ryzen/5000-series/amd-ryzen-7-5700x.html",
    "ryzen 7 5700g": "https://www.amd.com/en/products/processors/desktops/ryzen/5000-series/amd-ryzen-7-5700g.html",
    "ryzen 7 5800x": "https://www.amd.com/en/products/processors/desktops/ryzen/5000-series/amd-ryzen-7-5800x.html",
    "ryzen 7 5800x3d": "https://www.amd.com/en/products/processors/desktops/ryzen/5000-series/amd-ryzen-7-5800x3d.html",
    "ryzen 5 7600": "https://www.amd.com/en/products/processors/desktops/ryzen/7000-series/amd-ryzen-5-7600.html",
    "ryzen 5 7600x": "https://www.amd.com/en/products/processors/desktops/ryzen/7000-series/amd-ryzen-5-7600x.html",
    "ryzen 7 7700": "https://www.amd.com/en/products/processors/desktops/ryzen/7000-series/amd-ryzen-7-7700.html",
    "ryzen 7 7700x": "https://www.amd.com/en/products/processors/desktops/ryzen/7000-series/amd-ryzen-7-7700x.html",
    "ryzen 7 7800x3d": "https://www.amd.com/en/products/processors/desktops/ryzen/7000-series/amd-ryzen-7-7800x3d.html",
    "ryzen 9 7900x": "https://www.amd.com/en/products/processors/desktops/ryzen/7000-series/amd-ryzen-9-7900x.html",
    "ryzen 9 7900x3d": "https://www.amd.com/en/products/processors/desktops/ryzen/7000-series/amd-ryzen-9-7900x3d.html",
    "ryzen 9 7950x": "https://www.amd.com/en/products/processors/desktops/ryzen/7000-series/amd-ryzen-9-7950x.html",
    "ryzen 9 7950x3d": "https://www.amd.com/en/products/processors/desktops/ryzen/7000-series/amd-ryzen-9-7950x3d.html",
    "ryzen 5 9600x": "https://www.amd.com/en/products/processors/desktops/ryzen/9000-series/amd-ryzen-5-9600x.html",
    "ryzen 7 9700x": "https://www.amd.com/en/products/processors/desktops/ryzen/9000-series/amd-ryzen-7-9700x.html",
    "ryzen 7 9800x3d": "https://www.amd.com/en/products/processors/desktops/ryzen/9000-series/amd-ryzen-7-9800x3d.html",
    "ryzen 9 9900x": "https://www.amd.com/en/products/processors/desktops/ryzen/9000-series/amd-ryzen-9-9900x.html",
    "ryzen 9 9900x3d": "https://www.amd.com/en/products/processors/desktops/ryzen/9000-series/amd-ryzen-9-9900x3d.html",
    "ryzen 9 9950x": "https://www.amd.com/en/products/processors/desktops/ryzen/9000-series/amd-ryzen-9-9950x.html",
    "ryzen 9 9950x3d": "https://www.amd.com/en/products/processors/desktops/ryzen/9000-series/amd-ryzen-9-9950x3d.html",
}
OFFICIAL_SNAPSHOTS = {
    "ryzen 5 5500": {"cores": "6", "threads": "12", "boost": "4.2 ghz", "base_clock": "3.6 ghz", "total_cache": "19 mb", "tdp": "65 w", "pcie": "gen 3", "socket": "am4", "architecture": "zen 3"},
    "ryzen 5 5600": {"cores": "6", "threads": "12", "boost": "4.4 ghz", "base_clock": "3.5 ghz", "total_cache": "35 mb", "tdp": "65 w", "pcie": "gen 4", "socket": "am4"},
    "ryzen 5 5600x": {"cores": "6", "threads": "12", "boost": "4.6 ghz", "base_clock": "3.7 ghz", "total_cache": "35 mb", "tdp": "65 w", "pcie": "gen 4", "socket": "am4"},
    "ryzen 5 5600g": {"cores": "6", "threads": "12", "boost": "4.4 ghz", "base_clock": "3.9 ghz", "total_cache": "19 mb", "tdp": "65 w", "pcie": "gen 3", "socket": "am4", "architecture": "zen 3"},
    "ryzen 5 5600gt": {"cores": "6", "threads": "12", "boost": "4.6 ghz", "base_clock": "3.6 ghz", "total_cache": "19 mb", "tdp": "65 w", "pcie": "gen 3", "socket": "am4", "architecture": "zen 3"},
    "ryzen 7 5700": {"cores": "8", "threads": "16", "boost": "4.6 ghz", "base_clock": "3.7 ghz", "total_cache": "20 mb", "tdp": "65 w", "pcie": "gen 3", "socket": "am4", "architecture": "zen 3"},
    "ryzen 7 5700x": {"cores": "8", "threads": "16", "boost": "4.6 ghz", "base_clock": "3.4 ghz", "total_cache": "36 mb", "tdp": "65 w", "pcie": "gen 4", "socket": "am4", "architecture": "zen 3"},
    "ryzen 7 5700g": {"cores": "8", "threads": "16", "boost": "4.6 ghz", "base_clock": "3.8 ghz", "total_cache": "20 mb", "tdp": "65 w", "pcie": "gen 3", "socket": "am4", "architecture": "zen 3"},
    "ryzen 7 5800x": {"cores": "8", "threads": "16", "boost": "4.7 ghz", "base_clock": "3.8 ghz", "total_cache": "36 mb", "tdp": "105 w", "pcie": "gen 4", "socket": "am4", "architecture": "zen 3"},
    "ryzen 7 5800x3d": {"cores": "8", "threads": "16", "boost": "4.5 ghz", "base_clock": "3.4 ghz", "total_cache": "100 mb", "tdp": "105 w", "pcie": "gen 4", "socket": "am4", "architecture": "zen 3"},
    "ryzen 5 7600": {"cores": "6", "threads": "12", "boost": "5.1 ghz", "base_clock": "3.8 ghz", "l3_cache": "32 mb", "tdp": "65 w", "pcie": "gen 5", "socket": "am5", "architecture": "zen 4"},
    "ryzen 5 7600x": {"cores": "6", "threads": "12", "boost": "5.3 ghz", "base_clock": "4.7 ghz", "total_cache": "38 mb", "tdp": "105 w", "pcie": "gen 5", "socket": "am5", "architecture": "zen 4"},
    "ryzen 7 7700": {"cores": "8", "threads": "16", "boost": "5.3 ghz", "base_clock": "3.8 ghz", "total_cache": "40 mb", "tdp": "65 w", "pcie": "gen 5", "socket": "am5", "architecture": "zen 4"},
    "ryzen 7 7700x": {"cores": "8", "threads": "16", "boost": "5.4 ghz", "base_clock": "4.5 ghz", "total_cache": "40 mb", "tdp": "105 w", "pcie": "gen 5", "socket": "am5", "architecture": "zen 4"},
    "ryzen 7 7800x3d": {"cores": "8", "threads": "16", "boost": "5.0 ghz", "base_clock": "4.2 ghz", "total_cache": "104 mb", "tdp": "120 w", "pcie": "gen 5", "socket": "am5", "architecture": "zen 4"},
    "ryzen 9 7900x": {"cores": "12", "threads": "24", "boost": "5.6 ghz", "base_clock": "4.7 ghz", "total_cache": "76 mb", "tdp": "170 w", "pcie": "gen 5", "socket": "am5", "architecture": "zen 4"},
    "ryzen 9 7900x3d": {"cores": "12", "threads": "24", "boost": "5.6 ghz", "base_clock": "4.4 ghz", "total_cache": "140 mb", "tdp": "120 w", "pcie": "gen 5", "socket": "am5", "architecture": "zen 4"},
    "ryzen 9 7950x": {"cores": "16", "threads": "32", "boost": "5.7 ghz", "base_clock": "4.5 ghz", "total_cache": "80 mb", "tdp": "170 w", "pcie": "gen 5", "socket": "am5", "architecture": "zen 4"},
    "ryzen 9 7950x3d": {"cores": "16", "threads": "32", "boost": "5.7 ghz", "base_clock": "4.2 ghz", "total_cache": "144 mb", "tdp": "120 w", "pcie": "gen 5", "socket": "am5", "architecture": "zen 4"},
    "ryzen 5 9600x": {"cores": "6", "threads": "12", "boost": "5.4 ghz", "base_clock": "3.9 ghz", "total_cache": "38 mb", "tdp": "65 w", "pcie": "gen 5", "socket": "am5", "architecture": "zen 5"},
    "ryzen 7 9700x": {"cores": "8", "threads": "16", "boost": "5.5 ghz", "base_clock": "3.8 ghz", "total_cache": "40 mb", "tdp": "65 w", "pcie": "gen 5", "socket": "am5", "architecture": "zen 5"},
    "ryzen 7 9800x3d": {"cores": "8", "threads": "16", "boost": "5.2 ghz", "base_clock": "4.7 ghz", "total_cache": "104 mb", "tdp": "120 w", "pcie": "gen 5", "socket": "am5", "architecture": "zen 5"},
    "ryzen 9 9900x": {"cores": "12", "threads": "24", "boost": "5.6 ghz", "base_clock": "4.4 ghz", "total_cache": "76 mb", "tdp": "120 w", "pcie": "gen 5", "socket": "am5", "architecture": "zen 5"},
    "ryzen 9 9900x3d": {"cores": "12", "threads": "24", "boost": "5.5 ghz", "base_clock": "4.4 ghz", "total_cache": "140 mb", "tdp": "120 w", "pcie": "gen 5", "socket": "am5", "architecture": "zen 5"},
    "ryzen 9 9950x": {"cores": "16", "threads": "32", "boost": "5.7 ghz", "base_clock": "4.3 ghz", "total_cache": "80 mb", "tdp": "170 w", "pcie": "gen 5", "socket": "am5", "architecture": "zen 5"},
    "ryzen 9 9950x3d": {"cores": "16", "threads": "32", "boost": "5.7 ghz", "base_clock": "4.3 ghz", "total_cache": "144 mb", "tdp": "170 w", "pcie": "gen 5", "socket": "am5", "architecture": "zen 5"},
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


def detect_amd_model(message, catalog_bundle=None):
    candidates = [str(message or "")]
    candidates.extend(str(item.get("name") or "") for item in ((catalog_bundle or {}).get("CPU") or [])[:1])
    joined = _normalize(" ".join(candidates))
    match = re.search(r"\bryzen\s*([3579])\s*(\d{4})(x3d|gt|xt|x|g|f)?\b", joined)
    if not match:
        return None
    return f"ryzen {match.group(1)} {match.group(2)}{match.group(3) or ''}"


def _extract_value(text, labels, pattern):
    for label in labels:
        match = re.search(rf"{label}\s+({pattern})", text, flags=re.IGNORECASE)
        if match:
            return match.group(1).strip()
    return None


def parse_amd_specifications(html_text):
    parser = _TextExtractor()
    parser.feed(html_text)
    text = _normalize(" ".join(parser.parts))
    specs = {
        "architecture": _extract_value(text, ("processor architecture", "arquitetura do processador"), r"zen\s*\d"),
        "cores": _extract_value(text, ("# of cpu cores", "numero de nucleos de cpu"), r"\d+"),
        "threads": _extract_value(text, ("# of threads", "numero de threads"), r"\d+"),
        "boost": _extract_value(text, (r"max\. boost clock", "clock de boost maximo"), r"(?:up to\s*)?[\d.,]+\s*ghz"),
        "base_clock": _extract_value(text, ("base clock", "clock basico"), r"[\d.,]+\s*ghz"),
        "l3_cache": _extract_value(text, ("l3 cache", "cache l3"), r"[\d.,]+\s*mb"),
        "tdp": _extract_value(text, ("default tdp", "tdp padrao"), r"\d+\s*w"),
        "socket": _extract_value(text, ("cpu socket", "soquete da cpu"), r"am[45]"),
    }
    return {key: value for key, value in specs.items() if value}


def fetch_amd_specifications(message, catalog_bundle=None, timeout=5):
    model = detect_amd_model(message, catalog_bundle)
    url = AMD_PRODUCTS.get(model)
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
        if (urlparse(response.url).hostname or "").lower() not in ALLOWED_HOSTS:
            raise ValueError("Redirecionamento recusado: dominio fora da lista AMD permitida.")
        specs = parse_amd_specifications(response.text)
    except requests.RequestException:
        specs = dict(OFFICIAL_SNAPSHOTS.get(model) or {})
        retrieval = "official_snapshot"
    if not specs:
        return None
    result = {"model": model, "source": "AMD Product Specifications", "url": url, "retrieval": retrieval, "specifications": specs}
    with _cache_lock:
        _cache[model] = {"cached_at": now, "result": result}
    return dict(result)


def summarize_amd_context(result):
    if not result:
        return "Fonte AMD: nenhuma especificacao oficial foi recuperada nesta consulta."
    lines = [
        "ESPECIFICACOES OFICIAIS RECUPERADAS DA AMD:",
        "Use somente os campos abaixo. Nao complete campos ausentes por inferencia.",
        f"Modelo: {result['model']}",
    ]
    for key, value in result["specifications"].items():
        lines.append(f"{key}: {value}")
    lines.append(f"Fonte oficial: {result['url']}")
    return "\n".join(lines)
