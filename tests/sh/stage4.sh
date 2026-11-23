#!/bin/sh
# Этап 4: АЛУ — команда побитовое «и», результат сохраняется в память.
cd "$(dirname "$0")/../.." || exit 1
mkdir -p out
run() {
    echo "=== ./run.sh $*"
    ./run.sh "$@"
    echo "(код выхода $?)"
    echo
}
run asm programs/and_test.asm out/and_test.bin --test
run run out/and_test.bin out/and_test.json 300-313
echo "Ожидается: 310 = 10 & 12 = 8, 311 = 3855 & 255 = 15,"
echo "           312 = 13107 & 21845 = 4369, 313 = 8 & 7 = 0"
