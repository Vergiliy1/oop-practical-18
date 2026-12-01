"""Тести відкритого API команд і завершених сценаріїв обох режимів."""
import unittest
from unittest.mock import Mock

from cli.core import CommandRegistry, parse_options
from verify_cli import check_characters, check_registry_and_app


class CommandTests(unittest.TestCase):
    def test_command_quotes_case_and_mock_handler(self):
        registry, handler = CommandRegistry(), Mock(return_value='Done')
        registry.register('echo', handler, 'echo <text>')
        result = registry.execute('ECHO "two words"')
        self.assertEqual(result, 'Done')
        handler.assert_called_once_with(['two words'])
        self.assertEqual(registry.help(), 'echo <text>')


    def test_mode_selection_help_and_registry_scenario(self):
        check_registry_and_app()


if __name__ == '__main__':
    unittest.main()
