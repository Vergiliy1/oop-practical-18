from models.game import ItemModel

class Item:
    """Предмет екіпірування з бонусами до атаки та броні."""

    def __init__(self, name, attack_bonus=0, armor_bonus=0, description='',
                 weapon_type='', rarity=0, source_id=''):
        if not name:
            raise ValueError("Назва предмета не може бути порожньою.")
        if attack_bonus < 0 or armor_bonus < 0:
            raise ValueError("Бонуси предмета не можуть бути від'ємними.")

        if any(not isinstance(value, str) for value in (description, weapon_type, source_id)):
            raise ValueError('Метадані предмета мають бути текстом.')
        if type(rarity) is not int or not 0 <= rarity <= 5:
            raise ValueError('Некоректна рідкість предмета.')
        self._model = ItemModel(name, attack_bonus, armor_bonus, description,
                                weapon_type, rarity, source_id)

    @property
    def description(self):
        return self._model.description

    @property
    def weapon_type(self):
        return self._model.weapon_type

    @property
    def rarity(self):
        return self._model.rarity

    @property
    def source_id(self):
        return self._model.source_id

    def to_model(self):
        return self._model

    @property
    def name(self):
        return self._model.name

    @property
    def attack_bonus(self):
        return self._model.attack_bonus

    @property
    def armor_bonus(self):
        return self._model.armor_bonus
