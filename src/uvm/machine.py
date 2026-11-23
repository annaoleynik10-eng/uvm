"""Модель УВМ: общая память команд и данных, стек и цикл интерпретации.

Память — один список ячеек. Программа загружается в начало памяти (одна
ячейка — один байт кода), данные хранятся в тех же ячейках по другим
адресам. Выполнение идёт, пока счётчик команд не дойдёт до конца
загруженной программы.
"""
from uvm.decoder import decode
from uvm.errors import UvmError
from uvm.spec import (BIT_AND, COMMAND_SIZE, LOAD_CONST, READ_MEM,
                      WRITE_MEM)

MEMORY_SIZE = 1 << 16


class VmError(UvmError):
    """Ошибка во время выполнения программы."""


class Machine:
    """Учебная виртуальная машина со стеком."""

    def __init__(self, size=MEMORY_SIZE):
        """Создать пустую память заданного размера и пустой стек."""
        self.memory = [0] * size
        self.stack = []
        self.pc = 0
        self.program_end = 0
        self.steps = 0
        self.handlers = {
            LOAD_CONST: self.load_const,
            READ_MEM: self.read_mem,
            WRITE_MEM: self.write_mem,
            BIT_AND: self.bit_and,
        }

    def load(self, code):
        """Загрузить машинный код в начало памяти."""
        if len(code) > len(self.memory):
            raise VmError("программа не помещается в память")
        self.memory[:len(code)] = list(code)
        self.program_end = len(code)

    def pop(self):
        """Снять элемент с вершины стека."""
        if not self.stack:
            raise VmError(f"стек пуст (адрес команды {self.pc})")
        return self.stack.pop()

    def address(self, base, offset):
        """Адрес = база (со стека) + смещение (поле B); проверить границы."""
        result = base + offset
        if result < 0 or result >= len(self.memory):
            raise VmError(f"адрес {result} вне памяти (команда {self.pc})")
        return result

    def fetch(self):
        """Прочитать 3 байта текущей команды из памяти."""
        cells = self.memory[self.pc:self.pc + COMMAND_SIZE]
        try:
            data = bytes(cells)
        except ValueError:
            raise VmError(f"в ячейках команды {self.pc} не байты") from None
        if len(data) < COMMAND_SIZE:
            raise VmError(f"команда по адресу {self.pc} обрезана")
        return data

    def step(self):
        """Выполнить одну команду: прочитать, декодировать, исполнить."""
        instruction = decode(self.fetch())
        handler = self.handlers.get(instruction.name)
        if handler is None:
            raise VmError(f"команда {instruction.name} не поддерживается")
        handler(instruction.b)
        self.pc += COMMAND_SIZE
        self.steps += 1

    def run(self):
        """Основной цикл: выполнять команды до конца программы."""
        while self.pc < self.program_end:
            self.step()

    def load_const(self, value):
        """Загрузка константы: положить B на стек."""
        self.stack.append(value)

    def read_mem(self, offset):
        """Чтение: снять адрес, положить mem[адрес + B] на стек."""
        self.stack.append(self.memory[self.address(self.pop(), offset)])

    def write_mem(self, offset):
        """Запись: снять значение, потом адрес; mem[адрес + B] = значение."""
        value = self.pop()
        self.memory[self.address(self.pop(), offset)] = value

    def bit_and(self, offset):
        """Побитовое «и»: снять x, потом адрес; положить x & mem[адрес + B]."""
        value = self.pop()
        operand = self.memory[self.address(self.pop(), offset)]
        self.stack.append(value & operand)
