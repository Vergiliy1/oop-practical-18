"""Демонстрація повного сценарію з реальними HTTP-запитами."""
from cli.chars import CharactersMode
from infra.console import ConsoleIO


def main():
    mode = CharactersMode(ConsoleIO())
    commands = (
        'remote chars --limit 3',
        'remote weapons --limit 3',
        'import char amber',
        'import weapon amos-bow',
        'add item "Amos\' Bow" Amber',
        'card Amber',
    )
    try:
        for line in commands:
            print(f'> {line}', flush=True)
            print(mode.commands.execute(line), flush=True)
    except (ValueError, OSError) as exc:
        print(f'Помилка: {exc}')
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
