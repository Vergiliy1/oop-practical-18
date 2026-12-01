"""Сценарії нових функцій, написані перед їх реалізацією (TDD)."""
import io
import json
import random
import unittest
from copy import deepcopy
from unittest.mock import Mock
from urllib.error import URLError

from infra.http_client import JsonHttpClient, RemoteError
from infra.game_api import GameApi
from game_app.remote_import import character_from_api, weapon_from_api
from presentation.character_card import character_document
from cli.chars import CharactersMode
from data.repository import Repository
from infra.display import MemoryDisplayer
from text_system import Text
from tests.fixtures import CHARACTER, WEAPON, api_fixture
from tests.test_adapters import FakeStorage


class HttpTests(unittest.TestCase):
    def test_http_client_reads_json_and_sets_timeout(self):
        # Arrange
        opener = Mock(return_value=io.BytesIO(b'{"name":"Amber"}'))
        client = JsonHttpClient(opener=opener, timeout=7)
        # Act
        result = client.get('https://example.org/data')
        # Assert
        self.assertEqual(result, {'name': 'Amber'})
        self.assertEqual(opener.call_args.kwargs['timeout'], 7)
        self.assertEqual(opener.call_args.args[0].full_url, 'https://example.org/data')

    def test_network_and_invalid_json_have_readable_errors(self):
        opener = Mock(side_effect=URLError('offline'))
        with self.assertRaises(RemoteError):
            JsonHttpClient(opener=opener).get('https://example.org/data')
        opener = Mock(return_value=io.BytesIO(b'{broken'))
        with self.assertRaises(RemoteError):
            JsonHttpClient(opener=opener).get('https://example.org/data')


class ApiTests(unittest.TestCase):
    def test_api_lists_directory_ids_and_caches_response(self):
        http = Mock(spec=['get'])
        http.get.return_value = [{'name': 'amber', 'type': 'dir'},
                                 {'name': 'README.md', 'type': 'file'}]
        api = GameApi(http)
        self.assertEqual(api.list_characters(), ['amber'])
        self.assertEqual(api.list_characters(), ['amber'])
        http.get.assert_called_once()
        self.assertIn('/contents/assets/data/characters', http.get.call_args.args[0])

    def test_api_reads_character_and_weapon_json(self):
        http = Mock(spec=['get'])
        http.get.side_effect = [deepcopy(CHARACTER), deepcopy(WEAPON)]
        api = GameApi(http)
        self.assertEqual(api.character('amber')['name'], 'Amber')
        self.assertEqual(api.weapon('amos-bow')['baseAttack'], 46)
        self.assertIn('/characters/amber/en.json', http.get.call_args_list[0].args[0])
        self.assertIn('/weapons/amos-bow/en.json', http.get.call_args_list[1].args[0])

    def test_invalid_slug_and_response_are_rejected(self):
        http = Mock(spec=['get'])
        with self.assertRaises(ValueError):
            GameApi(http).character('../secret')
        http.get.assert_not_called()
        http.get.return_value = {'unexpected': 'format'}
        with self.assertRaises(RemoteError):
            GameApi(http).list_weapons()


class ImportTests(unittest.TestCase):
    def test_character_has_description_skills_and_source_stats(self):
        hero = character_from_api('amber', deepcopy(CHARACTER))
        self.assertEqual((hero.health, hero.attack_power, hero.armor), (793, 19, 50))
        self.assertEqual((hero.description, hero.element, hero.rarity), ('An energetic archer.', 'Pyro', 4))
        self.assertEqual(hero.source_id, 'amber')
        self.assertEqual(hero.abilities[0].description, 'Fires arrows.')

    def test_missing_stats_are_generated_in_rarity_ranges(self):
        data = deepcopy(CHARACTER)
        data.pop('ascension_data')
        hero = character_from_api('amber', data, random.Random(2))
        self.assertTrue(400 <= hero.health <= 600)
        self.assertTrue(8 <= hero.armor <= 16)
        self.assertTrue(16 <= hero.attack_power <= 28)

    def test_weapon_equips_only_on_compatible_character(self):
        hero = character_from_api('amber', deepcopy(CHARACTER))
        bow = weapon_from_api('amos-bow', deepcopy(WEAPON))
        self.assertTrue(hero.equip(bow))
        self.assertEqual(hero.attack_power, 65)
        self.assertIn('arrow', bow.description)
        sword = dict(WEAPON, name='Sword', type='Sword')
        with self.assertRaises(ValueError):
            hero.equip(weapon_from_api('sword', sword))
        self.assertEqual(hero.items, (bow,))

    def test_incomplete_character_or_weapon_is_rejected(self):
        for factory, data in [(character_from_api, {}), (weapon_from_api, {}),
                              (character_from_api, dict(CHARACTER, rarity=0)),
                              (weapon_from_api, dict(WEAPON, baseAttack=-1))]:
            with self.subTest(factory=factory.__name__), self.assertRaises(ValueError):
                factory('example', data)


class RemoteScenarioTests(unittest.TestCase):
    def test_character_card_is_a_structured_text_document(self):
        hero = character_from_api('amber', deepcopy(CHARACTER))
        hero.equip(weapon_from_api('amos-bow', deepcopy(WEAPON)))
        document = character_document(hero)
        self.assertIsInstance(document, Text)
        text = document.render()
        for expected in ['# Amber', 'An energetic archer.', 'Pyro', "Amos' Bow", 'Sharpshooter', 'Fires arrows.', '65']:
            self.assertIn(expected, text)

    def test_commands_import_equip_show_save_and_restore(self):
        # Arrange: a fixture isolates HTTP and uses an in-memory repository.
        api = api_fixture()
        repository = Repository(FakeStorage())
        mode = CharactersMode(Mock(), repository, MemoryDisplayer(), remote_api=api)
        command = mode.commands.execute
        # Act
        self.assertIn('amber', command('remote chars'))
        self.assertIn('amos-bow', command('remote weapons'))
        command('import char amber')
        command('import weapon amos-bow')
        command('add item 3 1')
        card = command('card 1')
        command('save remote')
        restored = CharactersMode(Mock(), repository, MemoryDisplayer(), remote_api=api)
        restored.commands.execute('load remote')
        # Assert
        self.assertEqual(restored.commands.execute('card 1'), card)
        self.assertIn("Amos' Bow", card)
        api.character.assert_called_once_with('amber')
        api.weapon.assert_called_once_with('amos-bow')


if __name__ == '__main__':
    unittest.main()
