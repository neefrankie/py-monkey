import unittest


from monkey.parser import (
    parse,
)
from monkey.object import (
    Object,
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
    CompileError,
)
from monkey.vm import (
    VM,
)

class TestVM(unittest.TestCase):

    def test_integer_arithmetic(self):
        cases = [
            (
                "1",
                Integer(1),
            ),
            (
                "2",
                Integer(2)
            ),
            (
                "1 + 2",
                Integer(3)
            ), 
        ]

        for source, expected in cases:
            program = parse(source)

            comp = Compiler()
            comp.compile(program)

            vm = VM(comp.bytecode())
            vm.run()

            stack_elem = vm.stack_top()
            self.assertEqual(stack_elem, expected)
            


if __name__ == "__main__":
    unittest.main()