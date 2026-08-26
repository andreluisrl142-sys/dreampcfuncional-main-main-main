import json
import os
import re
import time
from html import unescape
from pathlib import Path
from urllib.parse import urlparse
from xml.etree import ElementTree

import requests
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent
load_dotenv(dotenv_path=BASE_DIR / ".env")

PICHAU_BASE_URL = "https://www.pichau.com.br"
PICHAU_SITEMAP_URL = f"{PICHAU_BASE_URL}/media/sitemap.xml"
PICHAU_CACHE_PATH = BASE_DIR / ".pichau_sitemap_cache.json"
DEFAULT_TIMEOUT = 12


class PichauApiError(RuntimeError):
    pass


def get_pichau_config_status():
    enabled = (os.getenv("PICHAU_ENABLED") or "true").strip().lower() in {"1", "true", "yes", "sim"}
    return {
        "configured": enabled,
        "enabled": enabled,
        "source": "sitemap_publico",
        "base_url": PICHAU_BASE_URL,
        "notes": (
            "Usa sitemap e paginas publicas de produto. Nao usa /api/ nem URLs com query, "
            "porque o robots.txt da Pichau bloqueia esses caminhos."
        ),
    }


def is_pichau_configured():
    return get_pichau_config_status()["configured"]


def _timeout():
    value = os.getenv("PICHAU_TIMEOUT_SECONDS") or str(DEFAULT_TIMEOUT)
    try:
        return max(3, min(int(value), 30))
    except ValueError:
        return DEFAULT_TIMEOUT


def _max_sitemaps():
    value = os.getenv("PICHAU_MAX_SITEMAPS") or "20"
    try:
        return max(1, min(int(value), 120))
    except ValueError:
        return 20


def _cache_ttl_seconds():
    value = os.getenv("PICHAU_CACHE_TTL_HOURS") or "24"
    try:
        return max(1, int(value)) * 3600
    except ValueError:
        return 24 * 3600


def _fetch_text(url):
    parsed = urlparse(url)
    if parsed.netloc != "www.pichau.com.br":
        raise PichauApiError("URL fora do dominio da Pichau.")
    if parsed.path.startswith("/api/") or parsed.query:
        raise PichauApiError("Caminho bloqueado pela politica publica do site da Pichau.")

    response = requests.get(
        url,
        headers={
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
            "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
            "Cache-Control": "no-cache",
            "Referer": PICHAU_BASE_URL + "/",
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/126.0.0.0 Safari/537.36"
            ),
        },
        timeout=_timeout(),
    )
    if response.status_code != 200:
        raise PichauApiError(f"Pichau HTTP {response.status_code} ao consultar {url}")
    return response.text


def _xml_locs(xml_text):
    try:
        root = ElementTree.fromstring(xml_text)
    except ElementTree.ParseError as exc:
        raise PichauApiError("Sitemap da Pichau retornou XML invalido.") from exc

    locs = []
    for element in root.iter():
        if element.tag.endswith("loc") and element.text:
            locs.append(element.text.strip())
    return locs


