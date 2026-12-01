"""Перевірки нових точок розширення та незмінності правил гри."""
import unittest
from unittest.mock import Mock

from cli.core import CommandRegistry
from game_app import Game
from game_core import Character, Mage, Warrior
from game_core.damage import ArmorDamage, PiercingDamage
from game_services.events import EventBus


class BehavioralTests(unittest.TestCase):
    def test_prepared_command_is_delayed_and_keeps_its_arguments(self):
        received = []

        def receiver(args):
            received.append(args.pop())
            return len(args)

        registry = CommandRegistry()
        registry.register('put', receiver, 'put <text>')
        first = registry.prepare('PUT "two words"')
        second = registry.prepare('put second')
        self.assertEqual(received, [])
        self.assertEqual(first.arguments, ('two words',))
        self.assertEqual(first.execute(), 0)
        second.execute()
        first.execute()
        self.assertEqual(received, ['two words', 'second', 'two words'])
        self.assertEqual(first.arguments, ('two words',))

    def test_game_notifies_subscribers_once_after_turn_and_can_unsubscribe(self):
        logger = Mock(spec=['log'])
        game = Game(logger)
        hero, enemy = Warrior('Hero'), Mage('Enemy')
        game.add_character(hero)
        game.add_character(enemy)
        logger.reset_mock()
        observed = []

        def observer(message):
            observed.append((message, game.current_character.name, enemy.health))

        game.subscribe(observer)
        game.subscribe(observer)
        message = game.attack(hero, enemy)
        self.assertEqual(observed, [(message, 'Enemy', 63)])
        logger.log.assert_called_once_with(message)
        game.unsubscribe(observer)
        game.defend(enemy)
        self.assertEqual(len(observed), 1)
        self.assertEqual(logger.log.call_count, 2)

    def test_subscriptions_changed_during_notification_apply_to_next_event(self):
        bus, messages = EventBus(), []

        def second(message):
            messages.append(('second', message))

        def first(message):
            messages.append(('first', message))
            bus.unsubscribe(second)

        bus.subscribe(first)
        bus.subscribe(second)
        bus.publish('one')
        bus.publish('two')
        self.assertEqual(messages, [('first', 'one'), ('second', 'one'), ('first', 'two')])
        with self.assertRaises(TypeError):
            bus.subscribe(None)

    def test_damage_strategy_changes_algorithm_without_exposing_health(self):
        self.assertEqual(Warrior('Fractional').receive_damage(20.5), 12.5)
        hero = Warrior('Hero')
        self.assertEqual(hero.receive_damage(20), 12)
        hero.set_damage_strategy(PiercingDamage())
        hero.prepare_defense()
        self.assertEqual(hero.receive_damage(20), 10)
        self.assertEqual(hero.receive_damage(20), 20)
        hero.set_damage_strategy(ArmorDamage())
        self.assertEqual(hero.receive_damage(20), 12)
        self.assertEqual(hero.health, 66)
        with self.assertRaises(TypeError):
            hero.set_damage_strategy(object())
        invalid = Mock(spec=['calculate'])
        invalid.calculate.return_value = -1
        hero.set_damage_strategy(invalid)
        with self.assertRaises(ValueError):
            hero.receive_damage(20)
        self.assertEqual(hero.health, 66)

    def test_failed_turn_and_mana_shortage_do_not_consume_turn(self):
        logger = Mock(spec=['log'])
        game = Game(logger)
        mage, warrior = Mage('Mage'), Warrior('Hero')
        game.add_character(mage)
        game.add_character(warrior)
        logger.reset_mock()
        with self.assertRaises(ValueError):
            game.attack(warrior, mage)
        self.assertEqual((mage.health, warrior.health, game.turn_index), (80, 120, 0))
        logger.log.assert_not_called()
        mage.spend_mana(40)
        message = game.use_ability(mage, mage.abilities[0], warrior)
        self.assertIn('недостатньо мани', message)
        self.assertEqual((mage.mana, warrior.health, game.turn_index), (0, 120, 0))
        logger.log.assert_called_once_with(message)

    def test_turn_skips_defeated_character_and_invalid_heal_keeps_state(self):
        logger = Mock(spec=['log'])
        game = Game(logger)
        hero, weak, mage = Warrior('Hero'), Character('Weak', 5, 0, 1), Mage('Mage')
        for character in (hero, weak, mage):
            game.add_character(character)
        game.attack(hero, weak)
        self.assertEqual(weak.health, 0)
        self.assertIs(game.current_character, mage)
        logger.reset_mock()
        for target, amount in ((weak, 10), (mage, 0)):
            with self.subTest(target=target.name, amount=amount):
                with self.assertRaises(ValueError):
                    game.heal_target(mage, target, amount)
                self.assertIs(game.current_character, mage)
        logger.log.assert_not_called()
        mage.receive_damage(20)
        game.heal(mage, 100)
        self.assertEqual(mage.health, mage.max_health)
        self.assertIs(game.current_character, hero)
