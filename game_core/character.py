from copy import deepcopy
from models.game import CharacterModel
from presentation.dto import CharacterDTO
from .damage import ArmorDamage

class Character:
    """Базовий персонаж із захищеним станом і відкритою поведінкою."""

    def __init__(self, name, health, armor, attack_power, abilities=None, *,
                 description='', element='', weapon_type='', rarity=0, source_id='',
                 damage_strategy=None):
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Ім'я персонажа не може бути порожнім.")
        if health <= 0 or armor < 0 or attack_power < 0:
            raise ValueError("Некоректні характеристики персонажа.")

        if any(not isinstance(value, str) for value in (description, element, weapon_type, source_id)):
            raise ValueError('Метадані персонажа мають бути текстом.')
        if type(rarity) is not int or not 0 <= rarity <= 5:
            raise ValueError('Некоректна рідкість персонажа.')
        self._model = CharacterModel(name, health, health, armor, attack_power,
                                     description=description, element=element,
                                     weapon_type=weapon_type, rarity=rarity, source_id=source_id)
        self.__items = []
        self.__abilities = tuple(abilities or [])
        self.set_damage_strategy(damage_strategy if damage_strategy is not None else ArmorDamage())

    def set_damage_strategy(self, strategy):
        """Strategy — замінюємо алгоритм, не передаємо йому змінювану модель."""
        if not callable(getattr(strategy, 'calculate', None)):
            raise TypeError('Стратегія має реалізувати calculate(power, armor).')
        self.__damage_strategy = strategy

    @property
    def name(self):
        return self._model.name

    @property
    def description(self):
        return self._model.description

    @property
    def element(self):
        return self._model.element

    @property
    def weapon_type(self):
        return self._model.weapon_type

    @property
    def rarity(self):
        return self._model.rarity

    @property
    def source_id(self):
        return self._model.source_id

    @property
    def max_health(self):
        return self._model.max_health

    @property
    def health(self):
        return self._model.health

    @property
    def armor(self):
        item_bonus = sum(item.armor_bonus for item in self.__items)
        return self._model.base_armor + item_bonus

    @property
    def attack_power(self):
        item_bonus = sum(item.attack_bonus for item in self.__items)
        return self._model.base_attack_power + item_bonus

    @property
    def items(self):
        return tuple(self.__items)

    @property
    def abilities(self):
        return self.__abilities

    def is_alive(self):
        return self._model.health > 0

    def receive_damage(self, power):
        """Зменшує здоров'я та повертає фактичну шкоду."""
        if power < 0:
            raise ValueError("Сила удару не може бути від'ємною.")

        damage = self.__damage_strategy.calculate(power, self.armor)
        if damage < 0:
            raise ValueError('Стратегія має повернути невід’ємну шкоду.')
        if self._model.is_defending:
            damage //= 2
            self._model.is_defending = False

        damage = min(damage, self._model.health)
        self._model.health -= damage
        return damage

    def restore_health(self, amount):
        """Відновлює здоров'я та повертає фактичне значення лікування."""
        if amount <= 0:
            raise ValueError("Лікування має бути додатним.")
        if not self.is_alive():
            return 0

        restored = min(amount, self._model.max_health - self._model.health)
        self._model.health += restored
        return restored

    def prepare_defense(self):
        if not self.is_alive():
            return False
        self._model.is_defending = True
        return True

    def equip(self, item):
        if self.weapon_type and item.weapon_type and self.weapon_type.casefold() != item.weapon_type.casefold():
            raise ValueError(f'Персонажу потрібна зброя типу {self.weapon_type}.')
        if item in self.__items:
            return False
        self.__items.append(item)
        return True

    def find_ability(self, name):
        for ability in self.__abilities:
            if ability.name == name:
                return ability
        return None

    def add_ability(self, ability):
        """Додає здібність один раз, не відкриваючи колекцію для зміни ззовні."""
        from .ability import Ability

        if not isinstance(ability, Ability):
            raise TypeError("Можна додавати лише об'єкти Ability.")
        if ability in self.__abilities:
            return False
        self.__abilities += (ability,)
        return True

    def spend_mana(self, amount):
        """Звичайні персонажі не використовують ману."""
        return amount == 0

    def to_model(self):
        return deepcopy(self._model)

    @classmethod
    def from_model(cls, model, items=(), abilities=()):
        if (type(model.max_health) is not int or model.max_health <= 0
                or type(model.health) is not int or not 0 <= model.health <= model.max_health
                or type(model.base_armor) is not int or model.base_armor < 0
                or type(model.base_attack_power) is not int or model.base_attack_power < 0
                or not isinstance(model.name, str) or not model.name.strip()
                or type(model.is_defending) is not bool):
            raise ValueError("Некоректний стан персонажа.")
        if (any(not isinstance(value, str) for value in
                (model.description, model.element, model.weapon_type, model.source_id))
                or type(model.rarity) is not int or not 0 <= model.rarity <= 5):
            raise ValueError('Некоректні метадані персонажа.')
        from .mage import Mage
        from .warrior import Warrior
        if cls not in (Character, Mage, Warrior):
            raise ValueError("Невідомий тип персонажа.")
        if cls is Mage:
            if type(model.mana) is not int or not 0 <= model.mana <= 40:
                raise ValueError("Некоректний запас мани.")
        elif model.mana is not None:
            raise ValueError("Цей персонаж не використовує ману.")
        obj = cls(model.name) if cls is not Character else cls(
            model.name, model.max_health, model.base_armor, model.base_attack_power)
        obj._model = deepcopy(model)
        obj.__items = list(items)
        obj.__abilities = tuple(abilities)
        return obj

    def __str__(self):
        return CharacterDTO.from_character(self).render()
