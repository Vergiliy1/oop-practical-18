"""Коротка демонстрація патернів без мережі й сторонніх бібліотек."""
from cli.core import CommandRegistry
from game_app import Game
from game_core import Mage, Warrior
from game_core.damage import PiercingDamage
from game_services import MemoryLogger


def main():
    game = Game(MemoryLogger())
    hero, mage = Warrior('Остап'), Mage('Мирослав')
    game.add_character(hero)
    game.add_character(mage)
    game.subscribe(print)

    # Command зберігає дію та її аргументи до виклику execute.
    registry = CommandRegistry()
    registry.register('attack', lambda args: game.attack(hero, mage), 'attack')
    prepared = registry.prepare('attack')
    print('Команду підготовлено. Здоров’я мага:', mage.health)
    prepared.execute()

    # Різні дії проходять однакові етапи TurnAction.execute.
    game.defend(mage)
    game.use_ability(hero, hero.abilities[0], mage)
    game.heal(mage, 10)

    # Strategy: порівняння алгоритмів на окремих персонажах.
    regular, piercing = Warrior('Звичайний'), Warrior('Пробивний')
    piercing.set_damage_strategy(PiercingDamage())
    print('Сила удару 20, броня 8:')
    print('Звичайна шкода:', regular.receive_damage(20))
    print('Шкода без урахування броні:', piercing.receive_damage(20))
    print('\nПоточна гра:')
    print(game.status())


if __name__ == '__main__':
    main()
