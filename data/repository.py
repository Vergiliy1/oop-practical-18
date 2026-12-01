"""Репозиторій знімків і відомостей про останнє збереження."""
from contextlib import nullcontext
from copy import deepcopy
from ports import IStateStorage

class Repository:
    def __init__(self, storage: IStateStorage):
        self.storage = storage

    def _read(self):
        data = self.storage.read()
        if (not isinstance(data, dict) or type(data.get('schema_version')) is not int
                or data['schema_version'] != 1 or not isinstance(data.get('states'), dict)
                or any(k not in {'chars', 'text'} or not isinstance(v, dict)
                       for k, v in data['states'].items())):
            raise ValueError("Непідтримувана структура або версія сховища.")
        last_saved = data.get('last_saved', {})
        if not isinstance(last_saved, dict) or any(
            not isinstance(name, str) or name not in data['states'].get(section, {})
            for section, name in last_saved.items()
        ):
            raise ValueError("Пошкоджено дані про останнє збереження.")
        return data

    def save(self, section, name, snapshot):
        if section not in {'chars', 'text'} or not isinstance(name, str) or not name.strip():
            raise ValueError("Потрібні правильний розділ і непорожня назва збереження.")
        write_lock = getattr(self.storage, 'write_lock', nullcontext)
        with write_lock():
            data = self._read()
            data['states'].setdefault(section, {})[name] = deepcopy(snapshot)
            data.setdefault('last_saved', {})[section] = name
            self.storage.write(data)

    def load(self, section, name):
        try:
            return deepcopy(self._read()['states'][section][name])
        except KeyError as exc:
            raise ValueError(f"Збереження «{name}» не знайдено.") from exc

    def names(self, section):
        return tuple(sorted(self._read()['states'].get(section, {})))

    def load_latest(self, section):
        data = self._read()
        name = data.get('last_saved', {}).get(section)
        if name is None:
            raise ValueError("Останнього збереження немає. Створіть його через save або оберіть назву через saves.")
        return name, deepcopy(data['states'][section][name])
