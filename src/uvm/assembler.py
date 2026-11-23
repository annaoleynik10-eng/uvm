"""Ассемблер УВМ: python -m uvm.assembler <исходник> <результат> [-t]."""
import argparse
import sys

from uvm.encoder import encode, encode_program, format_bytes
from uvm.errors import UvmError
from uvm.parser import parse_program


def parse_args(argv):
    """Разобрать аргументы командной строки ассемблера."""
    parser = argparse.ArgumentParser(
        prog="uvm-asm", description="Ассемблер учебной виртуальной машины")
    parser.add_argument("source", help="путь к файлу с текстом программы")
    parser.add_argument("output", help="путь к двоичному файлу-результату")
    parser.add_argument("-t", "--test", action="store_true",
                        help="режим тестирования")
    return parser.parse_args(argv)


def read_source(path):
    """Прочитать текст программы из файла."""
    try:
        with open(path, encoding="utf-8") as file:
            return file.read()
    except OSError as exc:
        raise UvmError(f"не удалось прочитать {path}: {exc}") from None


def write_binary(path, data):
    """Записать машинный код в двоичный файл."""
    try:
        with open(path, "wb") as file:
            file.write(data)
    except OSError as exc:
        raise UvmError(f"не удалось записать {path}: {exc}") from None


def print_bytes(program):
    """Вывести машинный код каждой команды в байтовом формате."""
    for instruction in program:
        print(format_bytes(encode(instruction)))


def assemble(args):
    """Ассемблировать программу и записать результат в двоичный файл."""
    program = parse_program(read_source(args.source))
    data = encode_program(program)
    write_binary(args.output, data)
    if args.test:
        print_bytes(program)
    print(f"Размер двоичного файла: {len(data)} байт")


def main(argv=None):
    """Точка входа ассемблера; вернуть код выхода."""
    args = parse_args(argv)
    try:
        assemble(args)
    except UvmError as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
