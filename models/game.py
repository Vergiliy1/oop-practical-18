"""Чисті дані: без команд, правил гри, файлів і консольного виведення."""
from dataclasses import dataclass, field

@dataclass(frozen=True)
class ItemModel:
    name: str
    attack_bonus: int = 0
    armor_bonus: int = 0
    description: str = ''
    weapon_type: str = ''
    rarity: int = 0
    source_id: str = ''

@dataclass(frozen=True)
class AbilityModel:
    name: str
    power_bonus: int
    mana_cost: int = 0
    description: str = ''

@dataclass
class CharacterModel:
    name: str
    max_health: int
    health: int
    base_armor: int
    base_attack_power: int
    is_defending: bool = False
    mana: int | None = None
    description: str = ''
    element: str = ''
    weapon_type: str = ''
    rarity: int = 0
    source_id: str = ''

@dataclass
class GameModel:
    turn_index: int = 0
    history: list["Turn"] = field(default_factory=list)


@dataclass(frozen=True)
class Turn:
    number: int
    action: str
    actor: str
    target: str | None
    message: str

    def __post_init__(self):
        if type(self.number) is not int or self.number < 1:
            raise ValueError("Номер ходу має бути додатним цілим числом.")
        if self.action not in ("attack", "ability", "defend", "heal"):
            raise ValueError("Невідома дія в історії ходів.")
        if not isinstance(self.actor, str) or not self.actor.strip():
            raise ValueError("У записі ходу відсутнє ім’я персонажа.")
        if not isinstance(self.message, str) or not self.message.strip():
            raise ValueError("У записі ходу відсутній результат.")
        if self.action == "defend":
            if self.target is not None:
                raise ValueError("Захист не приймає ціль.")
        elif not isinstance(self.target, str) or not self.target.strip():
            raise ValueError("У записі ходу відсутня ціль.")
