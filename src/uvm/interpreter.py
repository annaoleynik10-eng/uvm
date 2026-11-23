"""Интерпретатор УВМ: python -m uvm.interpreter <программа.bin>
<дамп.json> <начало-конец>."""
import argparse
import json
import re
import sys

from uvm.errors import UvmError, run_safely
from uvm.machine import Machine

RANGE = re.compile(r"^(\d+)-(\d+)$")


def parse_args(argv):
    """Разобрать аргументы командной строки интерпретатора."""
    parser = argparse.ArgumentParser(
        prog="uvm-run", description="Интерпретатор учебной виртуальной машины")
    parser.add_argument("binary", help="путь к двоичному файлу с программой")
    parser.add_argument("dump", help="путь к файлу дампа памяти (JSON)")
    parser.add_argument("range", help="диапазон адресов дампа: начало-конец")
    return parser.parse_args(argv)


def parse_range(text, size):
    """Разобрать диапазон '200-215' и проверить его границы."""
    match = RANGE.match(text)
    if not match:
        raise UvmError(f"диапазон должен быть вида 200-215, а не '{text}'")
    start, end = int(match.group(1)), int(match.group(2))
    if start > end or end >= size:
        raise UvmError(
            f"неверный диапазон {start}-{end} (память 0-{size - 1})")
    return start, end


def read_binary(path):
    """Прочитать машинный код из двоичного файла."""
    try:
        with open(path, "rb") as file:
            return file.read()
    except OSError as exc:
        raise UvmError(f"не удалось прочитать {path}: {exc}") from None


def make_dump(memory, start, end):
    """Дамп памяти: словарь для JSON с диапазоном и значениями ячеек."""
    cells = {str(addr): memory[addr] for addr in range(start, end + 1)}
    return {"range": f"{start}-{end}", "memory": cells}


def save_dump(path, dump):
    """Записать дамп памяти в файл JSON."""
    try:
        with open(path, "w", encoding="utf-8") as file:
            json.dump(dump, file, indent=2)
            file.write("\n")
    except OSError as exc:
        raise UvmError(f"не удалось записать {path}: {exc}") from None


def interpret(args):
    """Загрузить программу, выполнить её и сохранить дамп памяти."""
    machine = Machine()
    start, end = parse_range(args.range, len(machine.memory))
    machine.load(read_binary(args.binary))
    machine.run()
    dump = make_dump(machine.memory, start, end)
    save_dump(args.dump, dump)
    print(f"Выполнено команд: {machine.steps}")
    print(f"Дамп памяти {start}-{end} сохранён в {args.dump}")
    print(json.dumps(dump["memory"]))


def main(argv=None):
    """Точка входа интерпретатора; вернуть код выхода."""
    return run_safely(interpret, parse_args(argv))


if __name__ == "__main__":
    sys.exit(main())
