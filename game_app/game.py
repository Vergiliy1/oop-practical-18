from models.game import GameModel, Turn
from ports import IDisplayer
from presentation.dto import TextDTO
from game_services.events import EventBus
from .actions import AttackAction, AbilityAction, DefendAction, HealAction

class Game:
    """Керує персонажами, ходами та всіма ігровими діями."""

    def __init__(self, logger, displayer: IDisplayer | None = None):
        self.__events = EventBus()
        self.__events.subscribe(logger.log)
        self.__characters = []
        self.__match_started = False
        self._model = GameModel()
        self._displayer = displayer

    @property
    def characters(self):
        return tuple(self.__characters)

    @property
    def current_character(self):
        if not self.__characters:
            return None
        return self.__characters[self._model.turn_index]

    def add_character(self, character):
        if self.__match_started or character in self.__characters:
            return False
        self.__characters.append(character)
        self._log(f"До гри приєднується {character.name}.")
        return True

    def start_match(self, first, second):
        if first is second:
            raise ValueError("Оберіть двох різних персонажів.")
        if not first.is_alive() or not second.is_alive():
            raise ValueError("У бою можуть брати участь лише живі персонажі.")
        self.__characters = [first, second]
        self._model.turn_index = 0
        self._model.history.clear()
        self.__match_started = True

    @property
    def match_started(self):
        return self.__match_started

    @property
    def winner(self):
        if self.__match_started:
            alive = [character for character in self.__characters if character.is_alive()]
            if len(alive) == 1:
                return alive[0]
        return None

    def equip(self, character, item):
        self._require_member(character)
        if not character.is_alive():
            return self._log(f"{character.name} не може екіпірувати предмет.")
        if not character.equip(item):
            return self._log(f"Предмет {item.name} уже екіпірований.")
        return self._log(
            f"{character.name} екіпірує {item.name}: "
            f"атака +{item.attack_bonus}, броня +{item.armor_bonus}."
        )

    def add_ability(self, character, ability):
        self._require_member(character)
        if not character.add_ability(ability):
            raise ValueError("Ця здібність уже є у персонажа.")
        return self._log(f"{character.name} отримує здібність «{ability.name}».")

    def attack(self, actor, target):
        return AttackAction(self, actor, target).execute()

    def use_ability(self, actor, ability, target):
        return AbilityAction(self, actor, ability, target).execute()

    def defend(self, actor):
        return DefendAction(self, actor).execute()

    def heal(self, actor, amount):
        return self.heal_target(actor, actor, amount)

    def heal_target(self, actor, target, amount):
        return HealAction(self, actor, target, amount).execute()

    def subscribe(self, observer):
        """Observer: додатковий отримувач ігрових повідомлень."""
        self.__events.subscribe(observer)

    def unsubscribe(self, observer):
        self.__events.unsubscribe(observer)

    def status(self):
        return "\n".join(str(character) for character in self.__characters)

    @property
    def turn_index(self):
        return self._model.turn_index

    @property
    def history(self):
        return tuple(self._model.history)

    def restore_history(self, turns):
        restored = list(turns)
        if any(turn.number != number for number, turn in enumerate(restored, start=1)):
            raise ValueError("Порушено нумерацію історії ходів.")
        self._model.history = restored

    def restore_turn(self, index, *, match_started=False):
        if type(index) is not int or not 0 <= index < max(1, len(self.__characters)):
            raise ValueError("Некоректний номер ходу.")
        if self.__characters and not self.__characters[index].is_alive():
            raise ValueError("Поточний персонаж має бути живим.")
        if type(match_started) is not bool or (match_started and len(self.__characters) != 2):
            raise ValueError("Збережений бій має містити двох учасників.")
        self._model.turn_index = index
        self.__match_started = match_started

    def set_displayer(self, displayer: IDisplayer):
        self._displayer = displayer

    def display(self):
        if self._displayer is None:
            raise ValueError("Спочатку задайте спосіб виведення.")
        self._displayer.display(TextDTO(self.status()))

    def _require_member(self, character):
        if character not in self.__characters:
            raise ValueError("Персонаж не бере участі у грі.")

    def _require_turn(self, actor):
        self._require_member(actor)
        if self.winner is not None:
            raise ValueError("Бій завершено. Оберіть учасників нової гри.")
        if actor is not self.current_character:
            raise ValueError(f"Зараз хід персонажа {self.current_character.name}.")
        if not actor.is_alive():
            raise ValueError("Переможений персонаж не може виконувати дію.")

    def _require_action(self, actor, target):
        self._require_turn(actor)
        self._require_member(target)
        if actor is target:
            raise ValueError("Персонаж не може атакувати себе.")
        if not target.is_alive():
            raise ValueError("Ціль уже переможена.")

    def _finish_turn(self):
        if not self.__characters:
            return
        for _ in self.__characters:
            self._model.turn_index = (self._model.turn_index + 1) % len(self.__characters)
            if self.current_character.is_alive():
                return

    def _complete_turn(self, action, actor, target, message):
        turn = Turn(
            len(self._model.history) + 1,
            action,
            actor.name,
            target.name if target is not None else None,
            message,
        )
        self._model.history.append(turn)
        self._finish_turn()

    def _log(self, message):
        self.__events.publish(message)
        return message
