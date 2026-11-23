"""Исключения ассемблера и интерпретатора."""
import sys


class UvmError(Exception):
    """Общая ошибка: печатается пользователю без трассировки."""


class AsmError(UvmError):
    """Ошибка в тексте программы на языке ассемблера."""

    def __init__(self, line, message):
        """Запомнить номер строки и текст ошибки."""
        super().__init__(f"строка {line}: {message}")
        self.line = line


def run_safely(action, args):
    """Выполнить действие; при ошибке напечатать её и вернуть код 1."""
    try:
        action(args)
    except UvmError as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 1
    return 0
