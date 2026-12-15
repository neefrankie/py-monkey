import unittest

from monkey.parser.infix_stack import InfixParser
from monkey.lexer import Lexer

class TestInfixParser(unittest.TestCase):
    def test_parse(self):
        lexer = Lexer("5 + 5 * 4")
        parser = InfixParser(lexer)
        program = parser.parse()
        print(program)

    def test_paren(self):
        lexer = Lexer("(5 + 5) * 4")
        parser = InfixParser(lexer)
        program = parser.parse()
        print(program)

if __name__ == '__main__':
    unittest.main()