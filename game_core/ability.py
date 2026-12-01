from models.game import AbilityModel

class Ability:
    """Описує спеціальну здібність персонажа."""

    def __init__(self, name, power_bonus, mana_cost=0, description=''):
        if not name:
            raise ValueError("Назва здібності не може бути порожньою.")
        if power_bonus < 0 or mana_cost < 0:
            raise ValueError("Значення здібності не можуть бути від'ємними.")

        if not isinstance(description, str):
            raise ValueError('Опис здібності має бути текстом.')
        self._model = AbilityModel(name, power_bonus, mana_cost, description)

    @property
    def description(self):
        return self._model.description

    def to_model(self):
        return self._model

    @property
    def name(self):
        return self._model.name

    @property
    def power_bonus(self):
        return self._model.power_bonus

    @property
    def mana_cost(self):
        return self._model.mana_cost
