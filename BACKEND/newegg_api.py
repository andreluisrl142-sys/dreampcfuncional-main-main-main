import os
from pathlib import Path

import requests
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(dotenv_path=BASE_DIR / ".env")


DEFAULT_TIMEOUT = 20


class NeweggApiError(RuntimeError):
    pass


ENV_ALIASES = {
    "url": (
        "NEWEGG_RAPIDAPI_URL",
        "RAPIDAPI_URL",
        "NEWEGG_API_URL",
    ),
    "key": (
        "NEWEGG_RAPIDAPI_KEY",
        "RAPIDAPI_KEY",
        "X_RAPIDAPI_KEY",
    ),
    "host": (
        "NEWEGG_RAPIDAPI_HOST",
        "RAPIDAPI_HOST",
        "X_RAPIDAPI_HOST",
    ),
}


def _get_env(*names):
    for name in names:
        value = (os.getenv(name) or "").strip()
        if value:
            return value
    raise NeweggApiError(
        f"Variavel de ambiente obrigatoria ausente. Aceitas: {', '.join(names)}"
    )


def get_newegg_config_status():
    resolved = {}
    missing = []

    for field, aliases in ENV_ALIASES.items():
        value = ""
        source = None
        for name in aliases:
            current = (os.getenv(name) or "").strip()
            if current:
                value = current
                source = name
                break

        resolved[field] = {
            "configured": bool(value),
            "source": source,
        }
        if not value:
            missing.append(aliases[0])

    return {
        "configured": not missing,
        "missing": missing,
        "resolved": resolved,
    }


def is_newegg_configured():
    return get_newegg_config_status()["configured"]


def _extract_products(payload):
    if isinstance(payload, list):
        return payload

    if not isinstance(payload, dict):
        return []

    common_keys = [
        "products",
        "items",
        "data",
        "results",
        "result",
    ]

    for key in common_keys:
        value = payload.get(key)
        if isinstance(value, list):
            return value
        if isinstance(value, dict):
            nested = _extract_products(value)
            if nested:
                return nested

    return []


def _normalize_product(item):
    if not isinstance(item, dict):
        return {"raw": item}

    return {
        "title": item.get("title") or item.get("name") or item.get("productTitle"),
        "price": item.get("price") or item.get("finalPrice") or item.get("salePrice"),
        "brand": item.get("brand") or item.get("vendor"),
        "url": item.get("url") or item.get("productUrl") or item.get("link"),
        "image": item.get("image") or item.get("imageUrl") or item.get("thumbnail"),
        "raw": item,
    }


def search_newegg_products(keyword, country="USA", limit=10, timeout=DEFAULT_TIMEOUT):
    if not keyword or not keyword.strip():
        raise NeweggApiError("Informe uma palavra-chave para pesquisar na Newegg.")

    url = _get_env(*ENV_ALIASES["url"])
    api_key = _get_env(*ENV_ALIASES["key"])
    api_host = _get_env(*ENV_ALIASES["host"])

    response = requests.get(
        url,
        headers={
            "X-RapidAPI-Key": api_key,
            "X-RapidAPI-Host": api_host,
        },
        params={
            "keyword": keyword.strip(),
            "country": country,
        },
        timeout=timeout,
    )

    try:
        payload = response.json()
    except ValueError as exc:
        raise NeweggApiError(
            f"Resposta invalida da API da Newegg/RapidAPI (HTTP {response.status_code})."
        ) from exc

    if response.status_code != 200:
        raise NeweggApiError(
            f"Erro HTTP {response.status_code} na Newegg/RapidAPI: {payload}"
        )

    products = _extract_products(payload)
    normalized = [_normalize_product(item) for item in products[:limit]]

    return {
        "keyword": keyword.strip(),
        "country": country,
        "count": len(normalized),
        "products": normalized,
        "raw": payload,
    }
