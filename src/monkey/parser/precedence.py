from enum import IntEnum

from monkey.token import TokenType

class Precedence(IntEnum):
    LOWEST = 1 
    EQUALS = 2 # ==
    LESSGREATER = 3 # > or <
    SUM = 4 # +
    PRODUCT = 5 # *
    PREFIX = 6 # -X or !X
    CALL = 7 # myFunction(X)
    INDEX = 8 # array[index]

def get_precedence(token_type: TokenType) -> Precedence:
    match token_type:
        case TokenType.EQ | TokenType.NOT_EQ:
            return Precedence.EQUALS
        case TokenType.LT | TokenType.GT:
            return Precedence.LESSGREATER
        case TokenType.PLUS | TokenType.MINUS:
            return Precedence.SUM
        case TokenType.SLASH | TokenType.ASTERISK:
            return Precedence.PRODUCT
        case TokenType.LPAREN:
            return Precedence.CALL
        case TokenType.LBRACKET:
            return Precedence.INDEX
        case _:
            return Precedence.LOWEST