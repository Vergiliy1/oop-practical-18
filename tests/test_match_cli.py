import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from cli.app import CLI
from cli.chars import CharactersMode
from data.repository import Repository
from infra.json_storage import JsonStorage


class MatchTests(unittest.TestCase):
    def make_mode(self, repository=None):
        io = Mock()
        io.ask.side_effect = [
            'base', 'Боєць А', '30', '0', '20',
            'base', 'Боєць Б', '15', '0', '5',
            'base', 'Боєць В', '20', '0', '6',
        ]
        mode = CharactersMode(io, repository)
        for _ in range(3):
            mode.commands.execute('create char')
        return mode

    def test_start_uses_only_selected_characters_and_detects_winner(self):
        mode = self.make_mode()
        execute = mode.commands.execute
        with self.assertRaisesRegex(ValueError, 'двох різних'):
            execute('start 1 1')
        self.assertFalse(mode.game.match_started)
        execute('start "Боєць А" 2')
        self.assertIn('Боєць В', execute('ls char'))
        self.assertNotIn('Боєць В', execute('status'))
        with self.assertRaisesRegex(ValueError, 'не бере участі'):
            execute('act attack 3 2')
        execute('act attack 1 2')
        self.assertIn('Переможець: Боєць А', execute('status'))
        with self.assertRaisesRegex(ValueError, 'Бій завершено'):
            execute('act defend 1')

    def test_named_save_restores_active_and_finished_match_with_full_catalog(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'states.json'
            mode = self.make_mode(Repository(JsonStorage(path)))
            execute = mode.commands.execute
            execute('start 2 1')
            execute('act attack 2 1')
            execute('save mid')
            execute('act attack 1 2')
            execute('save final')
            restored = CharactersMode(Mock(), Repository(JsonStorage(path)))
            restored.commands.execute('load mid')
            self.assertIn('Поточний хід: Боєць А', restored.commands.execute('status'))
            self.assertIn('Боєць В', restored.commands.execute('ls char'))
            restored.commands.execute('load final')
            self.assertIn('Переможець: Боєць А', restored.commands.execute('status'))
            self.assertEqual(restored._snapshot(), mode._snapshot())

    def test_save_without_match_flag_loads_as_previous_version(self):
        mode = self.make_mode()
        snapshot = mode._snapshot()
        del snapshot['match_started']
        restored = CharactersMode(Mock())
        restored._restore(snapshot)
        self.assertFalse(restored.game.match_started)
        self.assertEqual(restored._snapshot(), mode._snapshot())

    def test_switching_modes_keeps_existing_catalog(self):
        io = Mock()
        io.ask.side_effect = ['warrior', 'Остап', 'Абзац']
        cli = CLI(io)
        cli.use_mode('chars')
        cli.exec_command('create char')
        cli.exec_command('mode text')
        cli.exec_command('add leaf paragraph')
        self.assertIn('Абзац', cli.exec_command('print --whole'))
        cli.exec_command('mode chars')
        self.assertIn('Остап', cli.exec_command('ls char'))
        self.assertIs(CLI.EXIT, cli.exec_command('exit'))
