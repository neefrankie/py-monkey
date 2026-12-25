from dataclasses import dataclass

from monkey.ast import (
    Node,
    Program,
    ExpressionStatement,
    BlockStatement,
    InfixExpression,
    IntegerLiteral,
    BooleanLiteral,
    PrefixExpression,
    IfExpression,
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

@dataclass(slots=True)
class EmittedInstruction:
    op: OpCode
    pos: int

class Compiler:

    def __init__(self):
        self.instructions: bytearray = bytearray()
        self.constants: list[Object] = []

        self.previous_instruction: EmittedInstruction | None = None
        self.last_instruction: EmittedInstruction | None = None
        
    @property
    def last_instruction_is_pop(self) -> bool:
        return (
            bool(self.last_instruction) 
            and self.last_instruction.op == OpCode.POP
        )

    def remove_last_pop(self):
        if self.last_instruction:
            self.instructions = self.instructions[:self.last_instruction.pos]
            self.last_instruction = self.previous_instruction

    def replace_instruction(self, pos: int, new_instruction: bytes):
        for i, ins in enumerate(new_instruction):
            self.instructions[pos+i] = ins

    def change_operand(self, op_pos: int, operand: int):
        op = OpCode(self.instructions[op_pos])
        new_instruction = make(op, operand)

        self.replace_instruction(op_pos, new_instruction)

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
                    self.emit(OpCode.POP)

            case BlockStatement(statements=statements):
                for s in statements:
                    self.compile(s)

            case PrefixExpression(
                operator=operator,
                right=right
            ):
                self.compile(right)

                match operator:
                    case '!':
                        self.emit(OpCode.BANG)
                    case '-':
                        self.emit(OpCode.MINUS)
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
                    self.emit(OpCode.GREATER_THAN)
                    return
                
                self.compile(left)
                self.compile(right)
                match operator:
                    case '+':
                        self.emit(OpCode.ADD)
                    case '-':
                        self.emit(OpCode.SUB)
                    case '*':
                        self.emit(OpCode.MUL)
                    case '/':
                        self.emit(OpCode.DIV)
                    case '>':
                        self.emit(OpCode.GREATER_THAN)
                    case '==':
                        self.emit(OpCode.EQUAL)
                    case '!=':
                        self.emit(OpCode.NOT_EQUAL)
                    case _:
                        raise UnknownOperatorError(operator)

            case IfExpression(
                condition=condition, 
                consequence=consequence, 
                alternative=alternative
            ):
                self.compile(condition)
                jump_not_truthy_pos = self.emit(OpCode.JUMP_NOT_TRUTHY, 9999)
                self.compile(consequence)

                # Program
                #   Statements
                #     [ExpressionSatement]
                #       IfExpression
                #         BooleanLiteral
                #         BlockStatement
                #           [ExpressionStatement]
                # Produces:
                # 0007 OpPop
                # 0008 OpPop
                # There's an extra pop from BlockStatement's last ExpressionStatement.
                if self.last_instruction_is_pop:
                    self.remove_last_pop()

                

                if alternative is None:
                    after_consequence_pos = len(self.instructions)
                    self.change_operand(jump_not_truthy_pos, after_consequence_pos)
                else:
                    jump_pos = self.emit(OpCode.JUMP, 9999) # truthy jump over alternative.
                    after_consequence_pos = len(self.instructions) # alternative position.
                    self.change_operand(jump_not_truthy_pos, after_consequence_pos) # not truthy jump to alternative.

                    self.compile(alternative)

                    if self.last_instruction_is_pop:
                        self.remove_last_pop()

                    after_alternative_pos = len(self.instructions)
                    self.change_operand(jump_pos, after_alternative_pos)



            case IntegerLiteral(value=value):
                integer = Integer(value=value)
                self.emit(
                    OpCode.CONSTANT, 
                    self.add_constant(integer)
                )

            case BooleanLiteral(value=value):
                if value:
                    self.emit(OpCode.TRUE)
                else:
                    self.emit(OpCode.FALSE)


    def bytecode(self) -> Bytecode:
        return Bytecode(
            Instructions(self.instructions), 
            self.constants
        )

    def add_constant(self, obj: Object) -> int:
        """
        Add obj to constants and return its index.
        """
        self.constants.append(obj)
        return len(self.constants) - 1

    def emit(self, op: OpCode, *operands: int):
        ins = make(op, *operands)
        pos = self.add_instruction(ins)

        self.set_last_instruction(op, pos)
        return pos

    def add_instruction(self, ins: bytes) -> int:
        pos_new_instruction = len(self.instructions)
        self.instructions.extend(ins)
        return pos_new_instruction

    def set_last_instruction(self, op: OpCode, pos: int):
        self.previous_instruction = self.last_instruction
        self.last_instruction = EmittedInstruction(op, pos)

    