from models.text import ParagraphModel

from .element import Leaf


class Paragraph(Leaf):
    """A regular paragraph of text."""

    def __init__(self, content):
        super().__init__()
        self._model = ParagraphModel(content)

    @property
    def content(self):
        return self._model.content

    @content.setter
    def content(self, value):
        self._model.content = value

    def render(self):
        return str(self.content)
