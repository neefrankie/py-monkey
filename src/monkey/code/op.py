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
    EQUAL = 8
    NOT_EQUAL = 9
    GREATER_THAN = 10
    MINUS = 11
    BANG = 12
    JUMP_NOT_TRUTHY = 13
    JUMP = 14
    NULL = 15
    GET_GLOBAL = 16
    SET_GLOBAL = 17
    ARRAY = 18
    HASH = 19
    INDEX = 20
    CALL = 21
    RETURN_VALUE = 22
    RETURN = 23
    GET_LOCAL = 24
    SET_LOCAL = 25
    GET_BUILTIN = 26
    CLOSURE = 27
    GET_FREE = 28
    CURRENT_CLOSURE = 29

@dataclass(slots=True)
class Definition:
    name: str
    operand_widths: list[int] # byte each operand's index takes up.

DEFINITIONS = {
    OpCode.CONSTANT: Definition('OpConstant', [2]),
    OpCode.ADD: Definition('OpAdd', []),
    OpCode.POP: Definition('OpPop', []),
    OpCode.SUB: Definition('OpSub', []),
    OpCode.MUL: Definition('OpMul', []),
    OpCode.DIV: Definition('OpDiv', []),
    OpCode.TRUE: Definition('OpTrue', []),
    OpCode.FALSE: Definition('OpFalse', []),
    OpCode.EQUAL: Definition('OpEqual', []),
    OpCode.NOT_EQUAL: Definition('OpNotEqual', []),
    OpCode.GREATER_THAN: Definition('OpGreaterThan', []),
    OpCode.BANG: Definition('OpBang', []),
    OpCode.MINUS: Definition('OpMinus', []),
    OpCode.JUMP_NOT_TRUTHY: Definition('OpJumpNotTruthy', [2]),
    OpCode.JUMP: Definition('OpJump', [2]),
    OpCode.NULL: Definition('OpNull', []),
    OpCode.GET_GLOBAL: Definition('OpGetGlobal', [2]),
    OpCode.SET_GLOBAL: Definition('OpSetGlobal', [2]),
    OpCode.ARRAY: Definition('OpArray', [2]), # 2 bytes for length of array elements.
    OpCode.HASH: Definition('OpHash', [2]),
    OpCode.INDEX: Definition('OpIndex', []),
    OpCode.CALL: Definition('OpCall', [1]), # Use 1 byte to store the number of arguments. So max number of arguments is 256
    OpCode.RETURN_VALUE: Definition('OpReturnValue', []),
    OpCode.RETURN: Definition('OpReturn', []),
    OpCode.GET_LOCAL: Definition('OpGetLocal', [1]),
    OpCode.SET_LOCAL: Definition('OpSetLocal', [1]),
    OpCode.GET_BUILTIN: Definition('OpGetBuiltin', [1]), # 1 byte, max number of builtins is 256
    # Closure has two operands.
    # First operand is index in constant pool
    # Second operand tells how many free variables
    # should be transfered to the closure to be created.
    OpCode.CLOSURE: Definition('OpClosure', [2, 1]),
    OpCode.GET_FREE: Definition("OpGetFree", [1]),
    OpCode.CURRENT_CLOSURE: Definition("OpCurrentClosure", []),
}

def lookup(op: OpCode) -> Definition:
    if op not in DEFINITIONS:
        raise KeyError(f'opcode {op} undefined')

    return DEFINITIONS[op]