import io
import struct

from .op import Definition, lookup, OpCode

def read_operands(defn: Definition, ins: bytes) -> tuple[list[int], int]:
    operands: list[int] = [0] * len(defn.operand_widths)
    offset = 0

    for i, width in enumerate(defn.operand_widths):
        match width:
            case 2:
                operands[i] = read_uint16(ins, offset)
        
        offset += width

    return operands, offset

def read_uint16(ins: bytes, offset: int) -> int:
    return struct.unpack_from('>H', ins, offset)[0]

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

        return f"ERROR: unhandled operand_count for {defn.name}\n"

