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
    CompiledFunction,
    BUILTINS,
    BuiltInFn,
    Closure,
)
from monkey.code import (
    OpCode,
)
from monkey.compiler import (
    Bytecode,
)
from .errors import (
    StackOverflowError,
    StackUnderflowError,
    UnsupportedBinaryTypeError,
    UnsupportedUnaryTypeError,
    UnknownIntOperatorError,
    UnknownOperatorError,
    UnusableHashKeyError,
    UnsupportedIndexError,
    NoneFuncError,
    NotFunction,
    ArgNumMismatchError,
)
from .frame import Frame

STACK_SIZE = 2048
GLOBALS_SIZE = 65536
MAX_FRAMES = 1024

TRUE = Boolean(True)
FALSE = Boolean(False)
NULL = Null()

class VM:

    def __init__(self, bytecode: Bytecode):

        self.constants: list[Object] = bytecode.constants

        self.stack: list[Object] = []
        self._last_popped: Object | None = None

        self.globals: list[Object | None] = [None] * GLOBALS_SIZE

        main_fn = CompiledFunction(
            instructions=bytecode.instructions,
            num_locals=0,
            num_parameters=0,
        )
        main_closure = Closure(main_fn, [])
        main_frame = Frame(
            cl=main_closure,
            base_pointer=0
        )

        self.frames: list[Frame] = [main_frame]

        

    def with_globals_store(self, s: list[Object | None]):
        self.globals = s

    @property
    def last_popped_elem(self) -> Object | None:
        # return self.stack[self.sp]
        return self._last_popped

    @property
    def current_frame(self) -> Frame:
        return self.frames[- 1]

    def push_frame(self, f: Frame):
        self.frames.append(f)

    def pop_frame(self):
        return self.frames.pop()

    def push(self, o: Object):
        # if self.sp >= STACK_SIZE:
        if len(self.stack) >= STACK_SIZE:
            raise StackOverflowError()

        # self.stack[self.sp] = o
        # self.sp += 1
        self._last_popped = None
        self.stack.append(o)

    def pop(self) -> Object:
        # if self.sp <= 0:
        if not self.stack:
            raise StackUnderflowError()

        # self.sp -= 1
        # obj = self.stack[self.sp]
        obj = self.stack.pop()

        # assert obj is not None

        self._last_popped = obj
        return obj

    def push_closure(self, const_index: int, num_free: int):
        constant = self.constants[const_index]

        if not isinstance(constant, CompiledFunction):
            raise NotFunction(constant)

        start_index = len(self.stack) - num_free
        free = self.stack[start_index:]
        del self.stack[start_index:]

        closure = Closure(fn=constant, free=free)
        self.push(closure)

    def run(self):
        """
        Raises:
            StackOverflowError: if the stack overflows
            StackUnderflowError: if the stack underflows
            UnsupportedBinaryTypeError
            UnknownIntOperatorError
        """

        # while ip < len(self.instructions):
        while self.current_frame.pointer_is_valid:
            # self.current_frame.ip += 1
            self.current_frame.advance()
            ip = self.current_frame.ip
            op = self.current_frame.read_op(ip)

            match op:
                case OpCode.CONSTANT:
                    const_idx = self.current_frame.read_uint16(ip + 1)
                    self.current_frame.advance(2)
                    # const_idx = read_uint16(self.instructions, ip + 1)
                    # ip += 2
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
                    # pos = read_uint16(self.instructions, ip + 1)
                    # ip += 2 # before consequence
                    pos = self.current_frame.read_uint16(ip + 1)
                    self.current_frame.advance(2)

                    condition = self.pop() # dondition could be Object Null.
                    if not is_truthy(condition):
                        # ip = pos - 1 # before alternative
                        self.current_frame.ip = pos - 1

                case OpCode.JUMP:
                    # offset to jump to.
                    # pos = read_uint16(self.instructions, ip + 1)
                    # ip = pos - 1 # move one step back so that ip += 1 could move properly to target instruction.

                    pos = self.current_frame.read_uint16(ip + 1) # index in current instructions.
                    self.current_frame.move_to(pos - 1)

                case OpCode.NULL:
                    self.push(NULL)

                

                case OpCode.ARRAY:
                    # num_elements = read_uint16(self.instructions, ip + 1)
                    # ip += 2
                    num_elements = self.current_frame.read_uint16(ip + 1)
                    
                    self.current_frame.advance(2)

                    sp = len(self.stack)
                    arr = self.build_array(sp - num_elements, sp)
                    # self.sp -= num_elements

                    self.push(arr)

                case OpCode.HASH:
                    # num_elements = read_uint16(self.instructions, ip + 1)
                    # ip += 2
                    num_elements = self.current_frame.read_uint16(ip + 1)
                    self.current_frame.advance(2)

                    sp = len(self.stack)
                    hash_obj = self.build_hash(sp - num_elements, sp)
                    # self.sp -= num_elements
                    self.push(hash_obj)

                case OpCode.INDEX:
                    index = self.pop()
                    left = self.pop()

                    self.execute_index_expression(left, index)

                case OpCode.CALL:
                    num_args = self.current_frame.read_uint8(ip+1)
                    self.current_frame.advance()
                    # Create a new instruction frame for a function.
                    # 'myFn()' workflow:
                    # function name -> GET_GLOBAL -> push compiled function on stack;
                    # function call -> push new frame containing stack's last element (the function instructions)
                    # next loop excute instruction of the new frame (the function body).
                    # fn = self.stack[-1]
                    # self.call_function(num_args)
                    self.execute_call(num_args)

                case OpCode.RETURN_VALUE:
                    return_value = self.pop()

                    frame = self.pop_frame()
                    del self.stack[frame.base_pointer:]
                    self.pop() # CompiledFunction

                    self.push(return_value)

                case OpCode.RETURN:
                    frame = self.pop_frame()
                    del self.stack[frame.base_pointer:]
                    self.pop() # compiled function

                    self.push(NULL)

                case OpCode.SET_GLOBAL:
                    # the let statement.
                    # global_index = read_uint16(self.instructions, ip + 1) # identifier's index.
                    # ip += 2
                    global_index = self.current_frame.read_uint16(ip + 1)
                    self.current_frame.advance(2)
                    # Maps identifier name (as int) to its value.
                    # Save constant to global symbol store.
                    self.globals[global_index] = self.pop()

                case OpCode.GET_GLOBAL:
                    # handle the identifier node.
                    # global_index = read_uint16(self.instructions, ip + 1) # identifier's index.
                    # ip += 2
                    global_index = self.current_frame.read_uint16(ip + 1)
                    self.current_frame.advance(2)

                    # Maps identifier name (as int) to its value.
                    val = self.globals[global_index]
                    assert val is not None # compiler ensured this won't be none.
                    # Push constant on stack so that next operator could operate on it.
                    self.push(val)

                case OpCode.SET_LOCAL:
                    # let name = ...
                    # Inside a function frame now.
                    # After OpCode.CALL executed.
                    # The expression part of let is already on stack.
                    local_index = self.current_frame.read_uint8(ip + 1)
                    self.current_frame.advance()

                    frame = self.current_frame
                    self.stack[frame.base_pointer + local_index] = self.pop()

                case OpCode.GET_LOCAL:
                    local_index = self.current_frame.read_uint8(ip + 1)
                    self.current_frame.advance()

                    frame = self.current_frame
                    self.push(self.stack[frame.base_pointer + local_index])

                case OpCode.GET_BUILTIN:
                    built_index = self.current_frame.read_uint8(ip + 1)
                    self.current_frame.advance()

                    definition = BUILTINS[built_index]

                    self.push(definition.builtin)

                case OpCode.CLOSURE:
                    const_index = self.current_frame.read_uint16(ip + 1)
                    num_free = self.current_frame.read_uint8(ip + 3)
                    self.current_frame.advance(3)

                    self.push_closure(const_index, num_free)

                case OpCode.GET_FREE:
                    free_index = self.current_frame.read_uint8(ip+1)
                    self.current_frame.advance()
                    current_closure = self.current_frame.cl
                    self.push(current_closure.free[free_index])

                case OpCode.CURRENT_CLOSURE:
                    current_closure = self.current_frame.cl
                    self.push(current_closure)

    def execute_call(self, num_args: int):
        # The stack is:
        # [Fn, Arg1, Arg2, Arg3, ]
        sp = len(self.stack)
        callee = self.stack[sp - 1 - num_args]

        match callee:
            # case CompiledFunction():
            #     self.call_function(callee, num_args)
            case Closure():
                self.call_closure(callee, num_args)
            case BuiltInFn():
                self.call_builtin(callee, num_args)
            case _:
                raise NoneFuncError()

    def call_closure(self, cl: Closure, num_args: int):
        if num_args != cl.fn.num_parameters:
            raise ArgNumMismatchError(cl.fn.num_parameters, num_args)

        sp = len(self.stack)
        
        frame = Frame(cl=cl, base_pointer=sp - num_args)
        self.push_frame(frame)
        self.stack.extend([NULL] * cl.fn.num_locals)

    def call_builtin(self, fn: BuiltInFn, num_args: int):
        sp = len(self.stack)
        args = self.stack[sp - num_args : sp]

        result = fn(*args)
        del self.stack[sp - num_args : sp]

        self.push(result)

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
        if start_idx < 0 or end_idx > len(self.stack) or start_idx > end_idx:
            raise StackOverflowError()
        
        hashed_pairs: dict[HashKey, HashPair] = {}

        elements = self.stack[start_idx:end_idx]

        for key, value in zip(elements[::2], elements[1::2]):

        # for i in range(start_idx, end_idx, 2):
        #     key = self.stack[i]
        #     value = self.stack[i + 1]

            pair = HashPair(key=key, value=value)

            if not isinstance(key, Hashable):
                raise UnusableHashKeyError(key.type())

            hashed_pairs[key.hash_key()] = pair

        del self.stack[start_idx:end_idx]
        return Hash(pairs=hashed_pairs)

    def build_array(self, start_idx: int, end_idx: int) -> Object:
        # elements = [
        #     self.stack[i]
        #     for i in range(start_idx, end_idx)
        # ]

        # # elements = cast(list[Object], elements)

        # return Array(elements=elements)
        if start_idx < 0 or end_idx > len(self.stack) or start_idx > end_idx:
            raise StackOverflowError()

        elements = self.stack[start_idx:end_idx]
        del self.stack[start_idx:end_idx]
        return Array(elements=list(elements))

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