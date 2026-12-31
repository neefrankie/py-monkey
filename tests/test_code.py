from typing import NamedTuple
import unittest

from monkey.code import (
    make,
    OpCode,
    Instructions,
    lookup,
    read_operands,
)

class MakeCase(NamedTuple):
    op: OpCode
    operands: list[int]
    expected: bytes

class ReadCase(NamedTuple):
    op: OpCode
    operands: list[int]
    bytes_read: int


class TestByteCode(unittest.TestCase):

    def test_op_code(self):
        for op in OpCode:
            lookup(op)

    def test_make(self):
        cases = [
            MakeCase(
                OpCode.CONSTANT,
                [65534],
                bytes([OpCode.CONSTANT, 255, 254])
            ),
            MakeCase(
                (OpCode.ADD),
                [],
                bytes([OpCode.ADD])
            ),
            MakeCase(
                OpCode.GET_LOCAL,
                [255],
                bytes([OpCode.GET_LOCAL, 255])
            ),
            MakeCase(
                OpCode.CLOSURE,
                [65534, 255],
                bytes([OpCode.CLOSURE, 255, 254, 255])
            )
        ]

        for op, operands, expected in cases:
            with self.subTest(op.name):
                instruction = make(op, *operands)

                self.assertEqual(
                    len(instruction),
                    len(expected),
                    f"instruciton has wrong length. want={len(expected)}, got={len(instruction)}"
                )

                for i, (exp, got) in enumerate(zip(expected, instruction)):
                    self.assertEqual(
                        got,
                        exp,
                        f"wrong byte at pos {i}. want={exp:d}, got={got:d}"
                    )

    def test_instructions_string(self):
        cases = [
            (

                make(OpCode.CONSTANT, 1) + make(OpCode.CONSTANT, 2) + make(OpCode.CONSTANT, 65535),
                "0000 OpConstant 1\n0003 OpConstant 2\n0006 OpConstant 65535\n"
            ),
            (
                make(OpCode.ADD) + make(OpCode.CONSTANT, 2) + make(OpCode.CONSTANT, 65535),
                "0000 OpAdd\n0001 OpConstant 2\n0004 OpConstant 65535\n"
            ),
            (
                make(OpCode.ADD)
                + make(OpCode.GET_LOCAL, 1)
                + make(OpCode.CONSTANT, 2)
                + make(OpCode.CONSTANT, 65535),
                "0000 OpAdd\n0001 OpGetLocal 1\n0003 OpConstant 2\n0006 OpConstant 65535\n"
            ),
            (
                make(OpCode.ADD)
                + make(OpCode.GET_LOCAL, 1)
                + make(OpCode.CONSTANT, 2)
                + make(OpCode.CONSTANT, 65535)
                + make(OpCode.CLOSURE, 65535, 255),
                """\
0000 OpAdd
0001 OpGetLocal 1
0003 OpConstant 2
0006 OpConstant 65535
0009 OpClosure 65535 255
"""
            )
        ]

        for ins, expected in cases:
            self.assertEqual(
                str(Instructions(ins)),
                expected,
                f"instruction wrongly formatted.\nwant={expected}\ngot={str(Instructions(ins))}"
            )

    def test_read_operands(self):
        cases = [
            ReadCase(
                OpCode.CONSTANT,
                [65535],
                2
            ),
            ReadCase(
                OpCode.SET_LOCAL,
                [255],
                1
            ),
            ReadCase(
                OpCode.CLOSURE,
                [65535, 255],
                3,
            )
        ]

        for op, operands, bytes_read in cases:
            instruction = make(op, *operands)
            defn = lookup(op)
            operands_read, n = read_operands(defn, instruction[1:])

            self.assertEqual(
                n,
                bytes_read,
                f"n wrong. want={bytes_read}, got={n}"
            )

            for i, (want, got) in enumerate(zip(operands, operands_read)):
                self.assertEqual(
                    got,
                    want,
                    f"operand wrong. want={want}, got={got}"
                )



if __name__ == '__main__':
    unittest.main()