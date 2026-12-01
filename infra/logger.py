class Logger:
    """Спільний інтерфейс для різних способів логування."""

    def log(self, message):
        raise NotImplementedError


class ConsoleLogger(Logger):
    def log(self, message):
        print(message)


class MemoryLogger(Logger):
    """Зберігає повідомлення в пам'яті та зручний для перевірок."""

    def __init__(self):
        self.__messages = []

    @property
    def messages(self):
        return tuple(self.__messages)

    def log(self, message):
        self.__messages.append(message)
