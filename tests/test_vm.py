from typing import NamedTuple, Sequence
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
    Error,
    NULL,
    CompiledFunction,
)
from monkey.compiler import (
    Compiler,
)
from monkey.vm.vm import (
    VM,
)
from monkey.vm.errors import (
    ArgNumMismatchError,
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
                "true",
                Boolean(True)
            ),
            TestCase(
                "false",
                Boolean(False)
            ),
            TestCase(
                "1 < 2",
                Boolean(True)
            ),
            TestCase(
                "1 > 2",
                Boolean(False)
            ),
            TestCase(
                "1 < 1",
                Boolean(False)
            ),
            TestCase(
                "1 > 2",
                Boolean(False)
            ),
            TestCase(
                "1 == 1",
                Boolean(True)
            ),
            TestCase(
                "1 != 1",
                Boolean(False)
            ),
            TestCase(
                "1 == 2",
                Boolean(False)
            ),
            TestCase(
                "1 != 2",
                Boolean(True)
            ),
            TestCase(
                "true == true",
                Boolean(True)
            ),
            TestCase(
                "false == false",
                Boolean(True)
            ),
            TestCase(
                "true == false",
                Boolean(False)
            ),
            TestCase(
                "true != false",
                Boolean(True)
            ),
            TestCase(
                "false != true",
                Boolean(True)
            ),
            TestCase(
                "(1 < 2) == true",
                Boolean(True)
            ),
            TestCase(
                "(1 < 2) == false",
                Boolean(False)
            ),
            TestCase(
                "(1 > 2) == true",
                Boolean(False)
            ),
            TestCase(
                "(1 > 2) == false",
                Boolean(True)
            ),
            TestCase(
                "!true",
                Boolean(False),
            ),
            TestCase(
                "!false",
                Boolean(True),
            ),
            TestCase(
                "!5",
                Boolean(False),
            ),
            TestCase(
                "!!true",
                Boolean(True),
            ),
            TestCase(
                "!!false",
                Boolean(False),
            ),
            TestCase(
                "!!5",
                Boolean(True),
            ),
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
            TestCase(
                """
let returnsOneReturner = fn() {
    let returnsOne = fn() { 1; };
    returnsOne;
};
returnsOneReturner()();
""",
                Integer(1)
            )
        ]

        self.run_vm_tests(cases)

    def test_calling_functiton_with_bindings(self):
        cases = [
            TestCase(
                """
let one = fn() { let one = 1; one };
one();
""",
                Integer(1),
            ),
            TestCase(
                """
let oneAddTwo = fn() {
    let one = 1;
    let two = 2;
    one + two;
};
oneAddTwo();
""",
                Integer(3),
            ),
            TestCase(
                """
let oneAndTwo = fn() {
    let one = 1;
    let two = 2;
    one + two;
};
let threeAndFour = fn() {
    let three = 3;
    let four = 4;
    three + four;
};
oneAndTwo() + threeAndFour();
""",
                Integer(10),
            ),
            TestCase(
                """
let globalSeed = 50;
let minusOne = fn() {
    let num = 1;
    globalSeed - num;    
}
let minusTwo = fn() {
    let num = 2;
    globalSeed - num;
}
minusOne() + minusTwo();
""",
                Integer(97),
            )
        ]

        self.run_vm_tests(cases)

    def test_calling_funciton_with_arguments_and_bindings(self):
        cases = [
            TestCase(
                """
let identity = fn(a) { a; };
identity(4);
""",
                Integer(4),
            ),
            TestCase(
                """
let sum = fn(a, b) { a + b; };
sum(1, 2);
""",
                Integer(3),
            ),
            TestCase(
                """
let sum = fn(a, b) {
    let c = a + b;
    c;
};
sum(1, 2);
""",
                Integer(3),
            ),
            TestCase(
                """
let sum = fn(a, b) {
    let c = a + b;
    c;
};
sum(1, 2) + sum(3, 4);
""",
                Integer(10),
            ),
            TestCase(
                """
let sum = fn(a, b) {
    let c = a + b;
    c;
};
let outer = fn() {
    sum(1, 2) + sum(3, 4);
};
outer();
""",
                Integer(10),
            ),
            TestCase(
                """
let globalNum = 10;

let sum = fn(a, b) {
    let c = a + b;
    c + globalNum;
};

let outer = fn() {
    sum(1, 2) + sum(3, 4) + globalNum;
};

outer() + globalNum;
""",
                Integer(50),
            )
        ]

        self.run_vm_tests(cases)

    def test_calling_function_with_wrong_arguments(self):
        cases = [
            (
                "fn() { 1; }(1);",
                ArgNumMismatchError(0, 1),
            ),
            (
                "fn(a) { a; }();",
                ArgNumMismatchError(1, 0),
            ),
            (
                "fn(a, b) { a + b; }(1);",
                ArgNumMismatchError(2, 1),
            )
        ]

        for source, expected in cases:
            with self.subTest(source):
                program = parse(source)
                compiler = Compiler()
                compiler.compile(program)

                vm = VM(compiler.bytecode())
                try:
                    vm.run()

                    self.fail("expected VM error but resulted in none.")
                except ArgNumMismatchError as e:
                    self.assertEqual(
                        str(e),
                        str(expected),
                        f"wrong VM error: want={expected}, got={e}"
                    )

    def test_builtin_functions(self):
        cases = [
            TestCase(
                'len("")',
                Integer(0)
            ),
            TestCase(
                'len("four")',
                Integer(4)
            ),
            TestCase(
                'len("hello world")',
                Integer(11)
            ),
            TestCase(
                "len(1)",
                Error("argument to `len` not supported, got INTEGER")
            ),
            TestCase(
                'len("one", "two")',
                Error("wrong number of arguments. got=2, want=1")
            ),
            TestCase(
                'len([1, 2, 3])',
                Integer(3),
            ),
            TestCase(
                'len([])',
                Integer(0),
            ),
            TestCase(
                'puts("hello", "world")',
                NULL,
            ),
            TestCase(
                'first([1, 2, 3])',
                Integer(1),
            ),
            TestCase(
                'first([])',
                NULL,
            ),
            TestCase(
                'first(1)',
                Error("argument to `first` must be ARRAY, got INTEGER"),
            ),
            TestCase(
                'last([1, 2, 3])',
                Integer(3),
            ),
            (
                'last([])',
                NULL,
            ),
            (
                'last(1)',
                Error("argument to `last` must be ARRAY, got INTEGER")
            ),
            (
                'rest([1, 2, 3])',
                Array([Integer(2), Integer(3)])
            ),
            (
                'rest([])',
                NULL,
            ),
            (
                'push([], 1)',
                Array([Integer(1)])
            ),
            (
                'push(1, 1)',
                Error("argument to `push` must be ARRAY, got INTEGER")
            ),
        ]

        self.run_vm_tests(cases)

    def test_closures(self):
        cases = [
            TestCase(
                """
let newClosure = fn(a) {
    fn() { a; };
};
let closure = newClosure(99);
closure();
""",
                Integer(99),
            ),
            TestCase(
                """
let newAdder = fn(a, b) {
    fn(c) { a + b + c };
};
let adder = newAdder(1, 2);
adder(8);
""",
                Integer(11),
            ),
            TestCase(
                """
let newAdder = fn(a, b) {
    let c = a + b;
    fn(d) { c + d };
};
let adder = newAdder(1, 2);
adder(8);
""",
                Integer(11),
            ),
            TestCase(
                """
let newAdderOuter = fn(a, b) {
    let c = a + b;
    fn(d) {
        let e = d + c;
        fn(f) { e + f; };
    };
};
let newAdderInner = newAdderOuter(1, 2);
let adder = newAdderInner(3);
adder(8);
""",
                Integer(14),
            ),
            TestCase(
                """
let a = 1;
let newAdderOuter = fn(b) {
    fn(c) {
        fn(d) { a + b + c + d };
    };
};
let newAdderInner = newAdderOuter(2);
let adder = newAdderInner(3);
adder(8);
""",
                Integer(14),
            ),
            TestCase(
                """
let newClosure = fn(a, b) {
    let one = fn() { a; };
    let two = fn() { b; };
    fn() { one() + two(); };
};
let closure = newClosure(9, 90);
closure();
""",
                Integer(99),
            )
        ]

        self.run_vm_tests(cases)

    def test_recursive_function(self):
        cases = [
            TestCase(
                """
let countDown = fn(x) {
    if (x == 0) {
        return 0;
    } else {
        countDown(x - 1);
    }
};
countDown(1);
""",
                Integer(0),
            ),
            TestCase(
                """
let countDown = fn(x) {
    if (x == 0) {
        return 0;
    } else {
        countDown(x - 1);
    }
};
let wrapper = fn() {
    countDown(1);
};
wrapper()
""",
                Integer(0),
            ),
            TestCase(
                """
let wrapper = fn() {
    let countDown = fn(x) {
        if (x == 0) {
            return 0;
        } else {
            countDown(x - 1);
        }
    };
    countDown(1);
};
wrapper();
""",
                Integer(0),
            )
        ]

        self.run_vm_tests(cases)

    def run_vm_tests(self, cases: list[TestCase]):
        for source, expected in cases:
            with self.subTest(source):
                program = parse(source)

                comp = Compiler()
                comp.compile(program)

                # for i, constant in enumerate(comp.bytecode().constants):
                #     print(f"CONSTANT {i} {constant} ({type(constant)}):\n")
                #     match constant:
                #         case CompiledFunction(
                #             instructions=fn_ins
                #         ):
                #             print(f" Instructions:\n{fn_ins}")
                #         case Integer(value):
                #             print(f" Value: {value}")

                #     print()


                vm = VM(comp.bytecode())
                vm.run()

                self.assertEqual(
                    vm.last_popped_elem,
                    expected,
                    f'want={expected}, got={vm.last_popped_elem}'
                )

                last_popped_elem = vm.last_popped_elem

                assert last_popped_elem is not None

                self.expect_object(
                    expected,
                    last_popped_elem
                )

    def expect_object(
            self,
            expected: Object,
            actual: Object
        ):
        match (expected, actual):

            case (
                Integer(exp_int),
                Integer(got_int),
            ):
                self.assertEqual(
                    got_int,
                    exp_int,
                    f"integer object has wrong value. got={got_int}, want={exp_int}"
                )

            case (
                Boolean(exp_bool),
                Boolean(got_bool),
            ):
                self.assertEqual(
                    got_bool,
                    exp_bool,
                    f"boolean object has wrong value. got={got_bool}, want={exp_bool}"
                )

            case (
                String(exp_str),
                String(got_str),
            ):
                self.assertEqual(
                    got_str,
                    exp_str,
                    f"string object has wrong value. got={got_str}, want={exp_str}"
                )

            case (
                Error(exp_msg),
                Error(got_msg),
            ):
                self.assertEqual(
                    got_msg,
                    exp_msg,
                    f"wrong error message. expected={exp_msg}, got={got_msg}"
                )

            case (
                Array(),
                Array(),
            ):
                self.expect_array(
                    expected.elements,
                    actual.elements,
                )

            case (
                Hash(),
                Hash()
            ):
                self.expect_hash(expected, actual)

            case _:
                self.assertEqual(
                    actual,
                    expected,
                    f'want={expected}, got={actual}'
                )

    def expect_array(self, expected: Sequence[object], actual: Sequence[object]):

        self.assertEqual(
            len(actual),
            len(expected),
            f"wrong num of elements. want={len(expected)}, got={actual}"
        )
        
        for i, (exp, got) in enumerate(zip(expected, actual)):
            self.assertEqual(
                got,
                exp,
                f"array element mismatch at {i}\nwant={exp}, got={got}"
            )

    def expect_hash(self, expected: Hash, actual: Hash):

        self.assertEqual(
            len(expected.pairs),
            len(actual.pairs),
            f"hash has wrong number of Pairs. want={len(expected.pairs)}, got={len(actual.pairs)}"
        )

        for expected_key, expected_pair in expected.pairs.items():
            got_pair = actual.pairs.get(expected_key, None)
            if got_pair is None:
                self.fail(f"no pair for given key: {expected_key}")

            self.assertEqual(
                got_pair.value,
                expected_pair.value
            )

                


if __name__ == "__main__":
    unittest.main()