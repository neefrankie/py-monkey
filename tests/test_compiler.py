import unittest


from monkey.parser import (
    parse,
)
from monkey.object import (
    Integer,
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



class TestCompiler(unittest.TestCase):
    def test_integer_arithmetic(self):
        cases = [
            (
                "1 + 2",
                Bytecode(
                    instructions=Instructions(
                        # Index,
                        make(OpCode.CONSTANT, [0])
                        + make(OpCode.CONSTANT, [1])
                    ),
                    constants=[
                        Integer(1),
                        Integer(2)
                    ]
                )
            )
        ]

        for source, expected in cases:
            program = parse(source)
            compiler = Compiler()
            compiler.compile(program)

            actual = compiler.bytecode()

            self.assertEqual(
                len(actual.instructions),
                len(expected.instructions)
            )

            for i, ins in enumerate(actual.instructions):
                self.assertEqual(
                    ins,
                    expected.instructions[i]
                )

            self.assertEqual(
                len(actual.constants),
                len(expected.constants)
            )



if __name__ == "__main__":
    unittest.main()