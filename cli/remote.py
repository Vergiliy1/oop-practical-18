"""Команди віддаленого каталогу й представлення імпортованого персонажа."""
from game_app.remote_import import character_from_api, weapon_from_api
from infra.game_api import GameApi
from presentation.character_card import character_document
from .core import CommandError, require_count, parse_options, positive_int


class RemoteCommands:
    def _init_remote(self, api=None):
        self.remote_api = api if api is not None else GameApi()
        self.commands.register('remote', self.remote,
            'remote <chars|weapons> [--limit N] — список ID віддаленого каталогу')
        self.commands.register('import', self.import_remote,
            'import <char|weapon> <API-ID> — створити об’єкт із даних API')
        self.commands.register('card', self.card,
            'card <ID/ім’я> — стан персонажа як структурований текст')

    def remote(self, tokens):
        args, options = parse_options(tokens, values={'limit'})
        require_count(args, 1)
        if args[0] == 'chars':
            names = self.remote_api.list_characters()
        elif args[0] == 'weapons':
            names = self.remote_api.list_weapons()
        else:
            raise CommandError('Каталог: chars або weapons.')
        shown = names[:positive_int(options['limit'], 'Ліміт')] if 'limit' in options else names
        return f'У каталозі: {len(names)}. Показано: {len(shown)}.\n' + ', '.join(shown)

    def import_remote(self, tokens):
        require_count(tokens, 2)
        category, slug = tokens
        if category == 'char':
            obj = character_from_api(slug, self.remote_api.character(slug))
            number = self.characters.register(obj)
            self.game.add_character(obj)
            for ability in obj.abilities:
                self.abilities.register(ability)
        elif category == 'weapon':
            obj = weapon_from_api(slug, self.remote_api.weapon(slug))
            number = self.items.register(obj)
        else:
            raise CommandError('Імпорт: char або weapon.')
        return f'Імпортовано [{number}] {obj.name}.'

    def card(self, tokens):
        require_count(tokens, 1)
        return character_document(self.characters.resolve(tokens[0])).render()
