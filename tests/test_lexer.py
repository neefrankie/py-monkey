import unittest

from monkey.token import TokenType, Token
from monkey.lexer import Lexer

class TestLexer(unittest.TestCase):
    def test_token_1(self):
        source = '=+(){},;'

        expected_tokens = [
            Token(TokenType.ASSIGN, '='),
            Token(TokenType.PLUS, '+'),
            Token(TokenType.LPAREN, '('),
            Token(TokenType.RPAREN, ')'),
            Token(TokenType.LBRACE, '{'),
            Token(TokenType.RBRACE, '}'),
            Token(TokenType.COMMA, ','),
            Token(TokenType.SEMICOLON, ';'),
            Token(TokenType.EOF, ''),
        ]

        lexer = Lexer(source)
        for expected in expected_tokens:
            actual = lexer.next_token()
            self.assertEqual(actual, expected)

    def test_token_2(self):
        source = """
let five = 5;
let ten = 10;
let add = fn(x, y) {
    x + y;
};

let result = add(five, ten);
""".strip()
        expected_tokens = [
            Token(TokenType.LET, 'let'),
            Token(TokenType.IDENT, 'five'),
            Token(TokenType.ASSIGN, '='),
            Token(TokenType.INT, '5'),
            Token(TokenType.SEMICOLON, ';'),
            Token(TokenType.LET, 'let'),
            Token(TokenType.IDENT, 'ten'),
            Token(TokenType.ASSIGN, '='),
            Token(TokenType.INT, '10'),
            Token(TokenType.SEMICOLON, ';'),
            Token(TokenType.LET, 'let'),
            Token(TokenType.IDENT, 'add'),
            Token(TokenType.ASSIGN, '='),
            Token(TokenType.FUNCTION, 'fn'),
            Token(TokenType.LPAREN, '('),
            Token(TokenType.IDENT, 'x'),
            Token(TokenType.COMMA, ','),
            Token(TokenType.IDENT, 'y'),
            Token(TokenType.RPAREN, ')'),
            Token(TokenType.LBRACE, '{'),
            Token(TokenType.IDENT, 'x'),
            Token(TokenType.PLUS, '+'),
            Token(TokenType.IDENT, 'y'),
            Token(TokenType.SEMICOLON, ';'),
            Token(TokenType.RBRACE, '}'),
            Token(TokenType.SEMICOLON, ';'),
            Token(TokenType.LET, 'let'),
            Token(TokenType.IDENT, 'result'),
            Token(TokenType.ASSIGN, '='),
            Token(TokenType.IDENT, 'add'),
            Token(TokenType.LPAREN, '('),
            Token(TokenType.IDENT, 'five'),
            Token(TokenType.COMMA, ','),
            Token(TokenType.IDENT, 'ten'),
            Token(TokenType.RPAREN, ')'),
            Token(TokenType.SEMICOLON, ';'),
            Token(TokenType.EOF, ''),
        ]

        lexer = Lexer(source)
        for expected in expected_tokens:
            actual = lexer.next_token()
            self.assertEqual(actual, expected)

    def test_token_3(self):
        source = """
!-/*5;
5 < 10 > 5;
""".strip()
        expected_tokens = [
            Token(TokenType.BANG, '!'),
            Token(TokenType.MINUS, '-'),
            Token(TokenType.SLASH, '/'),
            Token(TokenType.ASTERISK, '*'),
            Token(TokenType.INT, '5'),
            Token(TokenType.SEMICOLON, ';'),
            Token(TokenType.INT, '5'),
            Token(TokenType.LT, '<'),
            Token(TokenType.INT, '10'),
            Token(TokenType.GT, '>'),
            Token(TokenType.INT, '5'),
            Token(TokenType.SEMICOLON, ';'),
            Token(TokenType.EOF, '')
        ]

        lexer = Lexer(source)
        for expected in expected_tokens:
            actual = lexer.next_token()
            self.assertEqual(actual, expected)

    def test_token_4(self):
        source = """        
if (5 < 10) {
    return true;
} else {
    return false;
}
""".strip()
        expected_tokens = [
            Token(TokenType.IF, 'if'),
            Token(TokenType.LPAREN, '('),
            Token(TokenType.INT, '5'),
            Token(TokenType.LT, '<'),
            Token(TokenType.INT, '10'),
            Token(TokenType.RPAREN, ')'),
            Token(TokenType.LBRACE, '{'),
            Token(TokenType.RETURN, 'return'),
            Token(TokenType.TRUE, 'true'),
            Token(TokenType.SEMICOLON, ';'),
            Token(TokenType.RBRACE, '}'),
            Token(TokenType.ELSE, 'else'),
            Token(TokenType.LBRACE, '{'),
            Token(TokenType.RETURN, 'return'),
            Token(TokenType.FALSE, 'false'),
            Token(TokenType.SEMICOLON, ';'),
            Token(TokenType.RBRACE, '}'),
            Token(TokenType.EOF, ''),
        ]

        lexer = Lexer(source)
        for expected in expected_tokens:
            actual = lexer.next_token()
            self.assertEqual(actual, expected)

    def test_token_5(self):
        source = """
10 == 10;
10 != 9;
"""
        expected_tokens = [
            Token(TokenType.INT, '10'),
            Token(TokenType.EQ, '=='),
            Token(TokenType.INT, '10'),
            Token(TokenType.SEMICOLON, ';'),
            Token(TokenType.INT, '10'),
            Token(TokenType.NOT_EQ, '!='),
            Token(TokenType.INT, '9'),
            Token(TokenType.SEMICOLON, ';'),
            Token(TokenType.EOF, ''),
        ]

        lexer = Lexer(source)
        for expected_token in expected_tokens:
            token = lexer.next_token()
            self.assertEqual(token, expected_token)

    def test_string(self):
        source = """
"foobar"
"foo bar"
"""
        expected_tokens = [
            Token(TokenType.STRING, "foobar"),
            Token(TokenType.STRING, "foo bar"),
        ]

        lexer = Lexer(source)
        for expected_token in expected_tokens:
            token = lexer.next_token()
            self.assertEqual(token, expected_token)

    def test_array(self):
        source = "[1, 2];"

        expected_tokens = [
            Token(TokenType.LBRACKET, "["),
            Token(TokenType.INT, "1"),
            Token(TokenType.COMMA, ","),
            Token(TokenType.INT, "2"),
            Token(TokenType.RBRACKET, "]"),
            Token(TokenType.SEMICOLON, ";"),
            Token(TokenType.EOF, ""),
        ]

        lexer = Lexer(source)
        for expected_token in expected_tokens:
            token = lexer.next_token()
            self.assertEqual(token, expected_token)

    def test_hash(self):
        source = '{"foo": "bar"}'
        expected_tokens = [
            Token(TokenType.LBRACE, "{"),
            Token(TokenType.STRING, "foo"),
            Token(TokenType.COLON, ":"),
            Token(TokenType.STRING, "bar"),
            Token(TokenType.RBRACE, "}"),
        ]

        lexer = Lexer(source)
        for expected_token in expected_tokens:
            token = lexer.next_token()
            self.assertEqual(token, expected_token)

    def test_macro(self):
        source = "macro(x, y) { x + y }"
        expected = [
            Token(TokenType.MACRO, "macro"),
            Token(TokenType.LPAREN, "("),
            Token(TokenType.IDENT, "x"),
            Token(TokenType.COMMA, ","),
            Token(TokenType.IDENT, "y"),
            Token(TokenType.RPAREN, ")"),
            Token(TokenType.LBRACE, "{"),
            Token(TokenType.IDENT, "x"),
            Token(TokenType.PLUS, "+"),
            Token(TokenType.IDENT, "y"),
            Token(TokenType.RBRACE, "}"),
            Token(TokenType.EOF, ""),
        ]

        lexer = Lexer(source)
        for expected_token in expected:
            token = lexer.next_token()
            self.assertEqual(token, expected_token)


        

if __name__ == '__main__':
    unittest.main()