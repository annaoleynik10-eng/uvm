"""Тесты этапа 4: команда побитовое «и»."""
import os
import unittest

from uvm.encoder import encode_program
from uvm.machine import Machine, VmError
from uvm.parser import parse_program

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run_source(source):
    """Ассемблировать и выполнить программу, вернуть машину."""
    machine = Machine()
    machine.load(encode_program(parse_program(source)))
    machine.run()
    return machine


class BitAndTest(unittest.TestCase):
    """Побитовое «и»: x снимается первым, адрес — вторым."""

    def test_result_on_stack(self):
        """Результат x & mem[адрес + B] кладётся на стек."""
        machine = run_source("push 0\npush 12\nmem[pop + 50] = pop\n"
                             "push 40\npush 10\npush pop & mem[pop + 10]\n")
        self.assertEqual(machine.stack, [8])

    def test_and_test_program(self):
        """Программа and_test.asm сохраняет верные результаты."""
        path = os.path.join(ROOT, "programs", "and_test.asm")
        with open(path, encoding="utf-8") as file:
            machine = run_source(file.read())
        self.assertEqual(machine.memory[300:304], [12, 255, 21845, 7])
        self.assertEqual(machine.memory[310:314],
                         [10 & 12, 3855 & 255, 13107 & 21845, 8 & 7])
        self.assertEqual(machine.stack, [])

    def test_needs_two_values(self):
        """Без адреса на стеке — ошибка."""
        with self.assertRaises(VmError):
            run_source("push 5\npush pop & mem[pop + 1]\n")


if __name__ == "__main__":
    unittest.main()
