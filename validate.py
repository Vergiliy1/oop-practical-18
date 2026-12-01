from game_app import Game
from game_core import Item, Mage, Warrior
from game_services import MemoryLogger


def run_checks():
    logger = MemoryLogger()
    game = Game(logger)
    warrior = Warrior("Остап")
    mage = Mage("Мирослав")

    assert game.add_character(warrior)
    assert game.add_character(mage)
    assert not game.add_character(warrior)
    assert game.current_character is warrior

    sword = Item("Меч", attack_bonus=5)
    assert game.equip(warrior, sword)
    assert warrior.attack_power == 25
    assert not warrior.equip(sword)

    game.attack(warrior, mage)
    assert mage.health == 58
    assert game.current_character is mage

    game.defend(mage)
    before = mage.health
    game.use_ability(warrior, warrior.abilities[0], mage)
    assert before - mage.health == 23

    before = warrior.health
    game.use_ability(mage, mage.abilities[0], warrior)
    assert before - warrior.health == 27
    assert mage.mana == 20

    try:
        warrior.health = 999
        raise AssertionError("Властивість health не повинна змінюватися напряму.")
    except AttributeError:
        pass

    assert len(logger.messages) >= 7
    print("Перевірка пройдена: інкапсуляція, екіпірування, ходи, захист і здібності працюють.")


if __name__ == "__main__":
    run_checks()
