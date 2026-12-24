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
                        make(OpCode.CONSTANT, 0) # 3 bytes
                        + make(OpCode.CONSTANT, 1) # 3 bytes
                        + make(OpCode.ADD)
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



if __name__ == "__main__":
    unittest.main()