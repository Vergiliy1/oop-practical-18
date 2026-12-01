"""Представлення персонажа через попередню систему структурованого тексту."""
from text_system import TextBuilder


def _line(value):
    return ' '.join(value.split())


def character_document(character):
    builder = TextBuilder()
    root = builder.add_heading(character.name)
    if character.description:
        builder.add_paragraph(_line(character.description), parent=root)
    if character.source_id:
        builder.add_paragraph(
            f'API ID: {character.source_id}; стихія: {character.element}; '
            f'рідкість: {character.rarity}; тип зброї: {character.weapon_type}.', parent=root)
    builder.add_paragraph(str(character), parent=root)
    equipment = builder.add_heading('Екіпірування', 2, parent=root)
    if not character.items:
        builder.add_paragraph('Немає.', parent=equipment)
    for item in character.items:
        builder.add_paragraph(f'{item.name}: атака +{item.attack_bonus}, броня +{item.armor_bonus}. '
                              f'{_line(item.description)}', parent=equipment)
    skills = builder.add_heading('Здібності', 2, parent=root)
    for ability in character.abilities:
        builder.add_paragraph(f'{ability.name}: {_line(ability.description)}', parent=skills)
    if not character.abilities:
        builder.add_paragraph('Немає.', parent=skills)
    return builder.document
