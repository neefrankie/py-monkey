from dataclasses import dataclass
from enum import IntEnum


class OpCode(IntEnum):
    CONSTANT = 0
    ADD = 1
    POP = 2
    SUB = 3
    MUL = 4
    DIV = 5
    TRUE = 6
    FALSE = 7

@dataclass(slots=True)
class Definition:
    name: str
    operand_widths: list[int] # the number of bytes each operand takes up.

DEFINITIONS = {
    OpCode.CONSTANT: Definition('OpConstant', [2]),
    OpCode.ADD: Definition('OpAdd', []),
    OpCode.POP: Definition('OpPop', []),
    OpCode.SUB: Definition('OpSub', []),
    OpCode.MUL: Definition('OpMul', []),
    OpCode.DIV: Definition('OpDiv', []),
    OpCode.TRUE: Definition('OpTrue', []),
    OpCode.FALSE: Definition('OpFalse', []),
}

def lookup(op: OpCode) -> Definition:
    if op not in DEFINITIONS:
        raise KeyError(f'opcode {op} undefined')

    return DEFINITIONS[op]