"""Strategy: алгоритм шкоди можна замінити без зміни Character."""
from typing import Protocol


class DamageStrategy(Protocol):
    def calculate(self, power: int, armor: int) -> int: ...


class ArmorDamage:
    """Звичайний удар: броня поглинає частину сили."""

    def calculate(self, power, armor):
        return max(0, power - armor)


class PiercingDamage:
    """Альтернативний алгоритм для ударів, що ігнорують броню."""

    def calculate(self, power, armor):
        return power
