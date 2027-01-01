from pathlib import Path
import sys

root_dir = Path(__file__).resolve().parent.parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

import unittest

from monkey.token import Token, TokenType
from monkey.lexer import Lexer
from monkey.parser import Parser
from monkey.ast import (
    Program,
    Statement,
    LetStatement,
    IntegerLiteral,
    ExpressionStatement,
)


from tests.helper import (
    new_token,
    new_let,
    new_infix,
    new_int,
    new_str,
    new_prefix,
    new_ident,
    new_bool,
    new_if,
    new_block,
    new_fn,
    new_call,
    new_return,
    new_array,
    new_index,
    new_hash,
    new_macro,
    new_exp_stmt,
)

# class TestUnit(unittest.TestCase):
#     def test_advance(self):
#         source = """
# let x = 5;
# let y = 10;
# let foobar = 838383;
# """
#         lexer = Lexer(source)

#         p = Parser(lexer)

#         expected = [
#             Token(TokenType.LET, "let"),
#             Token(TokenType.IDENT, "x"),
#             Token(TokenType.ASSIGN, "="),
#             Token(TokenType.INT, "5"),
#             Token(TokenType.SEMICOLON, ";"),
#             Token(TokenType.LET, "let"),
#             Token(TokenType.IDENT, "y"),
#             Token(TokenType.ASSIGN, "="),
#             Token(TokenType.INT, "10"),
#             Token(TokenType.SEMICOLON, ";"),
#             Token(TokenType.LET, "let"),
#             Token(TokenType.IDENT, "foobar"),
#             Token(TokenType.ASSIGN, "="),
#             Token(TokenType.INT, "838383"),
#             Token(TokenType.SEMICOLON, ";"),
#         ]

#         for exp in expected:
#             self.assertEqual(p.current_token, exp)
#             p.advance()

#     def test_primitive_prefix(self):
#         cases = [
#             (
#                 "x",
#                 new_ident("x")
#             ),
#             (
#                 "5",
#                 new_int(5),
#             ),
            
#             (
#                 "true",
#                 new_bool(True)
#             ),
#             (
#                 "false",
#                 new_bool(False)
#             ),
#             (
#                 "!true",
#                 new_prefix(
#                     op="!",
#                     right=new_bool(True)
#                 ),
#             ),
#             (
#                 "-5",
#                 new_prefix(
#                     op="-", 
#                     right=new_int(5)
#                 )
#             ),
#         ]

#         for source, expected in cases:
#             with self.subTest(source):
#                 lexer = Lexer(source)
#                 p = Parser(lexer)

#                 actual = p.parse_prefix_expression()

#                 self.assertEqual(actual, expected)

#     def test_grouped(self):
#         cases = [
#             (
#                 "(5)",
#                 new_int(5),
#             ),
#             (
#                 "(5 + 5)",
#                 new_infix(
#                     op="+",
#                     left=new_int(5),
#                     right=new_int(5),
#                 ),
#             )
#         ]

#         for source, expected in cases:
#             with self.subTest(source):
#                 lexer = Lexer(source)
#                 p = Parser(lexer)

#                 actual = p.parse_grouped_expression()

#                 self.assertEqual(actual, expected)

#     def test_block(self):
#         cases = [
#             (
#                 "{ 5 }",
#                 new_block([
#                     ExpressionStatement(
#                         token=new_token("5"),
#                         expression=new_int(5)
#                     )
#                 ]),
#             ),
#             (
#                 "{ let x = 5; return x; }",
#                 new_block([
#                     new_let(
#                         name="x",
#                         value=new_int(5)
#                     ),
#                     new_return(
#                         value=new_ident("x")
#                     )
#                 ]),
#             )
#         ]

#         for source, expected in cases:
#             with self.subTest(source):
#                 lexer = Lexer(source)
#                 p = Parser(lexer)
#                 actual = p.parse_block_statement()
#                 self.assertEqual(actual, expected)

