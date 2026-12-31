from typing import NamedTuple
import unittest


from monkey.parser import (
    parse,
)
from monkey.object import (
    Object,
    Integer,
    String,
    CompiledFunction,
)
from monkey.code import (
    make,
    OpCode,
    Instructions,
)
from monkey.compiler import (
    Bytecode,
    Compiler,
)

class TestCase(NamedTuple):
    source: str
    bytecode: Bytecode

class TestCompiler(unittest.TestCase):

    def test_integer_arithmetic(self):
        cases = [
            TestCase(
                "1 + 2",
                Bytecode(
                    instructions=Instructions(
                        # Index,
                        make(OpCode.CONSTANT, 0) # 3 bytes
                        + make(OpCode.CONSTANT, 1) # 3 bytes
                        + make(OpCode.ADD)
                        + make(OpCode.POP),
                    ),
                    constants=[
                        Integer(1),
                        Integer(2)
                    ]
                )
            ),
            TestCase(
                "1; 2",
                Bytecode(
                    instructions=Instructions(
                        make(OpCode.CONSTANT, 0)
                        + make(OpCode.POP)
                        + make(OpCode.CONSTANT, 1)
                        + make(OpCode.POP),
                    ),
                    constants=[
                        Integer(1),
                        Integer(2)
                    ]
                ),
            ),
            TestCase(
                "1 - 2",
                Bytecode(
                    instructions=Instructions(
                        make(OpCode.CONSTANT, 0)
                        + make(OpCode.CONSTANT, 1)
                        + make(OpCode.SUB)
                        + make(OpCode.POP),
                    ),
                    constants=[
                        Integer(1),
                        Integer(2)
                    ]
                ),
            ),
            TestCase(
                "1 * 2",
                Bytecode(
                    instructions=Instructions(
                        make(OpCode.CONSTANT, 0)
                        + make(OpCode.CONSTANT, 1)
                        + make(OpCode.MUL)
                        + make(OpCode.POP),
                    ),
                    constants=[
                        Integer(1),
                        Integer(2)
                    ]
                ),
            ),
            TestCase(
                "1 / 2",
                Bytecode(
                    instructions=Instructions(
                        make(OpCode.CONSTANT, 0)
                        + make(OpCode.CONSTANT, 1)
                        + make(OpCode.DIV)
                        + make(OpCode.POP),
                    ),
                    constants=[
                        Integer(1),
                        Integer(2)
                    ]
                ),
            ),
            TestCase(
                "-1",
                Bytecode(
                    instructions=Instructions(
                        make(OpCode.CONSTANT, 0)
                        + make(OpCode.MINUS)
                        + make(OpCode.POP),
                    ),
                    constants=[
                        Integer(1)
                    ]
                ),
            ),


            
        ]

        self.run_compiler_tests(cases)

    def test_boolean_expressions(self):
        cases = [
            TestCase(
                "true",
                Bytecode(
                    instructions=Instructions(
                        make(OpCode.TRUE)
                        + make(OpCode.POP),
                    ),
                    constants=[]
                ),
            ),
            TestCase(
                "false",
                Bytecode(
                    instructions=Instructions(
                        make(OpCode.FALSE)
                        + make(OpCode.POP),
                    ),
                    constants=[]
                ),
            ),
            TestCase(
                "1 > 2",
                Bytecode(
                    instructions=Instructions(
                        make(OpCode.CONSTANT, 0)
                        + make(OpCode.CONSTANT, 1)
                        + make(OpCode.GREATER_THAN)
                        + make(OpCode.POP),
                    ),
                    constants=[
                        Integer(1),
                        Integer(2),
                    ]
                ),
            ),
            TestCase(
                "1 < 2",
                Bytecode(
                    instructions=Instructions(
                        make(OpCode.CONSTANT, 0)
                        + make(OpCode.CONSTANT, 1)
                        + make(OpCode.GREATER_THAN)
                        + make(OpCode.POP),
                    ),
                    constants=[
                        Integer(2),
                        Integer(1),
                    ]
                ),
            ),
            TestCase(
                "1 == 2",
                Bytecode(
                    instructions=Instructions(
                        make(OpCode.CONSTANT, 0)
                        + make(OpCode.CONSTANT, 1)
                        + make(OpCode.EQUAL)
                        + make(OpCode.POP),
                    ),
                    constants=[
                        Integer(1),
                        Integer(2),
                    ]
                ),
            ),
            TestCase(
                "1 != 2",
                Bytecode(
                    instructions=Instructions(
                        make(OpCode.CONSTANT, 0)
                        + make(OpCode.CONSTANT, 1)
                        + make(OpCode.NOT_EQUAL)
                        + make(OpCode.POP),
                    ),
                    constants=[
                        Integer(1),
                        Integer(2),
                    ]
                ),
            ),
            TestCase(
                "true == false",
                Bytecode(
                    instructions=Instructions(
                        make(OpCode.TRUE)
                        + make(OpCode.FALSE)
                        + make(OpCode.EQUAL)
                        + make(OpCode.POP),
                    ),
                    constants=[]
                ),
            ),
            TestCase(
                "true != false",
                Bytecode(
                    instructions=Instructions(
                        make(OpCode.TRUE)
                        + make(OpCode.FALSE)
                        + make(OpCode.NOT_EQUAL)
                        + make(OpCode.POP),
                    ),
                    constants=[]
                ),
            ),
            TestCase(
                "!true",
                Bytecode(
                    instructions=Instructions(
                        make(OpCode.TRUE)
                        + make(OpCode.BANG)
                        + make(OpCode.POP),
                    ),
                    constants=[]
                ),
            ),
        ]

        self.run_compiler_tests(cases)

    def test_conditionals(self):
        cases = [
            TestCase(
                "if (true) { 10 }; 3333;",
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
                Bytecode(
                    instructions=Instructions(
                        # 0000
                        make(OpCode.TRUE)
                        # 0001
                        + make(OpCode.JUMP_NOT_TRUTHY, 10)
                        # 0004
                        + make(OpCode.CONSTANT, 0)
                        # 0007
                        + make(OpCode.JUMP, 11)
                        # 0010
                        + make(OpCode.NULL)
                        # 0011
                        + make(OpCode.POP)
                        # 00012
                        + make(OpCode.CONSTANT, 1)
                        # 00115
                        + make(OpCode.POP)
                    ),
                    constants=[
                        Integer(10),
                        Integer(3333)
                    ]
                )
            ),
            (
                "if (true) { 10 } else { 20 }; 3333;",
                Bytecode(
                    instructions=Instructions(
                        # 0000
                        make(OpCode.TRUE)
                        # 0001
                        + make(OpCode.JUMP_NOT_TRUTHY, 10)
                        # 0004
                        + make(OpCode.CONSTANT, 0)
                        # 0007
                        + make(OpCode.JUMP, 13)
                        # 0010
                        + make(OpCode.CONSTANT, 1)
                        # 0013
                        + make(OpCode.POP)
                        # 0014
                        + make(OpCode.CONSTANT, 2)
                        # 0017
                        + make(OpCode.POP)
                    ),
                    constants=[
                        Integer(10),
                        Integer(20),
                        Integer(3333)
                    ]
                )
            )
        ]

        self.run_compiler_tests(cases)

    def test_global_let_statements(self):
        cases = [
            TestCase(
                """\
let one=1;
let two=2;
""",
                Bytecode(
                    instructions=Instructions(
                        make(OpCode.CONSTANT, 0)
                        + make(OpCode.SET_GLOBAL, 0)
                        + make(OpCode.CONSTANT, 1)
                        + make(OpCode.SET_GLOBAL, 1)
                    ),
                    constants=[
                        Integer(1),
                        Integer(2)
                    ]
                )
            ),
            TestCase(
                """\
let one=1;
one;
""",
                Bytecode(
                    instructions=Instructions(
                        make(OpCode.CONSTANT, 0)
                        + make(OpCode.SET_GLOBAL, 0) # one's index in globals
                        + make(OpCode.GET_GLOBAL, 0)
                        + make(OpCode.POP)
                    ),
                    constants=[
                        Integer(1),
                    ]
                )
            ),
            TestCase(
                """\
let one=1;
let two=one;
two;
""",
                Bytecode(
                    instructions=Instructions(
                        make(OpCode.CONSTANT, 0)
                        + make(OpCode.SET_GLOBAL, 0)
                        + make(OpCode.GET_GLOBAL, 0)
                        + make(OpCode.SET_GLOBAL, 1)
                        + make(OpCode.GET_GLOBAL, 1)
                        + make(OpCode.POP)
                    ),
                    constants=[
                        Integer(1),
                    ]
                )
            )
        ]

        self.run_compiler_tests(cases)

    def test_string_expressions(self) -> None:
        cases = [
            TestCase(
                '"monkey"',
                Bytecode(
                    instructions=Instructions(
                        make(OpCode.CONSTANT, 0)
                        + make(OpCode.POP),
                    ),
                    constants=[
                        String("monkey")
                    ]
                )
            ),
            TestCase(
                '"mon" + "key"',
                Bytecode(
                    instructions=Instructions(
                        make(OpCode.CONSTANT, 0)
                        + make(OpCode.CONSTANT, 1)
                        + make(OpCode.ADD)
                        + make(OpCode.POP),
                    ),
                    constants=[
                        String("mon"),
                        String("key")
                    ]
                )
            ),
        ]

        self.run_compiler_tests(cases)

    def test_array_literals(self):
        cases = [
            TestCase(
                "[]",
                Bytecode(
                    instructions=Instructions(
                        make(OpCode.ARRAY, 0)
                        + make(OpCode.POP)
                    ),
                    constants=[]
                )
            ),
            TestCase(
                "[1, 2, 3]",
                Bytecode(
                    instructions=Instructions(
                        make(OpCode.CONSTANT, 0)
                        + make(OpCode.CONSTANT, 1)
                        + make(OpCode.CONSTANT, 2)
                        + make(OpCode.ARRAY, 3)
                        + make(OpCode.POP)
                    ),
                    constants=[
                        Integer(1),
                        Integer(2),
                        Integer(3)
                    ]
                )
            ),
            TestCase(
                "[1 + 2, 3 - 4, 5 * 6]",
                Bytecode(
                    instructions=Instructions(
                        make(OpCode.CONSTANT, 0)
                        + make(OpCode.CONSTANT, 1)
                        + make(OpCode.ADD)
                        + make(OpCode.CONSTANT, 2)
                        + make(OpCode.CONSTANT, 3)
                        + make(OpCode.SUB)
                        + make(OpCode.CONSTANT, 4)
                        + make(OpCode.CONSTANT, 5)
                        + make(OpCode.MUL)
                        + make(OpCode.ARRAY, 3)
                        + make(OpCode.POP)
                    ),
                    constants=[
                        Integer(1),
                        Integer(2),
                        Integer(3),
                        Integer(4),
                        Integer(5),
                        Integer(6),
                    ]
                )
            ),
        ]

    def test_hash_literals(self):
        cases = [
            TestCase(
                "{}",
                Bytecode(
                    instructions=Instructions(
                        make(OpCode.HASH, 0)
                        + make(OpCode.POP)
                    ),
                    constants=[]
                )
            ),
            TestCase(
                "{1: 2, 3: 4, 5: 6}",
                Bytecode(
                    instructions=Instructions(
                        make(OpCode.CONSTANT, 0)
                        + make(OpCode.CONSTANT, 1)
                        + make(OpCode.CONSTANT, 2)
                        + make(OpCode.CONSTANT, 3)
                        + make(OpCode.CONSTANT, 4)
                        + make(OpCode.CONSTANT, 5)
                        + make(OpCode.HASH, 6)
                        + make(OpCode.POP)
                    ),
                    constants=[
                        Integer(1),
                        Integer(2),
                        Integer(3),
                        Integer(4),
                        Integer(5),
                        Integer(6)
                    ]
                )
            ),
            TestCase(
                "{1: 2 + 3, 4: 5 * 6}",
                Bytecode(
                    instructions=Instructions(
                        make(OpCode.CONSTANT, 0)
                        + make(OpCode.CONSTANT, 1)
                        + make(OpCode.CONSTANT, 2)
                        + make(OpCode.ADD)
                        + make(OpCode.CONSTANT, 3)
                        + make(OpCode.CONSTANT, 4)
                        + make(OpCode.CONSTANT, 5)
                        + make(OpCode.MUL)
                        + make(OpCode.HASH, 4)
                        + make(OpCode.POP)
                    ),
                    constants=[
                        Integer(1),
                        Integer(2),
                        Integer(3),
                        Integer(4),
                        Integer(5),
                        Integer(6)
                    ]
                )
            )
        ]

        self.run_compiler_tests(cases)

    def test_index_expressions(self):
        cases = [
            TestCase(
                "[1, 2, 3][1 + 1]",
                Bytecode(
                    instructions=Instructions(
                        make(OpCode.CONSTANT, 0)
                        + make(OpCode.CONSTANT, 1)
                        + make(OpCode.CONSTANT, 2)
                        + make(OpCode.ARRAY, 3)
                        + make(OpCode.CONSTANT, 3)
                        + make(OpCode.CONSTANT, 4)
                        + make(OpCode.ADD)
                        + make(OpCode.INDEX)
                        + make(OpCode.POP)
                    ),
                    constants=[
                        Integer(1),
                        Integer(2),
                        Integer(3),
                        Integer(1),
                        Integer(1),
                    ]
                )
            ),
            TestCase(
                "{1: 2}[2 - 1]",
                Bytecode(
                    instructions=Instructions(
                        make(OpCode.CONSTANT, 0)
                        + make(OpCode.CONSTANT, 1)
                        + make(OpCode.HASH, 2)
                        + make(OpCode.CONSTANT, 2)
                        + make(OpCode.CONSTANT, 3)
                        + make(OpCode.SUB)
                        + make(OpCode.INDEX)
                        + make(OpCode.POP)
                    ),
                    constants=[
                        Integer(1),
                        Integer(2),
                        Integer(2),
                        Integer(1),
                    ]
                )
            )
        ]

        self.run_compiler_tests(cases)

    def test_compiler_scopes(self):
        compiler = Compiler()
        self.assertEqual(
            compiler.scope_index,
            0,
            f"scope_index wrong. got={compiler.scope_index}, want=0"
        )
        global_symbol_table = compiler.symbol_table

        compiler.emit(OpCode.MUL)

        compiler.enter_scope()

        self.assertEqual(
            compiler.scope_index,
            1,
            f"scope_index wrong. got={compiler.scope_index}, want=1"
        )

        compiler.emit(OpCode.SUB)

        self.assertEqual(
            len(compiler.scopes[compiler.scope_index].instructions),
            1,
            f"instructions length wrong. got={len(compiler.scopes[compiler.scope_index].instructions)}"
        )

        last = compiler.scopes[compiler.scope_index].last_instruction

        assert last is not None

        self.assertEqual(
            last.op_code,
            OpCode.SUB,
            f"last_instruction.op_code wrong. got={last.op_code.name}, want={OpCode.SUB.name}"
        )

        self.assertEqual(
            compiler.symbol_table.outer,
            global_symbol_table,
            f"lastInstruction.OpCode wrong. got={last.op_code.name}, want={OpCode.SUB.name}"
        )

        compiler.leave_scope()

        self.assertEqual(
            compiler.scope_index,
            0,
            f"scope_index wrong. got={compiler.scope_index}, want=0"
        )

        self.assertEqual(
            compiler.symbol_table,
            global_symbol_table,
            f"compiler did not restore global symbol table"
        )

        self.assertIsNone(
            compiler.symbol_table.outer,
            f"compiler modified global symbol table incorrectly"
        )

        compiler.emit(OpCode.ADD)

        self.assertEqual(
            len(compiler.scopes[compiler.scope_index].instructions),
            2,
            f"instructions length wrong. got={len(compiler.scopes[compiler.scope_index].instructions)}"
        )

        last = compiler.scopes[compiler.scope_index].last_instruction

        assert last is not None

        self.assertEqual(
            last.op_code,
            OpCode.ADD,
            f"last_instruction.op_code wrong. got={last.op_code.name}, want={OpCode.ADD.name}"
        )

        previous = compiler.scopes[compiler.scope_index].previous_instruction

        assert previous is not None
        self.assertEqual(
            previous.op_code,
            OpCode.MUL,
            f"previous_instruction.op_code wrong. got={previous.op_code.name}, want={OpCode.MUL.name}"
        ) 


    def test_functions(self):
        cases = [
            TestCase(
                "fn() { return 5 + 10 }",
                Bytecode(
                    instructions=Instructions(
                        make(OpCode.CLOSURE, 2, 0)
                        + make(OpCode.POP)
                    ),
                    constants=[
                        Integer(5),
                        Integer(10),
                        CompiledFunction(
                            instructions=Instructions(
                                make(OpCode.CONSTANT, 0)
                                + make(OpCode.CONSTANT, 1)
                                + make(OpCode.ADD)
                                + make(OpCode.RETURN_VALUE)
                            ),
                            num_locals=0
                        )
                    ]
                )
            ),
            TestCase(
                "fn() { 5 + 10 }",
                Bytecode(
                    instructions=Instructions(
                        make(OpCode.CLOSURE, 2, 0)
                        + make(OpCode.POP)
                    ),
                    constants=[
                        Integer(5),
                        Integer(10),
                        CompiledFunction(
                            instructions=Instructions(
                                make(OpCode.CONSTANT, 0)
                                + make(OpCode.CONSTANT, 1)
                                + make(OpCode.ADD)
                                + make(OpCode.RETURN_VALUE)
                            ),
                            num_locals=0
                        )
                    ]
                )
            ),
            TestCase(
                "fn() { 1; 2 }",
                Bytecode(
                    instructions=Instructions(
                        make(OpCode.CLOSURE, 2, 0)
                        + make(OpCode.POP)
                    ),
                    constants=[
                        Integer(1),
                        Integer(2),
                        CompiledFunction(
                            instructions=Instructions(
                                make(OpCode.CONSTANT, 0)
                                + make(OpCode.POP)
                                + make(OpCode.CONSTANT, 1)
                                + make(OpCode.RETURN_VALUE)
                            ),
                            num_locals=0
                        ),
                    ]
                )
            )
        ]

        self.run_compiler_tests(cases)

    def test_function_without_return_value(self):
        cases = [
            TestCase(
                "fn() { }",
                Bytecode(
                    instructions=Instructions(
                        make(OpCode.CLOSURE, 0, 0)
                        + make(OpCode.POP)
                    ),
                    constants=[
                        CompiledFunction(
                            instructions=Instructions(
                                make(OpCode.RETURN)
                            ),
                            num_locals=0
                        )
                    ]
                )
            ),
        ]

        self.run_compiler_tests(cases)

    def test_function_calls(self):
        cases = [
            TestCase(
                "fn() { 24 }();",
                Bytecode(
                    instructions=Instructions(
                        make(OpCode.CLOSURE, 1, 0) # compiled function
                        + make(OpCode.CALL, 0)
                        + make(OpCode.POP)
                    ),
                    constants=[
                        Integer(24),
                        CompiledFunction(Instructions(
                            make(OpCode.CONSTANT, 0) # 24
                            + make(OpCode.RETURN_VALUE)
                        ), 0)
                    ],
                )
            ),
            TestCase(
                """
let noArg = fn() { 24 };
noArg();
""",
                Bytecode(
                    instructions=Instructions(
                        make(OpCode.CLOSURE, 1, 0) # compiled function
                        + make(OpCode.SET_GLOBAL, 0) # let
                        + make(OpCode.GET_GLOBAL, 0) # identifier
                        + make(OpCode.CALL, 0) # ()
                        + make(OpCode.POP)
                    ),
                    constants=[
                        Integer(24),
                        CompiledFunction(Instructions(
                            make(OpCode.CONSTANT, 0) # 24
                            + make(OpCode.RETURN_VALUE)
                        ), 0)
                    ],
                )
            ),
            TestCase(
                """
let oneArg = fn(a) { a };
oneArg(24);
""",
                Bytecode(
                    instructions=Instructions(
                        make(OpCode.CLOSURE, 0, 0) # compiled function
                        + make(OpCode.SET_GLOBAL, 0) # let
                        + make(OpCode.GET_GLOBAL, 0) # identifier
                        + make(OpCode.CONSTANT, 1)
                        + make(OpCode.CALL, 1) # ()
                        + make(OpCode.POP)
                    ),
                    constants=[
                        CompiledFunction(Instructions(
                            make(OpCode.GET_LOCAL, 0) # 24
                            + make(OpCode.RETURN_VALUE)
                        )),
                        Integer(24),
                    ],
                )
            ),
            TestCase(
                """
let manyArg = fn(a, b, c) { a; b; c };
manyArg(24, 25, 26);
""",
                Bytecode(
                    instructions=Instructions(
                        make(OpCode.CLOSURE, 0, 0) # compiled function
                        + make(OpCode.SET_GLOBAL, 0) # let
                        + make(OpCode.GET_GLOBAL, 0) # identifier
                        + make(OpCode.CONSTANT, 1)
                        + make(OpCode.CONSTANT, 2)
                        + make(OpCode.CONSTANT, 3)
                        + make(OpCode.CALL, 3) # (), 3 args
                        + make(OpCode.POP)
                    ),
                    constants=[
                        CompiledFunction(Instructions(
                            make(OpCode.GET_LOCAL, 0)
                            + make(OpCode.POP)
                            + make(OpCode.GET_LOCAL, 1)
                            + make(OpCode.POP)
                            + make(OpCode.GET_LOCAL, 2)
                            + make(OpCode.RETURN_VALUE)
                        ), 0),
                        Integer(24),
                        Integer(25),
                        Integer(26),
                    ],
                )
            )
        ]

        self.run_compiler_tests(cases)

    def test_let_statement_scopes(self):
        cases = [
            TestCase(
                """
let num = 55;
fn() { num }
""",
                Bytecode(
                    instructions=Instructions(
                        make(OpCode.CONSTANT, 0)
                        + make(OpCode.SET_GLOBAL, 0)
                        + make(OpCode.CLOSURE, 1, 0)
                        + make(OpCode.POP)
                    ),
                    constants=[
                        Integer(55),
                        CompiledFunction(Instructions(
                            make(OpCode.GET_GLOBAL, 0)
                            + make(OpCode.RETURN_VALUE)
                        ), 0)
                    ]
                )
            ),
            TestCase(
                """
fn() {
    let num = 55;
    num
}
""",
                Bytecode(
                    instructions=Instructions(
                        make(OpCode.CLOSURE, 1, 0)
                        + make(OpCode.POP)
                    ),
                    constants=[
                        Integer(55),
                        CompiledFunction(Instructions(
                            make(OpCode.CONSTANT, 0) # 55. vm should push Integer(55) on stack.
                            + make(OpCode.SET_LOCAL, 0) # let num
                            + make(OpCode.GET_LOCAL, 0) # num
                            + make(OpCode.RETURN_VALUE) # function ends
                        ), 1)
                    ]
                )
            ),
            TestCase(
                """
fn() {
    let a = 55;
    let b = 77;
    a+b
}
""",
                Bytecode(
                    instructions=Instructions(
                        make(OpCode.CLOSURE, 2, 0)
                        + make(OpCode.POP)
                    ),
                    constants=[
                        Integer(55),
                        Integer(77),
                        CompiledFunction(Instructions(
                            make(OpCode.CONSTANT, 0)
                            + make(OpCode.SET_LOCAL, 0)
                            + make(OpCode.CONSTANT, 1)
                            + make(OpCode.SET_LOCAL, 1)
                            + make(OpCode.GET_LOCAL, 0)
                            + make(OpCode.GET_LOCAL, 1)
                            + make(OpCode.ADD)
                            + make(OpCode.RETURN_VALUE)
                        ), 2)
                    ]
                )
            )
        ]
        self.run_compiler_tests(cases)

    def test_builtins(self):
        cases = [
            TestCase(
                """
len([]);
push([], 1);
""",
                Bytecode(
                    instructions=Instructions(
                        make(OpCode.GET_BUILTIN, 0)
                        + make(OpCode.ARRAY, 0)
                        + make(OpCode.CALL, 1)
                        + make(OpCode.POP)
                        + make(OpCode.GET_BUILTIN, 5)
                        + make(OpCode.ARRAY, 0)
                        + make(OpCode.CONSTANT, 0)
                        + make(OpCode.CALL, 2)
                        + make(OpCode.POP)
                    ),
                    constants=[
                        Integer(1)
                    ]
                )
            ),
            TestCase(
                """
fn() { len([]) }
""",
                Bytecode(
                    instructions=Instructions(
                        make(OpCode.CLOSURE, 0, 0)
                        + make(OpCode.POP)
                    ),
                    constants=[
                        CompiledFunction(Instructions(
                            make(OpCode.GET_BUILTIN, 0)
                            + make(OpCode.ARRAY, 0)
                            + make(OpCode.CALL, 1)
                            + make(OpCode.RETURN_VALUE)
                        ))
                    ]
                )
            )
        ]

        self.run_compiler_tests(cases)

    def test_closures(self):
        cases = [
            TestCase(
                """
fn(a) {
    fn(b) {
        a + b
    }
}
""",
                Bytecode(
                    constants=[
                        CompiledFunction(Instructions(
                            make(OpCode.GET_FREE, 0)
                            + make(OpCode.GET_LOCAL, 0)
                            + make(OpCode.ADD)
                            + make(OpCode.RETURN_VALUE)
                        )),
                        CompiledFunction(Instructions(
                            make(OpCode.GET_LOCAL, 0)
                            + make(OpCode.CLOSURE, 0, 1)
                            + make(OpCode.RETURN_VALUE)
                        ))
                    ],
                    instructions=Instructions(
                        make(OpCode.CLOSURE, 1, 0)
                        + make(OpCode.POP)
                    )
                )
            ),
            TestCase(
                """
fn(a) {
    fn(b) {
        fn(c) {
            a + b + c
        }
    }
};
""",
                Bytecode(
                    constants=[
                        CompiledFunction(Instructions(
                            make(OpCode.GET_FREE, 0)
                            + make(OpCode.GET_FREE, 1)
                            + make(OpCode.ADD)
                            + make(OpCode.GET_LOCAL, 0)
                            + make(OpCode.ADD)
                            + make(OpCode.RETURN_VALUE)
                        )),
                        CompiledFunction(Instructions(
                            make(OpCode.GET_FREE, 0)
                            + make(OpCode.GET_LOCAL, 0)
                            + make(OpCode.CLOSURE, 0, 2)
                            + make(OpCode.RETURN_VALUE)
                        )),
                        CompiledFunction(Instructions(
                            make(OpCode.GET_LOCAL, 0)
                            + make(OpCode.CLOSURE, 1, 1)
                            + make(OpCode.RETURN_VALUE)
                        ))
                    ],
                    instructions=Instructions(
                        make(OpCode.CLOSURE, 2, 0)
                        + make(OpCode.POP)
                    )
                )
            ),
            TestCase(
                """
let global = 55;

fn() {
    let a = 66;

    fn() {
        let b = 77;

        fn() {
            let c = 88;

            global + a + b + c;
        }
    }
}
""",
                Bytecode(
                    constants=[
                        Integer(55),
                        Integer(66),
                        Integer(77),
                        Integer(88),
                        CompiledFunction(Instructions(
                            make(OpCode.CONSTANT, 3)
                            + make(OpCode.SET_LOCAL, 0)
                            + make(OpCode.GET_GLOBAL, 0)
                            + make(OpCode.GET_FREE, 0)
                            + make(OpCode.ADD)
                            + make(OpCode.GET_FREE, 1)
                            + make(OpCode.ADD)
                            + make(OpCode.GET_LOCAL, 0)
                            + make(OpCode.ADD)
                            + make(OpCode.RETURN_VALUE)
                        )),
                        CompiledFunction(Instructions(
                            make(OpCode.CONSTANT, 2)
                            + make(OpCode.SET_LOCAL, 0)
                            + make(OpCode.GET_FREE, 0)
                            + make(OpCode.GET_LOCAL, 0)
                            + make(OpCode.CLOSURE, 4, 2)
                            + make(OpCode.RETURN_VALUE)
                        )),
                        CompiledFunction(Instructions(
                            make(OpCode.CONSTANT, 1)
                            + make(OpCode.SET_LOCAL, 0)
                            + make(OpCode.GET_LOCAL, 0)
                            + make(OpCode.CLOSURE, 5, 1)
                            + make(OpCode.RETURN_VALUE)
                        ))
                    ],
                    instructions=Instructions(
                        make(OpCode.CONSTANT, 0)
                        + make(OpCode.SET_GLOBAL, 0)
                        + make(OpCode.CLOSURE, 6, 0)
                        + make(OpCode.POP)
                    )
                )
            )
        ]

        self.run_compiler_tests(cases)

    def test_recursive_functions(self):
        cases = [
            TestCase(
                """
let countDown = fn(x) { countDown(x - 1); };
countDown(1);
""",
                Bytecode(
                    constants=[
                        Integer(1),
                        CompiledFunction(Instructions(
                            make(OpCode.CURRENT_CLOSURE)
                            + make(OpCode.GET_LOCAL, 0)
                            + make(OpCode.CONSTANT, 0)
                            + make(OpCode.SUB)
                            + make(OpCode.CALL, 1)
                            + make(OpCode.RETURN_VALUE)
                        )),
                        Integer(1)
                    ],
                    instructions=Instructions(
                        make(OpCode.CLOSURE, 1, 0)
                        + make(OpCode.SET_GLOBAL, 0)
                        + make(OpCode.GET_GLOBAL, 0)
                        + make(OpCode.CONSTANT, 2)
                        + make(OpCode.CALL, 1)
                        + make(OpCode.POP)
                    )
                )
            ),
            TestCase(
                """
let wrapper = fn() {
    let countDown = fn(x) { countDown(x - 1); };
    countDown(1);
};
wrapper()
""",
                Bytecode(
                    constants=[
                        Integer(1),
                        CompiledFunction(Instructions(
                            make(OpCode.CURRENT_CLOSURE)
                            + make(OpCode.GET_LOCAL, 0)
                            + make(OpCode.CONSTANT, 0)
                            + make(OpCode.SUB)
                            + make(OpCode.CALL, 1)
                            + make(OpCode.RETURN_VALUE)
                        )),
                        Integer(1),
                        CompiledFunction(Instructions(
                            make(OpCode.CLOSURE, 1, 0)
                            + make(OpCode.SET_LOCAL, 0)
                            + make(OpCode.GET_LOCAL, 0)
                            + make(OpCode.CONSTANT, 2)
                            + make(OpCode.CALL, 1)
                            + make(OpCode.RETURN_VALUE)
                        )),
                    ],
                    instructions=Instructions(
                        make(OpCode.CLOSURE, 3, 0)
                        + make(OpCode.SET_GLOBAL, 0)
                        + make(OpCode.GET_GLOBAL, 0)
                        + make(OpCode.CALL, 0)
                        + make(OpCode.POP)
                    )
                )
            )
        ]

        self.run_compiler_tests(cases)

    def run_compiler_tests(self, cases: list[TestCase]):
        for source, expected in cases:
            with self.subTest(source):
                program = parse(source)
                compiler = Compiler()
                compiler.compile(program)

                actual = compiler.bytecode()

                self.expect_instructions(expected.instructions, actual.instructions)


                self.expect_constants(expected.constants, actual.constants)

    def expect_instructions(self, expected: Instructions, actual: Instructions):
        self.assertEqual(
            len(expected),
            len(actual),
            f"wrong instructions length.\nwant={len(expected)}\n{str(expected)}\ngot={len(actual)}\n{str(actual)}."
        )

        for i, (exp, act) in enumerate(zip(expected, actual)):
            self.assertEqual(
                exp,
                act,
                f"wrong instruction at {i}.\nwant={expected}.\ngot={actual}"
            )
            

    def expect_constants(self, expected: list[Object], actual: list[Object]):

        self.assertEqual(
            len(expected),
            len(actual),
            f"wrong constants length.\nwant={len(expected)}\ngot={len(actual)}."
        )

        for i, (exp, got) in enumerate(zip(expected, actual)):
            self.assertEqual(
                type(exp),
                type(got),
                f"constant type mismatch: want={type(exp)}, got={type(got)}"
            )

            match (exp, got):
                case (
                    Integer(value=exp_int),
                    Integer(value=got_int),
                ):
                    self.assertEqual(
                        got_int,
                        exp_int,
                        f"constant {i} - integer object has wrong value. got={got_int}, want={exp_int}"
                    )

                case (
                    String(exp_str),
                    String(got_str),
                ):
                    self.assertEqual(
                        got_str,
                        exp_str,
                        f"constant {i} - string object has wrong value. got={got_str}, want={exp_str}"
                    )
                    
                    
                case (
                    CompiledFunction(exp_ins),
                    CompiledFunction(got_ins)
                ):
                    self.expect_instructions(exp_ins, got_ins)

                

                case _:
                    self.assertEqual(
                        exp,
                        got,
                        f"wrong constant at {i}.\nwant={exp}.\ngot={got}"
                    )


    


if __name__ == "__main__":
    unittest.main()