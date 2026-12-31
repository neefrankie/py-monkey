from dataclasses import dataclass

from monkey.object import (
    CompiledFunction,
    Closure,
)

from monkey.code import (
    OpCode,
    Instructions,
    read_uint16,
    read_uint8,
)

@dataclass(slots=True)
class Frame:
    cl: Closure
    base_pointer: int
    ip: int = -1 # instruction pointer of current frame's instruction

    @property
    def instructions(self) -> Instructions:
        return self.cl.fn.instructions

    @property
    def pointer_is_valid(self) -> bool:
        return self.ip < len(self.instructions) - 1

    @property
    def next_pos(self) -> int:
        return self.ip + 1

    def read_op(self, pos: int) -> OpCode:
        return OpCode(self.instructions[pos])

    def read_uint16(self, offset: int) -> int:
        return read_uint16(self.instructions, offset)

    def read_uint8(self, offset: int) -> int:
        return read_uint8(self.instructions, offset)


    def advance(self, steps: int = 1):
        self.ip += steps

    def move_to(self, pos: int):
        self.ip = pos