def _read_cache():
    if not PICHAU_CACHE_PATH.exists():
        return None
    try:
        payload = json.loads(PICHAU_CACHE_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if time.time() - float(payload.get("created_at", 0)) > _cache_ttl_seconds():
        return None
    urls = payload.get("urls")
    return urls if isinstance(urls, list) else None


def _write_cache(urls):
    payload = {
        "created_at": time.time(),
        "urls": urls,
    }
    try:
        PICHAU_CACHE_PATH.write_text(json.dumps(payload, ensure_ascii=True), encoding="utf-8")
    except OSError:
        pass


def _load_product_urls(force_refresh=False):
    if not force_refresh:
        cached = _read_cache()
        if cached:
            return cached

    root_locs = _xml_locs(_fetch_text(PICHAU_SITEMAP_URL))
    sitemap_urls = [url for url in root_locs if url.endswith(".xml")][: _max_sitemaps()]

    product_urls = []
    loc_sources = sitemap_urls or [PICHAU_SITEMAP_URL]
    for sitemap_url in loc_sources:
        try:
            locs = _xml_locs(_fetch_text(sitemap_url))
        except PichauApiError:
            continue
        for loc in locs:
            parsed = urlparse(loc)
            if parsed.netloc != "www.pichau.com.br" or parsed.query:
                continue
            if loc.endswith(".xml") or parsed.path.startswith("/api/"):
                continue
            product_urls.append(loc)

    unique_urls = list(dict.fromkeys(product_urls))
    if not unique_urls:
        raise PichauApiError("Nenhuma URL publica de produto foi encontrada no sitemap da Pichau.")

    _write_cache(unique_urls)
    return unique_urls


def _normalize_text(value):
    value = unescape(str(value or "")).lower()
    value = re.sub(r"[^a-z0-9]+", " ", value)
    return " ".join(value.split())


def _tokens(value):
    return [token for token in _normalize_text(value).split() if len(token) >= 2]


def _candidate_urls(keyword, limit, force_refresh=False):
    query_tokens = _tokens(keyword)
    if not query_tokens:
        raise PichauApiError("Informe uma palavra-chave para pesquisar na Pichau.")

    candidates = []
    for url in _load_product_urls(force_refresh=force_refresh):
        path_text = _normalize_text(urlparse(url).path)
        score = sum(1 for token in query_tokens if token in path_text)
        if score:
            candidates.append((score, len(path_text), url))

    candidates.sort(key=lambda item: (-item[0], item[1], item[2]))
    return [url for _, _, url in candidates[:limit]]


def _parse_price_brl(text):
    patterns = (
        r'"price"\s*:\s*"?(?P<price>\d+(?:\.\d{2})?)"?',
        r'property=["\']product:price:amount["\']\s+content=["\'](?P<price>\d+(?:\.\d{2})?)["\']',
        r'R\$\s*(?P<brl>\d{1,3}(?:\.\d{3})*,\d{2})',
    )
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if not match:
            continue
        raw = match.groupdict().get("price") or match.groupdict().get("brl")
        if not raw:
            continue
        normalized = raw.replace(".", "").replace(",", ".") if "," in raw else raw
        try:
            return round(float(normalized), 2)
        except ValueError:
            continue
    return None


def _parse_first(pattern, text):
    match = re.search(pattern, text, flags=re.IGNORECASE | re.DOTALL)
    if not match:
        return None
    return unescape(re.sub(r"\s+", " ", match.group(1)).strip())


def _parse_product_page(url):
    html = _fetch_text(url)
    title = (
        _parse_first(r'<meta\s+property=["\']og:title["\']\s+content=["\']([^"\']+)["\']', html)
        or _parse_first(r'"name"\s*:\s*"([^"]+)"', html)
        or _parse_first(r"<title>(.*?)</title>", html)
    )
    image = _parse_first(r'<meta\s+property=["\']og:image["\']\s+content=["\']([^"\']+)["\']', html)
    availability = _parse_first(r'"availability"\s*:\s*"([^"]+)"', html)
    price_brl = _parse_price_brl(html)

    return {
        "title": title,
        "price_brl": price_brl,
        "currency": "BRL" if price_brl is not None else None,
        "url": url,
        "image": image,
        "availability": availability,
    }


def search_pichau_products(keyword, limit=5, force_refresh=False):
    if not is_pichau_configured():
        raise PichauApiError("Integracao com Pichau desativada em PICHAU_ENABLED.")

    urls = _candidate_urls(keyword, max(limit * 2, limit), force_refresh=force_refresh)
    products = []
    errors = []
    for url in urls:
        try:
            product = _parse_product_page(url)
        except PichauApiError as exc:
            errors.append(f"{url}: {exc}")
            continue
        if product.get("title"):
            products.append(product)
        if len(products) >= limit:
            break

    if not products and errors:
        raise PichauApiError(
            "A Pichau retornou bloqueio ao acessar as paginas publicas de produto pelo backend. "
            "O sitemap foi lido, mas os precos nao puderam ser extraidos. "
            f"Primeiro erro: {errors[0]}"
        )

    return {
        "keyword": keyword.strip(),
        "count": len(products),
        "products": products,
        "candidate_urls": urls[:limit],
        "source": "pichau_sitemap_public_pages",
    }
