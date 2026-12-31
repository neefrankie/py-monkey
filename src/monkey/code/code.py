import struct
import io
from typing import NamedTuple

from .op import (
    OpCode,
    Definition,
    DEFINITIONS,
    lookup, 
)

class DecodedOperands(NamedTuple):
    operands: list[int]
    bytes_read: int

class OperandsOverflowError(Exception):
    def __init__(self, n_operands: int, n_permitted: int) -> None:
        super().__init__(f'operands number overflow:{n_operands} given but {n_permitted} permitted')

class Instructions(bytes):

    def __str__(self) -> str:
        out = io.StringIO()
        i = 0
        while i < len(self):
            try:
                defn = lookup(OpCode(self[i]))
            except (KeyError, ValueError) as e:
                out.write(f'ERROR: {e}\n')
                i += 1
                continue

            operands, read = read_operands(defn, self[i+1:])

            out.write(f'{i:04d} {self._fmt_instruction(defn, operands)}\n')

            i += 1 + read

        return out.getvalue()

    def _fmt_instruction(self, defn: Definition, operands: list[int]) -> str:
        operand_count = len(defn.operand_widths)

        
        if len(operands) != operand_count:
            return f"ERROR: operand len {len(operands)} does not match defined {operand_count}\n"

        match operand_count:
            case 0:
                return defn.name
            case 1:
                return f"{defn.name} {operands[0]}"
            case 2:
                return f"{defn.name} {operands[0]} {operands[1]}"

        return f"ERROR: unhandled operand_count for {defn.name}\n"

def read_operands(defn: Definition, ins: bytes) -> DecodedOperands:
    operands: list[int] = []
    offset = 0

    for width in defn.operand_widths:
        match width:
            case 2:
                operands.append(read_uint16(ins, offset))

            case 1:
                operands.append(read_uint8(ins, offset))
        
        offset += width

    return DecodedOperands(operands, offset)

def read_uint16(ins: bytes, offset: int) -> int:
    return struct.unpack_from('>H', ins, offset)[0]

def read_uint8(ins: bytes, offset: int) -> int:
    return ins[offset]

def make(op: OpCode, *operands: int) -> bytes:
    """
    Make an instruction.
    The format of an instruction is:
    [opcode][operand1 index][operand2 index]...

    Args:
        op: OpCode
        operands: index of operands, not the operands themselves
    """
    definition = DEFINITIONS.get(op, None)
    if definition is None:
        return b''

    if len(operands) > len(definition.operand_widths):
        raise OperandsOverflowError(len(operands), len(definition.operand_widths))

    instruction_len = 1 + sum(definition.operand_widths)

    instruction = bytearray(instruction_len)
    instruction[0] = op

    offset = 1
    for o, width in zip(operands, definition.operand_widths):
        match width:
            case 2:
                # > for big endian
                # H for unsigned short, 2 bytes or 16 bits
                struct.pack_into('>H', instruction, offset, o)
            case 1:
                instruction[offset] = o

        offset += width

    return bytes(instruction)
