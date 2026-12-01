"""Моделі атрибутів текстових елементів та серіалізованого дерева."""
from dataclasses import dataclass, field

@dataclass
class HeadingModel:
    title: str
    level: int = 1

@dataclass
class ParagraphModel:
    content: str

@dataclass
class LinkModel:
    label: str
    url: str

@dataclass
class ImageModel:
    path: str
    description: str

@dataclass
class TextNodeModel:
    id: int
    kind: str
    attributes: dict = field(default_factory=dict)
    children: list['TextNodeModel'] = field(default_factory=list)
