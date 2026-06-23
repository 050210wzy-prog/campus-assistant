import math
import re
from collections import Counter

from app.services.data_service import load_knowledge


def _tokens(text: str) -> list[str]:
    text = text.lower()
    chinese = re.findall(r"[\u4e00-\u9fff]", text)
    words = re.findall(r"[a-z0-9]+", text)
    phrases = []
    for size in (2, 3):
        phrases.extend("".join(chinese[i : i + size]) for i in range(max(0, len(chinese) - size + 1)))
    return chinese + words + phrases


def _score(query: str, row: dict) -> float:
    query_tokens = Counter(_tokens(query))
    haystack = " ".join(
        [
            row.get("category", ""),
            row.get("question", ""),
            row.get("answer", ""),
            row.get("keywords", ""),
        ]
    )
    doc_tokens = Counter(_tokens(haystack))
    if not query_tokens or not doc_tokens:
        return 0.0
    overlap = sum(min(count, doc_tokens[token]) for token, count in query_tokens.items())
    exact_bonus = 0.0
    for item in row.get("keywords", "").split(";"):
        if item and item.lower() in query.lower():
            exact_bonus += 2.5
    if row.get("category", "") and row["category"] in query:
        exact_bonus += 2.0
    if ("坏" in query or "报修" in query or "维修" in query) and ("报修" in haystack or "后勤" in haystack):
        exact_bonus += 3.0
    if ("坏" in query or "报修" in query or "维修" in query) and ("大功率" in haystack or "违规电器" in haystack):
        exact_bonus -= 2.0
    if ("三天" in query or "3天" in query) and ("3天以内" in haystack or "三天以内" in haystack):
        exact_bonus += 1.5
    if ("超过三天" not in query and "超过3天" not in query) and ("超过3天" in haystack or "超过三天" in haystack):
        exact_bonus -= 1.2
    normalized = overlap / math.sqrt(sum(doc_tokens.values()))
    return normalized + exact_bonus


def search_knowledge(query: str, category: str | None = None, limit: int = 5) -> list[dict]:
    rows = load_knowledge()
    if category:
        rows = [row for row in rows if row.get("category") == category]
    ranked = []
    for row in rows:
        score = _score(query, row)
        if score > 0:
            item = dict(row)
            item["score"] = round(score, 3)
            ranked.append(item)
    ranked.sort(key=lambda item: item["score"], reverse=True)
    return ranked[:limit]
