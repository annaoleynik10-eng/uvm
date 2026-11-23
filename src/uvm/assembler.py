"""Ассемблер УВМ: python -m uvm.assembler <исходник> <результат> [-t]."""
import argparse
import sys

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


def print_program(program):
    """Вывести внутреннее представление: поля и значения каждой команды."""
    for instruction in program:
        print(instruction.fields())


def assemble(args):
    """Перевести программу во внутреннее представление."""
    program = parse_program(read_source(args.source))
    if args.test:
        print_program(program)
    print(f"Команд: {len(program)}")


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
