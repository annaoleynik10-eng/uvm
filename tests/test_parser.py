"""Тесты этапа 1: разбор языка ассемблера во внутреннее представление."""
import io
import os
import unittest
from contextlib import redirect_stderr, redirect_stdout

from uvm.assembler import main
from uvm.errors import AsmError
from uvm.parser import parse_program

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROGRAMS = os.path.join(ROOT, "programs")


def fields(source):
    """Поля всех команд программы списком строк."""
    return [item.fields() for item in parse_program(source)]


class ParserTest(unittest.TestCase):
    """Каждая команда спецификации разбирается в поля A и B."""

    def test_spec_tests(self):
        """Поля совпадают с тестами из спецификации УВМ."""
        with open(os.path.join(PROGRAMS, "spec_tests.asm"),
                  encoding="utf-8") as file:
            result = fields(file.read())
        self.assertEqual(result, ["A=3, B=312", "A=7, B=397",
                                  "A=0, B=503", "A=6, B=929"])

    def test_spaces_comments_semicolons(self):
        """Пробелы, комментарии, «;» и шестнадцатеричные числа."""
        source = ("  push   0x10 ;  // константа\n"
                  "push mem[ pop+2 ]  # чтение\n"
                  "\n"
                  "mem[pop] = pop;\n"
                  "push pop&mem[pop + 0b11]\n")
        self.assertEqual(fields(source), ["A=3, B=16", "A=7, B=2",
                                          "A=0, B=0", "A=6, B=3"])

    def test_names(self):
        """Внутреннее представление хранит имя команды и строку."""
        program = parse_program("# начало\npush 1\nmem[pop + 4] = pop\n")
        self.assertEqual([(i.name, i.line) for i in program],
                         [("load_const", 2), ("write", 3)])

    def test_field_limits(self):
        """Константа — 15 бит, смещение — 16 бит."""
        self.assertEqual(fields("push 32767"), ["A=3, B=32767"])
        self.assertEqual(fields("push mem[pop + 65535]"),
                         ["A=7, B=65535"])
        with self.assertRaises(AsmError):
            parse_program("push 32768")
        with self.assertRaises(AsmError):
            parse_program("mem[pop + 65536] = pop")

    def test_unknown_command(self):
        """Непонятная строка — ошибка с номером строки."""
        with self.assertRaises(AsmError) as ctx:
            parse_program("push 1\njump 10\n")
        self.assertEqual(ctx.exception.line, 2)


class AssemblerCliTest(unittest.TestCase):
    """Режим тестирования выводит поля команд."""

    def test_test_mode(self):
        """Вывод в формате полей и значений."""
        out = io.StringIO()
        with redirect_stdout(out):
            code = main([os.path.join(PROGRAMS, "spec_tests.asm"),
                         os.devnull, "--test"])
        self.assertEqual(code, 0)
        self.assertIn("A=7, B=397", out.getvalue())

    def test_error_code(self):
        """При ошибке код выхода 1."""
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            code = main([os.path.join(PROGRAMS, "errors.asm"),
                         os.devnull])
        self.assertEqual(code, 1)


if __name__ == "__main__":
    unittest.main()
