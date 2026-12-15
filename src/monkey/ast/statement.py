from dataclasses import dataclass

from monkey.token import Token

from .base import Statement, Expression
from .expression import Identifier


@dataclass(slots=True)
class LetStatement(Statement):
    # let x = 5;
    token: Token # let
    name: Identifier # x
    value: Expression | None = None

    def token_literal(self) -> str:
        return self.token.literal

    def __str__(self) -> str:
        out: list[str] = []
        out.append(self.token_literal() + ' ') # let
        out.append(str(self.name))
        out.append(' = ')

        if self.value is not None:
            out.append(str(self.value))

        out.append(';')
        return ''.join(out)



@dataclass(slots=True)
class ReturnStatement(Statement):
    # return 5;
    token: Token
    return_value: Expression | None = None

    def token_literal(self) -> str:
        return self.token.literal

    def __str__(self) -> str:
        out: list[str] = []
        out.append(self.token_literal() + ' ')

        if self.return_value is not None:
            out.append(str(self.return_value))

        out.append(';')

        return ''.join(out)

@dataclass(slots=True)
class ExpressionStatement(Statement):
    """
    Wrapper for expression
    """
    token: Token
    expression: Expression | None = None

    def token_literal(self) -> str:
        return self.token.literal

    def __str__(self) -> str:
        if self.expression is not None:
            return str(self.expression)

        return ''


