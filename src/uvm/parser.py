"""Разбор текста на языке ассемблера в список команд (внутреннее
представление).

Язык записан в «алгебраическом» стиле, как выражения в языках высокого
уровня. Слово pop означает «снять элемент с вершины стека», mem[...] —
ячейку памяти, push — «положить на стек»:

    push 312                    загрузка константы
    push mem[pop + 397]         чтение из памяти
    mem[pop + 503] = pop        запись в память
    push pop & mem[pop + 929]   побитовое «и»

Комментарий начинается с # или //, точка с запятой в конце не обязательна.
"""
import re

from uvm.errors import AsmError
from uvm.spec import (BIT_AND, LOAD_CONST, OPCODES, READ_MEM, WRITE_MEM,
                      Instruction, max_field_b)

NUMBER = r"(?:0[xX][0-9a-fA-F]+|0[bB][01]+|\d+)"
MEMORY = rf"mem\s*\[\s*pop\s*(?:\+\s*(?P<b>{NUMBER})\s*)?\]"
PATTERNS = (
    (LOAD_CONST, re.compile(rf"^push\s+(?P<b>{NUMBER})$")),
    (READ_MEM, re.compile(rf"^push\s+{MEMORY}$")),
    (BIT_AND, re.compile(rf"^push\s+pop\s*&\s*{MEMORY}$")),
    (WRITE_MEM, re.compile(rf"^{MEMORY}\s*=\s*pop$")),
)
COMMENT = re.compile(r"(#|//).*$")


def clean(text):
    """Убрать комментарий, пробелы по краям и «;» в конце строки."""
    text = COMMENT.sub("", text).strip()
    return text.rstrip(";").strip()


def parse_statement(text, line):
    """Разобрать одну строку и вернуть команду Instruction."""
    for name, pattern in PATTERNS:
        match = pattern.match(text)
        if match:
            value = int(match.group("b") or "0", 0)
            return make_instruction(name, value, line)
    raise AsmError(line, f"непонятная команда: {text}")


def make_instruction(name, value, line):
    """Проверить, что значение помещается в поле B, и создать команду."""
    limit = max_field_b(name)
    if value > limit:
        raise AsmError(
            line, f"значение {value} не помещается в поле B (0..{limit})")
    return Instruction(name, OPCODES[name], value, line)


def parse_program(source):
    """Разобрать весь текст программы в список команд."""
    program = []
    for number, raw in enumerate(source.splitlines(), start=1):
        text = clean(raw)
        if text:
            program.append(parse_statement(text, number))
    return program
