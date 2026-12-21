import unittest

from monkey.code import (
    make,
    OpCode,
)

class TestByteCode(unittest.TestCase):
    def test_make(self):
        cases = [
            (OpCode.CONSTANT, [65534], bytes([OpCode.CONSTANT, 255, 254]))
        ]

        for op, operands, expected in cases:
            instruction = make(op, operands)

            self.assertEqual(instruction, expected)

if __name__ == '__main__':
    unittest.main()