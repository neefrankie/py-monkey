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
    Hash,
    HashPair,
    Null,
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

    def test_hash_literals(self):
        cases = [
            TestCase(
                "{}",
                Hash()
            ),
            TestCase(
                "{1: 2, 2: 3}",
                Hash({
                    Integer(1).hash_key(): HashPair(
                        Integer(1),
                        Integer(2)
                    ),
                    Integer(2).hash_key(): HashPair(
                        Integer(2),
                        Integer(3)
                    )
                })
            ),
            TestCase(
                "{1 + 1: 2 * 2, 3 + 3: 4 * 4}",
                Hash({
                    Integer(2).hash_key(): HashPair(
                        Integer(2),
                        Integer(4)
                    ),
                    Integer(6).hash_key(): HashPair(
                        Integer(6),
                        Integer(16)
                    )
                })
            )
        ]

        self.run_vm_tests(cases)

    def test_index_expressions(self):
        cases = [
            TestCase(
                "[1, 2, 3][1]",
                Integer(2)
            ),
            TestCase(
                "[1, 2, 3][0 + 2]",
                Integer(3)
            ),
            TestCase(
                "[[1, 1, 1]][0][0]",
                Integer(1)
            ),
            TestCase(
                "[][0]",
                Null(),
            ),
            TestCase(
                "[1, 2, 3][99]",
                Null(),
            ),
            TestCase(
                "[1][-1]",
                Null(),
            ),
            TestCase(
                "{1: 1, 2: 2}[1]",
                Integer(1),
            ),
            TestCase(
                "{1: 1, 2: 2}[2]",
                Integer(2),
            ),
            TestCase(
                "{1: 1}[0]",
                Null(),
            ),
            TestCase(
                "{}[0]",
                Null(),
            )
        ]

        self.run_vm_tests(cases)

    def test_calling_functions(self):
        cases = [
            TestCase(
                """
let fivePlusTen = fn() { 5 + 10;};
fivePlusTen();
""",
                Integer(15)
            )
        ]

        self.run_vm_tests(cases)

    def test_calling_functions_without_arguments(self):
        cases = [
            TestCase(
                """
let one = fn() { 1; };
let two = fn() { 2; };
one() + two();
""",
                Integer(3)
            ),
            TestCase(
                """
let a = fn() { 1 };
let b = fn() { a() + 1 };
let c = fn() { b() + 1 };
c();
""",
                Integer(3)
            ),
        ]

        self.run_vm_tests(cases)

    def test_functions_with_return_statement(self):
        cases = [
            TestCase(
                """
let earlyExit = fn() { return 99; 100; };
earlyExit();
""",
                Integer(99),
            ),
            TestCase(
                """
let earlyExit = fn() { return 99; return 100; }
earlyExit();
""",
                Integer(99),
            ),
        ]

        self.run_vm_tests(cases)

    def test_function_without_return_value(self):
        cases = [
            TestCase(
                """
let noReturn = fn() { };
noReturn(); 
""",
                NULL,
            ),
            TestCase(
                """
let noReturn = fn() { };
let noReturnTwo = fn() { noReturn(); };
noReturn();
noReturnTwo();
""",
                NULL
            ),
        ]

        self.run_vm_tests(cases)

    def test_first_class_functions(self):
        cases = [
            TestCase(
                """
let returnsOne = fn() { 1; };
let returnsOneReturner = fn() { returnsOne; };
returnsOneReturner()();
""",
                Integer(1)
            ),
        ]

    def run_vm_tests(self, cases: list[TestCase]):
        for source, expected in cases:
            with self.subTest(source):
                program = parse(source)

                comp = Compiler()
                comp.compile(program)

                vm = VM(comp.bytecode())
                vm.run()

                self.assertEqual(vm.last_popped_elem, expected, f'want={expected}, got={vm.last_popped_elem}')

    def check_expected_object(self, expected: Object, actual: Object):
        match (expected, actual):
            case (
                Hash(expected_pairs),
                Hash(actual_pairs)
            ):
                if len(expected_pairs) != len(actual_pairs):
                    self.fail(f"hash has wrong number of Pairs. want={len(expected_pairs)}, got={len(actual_pairs)}")

                for expected_key, expected_pair in expected_pairs.items():
                    actual_pair = actual_pairs.get(expected_key, None)
                    if actual_pair is None:
                        self.fail(f"no pair for given key: {expected_key}")

                    self.assertEqual(
                        actual_pair.value,
                        expected_pair.value
                    )

                

            case _:
                self.assertEqual(
                    actual,
                    expected,
                    f'want={expected}, got={actual}'
                )

                


if __name__ == "__main__":
    unittest.main()