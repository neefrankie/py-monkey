from typing import Sequence
import unittest

from monkey.token import Token, TokenType, lookup_ident
from monkey.lexer import Lexer, is_digit, is_letter
from monkey.parser import Parser
from monkey.ast import (
    Expression,
    Statement,
    Program,
    LetStatement,
    Identifier,
    IntegerLiteral,
    ReturnStatement,
    ExpressionStatement,
    PrefixExpression,
    InfixExpression,
    Boolean,
    IfExpression,
    BlockStatement,
    FunctionLiteral,
    CallExpression,
)

token_maps: dict[str, TokenType] = {
    '=': TokenType.ASSIGN,
    '==': TokenType.EQ,
    '+': TokenType.PLUS,
    '-': TokenType.MINUS,
    '!': TokenType.BANG,
    '!=': TokenType.NOT_EQ,
    '/': TokenType.SLASH,
    '*': TokenType.ASTERISK,
    '<': TokenType.LT,
    '>': TokenType.GT,
    ';': TokenType.SEMICOLON,
    '(': TokenType.LPAREN,
    ')': TokenType.RPAREN,
    ',': TokenType.COMMA,
    '+': TokenType.PLUS,
    '{': TokenType.LBRACE,
    '}': TokenType.RBRACE,
    '': TokenType.EOF,
}

def new_token(s: str) -> Token:
    if s in token_maps:
        return Token(
            type=token_maps[s],
            literal=s
        )

    if all(is_letter(ch) for ch in s):
        return Token(
            type=lookup_ident(s),
            literal=s
        )
    elif all(is_digit(ch) for ch in s):
        return Token(
            type=TokenType.INT,
            literal=s,
        )
    else:
        return Token(
            type=TokenType.ILLEGAL,
            literal=s,
        )

def new_let(name: str, value: Expression) -> LetStatement:
    return LetStatement(
        token=new_token("let"),
        name=new_ident(name),
        value=value
    )

def new_infix(op: str, left: Expression, right: Expression) -> InfixExpression:
    return InfixExpression(
        token=new_token(op),
        operator=op,
        left=left,
        right=right,
    )

def new_int(value: int) -> IntegerLiteral:
    return IntegerLiteral(
        token=new_token(str(value)),
        value=value,
    )

def new_prefix(op: str, right: Expression) -> PrefixExpression:
    return PrefixExpression(
        token=new_token(op),
        operator=op,
        right=right
    )

def new_ident(value: str):
    return Identifier(
        token=new_token(value),
        value=value,
    )

def new_bool(value: bool) -> Boolean:
    if value:
        return Boolean(
            token=Token(TokenType.TRUE, "true"),
            value=True
        )

    return Boolean(
        token=Token(TokenType.FALSE, "false"),
        value=False
    )

def new_if(
    condition: Expression, 
    consequence:  BlockStatement,
    alternative: BlockStatement | None = None,
) -> IfExpression:
    return IfExpression(
        token=new_token("if"),
        condition=condition,
        consequence=consequence,
        alternative=alternative,
    )

def new_block(statements: list[Statement]) -> BlockStatement:
    return BlockStatement(
        token=new_token("{"),
        statements=statements,
    )

def new_fn(
    parameters: list[Identifier],
    body: BlockStatement
) -> FunctionLiteral:
    return FunctionLiteral(
        token=new_token("fn"),
        parameters=parameters,
        body=body,
    )

def new_call(name: str, args: Sequence[Expression]) -> CallExpression:
    return CallExpression(
        token=new_token('('),
        function=new_ident(name),
        arguments=args,
    )

def new_return(value: Expression | None) -> ReturnStatement:
    return ReturnStatement(
        token=new_token("return"),
        return_value=value,
    )

