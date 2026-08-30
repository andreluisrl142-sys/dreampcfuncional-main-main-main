import os
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


USD_TO_BRL_RATE = Decimal("5.14")
DEFAULT_BRAZIL_RETAIL_FACTOR = Decimal("1.70")


def _brazil_retail_factor():
    """Retorna o fator de importacao/varejo, limitado a uma faixa segura."""
    raw_value = (os.getenv("BRAZIL_RETAIL_FACTOR") or str(DEFAULT_BRAZIL_RETAIL_FACTOR)).strip()
    try:
        factor = Decimal(raw_value.replace(",", "."))
    except InvalidOperation:
        factor = DEFAULT_BRAZIL_RETAIL_FACTOR
    return min(Decimal("1.80"), max(Decimal("1.60"), factor))


BRAZIL_RETAIL_FACTOR = _brazil_retail_factor()


def usd_to_brl(value):
    if not isinstance(value, (int, float, Decimal)):
        return None
    return (Decimal(str(value)) * USD_TO_BRL_RATE).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP,
    )


def usd_to_brl_retail(value):
    """Estima o preco final brasileiro quando nao existe cotacao local real."""
    if not isinstance(value, (int, float, Decimal)):
        return None
    return (Decimal(str(value)) * USD_TO_BRL_RATE * BRAZIL_RETAIL_FACTOR).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP,
    )


def format_currency(value, currency):
    if not isinstance(value, (int, float, Decimal)):
        return "Nao disponivel"
    currency = str(currency or "").upper()
    if currency == "USD":
        return f"US$ {Decimal(str(value)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP):,.2f}"
    formatted = f"{Decimal(str(value)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP):,.2f}"
    formatted = formatted.replace(",", "_").replace(".", ",").replace("_", ".")
    return f"R$ {formatted}"


def format_brl(value):
    converted = usd_to_brl(value)
    if converted is None:
        return "Nao disponivel"
    formatted = f"{converted:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return f"R$ {formatted}"
