import re
import threading
import time
from collections import OrderedDict

from budgeting import detect_budget
from pricing import format_currency


class ConversationMemory:
    """Memoria curta em processo: guarda estado estruturado, nao o historico."""

    def __init__(self, max_sessions=500, ttl_seconds=7200):
        self.max_sessions = max_sessions
        self.ttl_seconds = ttl_seconds
        self._sessions = OrderedDict()
        self._lock = threading.Lock()

    def _prune(self, now):
        expired = [
            session_id for session_id, state in self._sessions.items()
            if now - state["updated_at"] > self.ttl_seconds
        ]
        for session_id in expired:
            self._sessions.pop(session_id, None)
        while len(self._sessions) > self.max_sessions:
            self._sessions.popitem(last=False)

    def get(self, session_id):
        if not session_id:
            return None
        now = time.time()
        with self._lock:
            self._prune(now)
            state = self._sessions.get(session_id)
            if not state:
                return None
            self._sessions.move_to_end(session_id)
            return {key: value for key, value in state.items() if key != "updated_at"}

    def save_build(self, session_id, catalog_bundle, simulation_report):
        if not session_id:
            return None
        builds = simulation_report.get("build_options") or []
        if not builds:
            return None
        build = builds[0]
        meta = catalog_bundle.get("_meta") or {}
        state = {
            "budget": meta.get("budget"),
            "budget_currency": meta.get("budget_currency"),
            "budget_brl": meta.get("budget_brl"),
            "parts": build.get("parts") or {},
            "total": build.get("total"),
            "currency": build.get("currency"),
            "total_brl": build.get("total_brl"),
            "status": build.get("status"),
            "bundle": {
                key: [dict(item) for item in values[:3]] if isinstance(values, list) else []
                for key, values in catalog_bundle.items()
                if key != "_meta"
            },
            "bundle_meta": dict(meta),
            "preferences": {},
            "updated_at": time.time(),
        }
        with self._lock:
            self._sessions[session_id] = state
            self._sessions.move_to_end(session_id)
            self._prune(state["updated_at"])
        return self.get(session_id)

    def update_preferences(self, session_id, **preferences):
        now = time.time()
        with self._lock:
            state = self._sessions.get(session_id)
            if not state:
                return None
            state.setdefault("preferences", {}).update({
                key: value for key, value in preferences.items() if value is not None
            })
            state["updated_at"] = now
            self._sessions.move_to_end(session_id)
        return self.get(session_id)

    def save_technical_context(self, session_id, user_message):
        if not session_id:
            return None
        now = time.time()
        with self._lock:
            state = self._sessions.get(session_id) or {
                "budget": None,
                "budget_currency": None,
                "budget_brl": None,
                "parts": {},
                "total": None,
                "currency": None,
                "total_brl": None,
                "status": None,
                "bundle": {},
                "bundle_meta": {},
                "preferences": {},
            }
            state["last_user_message"] = str(user_message or "").strip()[:500]
            state["updated_at"] = now
            self._sessions[session_id] = state
            self._sessions.move_to_end(session_id)
            self._prune(now)
        return self.get(session_id)

    def clear(self, session_id):
        with self._lock:
            return self._sessions.pop(session_id, None) is not None


def is_new_build_request(message):
    normalized = str(message or "").lower()
    return bool(re.search(
        r"\b(monte|monto|montar|montagem|nova build|outra build|novo pc|pc gamer|build|biuld|gaming pc|gaming computer|pc build)\b",
        normalized,
    ))


def is_budget_build_request(message):
    return detect_budget(message) is not None


