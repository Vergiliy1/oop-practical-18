from models.text import HeadingModel

from .element import Container


class Heading(Container):
    """Заголовок, який може містити вкладені елементи документа."""

    def __init__(self, title, level=1):
        super().__init__()
        if not isinstance(title, str) or not title.strip():
            raise ValueError("Заголовок не може бути порожнім.")
        if not isinstance(level, int) or not 1 <= level <= 6:
            raise ValueError("Рівень заголовка має бути від 1 до 6.")
        self._model = HeadingModel(title, level)

    @property
    def title(self):
        return self._model.title

    @title.setter
    def title(self, value):
        self._model.title = value

    @property
    def level(self):
        return self._model.level

    @level.setter
    def level(self, value):
        self._model.level = value

    def render(self):
        line = f"{'#' * self.level} {self.title}"
        children = self._render_children()
        return f"{line}\n\n{children}" if children else line
