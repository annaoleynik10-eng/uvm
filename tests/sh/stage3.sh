#!/bin/sh
# Этап 3: интерпретатор, память, загрузка константы, чтение и запись.
cd "$(dirname "$0")/../.." || exit 1
mkdir -p out
run() {
    echo "=== ./run.sh $*"
    ./run.sh "$@"
    echo "(код выхода $?)"
    echo
}
run asm programs/copy_array.asm out/copy_array.bin
run run out/copy_array.bin out/copy_array.json 200-215
echo "=== out/copy_array.json"
cat out/copy_array.json
echo
echo "Память общая: в начале лежит сам код программы (байты команд)"
run run out/copy_array.bin out/code.json 0-11
run asm programs/stack_error.asm out/stack_error.bin
run run out/stack_error.bin out/stack_error.json 0-2
run asm programs/address_error.asm out/address_error.bin
run run out/address_error.bin out/address_error.json 0-2
run run out/copy_array.bin out/copy_array.json 215-200
run run out/copy_array.bin out/copy_array.json abc
run run out/nope.bin out/nope.json 0-1
