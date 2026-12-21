from dataclasses import dataclass
from enum import StrEnum


class TokenType(StrEnum):
    ILLEGAL = 'ILLEGAL'
    EOF = 'EOF'

    # Identifiers + literals
    IDENT = 'IDENT'
    INT = 'INT'
    STRING = 'STRING'

    # Operators
    ASSIGN = '='
    PLUS = '+'
    MINUS = '-'
    ASTERISK = '*'
    SLASH = '/'
    BANG = '!'
    LT = '<'
    GT = '>'
    EQ = '=='
    NOT_EQ = '!='

    # Separators
    COMMA = ','
    SEMICOLON = ';'
    COLON = ':'

    LPAREN = '('
    RPAREN = ')'
    LBRACE = '{'
    RBRACE = '}'
    LBRACKET = '['
    RBRACKET = ']'

    # Keywords
    FUNCTION = 'FUNCTION'
    LET = 'LET'
    TRUE = 'TRUE'
    FALSE = 'FALSE'
    IF = 'IF'
    ELSE = 'ELSE'
    RETURN = 'RETURN'

    MACRO = 'MACRO'

@dataclass(slots=True, frozen=True)
class Token:
    type: TokenType
    literal: str

    def __str__(self) -> str:
        return f'{self.type.name}({self.literal})'

def lookup_ident(ident: str) -> TokenType:
    match ident:
        case 'fn':
            return TokenType.FUNCTION
        case 'let':
            return TokenType.LET
        case 'true':
            return TokenType.TRUE
        case 'false':
            return TokenType.FALSE
        case 'if':
            return TokenType.IF
        case 'else':
            return TokenType.ELSE
        case 'return':
            return TokenType.RETURN
        case "macro":
            return TokenType.MACRO
        case _:
            return TokenType.IDENT