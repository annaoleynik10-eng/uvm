"""Тесты этапа 2: машинный код и двоичный файл."""
import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout

from uvm.assembler import main
from uvm.encoder import encode, encode_program, format_bytes
from uvm.parser import parse_program

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPEC_PROGRAM = os.path.join(ROOT, "programs", "spec_tests.asm")
SPEC_BYTES = [
    bytes([0xC3, 0x09, 0x00]),
    bytes([0x6F, 0x0C, 0x00]),
    bytes([0xB8, 0x0F, 0x00]),
    bytes([0x0E, 0x1D, 0x00]),
]


def spec_program():
    """Программа с тестами спецификации во внутреннем представлении."""
    with open(SPEC_PROGRAM, encoding="utf-8") as file:
        return parse_program(file.read())


class EncoderTest(unittest.TestCase):
    """Байты совпадают с тестами спецификации."""

    def test_each_command(self):
        """Каждая команда кодируется ровно как в спецификации."""
        result = [encode(item) for item in spec_program()]
        self.assertEqual(result, SPEC_BYTES)

    def test_program(self):
        """Вся программа — подряд идущие байты команд."""
        self.assertEqual(encode_program(spec_program()), b"".join(SPEC_BYTES))

    def test_format(self):
        """Вывод байтов как в спецификации."""
        self.assertEqual(format_bytes(SPEC_BYTES[0]), "0xC3, 0x09, 0x00")

    def test_max_values(self):
        """Наибольшие значения полей занимают ровно 3 байта."""
        program = parse_program("push 32767\nmem[pop + 65535] = pop\n")
        self.assertEqual(encode_program(program),
                         bytes([0xFB, 0xFF, 0x03, 0xF8, 0xFF, 0x07]))


class AssemblerFileTest(unittest.TestCase):
    """Ассемблер пишет двоичный файл и выводит размер."""

    def test_binary_file(self):
        """Файл содержит 12 байт тестов, на экране размер и байты."""
        out = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "spec.bin")
            with redirect_stdout(out):
                code = main([SPEC_PROGRAM, path, "--test"])
            with open(path, "rb") as file:
                data = file.read()
        self.assertEqual(code, 0)
        self.assertEqual(data, b"".join(SPEC_BYTES))
        self.assertIn("0x6F, 0x0C, 0x00", out.getvalue())
        self.assertIn("Размер двоичного файла: 12 байт", out.getvalue())


if __name__ == "__main__":
    unittest.main()
