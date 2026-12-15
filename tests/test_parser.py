import unittest

from monkey.token import Token, TokenType
from monkey.lexer import Lexer
from monkey.parser import Parser
from monkey.ast import (
    Program,
    LetStatement,
    Identifier,
    IntegerLiteral,
)

class TestParser(unittest.TestCase):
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

    def check_parse_errors(self, p: Parser):
        errors = p.errors()
        if len(errors) == 0:
            return

        print(f'parser has {len(errors)} errors')
        for msg in errors:
            print(f'parser error: {msg}')

        self.fail()


    def test_let_statement(self):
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
        

if __name__ == '__main__':
    unittest.main()