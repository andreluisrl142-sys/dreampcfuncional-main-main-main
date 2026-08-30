import re
import unicodedata
from decimal import Decimal

from pricing import USD_TO_BRL_RATE, usd_to_brl_retail


BUDGET_ALLOCATION_RANGES = {
    "standard": {
        "GPU": (0.40, 0.45),
        "CPU": (0.20, 0.25),
        "Placa-Mae": (0.10, 0.12),
        "RAM": (0.06, 0.08),
        "Armazenamento": (0.06, 0.08),
        "Fonte": (0.06, 0.08),
        "Cooler": (0.05, 0.07),
    },
    "performance": {
        "GPU": (0.45, 0.50),
        "CPU": (0.18, 0.22),
        "Placa-Mae": (0.10, 0.12),
        "RAM": (0.06, 0.08),
        "Armazenamento": (0.06, 0.08),
        "Fonte": (0.06, 0.08),
        "Cooler": (0.05, 0.07),
    },
}


def _normalize(value):
    text = unicodedata.normalize("NFKD", str(value or "").lower())
    return "".join(character for character in text if not unicodedata.combining(character))


def _parse_amount(raw_value, scale=None):
    value = re.sub(r"\s+", "", str(raw_value or ""))
    if not value:
        return None

    if "." in value and "," in value:
        decimal_separator = "." if value.rfind(".") > value.rfind(",") else ","
        thousands_separator = "," if decimal_separator == "." else "."
        value = value.replace(thousands_separator, "").replace(decimal_separator, ".")
    elif "." in value or "," in value:
        separator = "." if "." in value else ","
        tail = value.rsplit(separator, 1)[-1]
        if len(tail) == 3:
            value = value.replace(separator, "")
        else:
            value = value.replace(separator, ".")

    try:
        amount = float(value)
    except ValueError:
        return None
    if scale in {"mil", "k"}:
        amount *= 1000
    return round(amount, 2)


def _money_match(text, currency_pattern):
    number = r"(?P<amount>\d{1,6}(?:[.,]\d{1,3})?(?:[.,]\d{2})?)"
    scale = r"(?P<scale>mil|k)?"
    prefix = re.search(rf"(?:{currency_pattern})\s*{number}\s*{scale}\b", text)
    if prefix:
        return _parse_amount(prefix.group("amount"), prefix.group("scale"))
    suffix = re.search(rf"{number}\s*{scale}\s*(?:{currency_pattern})\b", text)
    if suffix:
        return _parse_amount(suffix.group("amount"), suffix.group("scale"))
    return None


def detect_budget(user_message):
    """Detecta valor, moeda e mercado sem confundir modelos de GPU com orcamento."""
    text = _normalize(user_message)

    amount = _money_match(text, r"r\$|brl|reais?|real")
    if amount is not None:
        return {"amount": amount, "currency": "BRL", "market": "BR"}

    amount = _money_match(
        text,
        r"us\$|usd|us\s+(?:dollars?|dolars?)|dolares?|dolars?|dollars?",
    )
    if amount is None:
        # Um cifrao isolado segue a convencao internacional do pedido em USD.
        amount = _money_match(text, r"(?<![a-z])\$")
    if amount is not None:
        targets_brazil = bool(
            re.search(r"\b(?:converter?|converta|transformar?)\b.*\b(?:brl|reais?|mercado brasileiro|brasil)\b", text)
            or re.search(r"\b(?:para|em|no)\s+(?:brl|reais?|mercado brasileiro|brasil)\b", text)
        )
        if targets_brazil:
            return {
                "amount": float(usd_to_brl_retail(amount)),
                "currency": "BRL",
                "market": "BR",
                "source_amount": amount,
                "source_currency": "USD",
                "conversion": "retail_factor",
            }
        return {"amount": amount, "currency": "USD", "market": "US"}

    for match in re.finditer(r"(\d+(?:[.,]\d+)?)\s*(mil|k)\b", text):
        amount = _parse_amount(match.group(1), match.group(2))
        if amount is not None:
            return {"amount": amount, "currency": "BRL", "market": "BR"}

    for match in re.finditer(r"\b(\d{1,2})\.(\d{3})(?:,\d{2})?\b", text):
        return {"amount": float(f"{match.group(1)}{match.group(2)}"), "currency": "BRL", "market": "BR"}

    for match in re.finditer(r"\b(\d{4,5})\b", text):
        value = int(match.group(1))
        nearby_prefix = text[max(0, match.start() - 16):match.start()]
        is_gpu_model = bool(re.fullmatch(r"(?:20|30|40|50)[5-9]0", match.group(1)))
        is_named_hardware = bool(
            re.search(r"(?:rtx|gtx|geforce|radeon|rx|core\s*i[3579]|i[3579])[- ]*$", nearby_prefix)
        )
        if not is_gpu_model and not is_named_hardware and 2000 <= value <= 25000:
            return {"amount": float(value), "currency": "BRL", "market": "BR"}
    return None


def budget_brl_equivalent(budget):
    if not budget:
        return None
    amount = float(budget["amount"])
    if budget["currency"] == "BRL":
        return amount
    return round(amount * float(USD_TO_BRL_RATE), 2)


def budget_tier(budget):
    if not budget:
        return "balanced"
    amount = float(budget["amount"])
    if budget["currency"] == "USD":
        if amount < 900:
            return "entry"
        if amount < 1400:
            return "balanced"
        return "performance"
    if amount < 4500:
        return "entry"
    if amount < 7000:
        return "balanced"
    return "performance"


def allocation_profile(tier, user_message=""):
    text = _normalize(user_message)
    if tier == "performance" or re.search(r"\b(alta performance|high end|high-end|entusiasta|4k)\b", text):
        return "performance"
    return "standard"


def allocation_ranges(profile):
    return BUDGET_ALLOCATION_RANGES.get(profile, BUDGET_ALLOCATION_RANGES["standard"])


def allocation_midpoint(category, profile):
    minimum, maximum = allocation_ranges(profile)[category]
    return float((Decimal(str(minimum)) + Decimal(str(maximum))) / Decimal("2"))
