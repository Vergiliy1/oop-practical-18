from .ability import Ability
from .character import Character


class Mage(Character):
    """Маг витрачає ману на вогняну кулю."""

    def __init__(self, name):
        fireball = Ability("Вогняна куля", power_bonus=20, mana_cost=20)
        super().__init__(
            name,
            health=80,
            armor=3,
            attack_power=15,
            abilities=[fireball],
        )
        self._model.mana = 40

    @property
    def mana(self):
        return self._model.mana

    def spend_mana(self, amount):
        if amount < 0:
            raise ValueError("Витрати мани не можуть бути від'ємними.")
        if self._model.mana < amount:
            return False
        self._model.mana -= amount
        return True

