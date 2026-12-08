import re

from app.knowledge import KNOWLEDGE_BASE
from app.schemas import KnowledgeChunk


def tokenize(value: str) -> list[str]:
    return [token for token in re.sub(r"[^a-z0-9+#. ]+", " ", value.lower()).split() if len(token) > 2]


def retrieve_relevant_chunks(query: str, limit: int = 7) -> list[KnowledgeChunk]:
    query_tokens = set(tokenize(query))
    scored: list[tuple[int, KnowledgeChunk]] = []

    for chunk in KNOWLEDGE_BASE:
        haystack = tokenize(f"{chunk.title} {chunk.section} {chunk.content} {' '.join(chunk.tags)}")
        overlap = sum(1 for token in haystack if token in query_tokens)
        exact_boost = 3 if any(tag in query.lower() for tag in chunk.tags) else 0
        score = overlap + exact_boost
        if score:
            scored.append((score, chunk))

    scored.sort(key=lambda item: item[0], reverse=True)
    return [chunk for _, chunk in scored[:limit]]


def format_context(chunks: list[KnowledgeChunk]) -> str:
    return "\n".join(f"[{chunk.section}] {chunk.title}: {chunk.content}" for chunk in chunks)
