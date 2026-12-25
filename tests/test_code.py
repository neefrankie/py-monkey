import unittest

from monkey.code import (
    make,
    OpCode,
    Instructions,
    lookup,
)

class TestByteCode(unittest.TestCase):

    def test_op_code(self):
        for op in OpCode:
            lookup(op)

    def test_make(self):
        cases = [
            (
                (OpCode.CONSTANT, [65534]),
                bytes([OpCode.CONSTANT, 255, 254])
            ),
            (
                (OpCode.ADD, []),
                bytes([OpCode.ADD])
            )
        ]

        for args, expected in cases:
            instruction = make(args[0], *args[1])

            self.assertEqual(instruction, expected)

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
        ]

        for ins, expected in cases:
            self.assertEqual(str(Instructions(ins)), expected)


if __name__ == '__main__':
    unittest.main()