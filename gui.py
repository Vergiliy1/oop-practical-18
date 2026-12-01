"""Графічна оболонка текстової гри на PyQt6."""

from shlex import quote

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFontDatabase
from PyQt6.QtWidgets import (
    QApplication, QHBoxLayout, QInputDialog, QLabel, QLineEdit, QMainWindow,
    QPlainTextEdit, QPushButton, QSizePolicy, QVBoxLayout, QWidget,
)

from cli.app import CLI


class WindowIO:
    """Введення через діалог і виведення в поле журналу."""

    def __init__(self, window, transcript):
        self.window = window
        self.transcript = transcript

    def ask(self, prompt):
        answer, accepted = QInputDialog.getText(self.window, "Введення даних", prompt.strip())
        if not accepted:
            raise ValueError("Дію скасовано.")
        return answer

    def write(self, message):
        self.transcript.appendPlainText(str(message))


class GameWindow(QMainWindow):
    LATEST = "Останнє збереження"

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Покрокова текстова гра")
        self.resize(790, 510)
        self.setMinimumSize(600, 340)

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)
        self.setCentralWidget(content)

        self.save_name = None
        self.save_label = QLabel(self.LATEST)
        self.save_label.setTextFormat(Qt.TextFormat.PlainText)
        self.save_label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        select = QPushButton("Вибрати збереження")
        load = QPushButton("Завантажити")
        select.clicked.connect(self.choose_save)
        load.clicked.connect(self.load_save)
        save_row = QHBoxLayout()
        save_row.addWidget(self.save_label, 1)
        save_row.addWidget(select)
        save_row.addWidget(load)
        layout.addLayout(save_row)

        self.transcript = QPlainTextEdit()
        self.transcript.setAccessibleName("Вивід гри")
        self.transcript.setReadOnly(True)
        self.transcript.setTabChangesFocus(True)
        font = QFontDatabase.systemFont(QFontDatabase.SystemFont.FixedFont)
        font.setPointSize(11)
        self.transcript.setFont(font)
        layout.addWidget(self.transcript, 1)

        self.command = QLineEdit()
        self.command.setAccessibleName("Команда гри")
        self.command.setPlaceholderText("Введіть команду")
        execute = QPushButton("Виконати")
        self.command.returnPressed.connect(self.submit)
        execute.clicked.connect(self.submit)
        command_row = QHBoxLayout()
        command_row.addWidget(self.command, 1)
        command_row.addWidget(execute)
        layout.addLayout(command_row)

        self.io = WindowIO(self, self.transcript)
        self.cli = CLI(self.io)
        self.io.write(self.cli.use_mode("chars"))

    def submit(self):
        line = self.command.text().strip()
        if line:
            self.command.clear()
            self.execute(line)

    def execute(self, line):
        self.io.write(f"> {line}")
        if not self.cli.process(line):
            self.close()
        else:
            self.command.setFocus()

    def choose_save(self):
        try:
            names = self.cli.save_names()
        except (OSError, ValueError) as error:
            self.io.write(f"Помилка: {error}")
            return
        if not names:
            self.io.write("Збережень немає. Створіть збереження командою save <назва>.")
            return

        choices = {self.LATEST: None, **{f"«{name}»": name for name in names}}
        labels = list(choices)
        selected = self.save_label.text()
        index = labels.index(selected) if selected in choices else 0
        label, accepted = QInputDialog.getItem(
            self, "Збереження гри", "Виберіть збереження", labels, index, False,
        )
        if accepted:
            self.save_name = choices[label]
            self.save_label.setText(label)

    def load_save(self):
        line = "load" if self.save_name is None else f"load {quote(self.save_name)}"
        self.execute(line)


def main():
    app = QApplication([])
    window = GameWindow()
    window.show()
    window.command.setFocus()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
