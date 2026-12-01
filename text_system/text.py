from .element import Container
from .heading import Heading


class Text(Container):
    """Корінь документа; зберігає елементи у порядку відображення."""

    def render(self):
        return self._render_children()

    def table_of_contents(self):
        lines = []

        def visit(container):
            for element in container.elements:
                if isinstance(element, Heading):
                    indent = "    " * (element.level - 1)
                    lines.append(f"{indent}{element.title}")
                if isinstance(element, Container):
                    visit(element)

        visit(self)
        return "\n".join(lines)
