from dataclasses import dataclass
from enum import IntEnum
import struct


Instruction = bytes

class OpCode(IntEnum):
    CONSTANT = 0

@dataclass(slots=True)
class Definition:
    name: str
    operand_widths: list[int] # the number of bytes each operand takes up.

def lookup(op: OpCode) -> Definition | None:
    match op:
        case OpCode.CONSTANT:
            # OpConstant's only operand is two bytes wide, which makes it an
            # unit6 and limits its maximum value to 65535.
            return Definition('OpConstant', [2])

        case _:
            return None

def make(op: OpCode, operands: list[int]) -> bytes:
    definition = lookup(op)
    if definition is None:
        return b''

    instruction_len = 1 + sum(definition.operand_widths)

    instruction = bytearray(instruction_len)
    instruction[0] = op

    offset = 1
    for i, o in enumerate(operands):
        width = definition.operand_widths[i]
        match width:
            case 2:
                struct.pack_into('>H', instruction, offset, o)

        offset += width

    return bytes(instruction)
