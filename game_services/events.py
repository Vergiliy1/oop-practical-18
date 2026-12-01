"""Observer: гра публікує повідомлення, не знаючи всіх їх отримувачів."""
from collections.abc import Callable


class EventBus:
    def __init__(self):
        self.__observers: list[Callable[[str], None]] = []

    def subscribe(self, observer):
        if not callable(observer):
            raise TypeError('Спостерігач має бути функцією або методом.')
        if observer not in self.__observers:
            self.__observers.append(observer)

    def unsubscribe(self, observer):
        if observer in self.__observers:
            self.__observers.remove(observer)

    def publish(self, message):
        # Знімок підписок: відписка під час виклику діє з наступної події.
        for observer in tuple(self.__observers):
            observer(message)
