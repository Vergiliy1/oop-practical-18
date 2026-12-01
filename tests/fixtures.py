"""Спільні дані для тестів без мережевих запитів."""
from copy import deepcopy
from unittest.mock import Mock

CHARACTER = {
    'name': 'Amber', 'description': 'An energetic archer.', 'rarity': 4,
    'vision': 'Pyro', 'weapon': 'Bow',
    'skillTalents': [{'name': 'Sharpshooter', 'description': 'Fires arrows.'}],
    'ascension_data': [{'BaseHP': '793.26', 'BaseAtk': '18.70', 'BaseDef': '50.36'}],
}
WEAPON = {'name': "Amos' Bow", 'type': 'Bow', 'rarity': 5,
          'baseAttack': 46, 'passiveDesc': 'Increases arrow damage.'}


def api_fixture():
    api = Mock(spec=['list_characters', 'list_weapons', 'character', 'weapon'])
    api.list_characters.return_value = ['amber']
    api.list_weapons.return_value = ['amos-bow']
    api.character.side_effect = lambda slug: deepcopy(CHARACTER)
    api.weapon.side_effect = lambda slug: deepcopy(WEAPON)
    return api
