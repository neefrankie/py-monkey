from dataclasses import dataclass

from monkey.ast import (
    Node,
    Program,
    ExpressionStatement,
    BlockStatement,
    LetStatement,
    ReturnStatement,
    InfixExpression,
    PrefixExpression,
    IfExpression,
    Identifier,
    IntegerLiteral,
    BooleanLiteral,
    StringLiteral,
    ArrayLiteral,
    HashLiteral,
    IndexExpression,
    FunctionLiteral,
    CallExpression,
)
from monkey.object import (
    Object,
    Integer,
    String,
    CompiledFunction,
    BUILTINS,
)
from monkey.code import (
    Instructions,
    OpCode,
    make,
)

from .symbol_table import (
    SymbolTable,
    SymbolScope,
    Symbol,
)
from .error import (
    UnknownOperatorError,
    UndefinedVariableError,
)
from .scope import CompilationScope

@dataclass(slots=True)
class Bytecode:
    instructions: Instructions
    constants: list[Object]


class Compiler:

    def __init__(self):

        # instructions: bytearray = field(default_factory=bytearray) 
        self.constants: list[Object] = []
        self.symbol_table: SymbolTable = SymbolTable()

        for i, (name, _) in enumerate(BUILTINS):
            self.symbol_table.define_builtin(i, name)

        # previous_instruction: EmittedInstruction | None = None
        # last_instruction: EmittedInstruction | None = None

        main_scope = CompilationScope()

        self.scopes: list[CompilationScope] = [main_scope]
        self.scope_index: int = 0

    def with_state(self, s: SymbolTable, constants: list[Object]):
        self.constants = constants
        self.symbol_table = s

    @property
    def current_scope(self) -> CompilationScope:
        return self.scopes[self.scope_index]

    @property
    def current_instructions(self) -> bytearray:
        return self.current_scope.instructions

    def last_instruction_is(self, op: OpCode) -> bool:
        if len(self.current_instructions) == 0:
            return False

        return self.current_scope.last_instruction_is(op)

    def replace_last_pop_with_return(self):
        last_ins = self.current_scope.last_instruction
        if last_ins is None:
            return
        last_pos = last_ins.pos

        self.replace_instruction(last_pos, make(OpCode.RETURN_VALUE))

        self.current_scope.replace_last_op(OpCode.RETURN_VALUE)

    def remove_last_pop(self):
        self.current_scope.remove_last_pop()

    def replace_instruction(self, pos: int, new_instruction: bytes):
        self.current_scope.replace_instruction(pos, new_instruction)

    def change_operand(self, op_pos: int, operand: int):
        self.current_scope.change_operand(op_pos, operand)

    def enter_scope(self):
        scope = CompilationScope()
        self.scopes.append(scope)
        self.scope_index += 1

        self.symbol_table = SymbolTable.new_enclosed(self.symbol_table)

    def leave_scope(self):
        instructions = self.current_instructions
        self.scopes.pop()
        self.scope_index -= 1

        if self.symbol_table.outer is not None:
            self.symbol_table = self.symbol_table.outer

        return Instructions(instructions)

    def load_symbol(self, s: Symbol):
        match s.scope:
            case SymbolScope.GLOBAL:
                self.emit(OpCode.GET_GLOBAL, s.index)
            case SymbolScope.LOCAL:
                self.emit(OpCode.GET_LOCAL, s.index)
            case SymbolScope.BUILTIN:
                self.emit(OpCode.GET_BUILTIN, s.index)
            case SymbolScope.FREE:
                self.emit(OpCode.GET_FREE, s.index)
            case SymbolScope.FUNCTION:
                self.emit(OpCode.CURRENT_CLOSURE)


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

            case LetStatement(
                name=name,
                value=value
            ):
                assert value is not None

                # Swap name to an integer
                symbol = self.symbol_table.define(name.value) # support recursive.
                
                self.compile(value)
                
                if symbol.scope == SymbolScope.GLOBAL:
                    self.emit(OpCode.SET_GLOBAL, symbol.index)
                else:
                    self.emit(OpCode.SET_LOCAL, symbol.index)

            case Identifier(value=value):
                symbol = self.symbol_table.resolve(value)
                if symbol is None:
                    raise UndefinedVariableError(value)
                
                self.load_symbol(symbol)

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
                if self.last_instruction_is(OpCode.POP):
                    self.remove_last_pop()

                jump_pos = self.emit(OpCode.JUMP, 9999)

                after_consequence_pos = len(self.current_instructions)
                self.change_operand(jump_not_truthy_pos, after_consequence_pos)

                if alternative is None:
                    self.emit(OpCode.NULL)
                else:
                    self.compile(alternative)

                    if self.last_instruction_is(OpCode.POP):
                        self.remove_last_pop()

                after_alternative_pos = len(self.current_instructions)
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

            case StringLiteral(value=value):
                s = String(value=value)
                self.emit(
                    OpCode.CONSTANT,
                    self.add_constant(s)
                )

            case ArrayLiteral(elements=elements):
                for el in elements:
                    self.compile(el)
                    
                self.emit(
                    OpCode.ARRAY,
                    len(elements)
                )

            case HashLiteral(pairs=pairs):
                for k, v in pairs:
                    self.compile(k)
                    self.compile(v)

                self.emit(
                    OpCode.HASH,
                    len(pairs) * 2
                )

            case IndexExpression(left=left, index=index):
                self.compile(left)
                self.compile(index)
                self.emit(OpCode.INDEX)

            case FunctionLiteral(
                parameters=parameters,
                body=body,
                name=name,
            ):
                self.enter_scope()

                if name:
                    self.symbol_table.define_function_name(name)

                for p in parameters:
                    self.symbol_table.define(p.value)

                self.compile(body)
                # after this step, free variables are determined.

                if self.last_instruction_is(OpCode.POP):
                    self.replace_last_pop_with_return()

                if not self.last_instruction_is(OpCode.RETURN_VALUE):
                    self.emit(OpCode.RETURN)

                free_symbols = self.symbol_table.free_symbols

                num_locals = self.symbol_table.num_definitions

                instructions = self.leave_scope()

                for s in free_symbols:
                    self.load_symbol(s)

                compile_fn = CompiledFunction(
                    instructions=instructions,
                    num_locals=num_locals,
                    num_parameters=len(parameters)
                )
                fn_index = self.add_constant(compile_fn)
                self.emit(
                    OpCode.CLOSURE,
                    fn_index,
                    len(free_symbols)
                )

            case ReturnStatement(return_value=value):
                if value is not None:
                    self.compile(value)
                    self.emit(OpCode.RETURN_VALUE)

            case CallExpression(
                function=function,
                arguments=arguments
            ):
                self.compile(function)
                
                for a in arguments:
                    self.compile(a)

                self.emit(OpCode.CALL, len(arguments))



    def bytecode(self) -> Bytecode:
        return Bytecode(
            Instructions(self.current_instructions),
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
        pos_new_instruction = len(self.current_instructions)
        self.current_instructions.extend(ins)
        return pos_new_instruction

    def set_last_instruction(self, op: OpCode, pos: int):
        self.current_scope.set_last_instruction(op, pos)

    