def is_technical_hardware_question(message):
    """Identifica quando a pergunta principal e uma validacao, nao um pedido de build."""
    normalized = str(message or "").lower()
    question_signal = bool(
        "?" in normalized
        or re.search(
            r"\b(qual|quais|quanto|quantos|limite|maximo|máximo|vai|pode|podera|poderá|ira|irá|"
            r"seria|sera|será|tem|tera|terá|devo|precisa|causa|corre|existe|fica|funciona|"
            r"suport\w*|aguent\w*|risco|problema)\b",
            normalized,
        )
    )
    if not question_signal:
        return False

    high_signal_topic = re.search(
        r"\b(aquec\w*|esquent\w*|temperatur\w*|resfri\w*|refrigera\w*|cooling\w*|vrm|thermal\w*|throttl\w*|"
        r"bios|uefi|voltag\w*|tensao|tensão|estabil\w*)\b",
        normalized,
    )
    if high_signal_topic:
        return True

    compatibility_topic = re.search(r"\b(compativ\w*|compatív\w*|funcion\w*|suport\w*|aguent\w*)\b", normalized)
    explicit_hardware = re.search(
        r"\b(?:h|b|z|x|a)\d{3}[a-z0-9-]*\b|"
        r"\bi[3579][ -]?\d{4,5}[a-z]*\b|"
        r"\bryzen\s+[3579]\s+\d{4}[a-z0-9]*\b|"
        r"\b(?:rtx|gtx|rx)\s*\d{3,4}\b|"
        r"\bessas?\s+pecas?\b|\bessas?\s+peças?\b",
        normalized,
    )
    return bool(compatibility_topic and explicit_hardware)


def classify_message_intent(message):
    normalized = str(message or "").lower()
    if is_technical_hardware_question(normalized):
        return "technical_question"
    if is_new_build_request(normalized):
        return "new_build"
    if is_budget_build_request(normalized):
        return "new_build"
    if re.search(r"\b(meu objetivo|pretendo|vou jogar|jogar (?:em|a)|resolucao|1080p|1440p|4k)\b", normalized):
        return "context_update"
    if re.search(r"\b(trocar|troque|substituir|mudar|alterar|swapear)\b", normalized):
        return "component_change"
    if re.search(r"\b(versus|vs\.?|ou a|ou o|qual (?:e|é) melhor|compar)\b", normalized):
        return "comparison"
    return "follow_up"


def is_catalog_expansion_request(message):
    normalized = str(message or "").lower()
    return bool(re.search(r"\b(quais outros|que outros|outras opcoes|mais opcoes|alternativas)\b", normalized))


def bundle_from_memory(state):
    if not state or not state.get("bundle"):
        return None
    bundle = {key: [dict(item) for item in values] for key, values in state["bundle"].items()}
    bundle["_meta"] = dict(state.get("bundle_meta") or {})
    return bundle


def summarize_memory(state):
    if not state:
        return ""
    parts = state.get("parts") or {}
    last_user_message = state.get("last_user_message")
    if not parts and last_user_message:
        return "\n".join([
            "MEMORIA COMPACTA DA SESSAO:",
            "Ultima duvida tecnica do usuario:",
            str(last_user_message),
            "Use isso apenas para entender referencias curtas como 'essa placa', 'essa fonte' ou 'esse gabinete'.",
            "Nao invente pecas que nao tenham aparecido na conversa.",
        ])
    lines = [
        "MEMORIA COMPACTA DA SESSAO:",
        "Este estado veio de uma resposta anterior desta mesma sessao.",
        "Mantenha esta build como referencia; nao troque componentes silenciosamente.",
        "Se o usuario pedir outra peca, trate como comparacao ou alteracao explicita e explique o impacto.",
    ]
    budget = state.get("budget")
    budget_currency = state.get("budget_currency") or "BRL"
    if budget is None:
        budget = state.get("budget_brl")
    if budget is not None:
        lines.append(f"Orcamento anterior: {format_currency(budget, budget_currency)}.")
    for category in ("CPU", "GPU", "RAM", "Armazenamento", "Placa-Mae", "Cooler", "Fonte"):
        if parts.get(category):
            lines.append(f"{category}: {parts[category]}")
    total = state.get("total")
    currency = state.get("currency") or budget_currency
    if total is None:
        total = state.get("total_brl")
    if total is not None:
        lines.append(f"Total anterior calculado: {format_currency(total, currency)}.")
    if last_user_message:
        lines.append(f"Ultima duvida tecnica do usuario: {last_user_message}")
    return "\n".join(lines)


conversation_memory = ConversationMemory()
