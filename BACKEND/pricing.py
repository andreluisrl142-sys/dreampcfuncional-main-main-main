from decimal import Decimal, ROUND_HALF_UP


USD_TO_BRL_RATE = Decimal("5.14")


def usd_to_brl(value):
    if not isinstance(value, (int, float, Decimal)):
        return None
    return (Decimal(str(value)) * USD_TO_BRL_RATE).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP,
    )


def format_brl(value):
    converted = usd_to_brl(value)
    if converted is None:
        return "Nao disponivel"
    formatted = f"{converted:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return f"R$ {formatted}"
