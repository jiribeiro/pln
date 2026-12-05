"""Recuperação de reviews por TF-IDF pré-calculado.

Usa o índice gerado em unidade-4/02_indice_busca.ipynb
(unidade-4/search_index.json): cada review já vem com os pesos TF-IDF dos
seus termos mais relevantes, calculados uma vez em Python (scikit-learn).
Aqui só comparamos a pergunta do usuário com esses pesos já prontos — é a
mesma lógica que estava em JavaScript na versão anterior (a página web),
portada pra Python agora que isso vira uma rota de API.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

INDEX_PATH = Path(__file__).resolve().parent.parent / "search_index.json"

DOMAIN_STOPWORDS = {
    # termos do domínio (jogo, Steam...) que aparecem em quase toda review
    "game", "games", "play", "playing", "played", "steam", "valve", "cs2", "cs",
    # stopwords básicas em inglês
    "the", "a", "an", "and", "or", "but", "for", "with", "that", "this",
    "is", "are", "was", "were", "be", "been", "of", "to", "in", "on", "at",
    "as", "it", "its", "i", "you", "he", "she", "we", "they",
    # stopwords básicas em português
    "o", "os", "as", "de", "da", "do", "das", "dos", "em", "um", "uma",
    "para", "por", "com", "que", "e", "é", "ou", "se", "não",
}

TOKEN_PATTERN = re.compile(r"[a-zà-ÿ0-9]+")


def _load_index() -> dict:
    with open(INDEX_PATH, encoding="utf-8") as f:
        return json.load(f)


_INDEX = _load_index()
DOCUMENTS: list[dict] = _INDEX["documents"]
GAMES: list[str] = _INDEX["games"]


def tokenize(text: str) -> list[str]:
    tokens = TOKEN_PATTERN.findall(text.lower())
    return [t for t in tokens if len(t) >= 3 and t not in DOMAIN_STOPWORDS]


def _score(document: dict, query_tokens: list[str]) -> float:
    terms = document["terms"]
    return sum(terms.get(t, 0.0) for t in query_tokens)


def retrieve(query: str, k: int = 5) -> list[dict]:
    """Retorna as k reviews com maior soma de pesos TF-IDF para os termos
    da pergunta. Reviews sem nenhum termo em comum (score 0) não entram."""
    query_tokens = tokenize(query)
    if not query_tokens:
        return []

    scored = []
    for doc in DOCUMENTS:
        s = _score(doc, query_tokens)
        if s > 0:
            scored.append({
                "id": doc["id"],
                "appid": doc["appid"],
                "game": doc["game"],
                "voted_up": doc["voted_up"],
                "text": doc["text"],
                "score": round(s, 4),
            })

    scored.sort(key=lambda d: d["score"], reverse=True)
    return scored[:k]


def stats() -> dict:
    counts: dict[str, int] = {}
    for doc in DOCUMENTS:
        counts[doc["game"]] = counts.get(doc["game"], 0) + 1
    return {
        "total_documents": len(DOCUMENTS),
        "games": GAMES,
        "documents_per_game": counts,
        "language": _INDEX.get("language"),
    }
