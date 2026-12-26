from typing import NamedTuple
import unittest


from monkey.parser import (
    parse,
)
from monkey.object import (
    Integer,
    String,
)
from monkey.code import (
    make,
    OpCode,
    Instructions,
    lookup,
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

    def run_compiler_tests(self, cases: list[TestCase]):
        for source, expected in cases:
            with self.subTest(source):
                program = parse(source)
                compiler = Compiler()
                compiler.compile(program)

                actual = compiler.bytecode()

                self.assertEqual(
                    len(actual.instructions),
                    len(expected.instructions),
                    f"wrong instructions length.\ngot={actual.instructions}.\nwant={expected.instructions}"
                )

                for i, ins in enumerate(expected.instructions):
                    self.assertEqual(
                        actual.instructions[i],
                        ins,
                        f"wrong instruction at {i}.\ngot={actual.instructions}.\nwant={expected.instructions}"
                    )

                self.assertEqual(
                    len(actual.constants),
                    len(expected.constants),
                    f"wrong constants length.\ngot={len(actual.constants)}.\nwant={len(expected.constants)}"
                )

                for i, constant in enumerate(expected.constants):
                    self.assertEqual(
                        actual.constants[i],
                        constant,
                        f"wrong constant at {i}.\ngot={actual.constants[i]}.\nwant={constant}"
                    )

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


if __name__ == "__main__":
    unittest.main()