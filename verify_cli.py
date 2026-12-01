"""Перевірка реального потоку команд, ID, навігації та розширюваності."""

from cli import run
from cli.chars import CharactersMode
from cli.core import CommandError, CommandRegistry
from cli.text import TextMode
from text_system import Leaf


class ScriptIO:
    def __init__(self, answers=()):
        self.answers = list(answers)
        self.output = []

    def ask(self, prompt):
        if not self.answers:
            raise AssertionError(f"Неочікуваний запит: {prompt}")
        return self.answers.pop(0)

    def write(self, message):
        self.output.append(str(message))


def expect_error(action):
    try:
        action()
    except (CommandError, ValueError):
        return
    raise AssertionError("Мала виникнути помилка.")


def check_characters():
    io = ScriptIO(["warrior", "Остап", "mage", "Мирослав",
                   "Меч", "5", "0", "Лід", "10", "0"])
    mode = CharactersMode(io)
    command = mode.commands.execute
    assert "[1] Остап" in command("create char")
    assert "[3] Мирослав" in command("create char")
    assert "[5] Меч" in command("create item")
    assert "[10] Лід" in command("create ability --id 10")
    assert "Мирослав" in command("ls char")
    assert "Меч" in command("ls item --id 5")
    assert "екіпірує" in command("add --char_id 1 --id 5")
    assert "отримує" in command("add ability Лід Остап")
    assert "[10] Лід" in command("ls char --id Остап")
    assert "Остап" in command("ls ability --id 10")
    assert "атакує" in command("act attack Остап Мирослав")
    assert "відновлює" in command("act heal Мирослав Мирослав --amount 10")
    assert "використовує" in command("act ability Остап Мирослав --id 2")
    expect_error(lambda: command("act attack Остап Мирослав"))  # не його хід
    assert "уже" in command("add item --char_id Остап --id 5")


def check_text():
    io = ScriptIO(["Розділ", "1", "Вміст", "Джерело", "https://example.org"])
    mode = TextMode(io)
    command = mode.commands.execute
    assert command("pwd") == "/"
    assert "[2]" in command("add container heading")
    assert command("cd Розділ") == "/Розділ"
    assert "[3]" in command("add leaf paragraph")
    assert "[4]" in command("add leaf link")
    assert "Вміст" in command("print --whole")
    assert "[4]" in command("print --whole --id")
    assert command("up") == "/"
    assert command("cd --id 2") == "/Розділ"
    expect_error(lambda: command("cd --id 3"))  # абзац не контейнер
    assert command("rm --id 3 --yes") == "Елемент видалено."
    expect_error(lambda: command("cd /Розділ/Вміст"))
    assert command("rm --yes") == "Елемент видалено."
    assert command("pwd") == "/"

    class Quote(Leaf):
        def __init__(self, content):
            super().__init__()
            self.content = content

        def render(self):
            return f"> {self.content}"

    mode.register_element("leaf", "quote", (("content", "Цитата: ", str),), Quote)
    io.answers.append("Новий тип")
    assert "Новий тип" in command("add leaf quote")
    assert "> Новий тип" in command("print")


def check_registry_and_app():
    commands = CommandRegistry()
    commands.register("custom", lambda args: ":".join(args), "custom — приклад")
    assert commands.execute('custom "слова з пробілом"') == "слова з пробілом"
    io = ScriptIO(["text", "pwd", "exit"])
    assert run([], io) == 0
    assert "/" in io.output
    assert not io.answers
    io = ScriptIO(["help", "exit"])
    assert run(["--chars"], io) == 0
    assert any("create <char" in line for line in io.output)


if __name__ == "__main__":
    check_characters()
    check_text()
    check_registry_and_app()
    print("CLI перевірено: обидва режими, команди, ID, навігація і розширення.")
