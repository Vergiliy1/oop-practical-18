"""Команди навігації та редагування дерева структурованого тексту."""

from text_system import Container, Heading, Image, Link, Paragraph, TextBuilder

from data.codecs import capture_text, restore_text
from .persistence import PersistenceCommands

from .core import (CommandError, CommandRegistry, parse_options, positive_int,
                   require_count)
from .io import ask_text


class TextMode(PersistenceCommands):
    def __init__(self, io, repository=None, displayer=None):
        self.io = io
        self.builder = TextBuilder()
        self.current = self.builder.document
        self._ids = {self.current: 1}
        self._next_id = 2
        self._element_specs = {}
        self.register_element("container", "heading", (
            ("title", "Назва заголовка: ", str),
            ("level", "Рівень 1–6: ", lambda value: positive_int(value, "Рівень")),
        ))
        self.register_element("leaf", "paragraph", (
            ("content", "Текст абзацу: ", str),
        ))
        self.register_element("leaf", "link", (
            ("label", "Підпис посилання: ", str),
            ("url", "URL: ", str),
        ))
        self.register_element("leaf", "image", (
            ("path", "Шлях до зображення: ", str),
            ("description", "Опис: ", str),
        ))
        self.commands = CommandRegistry()
        self.commands.register("pwd", self.pwd, "pwd — поточний шлях у документі")
        self.commands.register("print", self.print_node,
                               "print [--whole] [--id] — поточний елемент або весь документ")
        self.commands.register("add", self.add,
                               "add <container|leaf> <heading|paragraph|link|image> — діалог створення")
        self.commands.register("rm", self.rm,
                               "rm [назва|--id N] [--yes] — видалити дочірній або поточний вузол")
        self.commands.register("up", self.up, "up — перейти до батьківського вузла")
        self.commands.register("cd", self.cd,
                               "cd <шлях>|--id N — перейти до контейнера")

        self._init_persistence('text', repository, displayer)

    def _facade(self):
        return self.builder

    def _set_displayer(self, displayer):
        self.builder.set_displayer(displayer)

    def _snapshot(self):
        return capture_text(self)

    def _restore(self, snapshot):
        builder, current, ids, next_id = restore_text(snapshot, self.displayer)
        builder._types.update(self.builder._types)
        self.builder, self.current = builder, current
        self._ids, self._next_id = ids, next_id

    def register_element(self, category, kind, fields, factory=None):
        """Розширення типів діалогу без зміни команди add."""
        if category not in {"container", "leaf"}:
            raise ValueError("Категорія має бути container або leaf.")
        if (category, kind) in self._element_specs:
            raise ValueError(f"Тип {kind} уже зареєстрований.")
        if factory is not None:
            self.builder.register_type(kind, factory)
        self._element_specs[(category, kind)] = tuple(fields)

    def _remember(self, node):
        self._ids[node] = self._next_id
        self._next_id += 1
        return self._ids[node]

    def _forget(self, node):
        if isinstance(node, Container):
            for child in node.elements:
                self._forget(child)
        self._ids.pop(node, None)

    def _by_id(self, selector):
        number = positive_int(selector, "ID")
        for node, saved_id in self._ids.items():
            if saved_id == number:
                return node
        raise CommandError(f"Елемент з ID {number} не знайдено.")

    def _name(self, node):
        if isinstance(node, Heading):
            return node.title
        if isinstance(node, Paragraph):
            return str(node.content)
        if isinstance(node, Link):
            return node.label
        if isinstance(node, Image):
            return node.description
        for field in ("title", "label", "description", "content", "name"):
            value = getattr(node, field, None)
            if value is not None:
                return str(value)
        return type(node).__name__

    def _child(self, parent, selector):
        matches = [node for node in parent.elements
                   if self._name(node).casefold() == selector.casefold()]
        if len(matches) == 1:
            return matches[0]
        if len(matches) > 1:
            raise CommandError(f"Назва «{selector}» неоднозначна. Використайте --id.")
        raise CommandError(f"У поточному контейнері немає елемента «{selector}».")

    def pwd(self, tokens):
        require_count(tokens, 0)
        names = []
        node = self.current
        while node is not self.builder.document:
            names.append(self._name(node))
            node = node.parent
        return "/" + "/".join(reversed(names))

    def _render_with_ids(self, node):
        number = self._ids[node]
        if node is self.builder.document:
            header = f"[{number}] /"
        elif isinstance(node, Heading):
            header = f"[{number}] {'#' * node.level} {node.title}"
        else:
            header = f"[{number}] {node.render()}"
        if isinstance(node, Container):
            children = "\n\n".join(self._render_with_ids(child)
                                   for child in node.elements)
            return f"{header}\n\n{children}" if children else header
        return header

    def print_node(self, tokens):
        args, opts = parse_options(tokens, flags={"whole", "id"})
        require_count(args, 0)
        node = self.builder.document if opts.get("whole") else self.current
        content = self._render_with_ids(node) if opts.get("id") else node.render()
        return content or "(порожньо)"

    def add(self, tokens):
        require_count(tokens, 2)
        category, kind = [value.lower() for value in tokens]
        fields = self._element_specs.get((category, kind))
        if fields is None:
            raise CommandError("Доступні: container heading; leaf paragraph|link|image.")
        data = {name: convert(ask_text(self.io, prompt))
                for name, prompt, convert in fields}
        node = self.builder.create(kind, parent=self.current, **data)
        return f"Додано [{self._remember(node)}] {self._name(node)}."

    def rm(self, tokens):
        args, opts = parse_options(tokens, values={"id"}, flags={"yes"})
        require_count(args, 0, 1)
        if args and "id" in opts:
            raise CommandError("Укажіть назву або --id, а не обидва.")
        if "id" in opts:
            node = self._by_id(opts["id"])
            if node.parent is not self.current:
                raise CommandError("ID має вказувати на прямий дочірній елемент.")
        elif args:
            node = self._child(self.current, args[0])
        else:
            node = self.current
        if node is self.builder.document:
            raise CommandError("Корінь документа видаляти не можна.")
        if not opts.get("yes"):
            answer = self.io.ask(f"Видалити «{self._name(node)}»? [так/ні]: ").strip().casefold()
            if answer not in {"так", "т", "yes", "y"}:
                return "Скасовано."
        parent = node.parent
        parent.remove(parent.elements.index(node))
        if node is self.current:
            self.current = parent
        self._forget(node)
        return "Елемент видалено."

    def up(self, tokens):
        require_count(tokens, 0)
        if self.current.parent is not None:
            self.current = self.current.parent
        return self.pwd([])

    def cd(self, tokens):
        args, opts = parse_options(tokens, values={"id"})
        if args and "id" in opts:
            raise CommandError("Укажіть шлях або --id, а не обидва.")
        if "id" in opts:
            require_count(args, 0)
            target = self._by_id(opts["id"])
            if not isinstance(target, Container):
                raise CommandError("Перейти можна лише до контейнера.")
            self.current = target
            return self.pwd([])
        require_count(args, 1)
        path = args[0]
        node = self.builder.document if path.startswith("/") else self.current
        for segment in path.split("/"):
            if segment in {"", "."}:
                continue
            if segment == "..":
                node = node.parent or node
                continue
            next_node = self._child(node, segment)
            if not isinstance(next_node, Container):
                raise CommandError(f"«{segment}» не є контейнером.")
            node = next_node
        self.current = node
        return self.pwd([])
