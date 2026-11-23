"""Тесты этапа 5: поэлементное побитовое «и» двух векторов длины 6."""
import ast
import os
import unittest

from uvm.encoder import encode_program
from uvm.machine import Machine
from uvm.parser import parse_program

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VECTOR_A = 400
VECTOR_B = 410
LENGTH = 6
EXAMPLES = ("vector_and_1.asm", "vector_and_2.asm", "vector_and_3.asm")


def read_vectors(source):
    """Достать исходные векторы из строк '# A = [...]' и '# B = [...]'."""
    vectors = {}
    for line in source.splitlines():
        for name in ("A", "B"):
            prefix = f"# {name} = "
            if line.startswith(prefix):
                vectors[name] = ast.literal_eval(line[len(prefix):])
    return vectors["A"], vectors["B"]


class VectorAndTest(unittest.TestCase):
    """Каждый пример: B[i] = A[i] & B[i], A не меняется."""

    def test_examples(self):
        """Дамп памяти соответствует условию задачи."""
        for name in EXAMPLES:
            with self.subTest(name=name):
                path = os.path.join(ROOT, "programs", name)
                with open(path, encoding="utf-8") as file:
                    source = file.read()
                vector_a, vector_b = read_vectors(source)
                machine = Machine()
                machine.load(encode_program(parse_program(source)))
                machine.run()
                memory = machine.memory
                self.assertEqual(memory[VECTOR_A:VECTOR_A + LENGTH], vector_a)
                self.assertEqual(memory[VECTOR_B:VECTOR_B + LENGTH],
                                 [a & b for a, b in zip(vector_a, vector_b)])

    def test_examples_differ(self):
        """Три примера работают с разными данными."""
        data = set()
        for name in EXAMPLES:
            path = os.path.join(ROOT, "programs", name)
            with open(path, encoding="utf-8") as file:
                data.add(str(read_vectors(file.read())))
        self.assertEqual(len(data), len(EXAMPLES))


if __name__ == "__main__":
    unittest.main()
