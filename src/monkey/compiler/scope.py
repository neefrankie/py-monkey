from dataclasses import dataclass, field

from monkey.code import (
    OpCode,
    make,
)


@dataclass(slots=True)
class EmittedInstruction:
    op_code: OpCode
    pos: int

@dataclass(slots=True)
class CompilationScope:
    instructions: bytearray = field(default_factory=bytearray)
    last_instruction: EmittedInstruction | None = None
    previous_instruction: EmittedInstruction | None = None

    def set_last_instruction(self, op: OpCode, pos: int):
        self.previous_instruction = self.last_instruction
        self.last_instruction = EmittedInstruction(op, pos)

    def last_instruction_is(self, op: OpCode) -> bool:
        return (
            self.last_instruction is not None 
            and self.last_instruction.op_code == op
        )

    def remove_last_pop(self):
        if self.last_instruction:
            self.instructions = self.instructions[:self.last_instruction.pos]
            self.last_instruction = self.previous_instruction

    def replace_instruction(self, pos: int, new_instruction: bytes):
        for i, ins in enumerate(new_instruction):
            self.instructions[pos+i] = ins

    def replace_last_op(self, op: OpCode):
        if self.last_instruction:
            self.last_instruction.op_code = op

    def change_operand(self, op_pos: int, operand: int):
        op = OpCode(self.instructions[op_pos])
        new_instruction = make(op, operand)

        self.replace_instruction(op_pos, new_instruction)