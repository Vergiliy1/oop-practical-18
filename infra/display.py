"""Способи виведення взаємозамінні через IDisplayer."""
from pathlib import Path
from ports import IDisplayable

class ConsoleDisplayer:
    def __init__(self, write=print):
        self.write = write

    def display(self, value: IDisplayable):
        self.write(value.render())

class FileDisplayer:
    def __init__(self, path):
        self.path = Path(path)

    def display(self, value: IDisplayable):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(value.render() + '\n', encoding='utf-8')

class MemoryDisplayer:
    def __init__(self):
        self.messages = []

    def display(self, value: IDisplayable):
        self.messages.append(value.render())
