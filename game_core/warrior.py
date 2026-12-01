from .ability import Ability
from .character import Character


class Warrior(Character):
    """Воїн із великим запасом здоров'я та сильним ударом."""

    def __init__(self, name):
        strong_hit = Ability("Сильний удар", power_bonus=25)
        super().__init__(
            name,
            health=120,
            armor=8,
            attack_power=20,
            abilities=[strong_hit],
        )
