# Покрокова текстова гра

Практична робота №18 з ООП. Двоє гравців обирають персонажів і по черзі виконують дії.

## Запуск у Windows

Розпакуйте весь ZIP у папку, доступну для запису. Відкрийте `TextGame.exe` для графічного вікна або виконайте `.\TextGameCLI.exe --chars` у терміналі. Збірку перевірено на Windows 11 x64. Для запуску достатньо файлів з архіву.

Уведіть `help` для довідки. Створіть двох персонажів через `create char`, подивіться їхні ID через `ls char` та почніть бій командою `start <ID1> <ID2>`. Команди `act` виконують хід, `status` і `history` показують стан та історію бою.

Команда `save бій` зберігає гру в `saves/states.json` поруч із EXE. Після перезапуску `load` або кнопка «Завантажити» відновлює останнє збереження. Кнопка «Вибрати збереження» відкриває список. Для команди `import char amber` потрібен інтернет.

## Збірка

У Windows x64 з Python 3.13 відкрийте термінал у папці з `gui.py`. В архіві це папка `source`.

```powershell
py -3.13 -m pip install -r requirements-build.txt
py -3.13 -m PyInstaller --onedir --windowed --name TextGame gui.py
py -3.13 -m PyInstaller --onefile --console --python-option "X utf8" --name TextGameCLI main.py
Copy-Item -LiteralPath 'dist/TextGameCLI.exe' -Destination 'dist/TextGame/'
```

Готовий застосунок буде у `dist/TextGame` разом із папкою `_internal`. Запуск тестів — `py -3.13 -m unittest discover -s tests`. Правила й будову проєкту описано в `Дизайн_документ.docx`. [Документація PyInstaller](https://pyinstaller.org/en/v6.22.3/usage.html)
