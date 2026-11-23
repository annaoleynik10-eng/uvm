"""Спецификация УВМ варианта 4: коды операций и размеры полей.

Каждая команда занимает 3 байта. Биты 0-2 — поле A (код операции),
дальше — поле B (константа или смещение).
"""
from dataclasses import dataclass

COMMAND_SIZE = 3
OPCODE_BITS = 3

LOAD_CONST = "load_const"
READ_MEM = "read"
WRITE_MEM = "write"
BIT_AND = "and"

OPCODES = {LOAD_CONST: 3, READ_MEM: 7, WRITE_MEM: 0, BIT_AND: 6}
FIELD_B_BITS = {LOAD_CONST: 15, READ_MEM: 16, WRITE_MEM: 16, BIT_AND: 16}


def max_field_b(name):
    """Наибольшее значение поля B для команды (по числу бит)."""
    return (1 << FIELD_B_BITS[name]) - 1


@dataclass
class Instruction:
    """Команда во внутреннем представлении: имя, поля A и B, строка."""

    name: str
    a: int
    b: int
    line: int = 0

    def fields(self):
        """Поля в формате теста из спецификации: A=3, B=312."""
        return f"A={self.a}, B={self.b}"
