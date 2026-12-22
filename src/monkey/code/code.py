import struct

from .op import OpCode, DEFINITIONS

def make(op: OpCode, operands: list[int]) -> bytes:
    definition = DEFINITIONS.get(op, None)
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
                # > for big endian
                # H for unsigned short, 2 bytes or 16 bits
                struct.pack_into('>H', instruction, offset, o)

        offset += width

    return bytes(instruction)
