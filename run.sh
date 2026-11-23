#!/bin/sh
# Запуск ассемблера:     ./run.sh asm <исходник.asm> <результат.bin> [--test]
# Запуск интерпретатора: ./run.sh run <программа.bin> <дамп.json> <начало-конец>
DIR="$(cd "$(dirname "$0")" && pwd)"
COMMAND="$1"
shift
case "$COMMAND" in
    asm) PYTHONPATH="$DIR/src" exec python3 -m uvm.assembler "$@" ;;
    run) PYTHONPATH="$DIR/src" exec python3 -m uvm.interpreter "$@" ;;
    *) echo "использование: ./run.sh asm <исходник> <результат> [--test]"
       echo "              ./run.sh run <программа.bin> <дамп.json> <начало-конец>"
       exit 1 ;;
esac
