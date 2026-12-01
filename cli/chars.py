"""Команди режиму Characters. Ігрові правила лишаються в game_core та Game."""

from game_app import Game
from game_core import Ability, Character, Item, Mage, Warrior
from game_services import MemoryLogger

from data.codecs import capture_game, restore_game
from .persistence import PersistenceCommands
from .remote import RemoteCommands

from .catalog import Catalog, IdAllocator
from .core import (CommandError, CommandRegistry, nonnegative_int,
                   parse_options, positive_int, require_count)
from .io import ask_text


class CharactersMode(PersistenceCommands, RemoteCommands):
    def __init__(self, io, repository=None, displayer=None, remote_api=None):
        self.io = io
        self.game = Game(MemoryLogger())
        ids = IdAllocator()
        self.characters = Catalog("персонажа", ids)
        self.items = Catalog("предмет", ids)
        self.abilities = Catalog("здібність", ids)
        self.commands = CommandRegistry()
        self.commands.register("create", self.create,
                               "create <char|item|ability> [--id N] — створити об'єкт у діалозі")
        self.commands.register("add", self.add,
                               "add <item|ability> <ID/назва> <персонаж> [--char_id X] [--id X]")
        self.commands.register("act", self.act,
                               "act <attack|heal|ability> <актор> <ціль> [--id X] [--amount N]\n"
                               "act defend <актор> — захистити персонажа")
        self.commands.register("ls", self.ls,
                               "ls <char|item|ability> [--id ID/назва] — список або повний стан")
        self.commands.register("start", self.start,
                               "start <перший> <другий> — почати бій за ID або іменами")
        self.commands.register("status", self.status,
                               "status — учасники, поточний хід або переможець")
        self.commands.register("history", self.history,
                               "history [--last N] — переглянути історію ходів")

        self._init_persistence('chars', repository, displayer)
        self._init_remote(remote_api)

    def _facade(self):
        return self.game

    def _set_displayer(self, displayer):
        self.game.set_displayer(displayer)

    def _snapshot(self):
        return capture_game(self)

    def _restore(self, snapshot):
        # Спочатку будуємо й перевіряємо новий стан, лише потім замінюємо поточний.
        game, characters, items, abilities = restore_game(snapshot, MemoryLogger(), self.displayer)
        allocator = IdAllocator()
        catalogs = [Catalog(label, allocator) for label in ('персонажа', 'предмет', 'здібність')]
        for catalog, entries in zip(catalogs, (characters, items, abilities)):
            for number, obj in entries.items():
                catalog.register(obj, number)
        self.game = game
        self.characters, self.items, self.abilities = catalogs

    def _catalog(self, category):
        lookup = {"char": self.characters, "item": self.items,
                  "ability": self.abilities}
        if category not in lookup:
            raise CommandError("Категорія: char, item або ability.")
        return lookup[category]

    def create(self, tokens):
        args, opts = parse_options(tokens, values={"id"})
        require_count(args, 1)
        category = args[0]
        catalog = self._catalog(category)
        if category == "char":
            kind = ask_text(self.io, "Тип (warrior/mage/base): ").lower()
            name = ask_text(self.io, "Ім'я: ")
            if kind == "warrior":
                obj = Warrior(name)
            elif kind == "mage":
                obj = Mage(name)
            elif kind == "base":
                health = positive_int(ask_text(self.io, "Здоров'я: "), "Здоров'я")
                armor = nonnegative_int(ask_text(self.io, "Броня: "), "Броня")
                power = nonnegative_int(ask_text(self.io, "Атака: "), "Атака")
                obj = Character(name, health, armor, power)
            else:
                raise CommandError("Тип персонажа: warrior, mage або base.")
            number = catalog.register(obj, opts.get("id"))
            self.game.add_character(obj)
            for ability in obj.abilities:
                self.abilities.register(ability)
        elif category == "item":
            name = ask_text(self.io, "Назва предмета: ")
            attack = nonnegative_int(ask_text(self.io, "Бонус атаки: "), "Бонус атаки")
            armor = nonnegative_int(ask_text(self.io, "Бонус броні: "), "Бонус броні")
            obj = Item(name, attack, armor)
            number = catalog.register(obj, opts.get("id"))
        else:
            name = ask_text(self.io, "Назва здібності: ")
            power = nonnegative_int(ask_text(self.io, "Бонус сили: "), "Бонус сили")
            mana = nonnegative_int(ask_text(self.io, "Витрата мани: "), "Витрата мани")
            obj = Ability(name, power, mana)
            number = catalog.register(obj, opts.get("id"))
        return f"Створено {category}: [{number}] {obj.name}."

    def _object_for_add(self, category, selector):
        if category:
            return category, self._catalog(category).resolve(selector)
        matches = []
        for name, catalog in (("item", self.items), ("ability", self.abilities)):
            try:
                matches.append((name, catalog.resolve(selector)))
            except CommandError as exc:
                if "неоднозначна" in str(exc):
                    raise
        if len(matches) == 1:
            return matches[0]
        if not matches:
            raise CommandError(f"Предмет або здібність {selector} не знайдено.")
        raise CommandError("Назва є в обох категоріях. Укажіть item або ability.")

    def add(self, tokens):
        args, opts = parse_options(tokens, values={"char_id", "id"})
        category = args.pop(0) if args and args[0] in {"item", "ability"} else None
        if len(args) > 2:
            raise CommandError("Формат: add [item|ability] [об'єкт] [персонаж].")
        selector = opts.get("id") or (args.pop(0) if args else None)
        char_selector = opts.get("char_id") or (args.pop(0) if args else None)
        if selector is None or char_selector is None or args:
            raise CommandError("Потрібні об'єкт і персонаж. Введіть help.")
        character = self.characters.resolve(char_selector)
        category, obj = self._object_for_add(category, selector)
        if category == "item":
            return self.game.equip(character, obj)
        return self.game.add_ability(character, obj)

    def start(self, tokens):
        require_count(tokens, 2)
        first, second = (self.characters.resolve(selector) for selector in tokens)
        self.game.start_match(first, second)
        return f"Бій розпочато: {first.name} проти {second.name}. Перший хід: {first.name}."

    def status(self, tokens):
        require_count(tokens, 0)
        players = self.game.characters
        if not players:
            return "Створіть персонажів через create char. Список — ls char."
        winner = self.game.winner
        if winner is not None:
            headline = f"Бій завершено. Переможець: {winner.name}."
        elif self.game.match_started:
            headline = f"Триває бій. Поточний хід: {self.game.current_character.name}."
        else:
            headline = "Для початку бою введіть start із двома ID або іменами."
        return "\n".join([headline, *(f"[{self.characters.number_of(p)}] {p}" for p in players)])

    def history(self, tokens):
        args, options = parse_options(tokens, values={"last"})
        require_count(args, 0)
        turns = self.game.history
        if "last" in options:
            limit = positive_int(options["last"], "Кількість ходів")
            turns = turns[-limit:]
        return "\n".join(f"{turn.number}. {turn.message}" for turn in turns) or "Ходів ще немає."

    def act(self, tokens):
        args, opts = parse_options(tokens, values={"id", "amount"})
        require_count(args, 2, 3)
        action, actor_selector, *rest = args
        actor = self.characters.resolve(actor_selector)
        if action == "defend":
            if rest or opts:
                raise CommandError("Формат: act defend <актор>.")
            return self.game.defend(actor)
        if len(rest) != 1:
            raise CommandError("Потрібно вказати ціль.")
        target = self.characters.resolve(rest[0])
        if action == "attack":
            if opts:
                raise CommandError("Атака не приймає опцій.")
            return self.game.attack(actor, target)
        if action == "heal":
            if "id" in opts:
                raise CommandError("Для лікування використовуйте --amount, а не --id.")
            amount = positive_int(opts.get("amount", "20"), "Сила лікування")
            return self.game.heal_target(actor, target, amount)
        if action == "ability":
            if "amount" in opts:
                raise CommandError("Здібність не приймає --amount.")
            if "id" in opts:
                ability = self.abilities.resolve(opts["id"])
            elif len(actor.abilities) == 1:
                ability = actor.abilities[0]
            else:
                raise CommandError("Укажіть здібність через --id.")
            return self.game.use_ability(actor, ability, target)
        raise CommandError("Дія: attack, heal, ability або defend.")

    def ls(self, tokens):
        args, opts = parse_options(tokens, values={"id"})
        require_count(args, 1)
        category = args[0]
        catalog = self._catalog(category)
        if "id" in opts:
            obj = catalog.resolve(opts["id"])
            number = catalog.number_of(obj)
            if category == "char":
                items = ", ".join(f"[{self.items.number_of(item)}] {item.name}"
                                  for item in obj.items) or "немає"
                abilities = ", ".join(f"[{self.abilities.number_of(a)}] {a.name}"
                                      for a in obj.abilities) or "немає"
                return f"[{number}] {obj}\nПредмети: {items}\nЗдібності: {abilities}"
            owners = self._owners(obj, category)
            if category == "item":
                return (f"[{number}] {obj.name}: атака +{obj.attack_bonus}, "
                        f"броня +{obj.armor_bonus}; використовують: {owners}")
            return (f"[{number}] {obj.name}: сила +{obj.power_bonus}, "
                    f"мана {obj.mana_cost}; використовують: {owners}")
        entries = catalog.entries()
        if not entries:
            return "Список порожній."
        if category == "char":
            return "\n".join(f"[{number}] {obj}" for number, obj in entries)
        return "\n".join(
            f"[{number}] {obj.name} — використовують: {self._owners(obj, category)}"
            for number, obj in entries
        )

    def _owners(self, obj, category):
        owners = [character.name for _, character in self.characters.entries()
                  if obj in (character.items if category == "item" else character.abilities)]
        return ", ".join(owners) if owners else "ніхто"
