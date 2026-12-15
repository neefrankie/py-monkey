from monkey.token import (
    TokenType, Token,
)
from monkey.lexer import Lexer
from monkey.ast import (
    Expression,
    IntegerLiteral,
    InfixExpression,
)

from .precedence import Precedence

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
        case _:
            return Precedence.LOWEST
        
class InfixParser:
    """
    Exmperiment implementation of infix parser using stacks.
    """
    def __init__(self, lexer: Lexer):
        self.lexer = lexer
        
        self.current_token = self.lexer.next_token()
        self.peek_token = self.lexer.next_token()
        
        self.exp_stack: list[Expression] = []
        self.operator_stack: list[Token] = []

    def advance(self):
        self.current_token = self.peek_token
        self.peek_token = self.lexer.next_token()

    def _reduce_top(self):
        op = self.operator_stack.pop()
        right = self.exp_stack.pop()
        left = self.exp_stack.pop()
        self.exp_stack.append(
            InfixExpression(
                token=op,
                left=left,
                operator=op.literal,
                right=right,
            )
        )

    def _can_reduce(self, incoming_prec: Precedence) -> bool:
        if not self.operator_stack:
            return False
        top = self.operator_stack[-1]
        if top.type == TokenType.LPAREN:
            return False

        return get_precedence(top.type) >= incoming_prec
        
    def parse(self):
        while self.current_token.type != TokenType.EOF:
            tok = self.current_token

            match self.current_token.type:
                case TokenType.INT:
                    self.exp_stack.append(
                        IntegerLiteral(
                            token=tok,
                            value=int(tok.literal)
                        )
                    )
                    self.advance()

                case (
                    TokenType.PLUS 
                    | TokenType.MINUS 
                    | TokenType.ASTERISK 
                    | TokenType.SLASH
                    | TokenType.EQ
                    | TokenType.NOT_EQ
                    | TokenType.LT
                    | TokenType.GT
                ):
                    incoming_prec = get_precedence(tok.type)
                    while self._can_reduce(incoming_prec):
                        self._reduce_top()
                    self.operator_stack.append(tok)
                    self.advance()

                case TokenType.LPAREN:
                    self.operator_stack.append(tok)
                    self.advance()
                case TokenType.RPAREN:
                    while (
                        self.operator_stack
                        and self.operator_stack[-1].type != TokenType.LPAREN
                    ):
                        self._reduce_top()
                    if self.operator_stack and self.operator_stack[-1].type == TokenType.LPAREN:
                        self.operator_stack.pop()
                    self.advance()
                case _:
                    self.advance()

        while self.operator_stack:
            if self.operator_stack[-1].type == TokenType.LPAREN:
                self.operator_stack.pop()
                continue
            self._reduce_top()

        return self.exp_stack[-1] if self.exp_stack else None

