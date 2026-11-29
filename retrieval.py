"""Lightweight multilingual lexical retrieval for short medicine leaflets."""
from __future__ import annotations

import math
import re
import unicodedata
from collections import Counter

STOPWORDS = {
    "the", "a", "an", "is", "are", "was", "of", "in", "on", "to", "and", "or", "it", "this", "that", "with",
    "for", "i", "my", "me", "do", "does", "what", "how", "can", "if", "you", "your", "be", "have", "not", "any",
    "ما", "ماذا", "هل", "هو", "هي", "في", "من", "على", "عن", "الى", "إلى", "و", "أو", "انا", "أنا", "ده", "دي", "دا",
    "ايه", "إيه", "يعني", "مع", "ال", "لل", "بال", "هذا", "هذه", "الذي", "التي", "ممكن", "لو", "كان", "كانت",
}
SYNONYMS = {
    "examplamine": {"examplamine", "اكسبلامين", "اكسابلامين"},
    "side effect": {"side", "effect", "effects", "adverse", "reaction", "reactions", "جانبي", "جانبية", "الاثار", "الآثار", "اثار", "اعراض", "أعراض"},
    "warning": {"warning", "warnings", "تحذير", "تحذيرات", "خطر", "مخاطر"},
    "interaction": {"interaction", "interactions", "interact", "تداخل", "تداخلات", "يتفاعل", "يتعارض"},
    "drowsiness": {"drowsiness", "drowsy", "sleepy", "نعاس", "النعاس", "ينعس", "منوم"},
    "contraindication": {"contraindicated", "contraindication", "ممنوع", "يمنع", "محظور", "مضاد", "استطباب"},
    "mao_inhibitor": {"inhibitor", "inhibitors", "مثبط", "مثبطات", "تثبيط", "mao"},
    "storage": {"store", "storage", "تخزين", "احفظ", "حفظ"},
    "ingredients": {"ingredient", "ingredients", "مكون", "مكونات", "المكونات"},
    "pregnancy": {"pregnant", "pregnancy", "حامل", "الحمل", "رضاعة", "الرضاعة", "breastfeeding"},
}
TOKEN_TO_CONCEPT = {term: concept for concept, terms in SYNONYMS.items() for term in terms}


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).lower()
    text = re.sub(r"[\u064b-\u065f\u0670\u0640]", "", text)
    return text.translate(str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ى": "ي", "ؤ": "و", "ئ": "ي"}))


def tokens(text: str) -> list[str]:
    output = []
    for word in re.findall(r"[\w]+", normalize(text)):
        if word.startswith("ال") and len(word) > 4:
            word = word[2:]
        if len(word) > 1 and word not in STOPWORDS:
            output.append(word)
    return output


def _expanded(words: list[str]) -> set[str]:
    expanded = set(words)
    expanded.update(TOKEN_TO_CONCEPT[word] for word in words if word in TOKEN_TO_CONCEPT)
    return expanded


def retrieve(question: str, chunks: list[dict], k: int = 3) -> list[dict]:
    """Rank chunks with a small BM25-style score plus Arabic/English synonyms."""
    query = _expanded(tokens(question))
    if not query or not chunks:
        return []
    corpus = [_expanded(tokens(f"{chunk.get('section', '')} {chunk.get('text', '')}")) for chunk in chunks]
    document_frequency = Counter(term for terms in corpus for term in terms)
    avg_len = sum(map(len, corpus)) / max(1, len(corpus))
    scored = []
    for chunk, terms in zip(chunks, corpus):
        length = max(1, len(terms))
        score = 0.0
        for term in query & terms:
            df = document_frequency[term]
            idf = math.log(1 + (len(corpus) - df + 0.5) / (df + 0.5))
            tf = 1 + sum(1 for token in tokens(f"{chunk.get('section', '')} {chunk.get('text', '')}") if token == term)
            score += idf * (tf * 2.2) / (tf + 1.2 * (0.25 + 0.75 * length / max(1, avg_len)))
        if score:
            scored.append((score, chunk))
    scored.sort(key=lambda item: item[0], reverse=True)
    return [chunk for _, chunk in scored[:k]]
