from models.text import LinkModel

from .element import Leaf


class Link(Leaf):
    """A named link to a web page."""

    def __init__(self, label, url):
        super().__init__()
        self._model = LinkModel(label, url)

    @property
    def label(self):
        return self._model.label

    @label.setter
    def label(self, value):
        self._model.label = value

    @property
    def url(self):
        return self._model.url

    @url.setter
    def url(self, value):
        self._model.url = value

    def render(self):
        return f"{self.label}: {self.url}"
