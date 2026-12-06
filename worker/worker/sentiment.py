"""Lab 4: простая rule-based классификация тональности.

В реальной системе — ML-модель (RuBERT / Dostoevsky / fine-tune).
Для учебного проекта — ключевые слова, воспроизводимо, без зависимостей.
"""
NEGATIVE = {
    "плохо", "ужасно", "брак", "сломалось", "разочарован", "отвратительно",
    "ужас", "плохой", "не работает", "разбит", "дефект", "недоволен",
}
POSITIVE = {
    "отлично", "супер", "хорошо", "рекомендую", "доволен", "прекрасно",
    "нравится", "люблю", "лучший", "качественно", "великолепно", "спасибо",
}


def classify(text: str) -> tuple[str, float, list]:
    """Возвращает (sentiment, confidence, topics)."""
    t = (text or "").lower()
    neg = sum(1 for w in NEGATIVE if w in t)
    pos = sum(1 for w in POSITIVE if w in t)

    if neg > pos:
        return "negative", min(0.95, 0.6 + 0.1 * neg), []
    if pos > neg:
        return "positive", min(0.95, 0.6 + 0.1 * pos), []
    return "neutral", 0.5, []