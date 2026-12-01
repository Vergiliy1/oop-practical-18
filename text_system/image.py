from models.text import ImageModel

from .element import Leaf


class Image(Leaf):
    """A text representation of an image for console output."""

    def __init__(self, path, description):
        super().__init__()
        self._model = ImageModel(path, description)

    @property
    def path(self):
        return self._model.path

    @path.setter
    def path(self, value):
        self._model.path = value

    @property
    def description(self):
        return self._model.description

    @description.setter
    def description(self, value):
        self._model.description = value

    def render(self):
        return f"[Зображення: {self.description}; файл: {self.path}]"
