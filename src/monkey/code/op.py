from dataclasses import dataclass
from enum import IntEnum


class OpCode(IntEnum):
    CONSTANT = 0
    ADD = 1

@dataclass(slots=True)
class Definition:
    name: str
    operand_widths: list[int] # the number of bytes each operand takes up.

DEFINITIONS = {
    OpCode.CONSTANT: Definition('OpConstant', [2]),
    OpCode.ADD: Definition('OpAdd', []),
}

def lookup(op: OpCode) -> Definition:
    if op not in DEFINITIONS:
        raise KeyError(f'opcode {op} undefined')

    return DEFINITIONS[op]