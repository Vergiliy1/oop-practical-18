"""Файловий адаптер: UTF-8 JSON і атомарна заміна файлу."""
import json
import os
import tempfile
from contextlib import contextmanager
from pathlib import Path

class JsonStorage:
    def __init__(self, path):
        self.path = Path(path)

    @contextmanager
    def write_lock(self):
        """Серіалізує читання й оновлення сховища між процесами."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        lock_path = self.path.with_name(self.path.name + '.lock')
        with lock_path.open('a+b') as lock_file:
            lock_file.seek(0)
            if os.name == 'nt':
                import msvcrt

                msvcrt.locking(lock_file.fileno(), msvcrt.LK_LOCK, 1)
            else:
                import fcntl

                fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX)
            yield

    def read(self):
        try:
            return json.loads(self.path.read_text(encoding='utf-8'))
        except FileNotFoundError:
            return {'schema_version': 1, 'states': {}}
        except (json.JSONDecodeError, UnicodeError) as exc:
            raise ValueError("Файл сховища пошкоджений або має неправильний формат.") from exc

    def write(self, data):
        content = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8',
                    dir=self.path.parent, prefix='.state-', delete=False) as stream:
                temporary = stream.name
                stream.write(content + '\n')
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, self.path)
        finally:
            if temporary and os.path.exists(temporary):
                os.unlink(temporary)
