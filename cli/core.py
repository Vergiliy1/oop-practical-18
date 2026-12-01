"""Розбір команд і реєстр, незалежні від конкретного режиму."""

import shlex
from dataclasses import dataclass
from collections.abc import Callable


class CommandError(ValueError):
    """Помилка введення, яку слід показати користувачу без traceback."""


@dataclass(frozen=True)
class Command:
    name: str
    usage: str
    action: Callable[[list[str]], object]

    def bind(self, arguments):
        return CommandInvocation(self, tuple(arguments))


@dataclass(frozen=True)
class CommandInvocation:
    """Command: дія, отримувач (bound method) і аргументи збережені разом."""
    command: Command
    arguments: tuple[str, ...]

    def execute(self):
        # Старі обробники отримують власний список і можуть змінювати його.
        return self.command.action(list(self.arguments))


class CommandRegistry:
    def __init__(self):
        self._commands = {}

    def register(self, name, action, usage):
        """Нові команди реєструються без зміни циклу інтерпретатора."""
        if name in self._commands:
            raise ValueError(f"Команда {name} уже зареєстрована.")
        self._commands[name] = Command(name, usage, action)

    def prepare(self, line):
        """Підготовлена команда може бути виконана пізніше або передана в чергу."""
        try:
            parts = shlex.split(line)
        except ValueError as exc:
            raise CommandError(f"Некоректні лапки: {exc}") from exc
        if not parts:
            return None
        name, *args = parts
        command = self._commands.get(name.lower())
        if command is None:
            raise CommandError(f"Невідома команда: {name}. Введіть help.")
        return command.bind(args)

    def execute(self, line):
        command = self.prepare(line)
        return command.execute() if command is not None else None

    def help(self):
        return "\n".join(command.usage for command in self._commands.values())


def parse_options(tokens, *, values=(), flags=()):
    """Повертає позиційні аргументи та іменовані опції --key value / --key=value."""
    values, flags = set(values), set(flags)
    positional, options = [], {}
    index = 0
    while index < len(tokens):
        token = tokens[index]
        if not token.startswith("--"):
            positional.append(token)
            index += 1
            continue
        name, has_equal, inline = token[2:].partition("=")
        if name in options:
            raise CommandError(f"Опцію --{name} указано двічі.")
        if name in flags:
            if has_equal:
                raise CommandError(f"Опція --{name} не приймає значення.")
            options[name] = True
        elif name in values:
            if has_equal:
                if not inline:
                    raise CommandError(f"Після --{name} потрібне значення.")
                options[name] = inline
            else:
                index += 1
                if index >= len(tokens) or tokens[index].startswith("--"):
                    raise CommandError(f"Після --{name} потрібне значення.")
                options[name] = tokens[index]
        else:
            raise CommandError(f"Невідома опція: --{name}.")
        index += 1
    return positional, options


def require_count(args, minimum, maximum=None):
    maximum = minimum if maximum is None else maximum
    if not minimum <= len(args) <= maximum:
        raise CommandError("Некоректна кількість аргументів. Введіть help.")


def nonnegative_int(value, label):
    try:
        number = int(value)
    except ValueError as exc:
        raise CommandError(f"{label} має бути цілим числом.") from exc
    if number < 0:
        raise CommandError(f"{label} не може бути від'ємним.")
    return number


def positive_int(value, label):
    number = nonnegative_int(value, label)
    if number == 0:
        raise CommandError(f"{label} має бути додатним.")
    return number
