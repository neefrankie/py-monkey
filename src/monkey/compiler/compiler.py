from dataclasses import dataclass
from typing import Sequence

from monkey.ast import (
    Node,
    Program,
    ExpressionStatement,
    InfixExpression,
    IntegerLiteral,
)
from monkey.object import (
    Object,
    Integer,
)
from monkey.code import (
    Instructions,
    OpCode,
    make,
)

@dataclass(slots=True)
class ByteCode:
    instructions: Instructions
    constants: Sequence[Object]

class Compiler:

    def __init__(self):
        self.instructions: bytearray = bytearray()
        self.constants: list[Object] = []

    def compile(self, node: Node):
        match node:
            case Program(statements=statements):
                for s in statements:
                    self.compile(s)
            
            case ExpressionStatement(expression=expression):
                if expression:
                    self.compile(expression)

            case InfixExpression(left=left, right=right):
                self.compile(left)
                self.compile(right)

            case IntegerLiteral(value=value):
                integer = Integer(value=value)
                self.emit(
                    OpCode.CONSTANT, 
                    [self.add_constant(integer)]
                )

    def bytecode(self) -> ByteCode:
        return ByteCode(
            Instructions(self.instructions), 
            self.constants
        )

    def add_constant(self, obj: Object) -> int:
        self.constants.append(obj)
        return len(self.constants) - 1

    def emit(self, op: OpCode, operands: list[int]):
        ins = make(op, operands)
        pos = self.add_instruction(ins)
        return pos

    def add_instruction(self, ins: bytes) -> int:
        pos_new_instruction = len(self.instructions)
        self.instructions.extend(ins)
        return pos_new_instruction

    