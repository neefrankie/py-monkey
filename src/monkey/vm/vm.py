from typing import cast

from monkey.object import (
    Object,
    Integer,
    Boolean,
    Null,
    String,
    Array,
    Hashable,
    HashKey,
    HashPair,
    Hash,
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
GLOBALS_SIZE = 65536

TRUE = Boolean(True)
FALSE = Boolean(False)
NULL = Null()

class VMError(Exception):
    pass

class StackOverflowError(VMError):

    def __init__(self) -> None:
        super().__init__("stack overflow")

class StackUnderflowError(VMError):

    def __init__(self) -> None:
        super().__init__("stack underflow")

class UnsupportedBinaryTypeError(VMError):
    def __init__(self, left: str, right: str) -> None:
        super().__init__(f"unsupported types for binary operation: {left} {right}")

class UnsupportedUnaryTypeError(VMError):
    def __init__(self, operator: str) -> None:
        super().__init__(f"unsupported type for unary operation: {operator}")

class UnknownIntOperatorError(VMError):
    def __init__(self, operator: str) -> None:
        super().__init__(f"unknown integer operator: {operator}")

class UnknownOperatorError(VMError):
    def __init__(self, operator: str, left_type: str, right_type: str) -> None:
        super().__init__(f"unknown operator: {operator} ({left_type} {right_type})")

class UnusableHashKeyError(VMError):
    def __init__(self, key_type: str):
        super().__init__(f"unusable as hash key: {key_type}")

class UnsupportedIndexError(VMError):
    def __init__(self, index_type: str) -> None:
        super().__init__(f"index operator not supported: {index_type}")

class VM:

    def __init__(self, bytecode: Bytecode):
        self.instructions: Instructions = bytecode.instructions
        self.constants: list[Object] = bytecode.constants
        self.stack: list[Object | None] = [None] * STACK_SIZE
        self.sp = 0
        self.globals: list[Object | None] = [None] * GLOBALS_SIZE

    def with_globals_store(self, s: list[Object | None]):
        self.globals = s


    @property
    def stack_top(self) -> Object | None:
        if self.sp == 0:
            return None
        return self.stack[self.sp - 1]

    @property
    def last_popped_elem(self) -> Object | None:
        return self.stack[self.sp]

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
        # self.stack[self.sp] = None

        assert obj is not None
        
        return obj

    def run(self):
        """
        Raises:
            StackOverflowError: if the stack overflows
            StackUnderflowError: if the stack underflows
            UnsupportedBinaryTypeError
            UnknownIntOperatorError
        """
        ip = 0
        while ip < len(self.instructions):
            op = OpCode(self.instructions[ip])

            match op:
                case OpCode.CONSTANT:
                    const_idx = read_uint16(self.instructions, ip + 1)
                    ip += 2
                    self.push(self.constants[const_idx])
                case (
                    OpCode.ADD
                    | OpCode.SUB
                    | OpCode.MUL
                    | OpCode.DIV
                ):
                    self.execute_binary_operation(op)

                case (
                    OpCode.EQUAL
                    | OpCode.NOT_EQUAL
                    | OpCode.GREATER_THAN
                ):
                    self.execute_comparison(op)

                case OpCode.BANG:
                    self.execute_bang_operator()

                case OpCode.MINUS:
                    self.execute_minus_operator()

                case OpCode.TRUE:
                    self.push(TRUE)

                case OpCode.FALSE:
                    self.push(FALSE)

                case OpCode.POP:
                    self.pop()

                case OpCode.JUMP_NOT_TRUTHY:
                    pos = read_uint16(self.instructions, ip + 1)
                    ip += 2 # before consequence

                    condition = self.pop() # dondition could be Object Null.
                    if not is_truthy(condition):
                        ip = pos - 1 # before alternative

                case OpCode.JUMP:
                    # offset to jump to.
                    pos = read_uint16(self.instructions, ip + 1)
                    ip = pos - 1 # move one step back so that ip += 1 could move properly to target instruction.

                case OpCode.NULL:
                    self.push(NULL)

                case OpCode.SET_GLOBAL:
                    # the let statement.
                    global_index = read_uint16(self.instructions, ip + 1) # identifier's index.
                    ip += 2
                    # Maps identifier name (as int) to its value.
                    self.globals[global_index] = self.pop()

                case OpCode.GET_GLOBAL:
                    # handle the identifier node.
                    global_index = read_uint16(self.instructions, ip + 1) # identifier's index.
                    ip += 2
                    # Maps identifier name (as int) to its value.
                    val = self.globals[global_index]
                    assert val is not None # compiler ensured this won't be none.
                    self.push(val)

                case OpCode.ARRAY:
                    num_elements = read_uint16(self.instructions, ip + 1)
                    ip += 2

                    arr = self.build_array(self.sp - num_elements, self.sp)
                    self.sp -= num_elements

                    self.push(arr)

                case OpCode.HASH:
                    num_elements = read_uint16(self.instructions, ip + 1)
                    ip += 2
                    hash_obj = self.build_hash(self.sp - num_elements, self.sp)
                    self.sp -= num_elements
                    self.push(hash_obj)

                case OpCode.INDEX:
                    index = self.pop()
                    left = self.pop()

                    self.execute_index_expression(left, index)

            ip += 1

    def execute_index_expression(self, left: Object, index: Object):
        match (left, index):
            case (
                Array(elements=elements),
                Integer(value=idx)
            ):
                last_idx = len(elements) - 1
                if idx < 0 or idx > last_idx:
                    self.push(NULL)
                    return

                self.push(elements[idx])
            case (
                Hash(pairs=pairs), _
            ):
                if not isinstance(index, Hashable):
                    raise UnusableHashKeyError(index.type())

                pair = pairs.get(index.hash_key(), None)
                if pair is None:
                    self.push(NULL)
                    return
                self.push(pair.value)
            case _:
                raise UnsupportedIndexError(left.type())

    def build_hash(self, start_idx: int, end_idx: int) -> Object:
        hashed_pairs: dict[HashKey, HashPair] = {}

        for i in range(start_idx, end_idx, 2):
            key = self.stack[i]
            value = self.stack[i + 1]

            assert key is not None
            assert value is not None

            pair = HashPair(key=key, value=value)

            if not isinstance(key, Hashable):
                raise UnusableHashKeyError(key.type())

            hashed_pairs[key.hash_key()] = pair

        return Hash(pairs=hashed_pairs)

    def build_array(self, start_idx: int, end_idx: int) -> Object:
        elements = [
            self.stack[i]
            for i in range(start_idx, end_idx)
        ]

        elements = cast(list[Object], elements)

        return Array(elements=elements)

    def execute_bang_operator(self):
        operand = self.pop()

        if operand == TRUE:
            self.push(FALSE)
        elif operand == FALSE:
            self.push(TRUE)
        elif operand == NULL:
            self.push(TRUE)
        else:
            self.push(FALSE)

    def execute_minus_operator(self):
        operand = self.pop()

        match operand:
            case Integer(value=value):
                self.push(Integer(-value))
            case _:
                raise UnsupportedUnaryTypeError(operand.type())

    def execute_comparison(self, op: OpCode):
        right = self.pop()
        left = self.pop()

        match (left, right):
            case (Integer(l), Integer(r)):
                self.execute_integer_comparison(op, l, r)
                return

            case _:
                match op:
                    case OpCode.EQUAL:
                        self.push(native_bool_to_boolean_object(left == right))
                    case OpCode.NOT_EQUAL:
                        self.push(native_bool_to_boolean_object(left != right))
                    case _:
                        raise UnknownOperatorError(op.name, left.type(), right.type())

    def execute_integer_comparison(self, op: OpCode, left: int, right: int):
        match op:
            case OpCode.EQUAL:
                self.push(native_bool_to_boolean_object(left == right))
            case OpCode.NOT_EQUAL:
                self.push(native_bool_to_boolean_object(left != right))
            case OpCode.GREATER_THAN:
                self.push(native_bool_to_boolean_object(left > right))
            case _:
                raise UnknownIntOperatorError(op.name)


    def execute_binary_operation(self, op: OpCode):
        right = self.pop()
        left = self.pop()

        match (left, right):
            case (Integer(l), Integer(r)):
                self.execute_binary_integer_operation(op, l, r)

            case (String(l), String(r)):
                self.push(String(l + r))

            case _:
                raise UnsupportedBinaryTypeError(left.type(), right.type())

    def execute_binary_integer_operation(self, op: OpCode, left: int, right: int):
        match op:
            case OpCode.ADD:
                self.push(Integer(left + right))

            case OpCode.SUB:
                self.push(Integer(left - right))

            case OpCode.MUL:
                self.push(Integer(left * right))

            case OpCode.DIV:
                self.push(Integer(int(left / right)))

            case _:
                raise UnknownIntOperatorError(op.name)

    

def native_bool_to_boolean_object(input: bool) -> Boolean:
    if input:
        return TRUE
    else:
        return FALSE

def is_truthy(obj: Object) -> bool:
    match obj:
        case Boolean(value=value):
            return value

        case Null():
            return False

        case _:
            return True