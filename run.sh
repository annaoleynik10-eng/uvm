#!/bin/sh
# Запуск ассемблера:  ./run.sh asm <исходник.asm> <результат.bin> [--test]
DIR="$(cd "$(dirname "$0")" && pwd)"
COMMAND="$1"
shift
case "$COMMAND" in
    asm) PYTHONPATH="$DIR/src" exec python3 -m uvm.assembler "$@" ;;
    *) echo "использование: ./run.sh asm <исходник> <результат> [--test]"
       exit 1 ;;
esac
