"""Сумісний імпорт консольного адаптера та перевірка вводу."""
from infra.console import ConsoleIO

def ask_text(io, prompt):
    value = io.ask(prompt).strip()
    if not value:
        raise ValueError("Значення не може бути порожнім.")
    return value
