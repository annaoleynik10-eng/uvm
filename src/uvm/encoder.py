"""Перевод команд из внутреннего представления в машинный код.

Команда — число, где биты 0-2 — поле A, а начиная с бита 3 — поле B.
Число записывается в 3 байта, младший байт первым (little-endian):
A=3, B=312 -> 3 | (312 << 3) = 0x0009C3 -> 0xC3, 0x09, 0x00.
"""
from uvm.spec import COMMAND_SIZE, OPCODE_BITS

BYTE_ORDER = "little"


def encode(instruction):
    """Перевести одну команду в 3 байта."""
    value = instruction.a | (instruction.b << OPCODE_BITS)
    return value.to_bytes(COMMAND_SIZE, BYTE_ORDER)


def encode_program(program):
    """Перевести всю программу в последовательность байтов."""
    return b"".join(encode(instruction) for instruction in program)


def format_bytes(data):
    """Байты в формате теста из спецификации: 0xC3, 0x09, 0x00."""
    return ", ".join(f"0x{byte:02X}" for byte in data)
