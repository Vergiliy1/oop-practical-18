"""Модульні тести правил гри. Кожний тест має структуру Arrange–Act–Assert."""
import unittest
from unittest.mock import Mock

from game_app import Game
from game_core import Item, Mage, Warrior


class CharacterTests(unittest.TestCase):
    def test_equipment_changes_stats_once(self):
        # Arrange
        hero, item = Warrior('Hero'), Item('Sword', 5, 2)
        # Act
        first, second = hero.equip(item), hero.equip(item)
        # Assert
        self.assertTrue(first)
        self.assertFalse(second)
        self.assertEqual((hero.attack_power, hero.armor, hero.items), (25, 10, (item,)))


    def test_defense_applies_to_one_hit_only(self):
        hero = Warrior('Hero')
        hero.prepare_defense()
        damages = (hero.receive_damage(29), hero.receive_damage(29))
        self.assertEqual(damages, (10, 21))
        self.assertEqual(hero.health, 89)


    def test_mage_mana_success_and_shortage(self):
        mage = Mage('Mage')
        self.assertTrue(mage.spend_mana(30))
        self.assertFalse(mage.spend_mana(20))
        self.assertEqual(mage.mana, 10)
        with self.assertRaises(ValueError):
            mage.spend_mana(-1)


class GameTests(unittest.TestCase):
    def setUp(self):
        self.logger = Mock(spec=['log'])
        self.game = Game(self.logger)
        self.warrior, self.mage = Warrior('Hero'), Mage('Mage')
        self.game.add_character(self.warrior)
        self.game.add_character(self.mage)
        self.logger.reset_mock()

    def test_attack_damage_turn_and_single_log_call(self):
        # Arrange: game and dependencies are created in setUp.
        # Act
        message = self.game.attack(self.warrior, self.mage)
        # Assert: public state and interaction with the mock logger.
        self.assertEqual(self.mage.health, 63)
        self.assertIs(self.game.current_character, self.mage)
        self.logger.log.assert_called_once_with(message)


if __name__ == '__main__':
    unittest.main()
