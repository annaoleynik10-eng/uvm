#!/bin/sh
# Этап 1: внутреннее представление программы (поля A и B), ошибки.
cd "$(dirname "$0")/../.." || exit 1
mkdir -p out
show() {
    echo "=== $*"
    ./run.sh asm "$@"
    echo "(код выхода $?)"
    echo
}
show programs/spec_tests.asm out/spec_tests.bin --test
show programs/errors.asm out/errors.bin --test
show programs/unknown.asm out/unknown.bin --test
show programs/nope.asm out/nope.bin --test
