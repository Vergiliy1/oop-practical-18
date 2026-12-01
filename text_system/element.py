from abc import ABC, abstractmethod


class IText(ABC):
    """Спільний тип усіх елементів структурованого тексту."""

    def __init__(self):
        self._parent = None

    @property
    def parent(self):
        return self._parent

    @abstractmethod
    def render(self):
        """Повернути текстове представлення елемента."""

    def __str__(self):
        return self.render()


class Container(IText, ABC):
    """Елемент, який може містити інші елементи."""

    def __init__(self):
        super().__init__()
        self._elements = []

    @property
    def elements(self):
        return tuple(self._elements)

    def add(self, element):
        if not isinstance(element, IText):
            raise TypeError("Можна додавати лише елементи IText.")
        if element.parent is not None:
            raise ValueError("Елемент уже належить іншому контейнеру.")
        ancestor = self
        while ancestor is not None:
            if ancestor is element:
                raise ValueError("Елемент не може містити самого себе.")
            ancestor = ancestor.parent
        self._elements.append(element)
        element._parent = self
        return element

    def remove(self, index):
        element = self._elements.pop(index)
        element._parent = None
        return element

    def move(self, old_index, new_index):
        if not (0 <= old_index < len(self._elements)
                and 0 <= new_index < len(self._elements)):
            raise IndexError("Позиція елемента поза межами контейнера.")
        element = self._elements.pop(old_index)
        self._elements.insert(new_index, element)

    def _render_children(self):
        return "\n\n".join(element.render() for element in self._elements)


class Leaf(IText, ABC):
    """Кінцевий елемент, який не містить інших елементів."""
