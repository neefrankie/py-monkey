from pathlib import Path
import sys

root_dir = Path(__file__).resolve().parent.parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))
    

import unittest
from monkey.lexer import Lexer
from monkey.parser import Parser
from monkey.object import (
    Object,
    Integer,
    Boolean,
    Null,
    Environment,
    Function,
    String,
    Error,
    Array,
    Hash,
    HashPair,
    Quote,
    Macro,
)
from monkey.ast import (
    ExpressionStatement,
    Program,
)
from monkey.evaluator import (
    eval,
    define_macros,
    expand_macros,
)

# with relative import you have to run it this way:
# python -m unittest tests/test_evaluator.py
from tests.helper import (
    new_token,
    new_block,
    new_infix,
    new_ident,
    new_int,
    new_bool,
    new_exp_stmt
)

def eval_src(source: str) -> Object:
    lexer = Lexer(source)
    p = Parser(lexer)
    program = p.parse_program()
    env = Environment()
    return eval(program, env)


class TestEvaluator(unittest.TestCase):
    def test_integer(self):
        cases = [
            ("5", Integer(5)),
            ("10", Integer(10)),
            ("-5", Integer(-5)),
            ("-10", Integer(-10)),
            ("5 + 5 + 5 + 5 - 10", Integer(10)),
            ("2 * 2 * 2 * 2 * 2", Integer(32)),
            ("-50 + 100 - 50", Integer(0)),
            ("5 * 2 + 10", Integer(20)),
            ("5 + 2 * 10", Integer(25)),
            ("20 + 2 * -10", Integer(0)),
            ("50 / 2 * 2 + 10", Integer(60)),
            ("2 * (5 + 10)", Integer(30)),
            ("3 * 3 * 3 + 10", Integer(37)),
            ("3 * (3 * 3) + 10", Integer(37)),
            ("(5 + 10 * 2 + 15 / 3) * 2 + -10", Integer(50))
        ]

        for src, expected in cases:
            with self.subTest(src):
                actual = eval_src(src)
                self.assertEqual(actual, expected)

    def test_string(self):
        source = '"Hello World!"'
        actual = eval_src(source)

        expected = String("Hello World!")

        self.assertEqual(actual, expected)

    def test_concat_str(self):
        source = '''
"Hello" + " " + "World!"
'''
        actual = eval_src(source)

        expected = String("Hello World!")

        self.assertEqual(actual, expected)


    def test_boolean(self):
        cases = [
            ("true", Boolean(True)),
            ("false", Boolean(False)),
            ("1 < 2", Boolean(True)),
            ("1 > 2", Boolean(False)),
            ("1 < 1", Boolean(False)),
            ("1 > 1", Boolean(False)),
            ("1 == 1", Boolean(True)),
            ("1 != 1", Boolean(False)),
            ("1 == 2", Boolean(False)),
            ("1 != 2", Boolean(True)),
            ("true == true", Boolean(True)),
            ("false == false", Boolean(True)),
            ("true == false", Boolean(False)),
            ("true != false", Boolean(True)),
            ("false != true", Boolean(True)),
            ("(1 < 2) == true", Boolean(True)),
            ("(1 < 2) == false", Boolean(False)),
            ("(1 > 2) == true", Boolean(False)),
            ("(1 > 2) == false", Boolean(True)),
        ]

        for src, expected in cases:
            with self.subTest(src):
                actual = eval_src(src)
                self.assertEqual(actual, expected)

    def test_bang_operator(self):
        cases = [
            ("!true", Boolean(False)),
            ("!false", Boolean(True)),
            ("!5", Boolean(False)),
            ("!!true", Boolean(True)),
            ("!!false", Boolean(False)),
            ("!!5", Boolean(True))
        ]

        for src, expected in cases:
            with self.subTest(src):
                actual = eval_src(src)
                self.assertEqual(actual, expected)

    def test_if_else(self):
        cases = [
            ("if (true) { 10 }", Integer(10)),
            ("if (false) { 10 }", Null()),
            ("if (1) { 10 }", Integer(10)),
            ("if (1 < 2) { 10 }", Integer(10)),
            ("if (1 > 2) { 10 }", Null()),
            ("if (1 > 2) { 10 } else { 20 }", Integer(20)),
            ("if (1 < 2) { 10 } else { 20 }", Integer(10)),
        ]

        for src, expected in cases:
            with self.subTest(src):
                actual = eval_src(src)
                self.assertEqual(actual, expected)

    def test_return(self):
        cases = [
            ("return 10;", Integer(10)),
            ("return 10; 9;", Integer(10)),
            ("return 2 * 5; 9;", Integer(10)),
            ("9; return 2 * 5; 9;", Integer(10))
        ]

        for src, expected in cases:
            with self.subTest(src):
                actual = eval_src(src)
                self.assertEqual(actual, expected)

    def test_let(self):
        cases = [
            ("let a = 5; a;", Integer(5)),
            ("let a = 5 * 5; a;", Integer(25)),
            ("let a = 5; let b = a; b;", Integer(5)),
            ("let a = 5; let b = a; let c = a + b + 5; c;", Integer(15))
        ]

        for src, expected in cases:
            with self.subTest(src):
                actual = eval_src(src)
                self.assertEqual(actual, expected)

    def test_function(self):
        source = """
fn(x) { x + 2; };
"""
        evaluated = eval_src(source)

        expected = Function(
            parameters=[
                new_ident("x")
            ],
            body=new_block([
                ExpressionStatement(
                    token=new_token("x"),
                    expression=new_infix(
                        op="+",
                        left=new_ident("x"),
                        right=new_int(2),
                    )
                )
            ]),
            env=Environment(),
        )

        self.assertEqual(evaluated, expected)

    def test_function_application(self):
        cases = [
            (
                "let identity = fn(x) { x; }; identity(5);",
                Integer(5),
            ),
            (
                "let identity = fn(x) { return x; }; identity(5);",
                Integer(5),
            ),
            (
                "let double = fn(x) { x * 2; }; double(5);",
                Integer(10),
            ),
            (
                "let add = fn(x, y) { x + y; }; add(5, 5);",
                Integer(10),
            ),
            (
                "let add = fn(x, y) { x + y; }; add(5 + 5, add(5, 5));",
                Integer(20),
            ),
            (
                "fn(x) { x; }(5)",
                Integer(5),
            ),
        ]

        for src, expected in cases:
            with self.subTest(src):
                actual = eval_src(src)
                self.assertEqual(actual, expected)

    def test_closures(self):
        source = """
let newAdder = fn(x) {
    fn(y) { x + y };
};

let addTwo = newAdder(2);
addTwo(2);
"""     
        expected = Integer(4)
        actual = eval_src(source)
        self.assertEqual(actual, expected)

    def test_len(self):
        cases = [
            (
                'len("")',
                Integer(0),
            ),
            (
                'len("four")',
                Integer(4),
            ),
            (
                'len("hello world")',
                Integer(11),
            ),
            (
                'len(1)',
                Error("argument to `len` not supported, got INTEGER")
            ),
            (
                'len("one", "two")',
                Error("wrong number of arguments. got=2, want=1")
            ),
            (
                'len([1, 2, 3])',
                Integer(3)
            )
        ]

        for src, expected in cases:
            with self.subTest(src):
                actual = eval_src(src)
                self.assertEqual(actual, expected)

    def test_array_literals(self):
        source = "[1, 2 * 2, 3 + 3]"

        expected = Array(
            elements=[
                Integer(1),
                Integer(4),
                Integer(6)
            ]
        )
        actual = eval_src(source)
        self.assertEqual(actual, expected)

    def test_array_index(self):
        cases = [
            (
                "[1, 2, 3][0]",
                Integer(1)
            ),
            (
                "[1, 2, 3][1]",
                Integer(2),
            ),
            (
                "[1, 2, 3][2]",
                Integer(3),
            ),
            (
                "let i = 0; [1][i];",
                Integer(1),
            ),
            (
                "[1, 2, 3][1 + 1];",
                Integer(3),
            ),
            (
                "let myArray = [1, 2, 3]; myArray[2];",
                Integer(3),
            ),
            (
                "let myArray = [1, 2, 3]; myArray[0] + myArray[1] + myArray[2];",
                Integer(6),
            ),
            (
                "let myArray = [1, 2, 3]; let i = myArray[0]; myArray[i]",
                Integer(2),
            ),
            (
                "[1, 2, 3][3]",
                Error(f"array index out of bounds. got=3")
            ),
            (
                "[1, 2, 3][-1]",
                Error(f"array index out of bounds. got=-1")
            )
        ]

        for src, expected in cases:
            with self.subTest(src):
                actual = eval_src(src)
                self.assertEqual(actual, expected)

    def test_hash_literal(self):
        source  = """
let two = "two";
{
    "one": 10 - 9,
    two: 1 + 1,
    "thr" + "ee": 6 / 2,
    4: 4,
    true: 5,
    false: 6
}
"""
        actual = eval_src(source)
        expected = Hash({
            String("one").hash_key(): HashPair(
                key=String("one"),
                value=Integer(1)
            ),
            String("two").hash_key(): HashPair(
                key=String("two"),
                value=Integer(2),
            ),
            String("three").hash_key(): HashPair(
                key=String("three"),
                value=Integer(3),
            ),
            Integer(4).hash_key(): HashPair(
                key=Integer(4),
                value=Integer(4)
            ),
            Boolean(True).hash_key(): HashPair(
                key=Boolean(True),
                value=Integer(5)
            ),
            Boolean(False).hash_key(): HashPair(
                key=Boolean(False),
                value=Integer(6),
            )
        })

        self.assertEqual(actual, expected)

    def test_hash_index(self):
        cases = [
            (
                '{"foo": 5}["foo"]',
                Integer(5),
            ),
            (
                '{"foo": 5}["bar"]',
                Null(),
            ),
            (
                'let key = "foo"; {"foo": 5}[key]',
                Integer(5),
            ),
            (
                '{}["foo"]',
                Null(),
            ),
            (
                '{5: 5}[5]',
                Integer(5),
            ),
            (
                '{true: 5}[true]',
                Integer(5),
            ),
            (
                '{false: 5}[false]',
                Integer(5),
            )
        ]

        for src, expected in cases:
            with self.subTest(src):
                actual = eval_src(src)
                self.assertEqual(actual, expected)

    def test_quote(self):
        cases = [
            (
                'quote(5)',
                Quote(new_int(5))
            ),
            (
                'quote(5 + 8)',
                Quote(
                    new_infix(
                        op="+",
                        left=new_int(5),
                        right=new_int(8)
                    )
                )
            ),
            (
                'quote(foobar)',
                Quote(new_ident("foobar"))
            ),
            (
                'quote(foobar + barfoo)',
                Quote(
                    new_infix(
                        op="+",
                        left=new_ident("foobar"),
                        right=new_ident("barfoo")
                    )
                )
            )
        ]

        for src, expected in cases:
            with self.subTest(src):
                actual = eval_src(src)
                self.assertEqual(actual, expected)

    def test_quote_unquote(self) -> None:
        cases = [
            (
                'quote(unquote(4))',
                Quote(
                    node=new_int(4)
                )
            ),
            (
                'quote(unquote(4 + 4))',
                Quote(
                    node=new_int(8)
                )
            ),
            (
                'quote(8 + unquote(4 + 4))',
                Quote(
                    node=new_infix(
                        op="+",
                        left=new_int(8),
                        right=new_int(8)
                    )
                )
            ),
            (
                'quote(unquote(4 + 4) + 8)',
                Quote(
                    node=new_infix(
                        op="+",
                        left=new_int(8),
                        right=new_int(8)
                    )
                )
            ),
            (
                'let foobar = 8; quote(foobar)',
                Quote(
                    node=new_ident("foobar")
                )
            ),
            (
                'let foobar = 8; quote(unquote(foobar))',
                Quote(
                    node=new_int(8)
                )
            ),
            (
                'quote(unquote(true))',
                Quote(
                    node=new_bool(True)
                )
            ),
            (
                'quote(unquote(true == false))',
                Quote(
                    node=new_bool(False)
                )
            ),
            (
                'quote(unquote(quote(4 + 4)))',
                Quote(
                    node=new_infix(
                        op="+",
                        left=new_int(4),
                        right=new_int(4),
                    )
                )
            )
        ]

        for src, expected in cases:
            with self.subTest(src):
                actual = eval_src(src)
                self.assertEqual(actual, expected)

    def test_define_macros(self):
        source = """
let number = 1;
let function = fn(x, y) { x + y };
let mymacro = macro(x, y) { x + y; };
"""
        lexer = Lexer(source)
        p = Parser(lexer)
        program = p.parse_program()
        env = Environment()

        define_macros(program, env)

        self.assertIsNone(env.get("number"))
        self.assertIsNone(env.get("function"))

        actual = env.get("mymacro")
        self.assertIsNotNone(actual)

        expected = Macro(
            parameters=[
                new_ident("x"),
                new_ident("y"),
            ],
            body=new_block([
                new_exp_stmt(
                    token="x",
                    expression=new_infix(
                        "+",
                        new_ident("x"),
                        new_ident("y")
                    )
                )
            ]),
            env=env
        )

        self.assertEqual(actual, expected)

    def test_expand_macros(self):
        cases = [
            (
                """
let infix_expression = macro(x, y) { quote(1 + 2); };
infix_expression(x, y);                
""",
                Program([
                    new_exp_stmt(
                        token="infix_expression", # token is not changed.
                        expression=new_infix(
                            op="+",
                            left=new_int(1),
                            right=new_int(2)
                        )
                    )
                ])
            ),
            (
                # What happens if we use quote(b - a) here?
                # evaluated = eval(macro.body, eval_env) perform these steps:
                # 
                # arguments in env is:
                # a: Quote(Infix( 2 + 1 ))
                # b: Quote(Infix( 10 - 5))
                # CallExpression("quote", [InfixNode(b - a)])
                # Call quote(Infix(b - a))
                # Call eval_unquote_calls(InfixNode(b - a))
                # Get Quote(InfixNode(b - a)) -> evaluated
                # So expand_macros will get InfixNode(b - a).
                # b and a are replace literally.
                # They are not replaced as arguments.
                # `unquote` treat b and a as variables so their
                # values are searched against environment.
                """
let reverse = macro(a, b) { quote(unquote(b) - unquote(a)); };
reverse(2 + 2, 10 - 5);
""",
                Program([
                    new_exp_stmt(
                        token="reverse",
                        expression=new_infix(
                            op="-",
                            left=new_infix(
                                op="-",
                                left=new_int(10),
                                right=new_int(5),
                            ),
                            right=new_infix(
                                op="+",
                                left=new_int(2),
                                right=new_int(2),
                            )
                        )
                    )
                ])

            )
        ]

        for source, expected in cases:
            lexer = Lexer(source)
            p = Parser(lexer)
            program = p.parse_program()

            env = Environment()
            define_macros(program, env)
            expanded = expand_macros(program, env)
            print(expanded)
            self.assertEqual(expanded, expected)
            

        
        


if __name__ == "__main__":
    unittest.main()