"""Перетворення зовнішніх JSON-даних на внутрішні ігрові об’єкти."""
import math
import random
from game_core import Ability, Character, Item


def _text(data, field):
    value = data.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f'У даних відсутнє текстове поле {field}.')
    return value.strip()


def _rarity(data):
    value = data.get('rarity')
    if type(value) is not int or not 1 <= value <= 5:
        raise ValueError('Рідкість має бути цілим числом від 1 до 5.')
    return value


def _stat(value, minimum=0):
    try:
        number = float(str(value).replace(',', ''))
        if not math.isfinite(number) or number < minimum:
            raise ValueError
        return round(number)
    except (ValueError, TypeError) as exc:
        raise ValueError('Неправильне числове значення характеристики.') from exc


def _character_stats(data, rarity, rng):
    stats = data.get('ascension_data')
    if stats:
        if not isinstance(stats, list) or not isinstance(stats[0], dict):
            raise ValueError('Неправильна таблиця характеристик.')
        first = stats[0]
        health = _stat(first.get('BaseHP'), 1)
        attack = _stat(first.get('BaseAtk'))
        armor = _stat(first.get('BaseDef'))
    else:
        rng = rng or random.Random()
        health = rng.randint(rarity * 100, rarity * 150)
        armor = rng.randint(rarity * 2, rarity * 4)
        attack = rng.randint(rarity * 4, rarity * 7)
    return health, armor, attack


def character_from_api(slug, data, rng=None):
    if not isinstance(data, dict):
        raise ValueError('Очікувався JSON-об’єкт персонажа.')
    name, description = _text(data, 'name'), _text(data, 'description')
    rarity, element, weapon = _rarity(data), _text(data, 'vision'), _text(data, 'weapon')
    skills = data.get('skillTalents')
    if not isinstance(skills, list) or not skills:
        raise ValueError('У персонажа немає списку здібностей.')
    abilities = []
    for skill in skills:
        if not isinstance(skill, dict):
            raise ValueError('Неправильний опис здібності.')
        abilities.append(Ability(_text(skill, 'name'), rarity * 3,
                                 description=_text(skill, 'description')))
    health, armor, attack = _character_stats(data, rarity, rng)
    return Character(name, health, armor, attack, abilities,
                     description=description, element=element, weapon_type=weapon,
                     rarity=rarity, source_id=slug)


def weapon_from_api(slug, data):
    if not isinstance(data, dict):
        raise ValueError('Очікувався JSON-об’єкт зброї.')
    name, kind, rarity = _text(data, 'name'), _text(data, 'type'), _rarity(data)
    description = data.get('passiveDesc') or data.get('description') or ''
    if not isinstance(description, str):
        raise ValueError('Опис зброї має бути текстом.')
    return Item(name, _stat(data.get('baseAttack')), description=description,
                weapon_type=kind, rarity=rarity, source_id=slug)
