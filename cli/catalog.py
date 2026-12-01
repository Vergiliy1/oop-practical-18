"""Єдина реалізація ідентифікації персонажів, предметів і здібностей."""

from .core import CommandError, positive_int


class IdAllocator:
    """Спільний простір ID для всіх категорій Characters."""

    def __init__(self):
        self._used = set()
        self._next = 1

    def allocate(self, requested=None):
        if requested is None:
            number = self._next
            while number in self._used:
                number += 1
        else:
            number = positive_int(str(requested), "Ідентифікатор")
            if number in self._used:
                raise CommandError(f"ID {number} уже зайнятий.")
        self._used.add(number)
        self._next = max(self._next, number + 1)
        return number


class Catalog:
    def __init__(self, label, allocator=None):
        self.label = label
        self._objects = {}
        self._allocator = allocator or IdAllocator()

    def register(self, obj, requested_id=None):
        for number, existing in self._objects.items():
            if existing is obj:
                return number
        number = self._allocator.allocate(requested_id)
        self._objects[number] = obj
        return number

    def resolve(self, selector):
        if selector is None:
            raise CommandError(f"Укажіть ID або назву: {self.label}.")
        if str(selector).isdigit():
            obj = self._objects.get(int(selector))
            if obj is not None:
                return obj
        matches = [obj for obj in self._objects.values()
                   if obj.name.casefold() == str(selector).casefold()]
        if len(matches) == 1:
            return matches[0]
        if len(matches) > 1:
            raise CommandError(f"Назва «{selector}» неоднозначна. Використайте ID.")
        raise CommandError(f"Не знайдено {self.label}: {selector}.")

    def number_of(self, obj):
        for number, existing in self._objects.items():
            if existing is obj:
                return number
        raise CommandError("Об'єкт не зареєстрований.")

    def entries(self):
        return tuple(sorted(self._objects.items()))
