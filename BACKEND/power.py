import math


PSU_SIZES = (450, 500, 550, 600, 650, 700, 750, 850, 1000, 1200)


def recommended_psu_watts(total_peak_watts, headroom_percent=35):
    """Replica computeRecommendedPSU da pagina principal."""
    total_peak = max(0, float(total_peak_watts or 0))
    headroom = max(0.3, min(0.35, float(headroom_percent or 35) / 100))
    raw = total_peak * (1 + headroom)

    if total_peak < 300:
        raw = max(raw, 450)
    elif total_peak < 500:
        raw = max(raw, 550)
    elif total_peak < 700:
        raw = max(raw, 650)
    else:
        raw = max(raw, 850)
    if total_peak >= 250:
        raw = max(raw, 600)

    for size in PSU_SIZES:
        if raw <= size:
            return size
    return int(math.ceil(raw / 100) * 100)


def infer_gpu_power_watts(gpu):
    if not gpu:
        return 0
    explicit = gpu.get("power_watts")
    if isinstance(explicit, (int, float)) and explicit > 0:
        return explicit

    identity = f"{gpu.get('name', '')} {gpu.get('chipset', '')}".lower()
    power_by_model = (
        ("rtx 5090", 575), ("rtx 5060 ti", 180), ("rtx 5060", 140),
        ("rtx 4090", 450), ("rtx 4080", 320), ("rtx 4070", 220),
        ("rtx 4060 ti", 160), ("rtx 4060", 165), ("rtx 3090", 350),
        ("rtx 3080", 320), ("rtx 3070", 220), ("rtx 3060 ti", 200),
        ("rtx 3060", 170), ("rx 7900 xtx", 355), ("rx 7900 xt", 579),
        ("rx 7800 xt", 450), ("rx 7700 xt", 245), ("rx 7600", 165),
        ("rx 6800 xt", 300), ("rx 6700 xt", 250), ("rx 6600", 130),
        ("rx 6500 xt", 107),
    )
    for model, watts in power_by_model:
        if model in identity:
            return watts
    return 180


def estimate_build_power(cpu, gpu, motherboard=None, ram=None, storage=None, cooler=None):
    def power(item, default):
        if not item:
            return 0
        value = item.get("power_watts")
        return value if isinstance(value, (int, float)) and value > 0 else default

    return int(
        power(cpu, 65)
        + infer_gpu_power_watts(gpu)
        + power(motherboard, 50)
        + power(ram, 8)
        + power(storage, 8)
        + power(cooler, 6)
    )
