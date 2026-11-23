"""Тесты этапа 3: декодер, память, интерпретатор."""
import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

from uvm.decoder import decode
from uvm.encoder import encode_program
from uvm.errors import UvmError
from uvm.interpreter import main, make_dump, parse_range
from uvm.machine import Machine, VmError
from uvm.parser import parse_program

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROGRAMS = os.path.join(ROOT, "programs")


def machine_for(source):
    """Ассемблировать текст, загрузить в машину и выполнить."""
    machine = Machine()
    machine.load(encode_program(parse_program(source)))
    machine.run()
    return machine


def program_file(name):
    """Текст программы из папки programs."""
    with open(os.path.join(PROGRAMS, name), encoding="utf-8") as file:
        return file.read()


class DecoderTest(unittest.TestCase):
    """Байты переводятся обратно в поля A и B."""

    def test_spec_bytes(self):
        """Тесты спецификации: байты -> поля."""
        cases = {
            bytes([0xC3, 0x09, 0x00]): "A=3, B=312",
            bytes([0x6F, 0x0C, 0x00]): "A=7, B=397",
            bytes([0xB8, 0x0F, 0x00]): "A=0, B=503",
            bytes([0x0E, 0x1D, 0x00]): "A=6, B=929",
        }
        for data, expected in cases.items():
            with self.subTest(expected=expected):
                self.assertEqual(decode(data).fields(), expected)

    def test_unknown_opcode(self):
        """Код операции, которого нет в спецификации."""
        with self.assertRaises(UvmError):
            decode(bytes([0x01, 0x00, 0x00]))


class MachineTest(unittest.TestCase):
    """Команды загрузки константы, чтения и записи."""

    def test_load_const(self):
        """Константа кладётся на стек."""
        self.assertEqual(machine_for("push 7\npush 9\n").stack, [7, 9])

    def test_write_and_read(self):
        """Запись: значение сверху, адрес под ним; чтение возвращает его."""
        machine = machine_for("push 100\npush 42\nmem[pop + 5] = pop\n"
                              "push 100\npush mem[pop + 5]\n")
        self.assertEqual(machine.memory[105], 42)
        self.assertEqual(machine.stack, [42])

    def test_unified_memory(self):
        """Код программы лежит в той же памяти, что и данные."""
        machine = machine_for("push 312\n")
        self.assertEqual(machine.memory[:3], [0xC3, 0x09, 0x00])

    def test_copy_array(self):
        """Тестовая программа копирует массив 200..205 в 210..215."""
        machine = machine_for(program_file("copy_array.asm"))
        self.assertEqual(machine.memory[200:206], machine.memory[210:216])
        self.assertEqual(machine.memory[210:216], [5, 17, 42, 100, 255, 1024])

    def test_errors(self):
        """Пустой стек и адрес вне памяти."""
        for name in ("stack_error.asm", "address_error.asm"):
            with self.subTest(name=name), self.assertRaises(VmError):
                machine_for(program_file(name))


class InterpreterCliTest(unittest.TestCase):
    """Командная строка: дамп в JSON и диапазон адресов."""

    def test_range(self):
        """Диапазон начало-конец и его ошибки."""
        self.assertEqual(parse_range("200-215", 300), (200, 215))
        for text in ("215-200", "abc", "0-300"):
            with self.subTest(text=text), self.assertRaises(UvmError):
                parse_range(text, 300)

    def test_dump(self):
        """Дамп содержит только ячейки из диапазона."""
        dump = make_dump([0, 1, 2, 3], 1, 2)
        self.assertEqual(dump, {"range": "1-2",
                                "memory": {"1": 1, "2": 2}})

    def test_run_program(self):
        """Ассемблер + интерпретатор: файл дампа в формате JSON."""
        with tempfile.TemporaryDirectory() as tmp:
            binary = os.path.join(tmp, "copy.bin")
            dump_path = os.path.join(tmp, "dump.json")
            with open(binary, "wb") as file:
                file.write(encode_program(
                    parse_program(program_file("copy_array.asm"))))
            with redirect_stdout(io.StringIO()):
                code = main([binary, dump_path, "210-215"])
            with open(dump_path, encoding="utf-8") as file:
                dump = json.load(file)
        self.assertEqual(code, 0)
        self.assertEqual(dump["memory"]["215"], 1024)

    def test_missing_file(self):
        """Нет двоичного файла — код выхода 1."""
        with redirect_stderr(io.StringIO()):
            code = main(["no_such.bin", os.devnull, "0-1"])
        self.assertEqual(code, 1)


if __name__ == "__main__":
    unittest.main()
