"""Template Method: спільний цикл ходу та окремі правила кожної дії."""
from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class ActionResult:
    message: str
    consumes_turn: bool = True


class TurnAction(ABC):
    target = None

    def __init__(self, game, actor):
        self.game, self.actor = game, actor

    def execute(self):
        # Завершений хід потрапляє до історії до повідомлення спостерігачів.
        self.validate()
        result = self.perform()
        if result.consumes_turn:
            self.game._complete_turn(self.kind, self.actor, self.target, result.message)
        return self.game._log(result.message)

    @abstractmethod
    def validate(self): ...

    @abstractmethod
    def perform(self) -> ActionResult: ...


class AttackAction(TurnAction):
    kind = "attack"

    def __init__(self, game, actor, target):
        super().__init__(game, actor)
        self.target = target

    def validate(self):
        self.game._require_action(self.actor, self.target)

    def perform(self):
        actor, target = self.actor, self.target
        damage = target.receive_damage(actor.attack_power)
        return ActionResult(
            f"{actor.name} атакує {target.name} і завдає {damage} шкоди. "
            f"Здоров'я цілі: {target.health}/{target.max_health}."
        )


class AbilityAction(AttackAction):
    kind = "ability"

    def __init__(self, game, actor, ability, target):
        super().__init__(game, actor, target)
        self.ability = ability

    def validate(self):
        super().validate()
        if self.ability not in self.actor.abilities:
            raise ValueError('Ця здібність не належить персонажу.')

    def perform(self):
        actor, target, ability = self.actor, self.target, self.ability
        if not actor.spend_mana(ability.mana_cost):
            return ActionResult(f'{actor.name}: недостатньо мани.', False)
        damage = target.receive_damage(actor.attack_power + ability.power_bonus)
        return ActionResult(
            f'{actor.name} використовує «{ability.name}» проти {target.name} '
            f'і завдає {damage} шкоди.'
        )


class DefendAction(TurnAction):
    kind = "defend"

    def validate(self):
        self.game._require_turn(self.actor)

    def perform(self):
        if not self.actor.prepare_defense():
            raise ValueError('Переможений персонаж не може захищатися.')
        return ActionResult(
            f'{self.actor.name} захищається: наступна шкода зменшиться вдвічі.'
        )


class HealAction(TurnAction):
    kind = "heal"

    def __init__(self, game, actor, target, amount):
        super().__init__(game, actor)
        self.target, self.amount = target, amount

    def validate(self):
        self.game._require_turn(self.actor)
        self.game._require_member(self.target)
        if not self.target.is_alive():
            raise ValueError('Переможену ціль не можна лікувати.')

    def perform(self):
        restored = self.target.restore_health(self.amount)
        return ActionResult(
            f"{self.actor.name} відновлює {restored} здоров'я персонажу {self.target.name}."
        )
