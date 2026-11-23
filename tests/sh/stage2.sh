#!/bin/sh
# Этап 2: машинный код, запись в двоичный файл, размер, байты на экране.
cd "$(dirname "$0")/../.." || exit 1
mkdir -p out
show() {
    echo "=== $*"
    ./run.sh asm "$@"
    echo "(код выхода $?)"
    echo
}
show programs/spec_tests.asm out/spec_tests.bin --test
echo "=== содержимое out/spec_tests.bin (od -An -tx1)"
od -An -tx1 out/spec_tests.bin
echo
show programs/spec_tests.asm out/spec_tests.bin
show programs/spec_tests.asm out/no_such_dir/x.bin
