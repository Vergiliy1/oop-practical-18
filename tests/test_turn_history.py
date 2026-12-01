import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from cli.chars import CharactersMode
from data.repository import Repository
from game_app import Game
from game_core import Mage, Warrior
from game_services import MemoryLogger
from infra.json_storage import JsonStorage


class TurnHistoryTests(unittest.TestCase):
    def test_ability_defense_healing_and_failed_actions(self):
        mage, warrior = Mage("Маг"), Warrior("Воїн")
        game = Game(MemoryLogger())
        game.start_match(mage, warrior)
        fireball = mage.abilities[0]

        game.use_ability(mage, fireball, warrior)
        self.assertEqual((mage.mana, warrior.health), (20, 93))
        game.defend(warrior)
        game.use_ability(mage, fireball, warrior)
        self.assertEqual((mage.mana, warrior.health), (0, 80))
        game.heal(warrior, 100)
        self.assertEqual(warrior.health, 120)

        self.assertIn("недостатньо мани", game.use_ability(mage, fireball, warrior))
        with self.assertRaisesRegex(ValueError, "Зараз хід"):
            game.attack(warrior, mage)
        self.assertIs(game.current_character, mage)
        self.assertEqual([turn.action for turn in game.history], ["ability", "defend", "ability", "heal"])
        self.assertEqual([turn.number for turn in game.history], [1, 2, 3, 4])
        self.assertEqual(game.history[0].target, "Воїн")
        self.assertIsNone(game.history[1].target)

        game.start_match(warrior, mage)
        self.assertEqual(game.history, ())
        self.assertIs(game.current_character, warrior)

    def test_history_cli_and_zero_damage(self):
        io = Mock()
        io.ask.side_effect = ["base", "А", "10", "0", "5", "base", "Б", "10", "7", "3"]
        mode = CharactersMode(io)
        execute = mode.commands.execute
        self.assertEqual(execute("history"), "Ходів ще немає.")
        execute("create char")
        execute("create char")
        execute("start 1 2")
        self.assertIn("0 шкоди", execute("act attack 1 2"))
        execute("act defend 2")
        self.assertEqual(len(execute("history").splitlines()), 2)
        self.assertTrue(execute("history --last=1").startswith("2. Б захищається"))
        with self.assertRaisesRegex(ValueError, "додатним"):
            execute("history --last 0")

    def test_save_reload_history_and_reject_corrupt_order(self):
        with tempfile.TemporaryDirectory() as folder:
            repository = Repository(JsonStorage(Path(folder) / "game.json"))
            io = Mock()
            io.ask.side_effect = ["base", "А", "30", "0", "20", "base", "Б", "10", "0", "3"]
            mode = CharactersMode(io, repository)
            for command in ("create char", "create char", "start 1 2", "act attack 1 2", "save бій"):
                mode.commands.execute(command)
            restored = CharactersMode(Mock(), repository)
            restored.commands.execute("load бій")
            self.assertEqual(restored.game.history, mode.game.history)
            self.assertEqual(restored.game.winner.name, "А")
            self.assertEqual(restored.characters.resolve(2).health, 0)
            saved = repository.load("chars", "бій")
            saved["history"][0]["number"] = 2
            repository.save("chars", "пошкоджене", saved)
            with self.assertRaisesRegex(ValueError, "нумерацію"):
                restored.commands.execute("load пошкоджене")
            self.assertEqual(restored.game.history, mode.game.history)

            del saved["history"]
            repository.save("chars", "старе", saved)
            restored.commands.execute("load старе")
            self.assertEqual(restored.game.history, ())
            self.assertEqual(restored.game.winner.name, "А")
