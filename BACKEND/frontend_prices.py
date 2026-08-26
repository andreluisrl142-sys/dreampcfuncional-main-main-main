import re
import unicodedata
from html.parser import HTMLParser


SUPPORTED_SELECTS = {
    "cpu-select": "cpus",
    "gpu-select": "gpus",
    "mobo-select": "motherboards",
    "ram-select": "ram",
    "storage-select": "ssd",
    "cooler-select": "coolers",
}


def _normalized(value):
    text = unicodedata.normalize("NFKD", str(value or ""))
    text = "".join(character for character in text if not unicodedata.combining(character))
    return " ".join(re.findall(r"[a-z0-9]+", text.lower()))


class _PriceOptionParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.current_select = None
        self.current_option = None
        self.options = {table: [] for table in SUPPORTED_SELECTS.values()}

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "select":
            self.current_select = attributes.get("id")
        elif tag == "option" and self.current_select in SUPPORTED_SELECTS and attributes.get("data-price"):
            self.current_option = {"attrs": attributes, "text": ""}

    def handle_data(self, data):
        if self.current_option is not None:
            self.current_option["text"] += data

    def handle_endtag(self, tag):
        if tag == "option" and self.current_option is not None:
            try:
                self.current_option["price"] = float(self.current_option["attrs"]["data-price"])
                self.options[SUPPORTED_SELECTS[self.current_select]].append(self.current_option)
            except (KeyError, TypeError, ValueError):
                pass
            self.current_option = None
        elif tag == "select":
            self.current_select = None


def load_frontend_prices(index_path):
    parser = _PriceOptionParser()
    parser.feed(index_path.read_text(encoding="utf-8"))
    return parser.options


def _cpu_matches(row, option):
    value = option["attrs"].get("value", "").lower()
    match = re.fullmatch(r"ryzen([3579])_([a-z0-9]+)", value)
    if match:
        identity = f"ryzen {match.group(1)} {match.group(2)}"
    else:
        match = re.fullmatch(r"i([3579])_([a-z0-9]+)", value)
        if not match:
            return False
        identity = f"i{match.group(1)} {match.group(2)}"
    return identity in _normalized(row.get("name"))


def _gpu_identity(option):
    text = option.get("text", "")
    match = re.search(r"\b(RTX|RX)\s*(\d{4})(?:\s*(TI|SUPER|XT))?\b", text, re.IGNORECASE)
    if not match:
        return None
    memory_match = re.search(r"\((\d+)\s*GB", text, re.IGNORECASE)
    return (
        f"{match.group(1).lower()} {match.group(2)}" + (f" {match.group(3).lower()}" if match.group(3) else ""),
        int(memory_match.group(1)) if memory_match else None,
    )


def _gpu_matches(row, option):
    option_identity = _gpu_identity(option)
    if not option_identity:
        return False
    model, memory = option_identity
    chipset = _normalized(row.get("chipset") or row.get("name"))
    chipset = re.sub(r"^(?:nvidia|amd|geforce|radeon)\s+", "", chipset)
    if chipset != model:
        return False
    return memory is None or row.get("memory") == memory


def _motherboard_matches(row, option):
    value = _normalized(option["attrs"].get("value"))
    identity = _normalized(f"{row.get('name', '')} {row.get('chipset', '')}")
    return bool(value and re.search(rf"\b{re.escape(value)}(?:\b|[a-z])", identity))


def _ram_matches(row, option):
    attrs = option["attrs"]
    text = option.get("text", "")
    capacity_match = re.search(r"\b(\d+)\s*GB", text, re.IGNORECASE)
    if not capacity_match:
        return False
    return (
        row.get("capacity_gb") == int(capacity_match.group(1))
        and str(row.get("ram_type", "")).upper() == attrs.get("data-ram-type", "").upper()
        and row.get("ram_speed_mhz") == int(attrs.get("data-ram-speed", 0))
    )


def _storage_matches(row, option):
    attrs = option["attrs"]
    capacity = attrs.get("data-capacity") or attrs.get("data-capaci")
    pcie = attrs.get("data-pcie-gen") or attrs.get("data-price-gen")
    try:
        return row.get("capacity_gb") == int(capacity) and float(row.get("pcie_gen")) == float(pcie)
    except (TypeError, ValueError):
        return False


def _cooler_matches(row, option):
    option_text = _normalized(option.get("text"))
    row_text = _normalized(row.get("name"))
    size_match = re.search(r"\b(120|240|360)\b", option_text)
    if not size_match or size_match.group(1) not in row_text:
        return False
    wants_water = "water" in option_text or "wather" in option_text
    row_is_water = "water" in row_text or "aio" in row_text
    return wants_water == row_is_water


MATCHERS = {
    "cpus": _cpu_matches,
    "gpus": _gpu_matches,
    "motherboards": _motherboard_matches,
    "ram": _ram_matches,
    "ssd": _storage_matches,
    "coolers": _cooler_matches,
}


def apply_frontend_price(table_name, row, prices):
    matcher = MATCHERS.get(table_name)
    if not matcher:
        return row
    for option in prices.get(table_name, []):
        if matcher(row, option):
            row["price"] = option["price"]
            break
    return row
