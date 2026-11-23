"""Перевод машинного кода обратно во внутреннее представление."""
from uvm.encoder import BYTE_ORDER
from uvm.errors import UvmError
from uvm.spec import OPCODE_BITS, OPCODES, Instruction, max_field_b

OPCODE_MASK = (1 << OPCODE_BITS) - 1
NAMES = {code: name for name, code in OPCODES.items()}


def decode(data):
    """Перевести 3 байта команды в Instruction (поля A и B)."""
    value = int.from_bytes(data, BYTE_ORDER)
    code = value & OPCODE_MASK
    if code not in NAMES:
        raise UvmError(f"неизвестный код операции A={code}")
    name = NAMES[code]
    return Instruction(name, code, (value >> OPCODE_BITS) & max_field_b(name))