#     def test_if_else(self):
#         source = """
# if (x < y) {
#     let x = 5;
# } else {
#     return y;
# }
# """     
#         expected = new_if(
#             condition=new_infix(
#                 left=new_ident("x"),
#                 op="<",
#                 right=new_ident("y"),
#             ),
#             consequence=new_block([
#                 new_let("x", new_int(5)),
#             ]),
#             alternative=new_block([
#                 new_return(new_ident("y")),
#             ]),
#         )
#         lexer = Lexer(source)
#         p = Parser(lexer)
#         actual = p.parse_if_expression()
#         self.assertEqual(actual, expected)
                

class TestParser(unittest.TestCase):
    def check_parse_errors(self, p: Parser):
        errors = p.errors()
        if len(errors) == 0:
            return

        for msg in errors:
            print(f'parser error: {msg}')

        self.fail(f'parser has {len(errors)} errors')

    def assert_let_stmt(self, got: Statement, expected: Statement):
        self.assertEqual(
            got.token_literal(),
            "let",
            f"s.token_literal not 'let'. got={got.token_literal()}"
        )

        if not isinstance(got, LetStatement):
            self.fail(f"s not LetStatement. got={got}")

        assert isinstance(expected, LetStatement)

        self.assertEqual(
            got.name.value,
            expected.name.value,
            f"let_stmt.name.value not {expected}. got={got.name.value}"
        )

        self.assertEqual(
            got.name.token_literal(),
            expected.name.token_literal(),
            f"let_stmt.name.token_literal() not '{expected}'. got={got.name.token_literal()}"
        )


    def test_let(self):
        source = """
let x = 5;
let y = 10;
let foobar = 838383;
"""
        

        expected = Program([
            new_let(
                "x",
                value=IntegerLiteral(
                    token=Token(TokenType.INT, "5"),
                    value=5,
                )
            ),
            new_let(
                "y",
                value=IntegerLiteral(
                    token=Token(TokenType.INT, "10"),
                    value=10,
                )
            ),
            new_let(
                "foobar",
                value=IntegerLiteral(
                    token=Token(TokenType.INT, "838383"),
                    value=838383,
                )
            )
        ])

        lexer = Lexer(source)
        p = Parser(lexer)
        program = p.parse_program()
        self.check_parse_errors(p)

        self.assertEqual(
            len(program.statements),
            3,
            f"program.statements does not contain 3 statements. got={len(program.statements)}"
        )

        for got, exp in zip(program.statements, expected.statements):
            self.assert_let_stmt(got, exp)

    def test_return(self):
        source = """
return 5;
return 10;
return 993;
"""
        lexer = Lexer(source)
        p = Parser(lexer)

        program = p.parse_program()
        self.check_parse_errors(p)

        expected = Program(
            statements=[
                new_return(new_int(5)),
                new_return(new_int(10)),
                new_return(new_int(993)),
            ]
        )

        self.assertEqual(program, expected)

    def test_identifier(self):
        source = "foobar;"

        lexer = Lexer(source)
        p = Parser(lexer)

        program = p.parse_program()
        self.check_parse_errors(p)

        expected = Program(
            statements=[
                ExpressionStatement(
                    token=new_token("foobar"),
                    expression=new_ident("foobar")
                )
            ]
        )

        self.assertEqual(program, expected)

    def test_integer_literal(self):
        source = "5;"
        
        lexer = Lexer(source)
        p = Parser(lexer)

        program = p.parse_program()
        self.check_parse_errors(p)

        expected = Program(
            statements=[
                ExpressionStatement(
                    token=new_token("5"),
                    expression=new_int(5)
                )
            ]
        )

        self.assertEqual(program, expected)

    def test_string(self):
        source = '"hello world"'
        lexer = Lexer(source)
        p = Parser(lexer)

        program = p.parse_program()
        self.check_parse_errors(p)

        expected = Program(
            statements=[
                ExpressionStatement(
                    token=new_token('"hello world"'),
                    expression=new_str("hello world")
                )
            ]
        )

        self.assertEqual(program, expected)


    def test_prefix(self):
        source = """
!5;
-15;
"""
                
        lexer = Lexer(source)
        p = Parser(lexer)

        program = p.parse_program()
        self.check_parse_errors(p)

        expected = Program(
            statements=[
                ExpressionStatement(
                    token=new_token("!"),
                    expression=new_prefix(
                        op="!",
                        right=new_int(5)
                    )
                ),
                ExpressionStatement(
                    token=new_token('-'),
                    expression=new_prefix(
                        op="-",
                        right=new_int(15)
                    )
                )
            ]
        )

        self.assertEqual(program, expected)

    def test_infix(self):
        cases = [
            (
                "5 + 5",
                Program(
                    statements=[
                        ExpressionStatement(
                            token=new_token("5"),
                            expression=new_infix(
                                left=new_int(5),
                                op="+",
                                right=new_int(5)
                            )
                        ),
                    ],
                ),
            ),
            (
                "5 - 5",
                Program(
                    statements=[
                        ExpressionStatement(
                            token=new_token('5'),
                            expression=new_infix(
                                left=new_int(5),
                                op="-",
                                right=new_int(5)
                            )
                        ),
                    ]
                ),
            ),
            (
                "5 * 5",
                Program(
                    statements=[
                        ExpressionStatement(
                            token=new_token('5'),
                            expression=new_infix(
                                left=new_int(5),
                                op="*",
                                right=new_int(5)
                            )
                        ),
                    ]
                )
            ),
            (
                "5 / 5",
                Program(
                    statements=[
                        ExpressionStatement(
                            token=new_token('5'),
                            expression=new_infix(
                                left=new_int(5),
                                op="/",
                                right=new_int(5)
                            )
                        ),
                    ]
                ),
            ),
            (
                "5 > 5",
                Program(
                    statements=[
                        ExpressionStatement(
                            token=new_token('5'),
                            expression=new_infix(
                                left=new_int(5),
                                op=">",
                                right=new_int(5)
                            )
                        ),
                    ]
                )
            ),
            (
                "5 < 5",
                Program(
                    statements=[
                        ExpressionStatement(
                            token=new_token('5'),
                            expression=new_infix(
                                left=new_int(5),
                                op="<",
                                right=new_int(5)
                            )
                        ),
                    ],
                ),
            ),
            (
                "5 == 5",
                Program(
                    statements=[
                        ExpressionStatement(
                            token=new_token('5'),
                            expression=new_infix(
                                left=new_int(5),
                                op="==",
                                right=new_int(5)
                            )
                        ),
                    ],
                ),
            ),
            (
                "5 != 5",
                Program(
                    statements=[
                        ExpressionStatement(
                            token=new_token('5'),
                            expression=new_infix(
                                left=new_int(5),
                                op="!=",
                                right=new_int(5)
                            )
                        ),
                    ]
                ),
            ),
            (
                "true == true",
                Program(
                    statements=[
                        ExpressionStatement(
                            token=new_token("true"),
                            expression=new_infix(
                                op='==',
                                left=new_bool(True),
                                right=new_bool(True)
                            )
                        )
                    ]
                )
            ),
            (
                "true != false",
                Program(
                    statements=[
                        ExpressionStatement(
                            token=new_token("true"),
                            expression=new_infix(
                                op="!=",
                                left=new_bool(True),
                                right=new_bool(False),
                            )
                        )
                    ]
                )
            ),
            (
                "false == false",
                Program(
                    statements=[
                        ExpressionStatement(
                            token=new_token("false"),
                            expression=new_infix(
                                op="==",
                                left=new_bool(False),
                                right=new_bool(False)
                            )
                        )
                    ]
                )
            )
        ]

        for source, expected in cases:
            with self.subTest(source):
                lexer = Lexer(source)
                p = Parser(lexer)
        
                program = p.parse_program()
                self.check_parse_errors(p)

                self.assertEqual(program, expected)


    def test_precedence(self):
        cases = [
            (
                "-a * b",
                Program(
                    statements=[
                        ExpressionStatement(
                            token=new_token("-"),
                            expression=new_infix(
                                left=new_prefix(
                                    op='-',
                                    right=new_ident("a"),
                                ),
                                op="*",
                                right=new_ident("b")
                            )
                        )
                    ]
                ),
                "((-a) * b)",
            ),
            (
                "!-a",
                Program(
                    statements=[
                        ExpressionStatement(
                            token=new_token("!"),
                            expression=new_prefix(
                                op="!",
                                right=new_prefix(
                                    op="-",
                                    right=new_ident("a")
                                )
                            )
                        )
                    ]
                ),
                "(!(-a))",
            ),
            (
                "a + b + c",
                Program(
                    statements=[
                        ExpressionStatement(
                            token=new_token("a"),
                            expression=new_infix(
                                op="+",
                                left=new_infix(
                                    op="+",
                                    left=new_ident("a"),
                                    right=new_ident("b")
                                ),
                                right=new_ident("c")
                            )
                        )
                    ]
                ),
                "((a + b) + c)"
            ),
            (
                "a + b - c",
                Program(
                    statements=[
                        ExpressionStatement(
                            token=new_token("a"),
                            expression=new_infix(
                                op="-",
                                left=new_infix(
                                    op="+",
                                    left=new_ident("a"),
                                    right=new_ident("b")
                                ),
                                right=new_ident("c")
                            )
                        )
                    ]
                ),
                "((a + b) - c)"
            ),
            (
                "a * b * c",
                Program(
                    statements=[
                        ExpressionStatement(
                            token=new_token("a"),
                            expression=new_infix(
                                op="*",
                                left=new_infix(
                                    op="*",
                                    left=new_ident("a"),
                                    right=new_ident("b")
                                ),
                                right=new_ident("c")
                            )
                        )
                    ]
                ),
                "((a * b) * c)"
            ),
            (
                "a * b / c",
                Program(
                    statements=[
                        ExpressionStatement(
                            token=new_token("a"),
                            expression=new_infix(
                                op="/",
                                left=new_infix(
                                    op="*",
                                    left=new_ident("a"),
                                    right=new_ident("b")
                                ),
                                right=new_ident("c")
                            )
                        )
                    ]
                ),
                "((a * b) / c)"
            ),
            (
                "a + b / c",
                Program(
                    statements=[
                        ExpressionStatement(
                            token=new_token("a"),
                            expression=new_infix(
                                op="+",
                                left=new_ident("a"),
                                right=new_infix(
                                    op="/",
                                    left=new_ident("b"),
                                    right=new_ident("c")
                                )
                            )
                        )
                    ]
                ),
                "(a + (b / c))"
            ),
            (
                "a + b * c + d / e - f",
                Program(
                    statements=[
                        ExpressionStatement(
                            token=new_token("a"),
                            expression=new_infix(
                                op="-",
                                left=new_infix(
                                    op="+",
                                    left=new_infix(
                                        op="+",
                                        left=new_ident("a"),
                                        right=new_infix(
                                            op="*",
                                            left=new_ident("b"),
                                            right=new_ident("c")
                                        )
                                    ),
                                    right=new_infix(
                                        op="/",
                                        left=new_ident("d"),
                                        right=new_ident("e")
                                    )
                                ),
                                right=new_ident("f")
                            )
                        )
                    ]
                ),
                "(((a + (b * c)) + (d / e)) - f)"
            ),
            (
                "3 + 4; -5 * 5",
                Program(
                    statements=[
                        ExpressionStatement(
                            token=new_token("3"),
                            expression=new_infix(
                                op="+",
                                left=new_int(3),
                                right=new_int(4)
                            )
                        ),
                        ExpressionStatement(
                            token=new_token("-"),
                            expression=new_infix(
                                op="*",
                                left=new_prefix(
                                    op="-",
                                    right=new_int(5)
                                ),
                                right=new_int(5)
                            )
                        )
                    ]
                ),
                "(3 + 4)((-5) * 5)"
            ),
            (
                "5 > 4 != 3 < 4",
                Program(
                    statements=[
                        ExpressionStatement(
                            token=new_token("5"),
                            expression=new_infix(
                                op="!=",
                                left=new_infix(
                                    op=">",
                                    left=new_int(5),
                                    right=new_int(4)
                                ),
                                right=new_infix(
                                    op="<",
                                    left=new_int(3),
                                    right=new_int(4)
                                )
                            )
                        ),
                    ]
                ),
                "((5 > 4) != (3 < 4))"
            ),
            (
                "3 + 4 * 5 == 3 * 1 + 4 * 5",
                Program(
                    statements=[
                        ExpressionStatement(
                            token=new_token("3"),
                            expression=new_infix(
                                op="==",
                                left=new_infix(
                                    op="+",
                                    left=new_int(3),
                                    right=new_infix(
                                        op="*",
                                        left=new_int(4),
                                        right=new_int(5)
                                    )
                                ),
                                right=new_infix(
                                    op="+",
                                    left=new_infix(
                                        op="*",
                                        left=new_int(3),
                                        right=new_int(1)
                                    ),
                                    right=new_infix(
                                        op="*",
                                        left=new_int(4),
                                        right=new_int(5)
                                    )
                                )
                            )
                        ),
                    ]
                ),
                "((3 + (4 * 5)) == ((3 * 1) + (4 * 5)))"
            ),
            (
                "true",
                Program(
                    statements=[
                        ExpressionStatement(
                            token=new_token("true"),
                            expression=new_bool(True)
                        )
                    ]
                ),
                "true"
            ),
            (
                "false",
                Program(
                    statements=[
                        ExpressionStatement(
                            token=new_token("false"),
                            expression=new_bool(False)
                        )
                    ]
                ),
                "false"
            ),
            (
                "3 > 5 == false",
                Program(
                    statements=[
                        ExpressionStatement(
                            token=new_token("3"),
                            expression=new_infix(
                                op="==",
                                left=new_infix(
                                    op=">",
                                    left=new_int(3),
                                    right=new_int(5),
                                ),
                                right=new_bool(False),
                            ),
                        ),
                    ]
                ),
                "((3 > 5) == false)"
            ),
            (
                "3 < 5 == true",
                Program(
                    statements=[
                        ExpressionStatement(
                            token=new_token("3"),
                            expression=new_infix(
                                op='==',
                                left=new_infix(
                                    op="<",
                                    left=new_int(3),
                                    right=new_int(5),
                                ),
                                right=new_bool(True)
                            )
                        )
                    ]
                ),
                "((3 < 5) == true)"
            ),
            (
                "1 + (2 + 3) + 4",
                Program(
                    statements=[
                        ExpressionStatement(
                            token=new_token("1"),
                            expression=new_infix(
                                op="+",
                                left=new_infix(
                                    op="+",
                                    left=new_int(1),
                                    right=new_infix(
                                        op="+",
                                        left=new_int(2),
                                        right=new_int(3)
                                    )
                                ),
                                right=new_int(4)
                            )
                        )
                    ]
                ),
                "((1 + (2 + 3)) + 4)",
            ),
            (
                "(5 + 5) * 2",
                Program(
                    statements=[
                        ExpressionStatement(
                            token=new_token("("),
                            expression=new_infix(
                                op="*",
                                left=new_infix(
                                    op="+",
                                    left=new_int(5),
                                    right=new_int(5)
                                ),
                                right=new_int(2)
                            )
                        )
                    ]
                ),
                "((5 + 5) * 2)"
            ),
            (
                "2 / (5 + 5)",
                Program(
                    statements=[
                        ExpressionStatement(
                            token=new_token("2"),
                            expression=new_infix(
                                op="/",
                                left=new_int(2),
                                right=new_infix(
                                    op="+",
                                    left=new_int(5),
                                    right=new_int(5)
                                )
                            )
                        )
                    ]
                ),
                "(2 / (5 + 5))",
            ),
            (
                "-(5 + 5)",
                Program(
                    statements=[
                        ExpressionStatement(
                            token=new_token("-"),
                            expression=new_prefix(
                                op="-",
                                right=new_infix(
                                    op="+",
                                    left=new_int(5),
                                    right=new_int(5),
                                )
                            )
                        )
                    ]
                ),
                "(-(5 + 5))"
            ),
            (
                "!(true == true)",
                Program(
                    statements=[
                        ExpressionStatement(
                            token=new_token("!"),
                            expression=new_prefix(
                                op="!",
                                right=new_infix(
                                    op="==",
                                    left=new_bool(True),
                                    right=new_bool(True)
                                )
                            )
                        )
                    ]
                ),
                "(!(true == true))",
            ),
            (
                "a + add(b * c) + d",
                Program([
                    ExpressionStatement(
                        token=new_token("a"),
                        expression=new_infix(
                            op="+",
                            left=new_infix(
                                op="+",
                                left=new_ident("a"),
                                right=new_call(
                                    "add",
                                    args=[
                                        new_infix(
                                            op="*",
                                            left=new_ident("b"),
                                            right=new_ident("c")
                                        )
                                    ],
                                )
                            ),
                            right=new_ident("d")
                        )
                    )
                ]),
                "((a + add((b * c))) + d)"
            ),
            (
                "add(a, b, 1, 2 * 3, 4 + 5, add(6, 7 * 8))",
                Program([
                    ExpressionStatement(
                        token=new_token("add"),
                        expression=new_call(
                            "add",
                            args=[
                                new_ident("a"),
                                new_ident("b"),
                                new_int(1),
                                new_infix(
                                    op="*",
                                    left=new_int(2),
                                    right=new_int(3)
                                ),
                                new_infix(
                                    op="+",
                                    left=new_int(4),
                                    right=new_int(5),
                                ),
                                new_call(
                                    "add",
                                    args=[
                                        new_int(6),
                                        new_infix(
                                            op="*",
                                            left=new_int(7),
                                            right=new_int(8),
                                        )
                                    ]
                                ),
                            ],
                        ),
                    ),
                ]),
                "add(a, b, 1, (2 * 3), (4 + 5), add(6, (7 * 8)))"
            ),
            (
                "add(a + b + c * d / f + g)",
                Program([
                    ExpressionStatement(
                        token=new_token("add"),
                        expression=new_call(
                            "add",
                            args=[
                                new_infix(
                                    op="+",
                                    left=new_infix(
                                        op="+",
                                        left=new_infix(
                                            op="+",
                                            left=new_ident("a"),
                                            right=new_ident("b")
                                        ),
                                        right=new_infix(
                                            op="/",
                                            left=new_infix(
                                                op="*",
                                                left=new_ident("c"),
                                                right=new_ident("d")
                                            ),
                                            right=new_ident("f")
                                        )
                                    ),
                                    right=new_ident("g")
                                )
                            ],
                        ),
                    ),
                ]),
                "add((((a + b) + ((c * d) / f)) + g))"
            )
        ]

        for source, expected, out in cases:
            with self.subTest(source):
                lexer = Lexer(source)
                p = Parser(lexer)
        
                program = p.parse_program()
                self.check_parse_errors(p)
                
                self.assertEqual(program, expected)
                self.assertEqual(str(program), out)

    def test_if(self):
        source = """
if (x < y) {
    x
}
"""
        expected = Program(
            statements=[
                ExpressionStatement(
                    token=new_token("if"),
                    expression=new_if(
                        condition=new_infix(
                            op="<",
                            left=new_ident("x"),
                            right=new_ident("y"),
                        ),
                        consequence=new_block([
                            ExpressionStatement(
                                token=new_token("x"),
                                expression=new_ident("x")
                            ),
                        ])
                    ),
                )
            ]
        )

        lexer = Lexer(source)
        p = Parser(lexer)
        program = p.parse_program()
        self.check_parse_errors(p)
        
        self.assertEqual(program, expected)

    def test_nested_if(self):
        source = """
if (x < y) {
    if (10 > 1) {
        return 10;
    }

    return 1;
}
"""
        expected = Program(
            statements=[
                ExpressionStatement(
                    token=new_token("if"),
                    expression=new_if(
                        condition=new_infix(
                            op="<",
                            left=new_ident("x"),
                            right=new_ident("y"),
                        ),
                        consequence=new_block([
                            ExpressionStatement(
                                token=new_token("if"),
                                expression=new_if(
                                    condition=new_infix(
                                        op=">",
                                        left=new_int(10),
                                        right=new_int(1)
                                    ),
                                    consequence=new_block([
                                        new_return(new_int(10))
                                    ])
                                )
                            ),
                            new_return(new_int(1))
                        ])
                    ),
                )
            ]
        )

        lexer = Lexer(source)
        p = Parser(lexer)
        program = p.parse_program()
        self.check_parse_errors(p)
        
        self.assertEqual(program, expected)

    def test_function(self):
        source = """
fn(x, y) {
    x + y;
}
"""
        expected = Program([
            ExpressionStatement(
                token=new_token("fn"),
                expression=new_fn(
                    parameters=[
                        new_ident("x"),
                        new_ident("y"),
                    ],
                    body=new_block([
                        ExpressionStatement(
                            token=new_token("x"),
                            expression=new_infix(
                                op="+",
                                left=new_ident("x"),
                                right=new_ident("y")
                            )
                        )
                    ])
                )
            )
        ])

        lexer = Lexer(source)
        p = Parser(lexer)
        program = p.parse_program()
        self.check_parse_errors(p)
        
        self.assertEqual(program, expected)

    def test_function_literal_with_name(self):
        source = "let myFunction = fn() { };"

        lex = Lexer(source)
        p = Parser(lex)
        program = p.parse_program()
        self.check_parse_errors(p)

        expected = Program([
            new_let(
                "myFunction", 
                value=new_fn(
                    parameters=[],
                    body=new_block([]),
                    name="myFunction"
                )
            )
        ])

        self.assertEqual(program, expected)

    def test_fn_params(self):
        cases = [
            (
                "fn() {};",
                Program([
                    ExpressionStatement(
                        token=new_token("fn"),
                        expression=new_fn(
                            parameters=[],
                            body=new_block([])
                        )
                    )
                ])
            ),
            (
                "fn(x) {};",
                Program([
                    ExpressionStatement(
                        token=new_token("fn"),
                        expression=new_fn(
                            parameters=[
                                new_ident("x")
                            ],
                            body=new_block([]),
                        )
                    )
                ])
            ),
            (
                "fn(x, y, z) {}",
                Program([
                    ExpressionStatement(
                        token=new_token("fn"),
                        expression=new_fn(
                            parameters=[
                                new_ident("x"),
                                new_ident("y"),
                                new_ident("z")
                            ],
                            body=new_block([])
                        ),
                        
                    )
                ])
            )
        ]

        for source, expected in cases:
            with self.subTest(source):
                lexer = Lexer(source)
                p = Parser(lexer)
        
                program = p.parse_program()
                self.check_parse_errors(p)
                
                self.assertEqual(program, expected)

    def test_call(self):
        source = """
add(1, 2 * 3, 4 + 5);
"""
        expected = Program([
            ExpressionStatement(
                token=new_token("add"),
                expression=new_call(
                    "add",
                    args=[
                        new_int(1),
                        new_infix(
                            op="*",
                            left=new_int(2),
                            right=new_int(3),
                        ),
                        new_infix(
                            op="+",
                            left=new_int(4),
                            right=new_int(5),
                        )
                    ]
                )
            )
        ])

        lexer = Lexer(source)
        p = Parser(lexer)
        program = p.parse_program()
        self.check_parse_errors(p)
        
        self.assertEqual(program, expected)

    def test_array_literal(self):
        source = "[1, 2 * 2, 3 + 3]"

        expected = Program([
            ExpressionStatement(
                token=new_token("["),
                expression=new_array([
                    new_int(1),
                    new_infix(
                        op="*",
                        left=new_int(2),
                        right=new_int(2),
                    ),
                    new_infix(
                        op="+",
                        left=new_int(3),
                        right=new_int(3),
                    )
                ])
            )
        ])

        lexer = Lexer(source)
        p = Parser(lexer)
        program = p.parse_program()
        self.check_parse_errors(p)
        
        self.assertEqual(program, expected)

    def test_array_index(self):
        source = "myArray[1 + 1]"

        expected = Program([
            ExpressionStatement(
                token=new_token("myArray"),
                expression=new_index(
                    left=new_ident("myArray"),
                    index=new_infix(
                        op="+",
                        left=new_int(1),
                        right=new_int(1),
                    )
                )
            )
        ])

        lexer = Lexer(source)
        p = Parser(lexer)
        program = p.parse_program()
        self.check_parse_errors(p)
        
        self.assertEqual(program, expected)

    def test_hash_literal(self):
        cases = [
            (
                '{"one": 1, "two": 2, "three": 3}',
                Program([
                    ExpressionStatement(
                        token=new_token("{"),
                        expression=new_hash([
                            (new_str("one"), new_int(1)),
                            (new_str("two"), new_int(2)),
                            (new_str("three"), new_int(3)),
                        ])
                    )
                ])
            ),
            (
                '{}',
                Program([
                    ExpressionStatement(
                        token=new_token("{"),
                        expression=new_hash([])
                    )
                ])
            ),
            (
                '{"one": 0 + 1, "two": 10 - 8, "three": 15 / 5}',
                Program([
                    ExpressionStatement(
                        token=new_token("{"),
                        expression=new_hash([
                            (
                                new_str("one"), 
                                new_infix(
                                    op="+",
                                    left=new_int(0),
                                    right=new_int(1)
                                )
                            ),
                            (
                                new_str("two"),
                                new_infix(
                                    op="-",
                                    left=new_int(10),
                                    right=new_int(8)
                                )
                            ),
                            (
                                new_str("three"),
                                new_infix(
                                    op="/",
                                    left=new_int(15),
                                    right=new_int(5),
                                )
                            ),
                        ])
                    )
                ])
            )
        ]

        for source, expected in cases:
            with self.subTest(source):
                lexer = Lexer(source)
                p = Parser(lexer)
                program = p.parse_program()
                self.check_parse_errors(p)
                
                self.assertEqual(program, expected)

    def test_quote_unquote(self):
        cases = [
            (
                'quote(unquote(4))',
                Program([
                    ExpressionStatement(
                        token=new_token("quote"),
                        expression=new_call(
                            name="quote",
                            args=[
                                new_call(
                                    name="unquote",
                                    args=[
                                        new_int(4)
                                    ]
                                )
                            ]
                        )
                    )
                ])
            ),
            (
                'quote(unquote(4 + 4))',
                Program([
                    ExpressionStatement(
                        token=new_token("quote"),
                        expression=new_call(
                            name="quote",
                            args=[
                                new_call(
                                    name="unquote",
                                    args=[
                                        new_infix(
                                            op="+",
                                            left=new_int(4),
                                            right=new_int(4)
                                        )
                                    ]
                                )
                            ]
                        )
                    )
                ])
            ),
            (
                'quote(8 + unquote(4 + 4))',
                Program([
                    ExpressionStatement(
                        token=new_token("quote"),
                        expression=new_call(
                            name="quote",
                            args=[
                                new_infix(
                                    op="+",
                                    left=new_int(8),
                                    right=new_call(
                                        name="unquote",
                                        args=[
                                            new_infix(
                                                op="+",
                                                left=new_int(4),
                                                right=new_int(4),
                                            )
                                        ]
                                    )
                                )
                            ]
                        )
                    )
                ])
            ),
            (
                'quote(unquote(4 + 4) + 8)',
                Program([
                    ExpressionStatement(
                        token=new_token("quote"),
                        expression=new_call(
                            name="quote",
                            args=[
                                new_infix(
                                    op="+",
                                    left=new_call(
                                        name="unquote",
                                        args=[
                                            new_infix(
                                                op="+",
                                                left=new_int(4),
                                                right=new_int(4),
                                            )
                                        ]
                                    ),
                                    right=new_int(8),
                                )
                            ]
                        )
                    )
                ])
            )
        ]

        for source, expected in cases:
            with self.subTest(source):
                lexer = Lexer(source)
                p = Parser(lexer)
                program = p.parse_program()
                self.check_parse_errors(p)
                self.assertEqual(program, expected)

    def test_macro_literal(self):
        source = 'macro(x, y) { x + y; }'

        expected = Program([
            new_exp_stmt(
                "macro",
                expression=new_macro(
                    parameters=[
                        new_ident("x"),
                        new_ident("y"),
                    ],
                    body=new_block([
                        new_exp_stmt(
                            token="x",
                            expression=new_infix(
                                op="+",
                                left=new_ident("x"),
                                right=new_ident("y"),
                            )
                        )
                    ]),
                )
            )
        ])

        lexer = Lexer(source)
        p = Parser(lexer)
        program = p.parse_program()
        self.check_parse_errors(p)
        self.assertEqual(program, expected)
        

if __name__ == '__main__':
    unittest.main()