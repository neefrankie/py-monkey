from monkey.token import (
    Token,
    TokenType,
    lookup_ident,
)

class Lexer:
    WHITESPACE_SET = frozenset([" ", "\t", "\n", "\r"])

    def __init__(self, input: str):
        self.input: str = input
        self.length = len(input)
        self.pos = 0

    @property
    def current_char(self) -> str | None:
        if self.pos >= self.length:
            return None

        return self.input[self.pos]

    def peek_char(self) -> str | None:
        if self.pos + 1 >= len(self.input):
            return None

        return self.input[self.pos + 1]

    def char_at(self, pos: int) -> str | None:
        if pos >= self.length:
            return None

        return self.input[pos]

    def advance(self, step: int = 1):
        self.pos += step

    def read_and_advance(self, n: int) -> str:
        start = self.pos
        self.advance(n)
        return self.input[start:self.pos]

    def skip_space(self, pos: int) -> int:
        start = pos
        while pos < self.length:
            ch = self.input[pos]
            if ch in self.WHITESPACE_SET:
                pos += 1
                continue
            else:
                break

        return pos - start

    def read_identifier(self, pos: int) -> int:
        start = pos
        while pos < self.length:
            if is_letter(self.input[pos]):
                pos += 1
            else:
                break
        return pos - start

    def read_number(self, pos: int) -> int:
        start = pos
        while pos < self.length:
            if is_digit(self.input[pos]):
                pos += 1
            else:
                break

        return pos - start

    def read_string(self, pos: int) -> int:
        start = pos
        while pos < self.length:
            ch = self.input[pos]
            if ch == '"':
                break
            pos += 1

        return pos - start

    def next_token(self) -> Token:

        n = self.skip_space(self.pos)
        self.advance(n)

        ch = self.current_char

        match ch:
            case '=':
                if self.peek_char() == '=':
                    literal = self.read_and_advance(2)
                    return Token(TokenType.EQ, literal)
                else: 
                    self.advance()
                    return Token(TokenType.ASSIGN, ch)
            case '+':
                self.advance()
                return Token(TokenType.PLUS, ch)
            case '-':
                self.advance()
                return Token(TokenType.MINUS, ch)
            case '*':
                self.advance()
                return Token(TokenType.ASTERISK, ch)
            case '/':
                self.advance()
                return Token(TokenType.SLASH, ch)
            case '!':
                if self.peek_char() == '=':
                    literal = self.read_and_advance(2)
                    return Token(TokenType.NOT_EQ, literal)
                else: 
                    self.advance()
                    return Token(TokenType.BANG, ch)
            case '<':
                self.advance()
                return Token(TokenType.LT, ch)
            case '>':
                self.advance()
                return Token(TokenType.GT, ch)
            case ',':
                self.advance()
                return Token(TokenType.COMMA, ch)
            case ';':
                self.advance()
                return Token(TokenType.SEMICOLON, ch)
            case ':':
                self.advance()
                return Token(TokenType.COLON, ch)
            case '(':
                self.advance()
                return Token(TokenType.LPAREN, ch)
            case ')':
                self.advance()
                return Token(TokenType.RPAREN, ch)
            case '{':
                self.advance()
                return Token(TokenType.LBRACE, ch)
            case '}':
                self.advance()
                return Token(TokenType.RBRACE, ch)
            case '[':
                self.advance()
                return Token(TokenType.LBRACKET, ch)
            case ']':
                self.advance()
                return Token(TokenType.RBRACKET, ch)
            case '"':
                self.advance()
                n = self.read_string(self.pos)
                s = self.read_and_advance(n)
                self.advance() # skip second "
                return Token(TokenType.STRING, s)
            case None:
                self.advance()
                return Token(TokenType.EOF, '')
            case _:
                if is_letter(ch):
                    n = self.read_identifier(self.pos)
                    ident = self.read_and_advance(n)
                    return Token(
                        lookup_ident(ident),
                        ident
                    )
                elif is_digit(ch):
                    n = self.read_number(self.pos)
                    num = self.read_and_advance(n)
                    return Token(
                        TokenType.INT,
                        num
                    )
                else:
                    self.advance()
                    return Token(
                        TokenType.ILLEGAL,
                        ch
                    )

    def __iter__(self):
        return self

    def __next__(self) -> Token:
        token = self.next_token()
        if token.type == TokenType.EOF:
            raise StopIteration

        return token

def is_letter(ch: str) -> bool:
    return 'a' <= ch <= 'z' or 'A' <= ch <= 'Z' or ch == '_'

def is_digit(ch: str) -> bool:
    return '0' <= ch <= '9'