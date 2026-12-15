import unittest

from monkey.lexer import Lexer
from monkey.parser import Parser

class TestParser(unittest.TestCase):
    def test_let_statement(self):
        source = """
let x = 5;
let y = 10;
let foobar = 838383;
"""
        lexer = Lexer(source)

        p = Parser(lexer)

        program = p.parse_program()
        assert program is not None

        self.assertEqual(len(program.statements), 3)
        

if __name__ == '__main__':
    unittest.main()