class TestUnit(unittest.TestCase):
    def test_advance(self):
        source = """
let x = 5;
let y = 10;
let foobar = 838383;
"""
        lexer = Lexer(source)

        p = Parser(lexer)

        expected = [
            Token(TokenType.LET, "let"),
            Token(TokenType.IDENT, "x"),
            Token(TokenType.ASSIGN, "="),
            Token(TokenType.INT, "5"),
            Token(TokenType.SEMICOLON, ";"),
            Token(TokenType.LET, "let"),
            Token(TokenType.IDENT, "y"),
            Token(TokenType.ASSIGN, "="),
            Token(TokenType.INT, "10"),
            Token(TokenType.SEMICOLON, ";"),
            Token(TokenType.LET, "let"),
            Token(TokenType.IDENT, "foobar"),
            Token(TokenType.ASSIGN, "="),
            Token(TokenType.INT, "838383"),
            Token(TokenType.SEMICOLON, ";"),
        ]

        for exp in expected:
            self.assertEqual(p.current_token, exp)
            p.advance()

    def test_primitive_prefix(self):
        cases = [
            (
                "x",
                new_ident("x")
            ),
            (
                "5",
                new_int(5),
            ),
            
            (
                "true",
                new_bool(True)
            ),
            (
                "false",
                new_bool(False)
            ),
            (
                "!true",
                new_prefix(
                    op="!",
                    right=new_bool(True)
                ),
            ),
            (
                "-5",
                new_prefix(
                    op="-", 
                    right=new_int(5)
                )
            ),
        ]

        for source, expected in cases:
            with self.subTest(source):
                lexer = Lexer(source)
                p = Parser(lexer)

                actual = p.parse_prefix_expression()

                self.assertEqual(actual, expected)

    def test_grouped(self):
        cases = [
            (
                "(5)",
                new_int(5),
            ),
            (
                "(5 + 5)",
                new_infix(
                    op="+",
                    left=new_int(5),
                    right=new_int(5),
                ),
            )
        ]

        for source, expected in cases:
            with self.subTest(source):
                lexer = Lexer(source)
                p = Parser(lexer)

                actual = p.parse_grouped_expression()

                self.assertEqual(actual, expected)

    def test_block(self):
        cases = [
            (
                "{ 5 }",
                new_block([
                    ExpressionStatement(
                        token=new_token("5"),
                        expression=new_int(5)
                    )
                ]),
            ),
            (
                "{ let x = 5; return x; }",
                new_block([
                    new_let(
                        name="x",
                        value=new_int(5)
                    ),
                    new_return(
                        value=new_ident("x")
                    )
                ]),
            )
        ]

        for source, expected in cases:
            with self.subTest(source):
                lexer = Lexer(source)
                p = Parser(lexer)
                actual = p.parse_block_statement()
                self.assertEqual(actual, expected)

    def test_if_else(self):
        source = """
if (x < y) {
    let x = 5;
} else {
    return y;
}
"""     
        expected = new_if(
            condition=new_infix(
                left=new_ident("x"),
                op="<",
                right=new_ident("y"),
            ),
            consequence=new_block([
                new_let("x", new_int(5)),
            ]),
            alternative=new_block([
                new_return(new_ident("y")),
            ]),
        )
        lexer = Lexer(source)
        p = Parser(lexer)
        actual = p.parse_if_expression()
        self.assertEqual(actual, expected)
                

class TestParser(unittest.TestCase):
    def check_parse_errors(self, p: Parser):
        errors = p.errors()
        if len(errors) == 0:
            return

        print(f'parser has {len(errors)} errors')
        for msg in errors:
            print(f'parser error: {msg}')

        self.fail()


    def test_let(self):
        source = """
let x = 5;
let y = 10;
let foobar = 838383;
"""
        lexer = Lexer(source)

        p = Parser(lexer)

        actual = p.parse_program()
        self.check_parse_errors(p)

        expected = Program(
            statements=[
                LetStatement(
                    token=Token(TokenType.LET, "let"),
                    name=Identifier(
                        Token(TokenType.IDENT, "x"),
                        "x"
                    ),
                    value=IntegerLiteral(
                        token=Token(TokenType.INT, "5"),
                        value=5,
                    )
                ),
                LetStatement(
                    token=Token(TokenType.LET, "let"),
                    name=Identifier(
                        Token(TokenType.IDENT, "y"),
                        "y"
                    ),
                    value=IntegerLiteral(
                        token=Token(TokenType.INT, "10"),
                        value=10,
                    )
                ),
                LetStatement(
                    token=Token(TokenType.LET, "let"),
                    name=Identifier(
                        Token(TokenType.IDENT, "foobar"),
                        "foobar"
                    ),
                    value=IntegerLiteral(
                        token=Token(TokenType.INT, "838383"),
                        value=838383,
                    )
                )
            ]
        )

        self.assertEqual(actual, expected)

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
        

if __name__ == '__main__':
    unittest.main()