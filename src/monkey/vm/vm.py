from monkey.object import (
    Object,
    Integer,
)
from monkey.code import (
    Instructions,
    OpCode,
    read_uint16,
)
from monkey.compiler import (
    Bytecode,
)

STACK_SIZE = 2048

class VMError(Exception):
    pass

class StackOverflowError(VMError):

    def __init__(self) -> None:
        super().__init__("stack overflow")

class StackUnderflowError(VMError):

    def __init__(self) -> None:
        super().__init__("stack underflow")

class VM:

    def __init__(self, bytecode: Bytecode):
        self.instructions: Instructions = bytecode.instructions
        self.constants: list[Object] = bytecode.constants
        self.stack: list[Object | None] = [None] * STACK_SIZE
        self.sp = 0

    def stack_top(self) -> Object | None:
        if self.sp == 0:
            return None
        return self.stack[self.sp - 1]

    def run(self):
        """
        Raises:
            StackOverflowError: if the stack overflows

        """
        ip = 0
        while ip < len(self.instructions):
            op = OpCode(self.instructions[ip])

            match op:
                case OpCode.CONSTANT:
                    const_idx = read_uint16(self.instructions, ip + 1)
                    ip += 2
                    self.push(self.constants[const_idx])
                case OpCode.ADD:
                    right = self.pop()
                    left = self.pop()
                    match (left, right):
                        case (Integer(l), Integer(r)):
                            self.push(Integer(l + r))
                        
                        

            ip += 1

    def push(self, o: Object):
        if self.sp >= STACK_SIZE:
            raise StackOverflowError()

        self.stack[self.sp] = o
        self.sp += 1

    def pop(self) -> Object:
        if self.sp <= 0:
            raise StackUnderflowError()

        self.sp -= 1
        obj = self.stack[self.sp]
        self.stack[self.sp] = None

        assert obj is not None
        
        return obj