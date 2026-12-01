"""DTO готують представлення, але самі нічого не друкують."""
from dataclasses import dataclass

@dataclass(frozen=True)
class TextDTO:
    content: str

    def render(self):
        return self.content

@dataclass(frozen=True)
class CharacterDTO:
    name: str
    health: int
    max_health: int
    armor: int
    attack: int
    mana: int | None = None

    @classmethod
    def from_character(cls, character):
        return cls(character.name, character.health, character.max_health,
                   character.armor, character.attack_power,
                   getattr(character, 'mana', None))

    def render(self):
        result = (f"{self.name}: здоров'я {self.health}/{self.max_health}, "
                  f"броня {self.armor}, атака {self.attack}")
        return result if self.mana is None else f"{result}, мана {self.mana}"
