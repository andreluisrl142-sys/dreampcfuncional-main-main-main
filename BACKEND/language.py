import re
import unicodedata


def _normalize(value):
    text = unicodedata.normalize("NFKD", str(value or "").lower())
    text = "".join(character for character in text if not unicodedata.combining(character))
    return " ".join(re.findall(r"[a-z0-9$]+", text))


def detect_response_language(message):
    """Detecta ingles/portugues com tolerancia aos erros comuns de digitacao."""
    text = f" {_normalize(message)} "
    english_terms = (
        " how ", " build ", " biuld ", " gaming ", " computer ", " with ", " whit ",
        " dollars ", " dolars ", " usd ", " what ", " which ", " can ", " should ",
        " my ", " for ", " budget ", " need ", " want ", " please ", " is ",
        " enough ", " power ", " supply ",
    )
    portuguese_terms = (
        " como ", " montar ", " monte ", " computador ", " com ", " reais ", " brl ",
        " qual ", " quais ", " posso ", " meu ", " minha ", " para ", " orcamento ",
        " preciso ", " quero ", " placa ", " processador ", " fonte ",
    )
    english_score = sum(1 for term in english_terms if term in text)
    portuguese_score = sum(1 for term in portuguese_terms if term in text)
    return "en" if english_score >= 2 and english_score > portuguese_score else "pt"
