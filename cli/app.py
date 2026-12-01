"""Вибір режиму та спільний цикл інтерпретатора."""

from infra.display import ConsoleDisplayer

from .chars import CharactersMode
from .core import CommandError, require_count
from .io import ConsoleIO
from .text import TextMode


class CLI:
    """Фасад для вибору набору команд, виконання і виведення."""

    EXIT = object()
    _factories = {"chars": CharactersMode, "text": TextMode}

    def __init__(self, io):
        self.io = io
        self._modes = {}
        self._active_mode = None

    def use_mode(self, name):
        if name not in self._factories:
            raise CommandError("Введіть chars або text.")
        if name not in self._modes:
            mode = self._factories[name](self.io, displayer=ConsoleDisplayer(self.io.write))
            mode.commands.register("help", self._help, "help — перелік команд")
            mode.commands.register("mode", self._switch, "mode chars|text — змінити режим")
            mode.commands.register("exit", self._exit, "exit — завершити роботу")
            self._modes[name] = mode
        self._active_mode = self._modes[name]
        return f"Режим {name}. Введіть help для списку команд."

    def exec_command(self, line):
        return self._active_mode.commands.execute(line)

    def display(self, result):
        if result is not None:
            self.io.write(result)

    def process(self, line):
        """Виконує один крок для термінала або графічного вікна."""
        try:
            result = self.exec_command(line)
        except (ValueError, TypeError, IndexError, OSError) as exc:
            result = f"Помилка: {exc}"
        if result is self.EXIT:
            return False
        self.display(result)
        return True

    def save_names(self):
        return self._active_mode.save_names()

    def _help(self, args):
        require_count(args, 0)
        return self._active_mode.commands.help()

    def _switch(self, args):
        require_count(args, 1)
        return self.use_mode(args[0].lower())

    def _exit(self, args):
        require_count(args, 0)
        return self.EXIT


def _choose_mode(argv, io):
    flags = [value for value in argv if value in {"--chars", "--text"}]
    if len(argv) != len(flags) or len(flags) > 1:
        raise CommandError("Запуск: python main.py [--chars|--text].")
    if flags:
        return flags[0][2:]
    while True:
        value = io.ask("Режим (chars/text): ").strip().lower().lstrip("-")
        if value in {"chars", "text"}:
            return value
        io.write("Введіть chars або text.")


def run(argv=None, io=None):
    if argv is None:
        import sys
        argv = sys.argv[1:]
    if io is None:
        io = ConsoleIO()
    cli = CLI(io)
    try:
        cli.display(cli.use_mode(_choose_mode(argv, io)))
    except CommandError as exc:
        cli.display(f"Помилка: {exc}")
        return 2
    except (EOFError, KeyboardInterrupt):
        cli.display("Завершено.")
        return 0
    while True:
        try:
            if not cli.process(io.ask("> ")):
                break
        except (EOFError, KeyboardInterrupt):
            break
        except (ValueError, TypeError, IndexError, OSError) as exc:
            cli.display(f"Помилка: {exc}")
    cli.display("Завершено.")
    return 0
