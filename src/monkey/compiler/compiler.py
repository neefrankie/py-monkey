from dataclasses import dataclass

from monkey.ast import (
    Node,
    Program,
    ExpressionStatement,
    InfixExpression,
    IntegerLiteral,
    BooleanLiteral,
    PrefixExpression,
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

class CompileError(Exception):
    pass

class UnknownOperatorError(CompileError):
    def __init__(self, op: str) -> None:
        self.operator = op
        super().__init__(f"unknown operator: {op}")

@dataclass(slots=True)
class Bytecode:
    instructions: Instructions
    constants: list[Object]

class Compiler:

    def __init__(self):
        self.instructions: bytearray = bytearray()
        self.constants: list[Object] = []

    def compile(self, node: Node):
        """
        Raises:
            UnknownOperatorError: for InfixExpression
        """
        match node:
            case Program(statements=statements):
                for s in statements:
                    self.compile(s)
            
            case ExpressionStatement(expression=expression):
                if expression:
                    self.compile(expression)
                    self.emit(OpCode.POP, [])

            case PrefixExpression(
                operator=operator,
                right=right
            ):
                self.compile(right)

                match operator:
                    case '!':
                        self.emit(OpCode.BANG, [])
                    case '-':
                        self.emit(OpCode.MINUS, [])
                    case _:
                        raise UnknownOperatorError(operator)

            case InfixExpression(
                left=left,
                operator=operator,
                right=right
            ):
                if operator == '<':
                    self.compile(right)
                    self.compile(left)
                    self.emit(OpCode.GREATER_THAN, [])
                    return
                
                self.compile(left)
                self.compile(right)
                match operator:
                    case '+':
                        self.emit(OpCode.ADD, [])
                    case '-':
                        self.emit(OpCode.SUB, [])
                    case '*':
                        self.emit(OpCode.MUL, [])
                    case '/':
                        self.emit(OpCode.DIV, [])
                    case '>':
                        self.emit(OpCode.GREATER_THAN, [])
                    case '==':
                        self.emit(OpCode.EQUAL, [])
                    case '!=':
                        self.emit(OpCode.NOT_EQUAL, [])
                    case _:
                        raise UnknownOperatorError(operator)

            case IntegerLiteral(value=value):
                integer = Integer(value=value)
                self.emit(
                    OpCode.CONSTANT, 
                    [self.add_constant(integer)]
                )

            case BooleanLiteral(value=value):
                if value:
                    self.emit(OpCode.TRUE, [])
                else:
                    self.emit(OpCode.FALSE, [])


    def bytecode(self) -> Bytecode:
        return Bytecode(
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

    