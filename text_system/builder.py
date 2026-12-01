from ports import IDisplayer
from presentation.dto import TextDTO

from .element import Container, IText
from .heading import Heading
from .image import Image
from .link import Link
from .paragraph import Paragraph
from .text import Text


class TextBuilder:
    """Єдиний API для створення та компонування структурованого тексту."""

    def __init__(self, document=None, displayer: IDisplayer | None = None):
        self._displayer = displayer
        if document is not None and not isinstance(document, Text):
            raise TypeError("Документ має бути об'єктом Text.")
        self._document = document if document is not None else Text()
        self._types = {"heading": Heading, "paragraph": Paragraph,
                       "link": Link, "image": Image}

    @property
    def document(self):
        return self._document

    def _add(self, element, parent):
        target = self._document if parent is None else parent
        if not isinstance(target, Container):
            raise TypeError("Батьківський елемент має бути контейнером.")
        node = target
        while node is not None and node is not self._document:
            node = node.parent
        if node is not self._document:
            raise ValueError("Контейнер не належить цьому документу.")
        return target.add(element)

    def register_type(self, name, factory):
        """Розширення новим типом без зміни методу створення."""
        if name in self._types:
            raise ValueError(f"Тип {name} уже зареєстрований.")
        if not callable(factory):
            raise TypeError("Фабрика має бути функцією або класом.")
        self._types[name] = factory

    def create(self, kind, *, parent=None, **data):
        try:
            factory = self._types[kind]
        except KeyError as exc:
            raise ValueError(f"Невідомий тип елемента: {kind}.") from exc
        element = factory(**data)
        if not isinstance(element, IText):
            raise TypeError("Фабрика повинна повертати елемент IText.")
        return self._add(element, parent)

    def add_heading(self, title, level=1, parent=None):
        return self.create("heading", title=title, level=level, parent=parent)

    def add_paragraph(self, content, parent=None):
        return self.create("paragraph", content=content, parent=parent)

    def add_link(self, label, url, parent=None):
        return self.create("link", label=label, url=url, parent=parent)

    def add_image(self, path, description, parent=None):
        return self.create("image", path=path, description=description, parent=parent)

    def render(self):
        return self._document.render()

    def set_displayer(self, displayer: IDisplayer):
        self._displayer = displayer

    def display(self):
        if self._displayer is None:
            raise ValueError("Спочатку задайте спосіб виведення.")
        self._displayer.display(TextDTO(self.render()))
