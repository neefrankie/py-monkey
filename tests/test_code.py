import unittest

from monkey.code import (
    make,
    OpCode,
    Instructions,
)

class TestByteCode(unittest.TestCase):
    def test_make(self):
        cases = [
            (
                (OpCode.CONSTANT, [65534]),
                bytes([OpCode.CONSTANT, 255, 254])
            )
        ]

        for args, expected in cases:
            instruction = make(op=args[0], operands=args[1])

            self.assertEqual(instruction, expected)

    def test_instructions_string(self):

        expected = "0000 OpConstant 1\n0003 OpConstant 2\n0006 OpConstant 65535\n"

        actual = Instructions(
            make(OpCode.CONSTANT, [1]) 
            + make(OpCode.CONSTANT, [2]) 
            + make(OpCode.CONSTANT, [65535])
        )

        self.assertEqual(str(actual), expected)

if __name__ == '__main__':
    unittest.main()