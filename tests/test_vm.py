from typing import NamedTuple
import unittest


from monkey.parser import (
    parse,
)
from monkey.object import (
    Object,
    Integer,
    Boolean,
    String,
    Array,
)
from monkey.compiler import (
    Compiler,
)
from monkey.vm.vm import (
    NULL,
    VM,
)

class TestCase(NamedTuple):
    source: str
    expected: Object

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
            (
                "1 - 2",
                Integer(-1)
            ), 
            (
                "1 * 2",
                Integer(2)
            ), 
            (
                "4 / 2",
                Integer(2)
            ), 
            (
                "50 / 2 * 2 + 10 - 5",
                Integer(55)
            ), 
            (
                "2 * 2 * 2 * 2 * 2",
                Integer(32)
            ), 
            (
                "5 * 2 + 10",
                Integer(20)
            ), 
            (
                "5 + 2 * 10",
                Integer(25)
            ), 
            (
                "5 * (2 + 10)",
                Integer(60)
            ),
            (
                "true",
                Boolean(True)
            ),
            (
                "false",
                Boolean(False)
            ),
            (
                "1 < 2",
                Boolean(True)
            ),
            (
                "1 > 2",
                Boolean(False)
            ),
            (
                "1 < 1",
                Boolean(False)
            ),
            (
                "1 > 2",
                Boolean(False)
            ),
            (
                "1 == 1",
                Boolean(True)
            ),
            (
                "1 != 1",
                Boolean(False)
            ),
            (
                "1 == 2",
                Boolean(False)
            ),
            (
                "1 != 2",
                Boolean(True)
            ),
            (
                "true == true",
                Boolean(True)
            ),
            (
                "false == false",
                Boolean(True)
            ),
            (
                "true == false",
                Boolean(False)
            ),
            (
                "true != false",
                Boolean(True)
            ),
            (
                "false != true",
                Boolean(True)
            ),
            (
                "(1 < 2) == true",
                Boolean(True)
            ),
            (
                "(1 < 2) == false",
                Boolean(False)
            ),
            (
                "(1 > 2) == true",
                Boolean(False)
            ),
            (
                "(1 > 2) == false",
                Boolean(True)
            ),
            (
                "-5",
                Integer(-5),
            ),
            (
                "-10",
                Integer(-10),
            ),
            (
                "-50 + 100 + -50",
                Integer(0),
            ),
            (
                "(5 + 10 * 2 + 15 / 3) * 2 + -10",
                Integer(50),
            ),
            (
                "!true",
                Boolean(False),
            ),
            (
                "!false",
                Boolean(True),
            ),
            (
                "!5",
                Boolean(False),
            ),
            (
                "!!true",
                Boolean(True),
            ),
            (
                "!!false",
                Boolean(False),
            ),
            (
                "!!5",
                Boolean(True),
            ),
            
        ]

        for source, expected in cases:
            with self.subTest(source):
                program = parse(source)

                comp = Compiler()
                comp.compile(program)

                vm = VM(comp.bytecode())
                vm.run()

                self.assertEqual(vm.last_popped_elem, expected)

    def run_vm_tests(self, cases: list[TestCase]):
        for source, expected in cases:
            with self.subTest(source):
                program = parse(source)

                comp = Compiler()
                comp.compile(program)

                vm = VM(comp.bytecode())
                vm.run()

                self.assertEqual(vm.last_popped_elem, expected)

    def test_boolean_expressions(self):
        cases = [
            TestCase(
                "!(if (false) { 5;})", # not null
                Boolean(True)
            )
        ]

        self.run_vm_tests(cases)

    def test_conditionals(self):
        cases = [
            TestCase(
                "if (true) { 10 }",
                Integer(10)
            ),
            TestCase(
                "if (true) { 10 } else { 20 }",
                Integer(10)
            ),
            TestCase(
                "if (false) { 10 } else { 20 }",
                Integer(20)
            ),
            TestCase(
                "if (1) { 10 }",
                Integer(10)
            ),
            TestCase(
                "if (1 < 2) { 10 }",
                Integer(10)
            ),
            TestCase(
                "if (1 < 2) { 10 } else { 20 }",
                Integer(10)
            ),
            TestCase(
                "if (1 > 2) { 10 } else { 20 }",
                Integer(20)
            ),
            TestCase(
                "if (1 > 2) { 10 }",
                NULL,
            ),
            TestCase(
                "if ( false ) { 10 }",
                NULL,
            ),
            # null in condition
            TestCase(
                "if ((if (false) { 10 })) { 10 } else { 20 }",
                Integer(20),
            )
        ]

        self.run_vm_tests(cases)

    def test_global_let_statements(self):
        cases = [
            TestCase(
                "let one = 1; one",
                Integer(1),
            ),
            TestCase(
                "let one = 1; let two = 2; one + two",
                Integer(3),
            ),
            TestCase(
                "let one = 1; let two = one + one; one + two",
                Integer(3),
            ),
        ]

        self.run_vm_tests(cases)

    def test_string_expressions(self):
        cases = [
            TestCase(
                '"monkey"',
                String("monkey"),
            ),
            TestCase(
                '"mon" + "key"',
                String("monkey"),
            ),
            TestCase(
                '"mon" + "key" + "banana"',
                String("monkeybanana"),
            ),
        ]

        self.run_vm_tests(cases)

    def test_array_literals(self):
        cases = [
            TestCase(
                "[]",
                Array([])
            ),
            TestCase(
                "[1, 2, 3]",
                Array([
                    Integer(1),
                    Integer(2),
                    Integer(3),
                ])
            ),
            TestCase(
                "[1 + 2, 3 * 4, 5 + 6]",
                Array([
                    Integer(3),
                    Integer(12),
                    Integer(11),
                ])
            )
        ]

        self.run_vm_tests(cases)

                


if __name__ == "__main__":
    unittest.main()