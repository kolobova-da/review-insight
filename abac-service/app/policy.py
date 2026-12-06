"""Lab 7: policy-engine — интерпретатор правил из БД.

Правила лежат в таблице `policies` в JSONB. Движок не знает про роли
и не содержит захардкоженных проверок. Он умеет только матчить
атрибуты субъекта и ресурса по правилам из БД.

Формат condition:
    {
      "subject.role": "executor",                  # точное совпадение
      "subject.department": "=resource.work_type", # равенство с атрибутом ресурса
      "subject.district":   "=resource.district",
      "resource.status":    "in:in_progress,done"  # значение из списка
    }

Все ключи в condition должны выполниться (AND). Если хотя бы один не
совпал — правило не применяется.
"""
from typing import Any

# Префиксы атрибутов
SUBJECT_PREFIX = "subject."
RESOURCE_PREFIX = "resource."


def _resolve(condition_key: str, subject: dict, resource: dict) -> Any:
    """Вернуть значение атрибута по ключу вида 'subject.role' / 'resource.status'."""
    if condition_key.startswith(SUBJECT_PREFIX):
        return subject.get(condition_key[len(SUBJECT_PREFIX):])
    if condition_key.startswith(RESOURCE_PREFIX):
        return resource.get(condition_key[len(RESOURCE_PREFIX):])
    return None


def _match_value(actual: Any, expected: Any, subject: dict, resource: dict) -> bool:
    """Сравнить фактическое значение атрибута с ожидаемым из правила."""
    if isinstance(expected, str) and expected.startswith("=resource."):
        return actual == resource.get(expected[len("=resource."):])
    if isinstance(expected, str) and expected.startswith("=subject."):
        return actual == subject.get(expected[len("=subject."):])
    if isinstance(expected, str) and expected.startswith("in:"):
        options = [o.strip() for o in expected[3:].split(",")]
        return actual in options
    return actual == expected


def rule_matches(condition: dict, subject: dict, resource: dict) -> bool:
    """Проверить, что ВСЕ условия правила выполнены (AND)."""
    if not condition:
        return False
    for key, expected in condition.items():
        actual = _resolve(key, subject, resource)
        if not _match_value(actual, expected, subject, resource):
            return False
    return True


def evaluate(policies: list, action: str, subject: dict, resource: dict) -> bool:
    """True, если хотя бы одно allow-правило для action подходит."""
    for p in policies:
        if p.action != action:
            continue
        if p.effect != "allow":
            continue
        if rule_matches(p.condition, subject, resource):
            return True
    return False


def allowed_actions(policies: list, subject: dict, resource: dict,
                    candidate_actions: list[str]) -> list[str]:
    """Для каждой заявки: какие действия разрешены. Для UI-флагов."""
    return [a for a in candidate_actions if evaluate(policies, a, subject, resource)]