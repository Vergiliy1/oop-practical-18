"""Перетворення об'єктів у чисті знімки та перевірене відновлення."""
from dataclasses import asdict
from game_app import Game
from game_core import Ability, Character, Item, Mage, Warrior
from models.game import CharacterModel, Turn
from models.text import TextNodeModel
from text_system import Container, Heading, Image, Link, Paragraph, Text, TextBuilder


def positive_id(value):
    if type(value) is not int or value <= 0:
        raise ValueError('ID має бути додатним цілим числом.')
    return value


def unique_ids(values):
    if not isinstance(values, list):
        raise ValueError('Очікувався список ID.')
    for value in values:
        positive_id(value)
    if len(set(values)) != len(values):
        raise ValueError('Список містить повторні ID.')
    return values


def capture_game(mode):
    kinds = {Character: 'base', Mage: 'mage', Warrior: 'warrior'}
    characters = []
    for number, obj in mode.characters.entries():
        if type(obj) not in kinds:
            raise ValueError('Для нового типу персонажа потрібно додати кодек.')
        characters.append({'id': number, 'kind': kinds[type(obj)],
                           'state': asdict(obj.to_model()),
                           'items': [mode.items.number_of(x) for x in obj.items],
                           'abilities': [mode.abilities.number_of(x) for x in obj.abilities]})
    return {'version': 1, 'kind': 'chars', 'characters': characters,
            'items': [{'id': n, 'state': asdict(x.to_model())} for n, x in mode.items.entries()],
            'abilities': [{'id': n, 'state': asdict(x.to_model())} for n, x in mode.abilities.entries()],
            'order': [mode.characters.number_of(x) for x in mode.game.characters],
            'turn_index': mode.game.turn_index, 'match_started': mode.game.match_started,
            'history': [asdict(turn) for turn in mode.game.history]}


def restore_game(snapshot, logger, displayer):
    try:
        if type(snapshot['version']) is not int or snapshot['version'] != 1 or snapshot['kind'] != 'chars':
            raise ValueError('Непідтримуваний знімок гри.')
        used = set()

        def entries(name, factory):
            result = {}
            for entry in snapshot[name]:
                number = positive_id(entry['id'])
                if number in used:
                    raise ValueError('Повторний ID у каталозі.')
                used.add(number)
                state = entry['state']
                if not isinstance(state['name'], str) or not state['name'].strip():
                    raise ValueError('Порожня назва об’єкта.')
                numeric = {'attack_bonus', 'armor_bonus', 'power_bonus', 'mana_cost', 'rarity'}
                if any(type(v) is not int or v < 0 for k, v in state.items() if k in numeric):
                    raise ValueError('Характеристики мають бути невід’ємними цілими числами.')
                result[number] = factory(**state)
            return result

        items = entries('items', Item)
        abilities = entries('abilities', Ability)
        characters = {}
        for entry in snapshot['characters']:
            number = positive_id(entry['id'])
            if number in used:
                raise ValueError('Повторний ID у каталозі.')
            used.add(number)
            cls = {'base': Character, 'mage': Mage, 'warrior': Warrior}[entry['kind']]
            characters[number] = cls.from_model(
                CharacterModel(**entry['state']),
                [items[n] for n in unique_ids(entry['items'])],
                [abilities[n] for n in unique_ids(entry['abilities'])])
        order = unique_ids(snapshot['order'])
        match_started = snapshot.get('match_started', False)
        if any(number not in characters for number in order):
            raise ValueError('Учасник бою відсутній у каталозі.')
        if not match_started and set(order) != set(characters):
            raise ValueError('Порядок ходів не відповідає каталогу персонажів.')
        game = Game(logger, displayer)
        for number in order:
            game.add_character(characters[number])
        game.restore_turn(snapshot['turn_index'], match_started=match_started)
        history = snapshot.get('history', [])
        if not isinstance(history, list):
            raise ValueError('Історія ходів має бути списком.')
        game.restore_history(Turn(**entry) for entry in history)
        return game, characters, items, abilities
    except (KeyError, TypeError, AttributeError, OverflowError) as exc:
        raise ValueError('Некоректний знімок гри: перевірте структуру й посилання ID.') from exc


_TEXT_TYPES = {Text: ('text', ()), Heading: ('heading', ('title', 'level')),
               Paragraph: ('paragraph', ('content',)), Link: ('link', ('label', 'url')),
               Image: ('image', ('path', 'description'))}


def capture_text(mode):
    def visit(node):
        if type(node) not in _TEXT_TYPES:
            raise ValueError('Для нового типу тексту потрібно додати кодек в data/codecs.py.')
        kind, fields = _TEXT_TYPES[type(node)]
        attributes = {name: getattr(node, name) for name in fields}
        if any(not isinstance(v, str) for k, v in attributes.items() if k != 'level'):
            raise ValueError('Для збереження текстові атрибути мають бути рядками.')
        return TextNodeModel(mode._ids[node], kind, attributes,
                             [visit(x) for x in node.elements] if isinstance(node, Container) else [])
    return {'version': 1, 'kind': 'text', 'root': asdict(visit(mode.builder.document)),
            'current_id': mode._ids[mode.current], 'next_id': mode._next_id}


def restore_text(snapshot, displayer):
    try:
        if type(snapshot['version']) is not int or snapshot['version'] != 1 or snapshot['kind'] != 'text':
            raise ValueError('Непідтримуваний знімок документа.')
        ids, numbers = {}, {}
        factories = {kind: (cls, set(fields)) for cls, (kind, fields) in _TEXT_TYPES.items()}

        def visit(data, root=False):
            number = positive_id(data['id'])
            if number in numbers:
                raise ValueError('Повторний ID текстового елемента.')
            cls, fields = factories[data['kind']]
            if (root and cls is not Text) or (not root and cls is Text):
                raise ValueError('Документ має містити один кореневий Text.')
            attributes = data['attributes']
            if not isinstance(attributes, dict) or set(attributes) != fields:
                raise ValueError('Некоректні атрибути елемента.')
            if any(not isinstance(v, str) for k, v in attributes.items() if k != 'level'):
                raise ValueError('Текстові атрибути мають бути рядками.')
            if 'level' in attributes and type(attributes['level']) is not int:
                raise ValueError('Рівень заголовка має бути цілим числом.')
            node = cls(**attributes)
            numbers[number], ids[node] = node, number
            children = data['children']
            if not isinstance(children, list) or (children and not isinstance(node, Container)):
                raise ValueError('Лист дерева не може містити дочірні елементи.')
            for child in children:
                node.add(visit(child))
            return node

        document = visit(snapshot['root'], root=True)
        current = numbers[positive_id(snapshot['current_id'])]
        if not isinstance(current, Container):
            raise ValueError('Поточний елемент має бути контейнером.')
        next_id = positive_id(snapshot['next_id'])
        if next_id <= max(numbers):
            raise ValueError('Наступний ID має перевищувати наявні ID.')
        return TextBuilder(document, displayer), current, ids, next_id
    except (KeyError, TypeError, AttributeError, RecursionError) as exc:
        raise ValueError('Некоректне дерево документа або посилання ID.') from exc
