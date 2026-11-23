#!/bin/sh
# Этап 5: поэлементное побитовое «и» двух векторов длины 6, три примера.
# Вектор A — адреса 400..405, вектор B — 410..415, результат пишется в B.
cd "$(dirname "$0")/../.." || exit 1
mkdir -p out
for n in 1 2 3; do
    echo "=== Пример $n"
    grep "^# [ABО]" "programs/vector_and_$n.asm"
    ./run.sh asm "programs/vector_and_$n.asm" "out/vector_and_$n.bin"
    ./run.sh run "out/vector_and_$n.bin" "out/vector_and_$n.json" 400-415
    echo "(код выхода $?)"
    echo
done
