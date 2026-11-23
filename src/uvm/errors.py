"""Исключения ассемблера и интерпретатора."""


class UvmError(Exception):
    """Общая ошибка: печатается пользователю без трассировки."""


class AsmError(UvmError):
    """Ошибка в тексте программы на языке ассемблера."""

    def __init__(self, line, message):
        """Запомнить номер строки и текст ошибки."""
        super().__init__(f"строка {line}: {message}")
        self.line = line
