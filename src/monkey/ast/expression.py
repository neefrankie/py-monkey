from dataclasses import dataclass, field
from typing import Sequence

from monkey.token import Token

from .base import Expression, BlockStatement

@dataclass(slots=True)
class Identifier(Expression):
    # x, y, add, etc.
    token: Token
    value: str

    def token_literal(self) -> str:
        return self.token.literal

    def __str__(self) -> str:
        return self.value

@dataclass(slots=True)
class IntegerLiteral(Expression):
    token: Token
    value: int

    def token_literal(self) -> str:
        return self.token.literal

    def __str__(self) -> str:
        return str(self.value)

@dataclass(slots=True)
class PrefixExpression(Expression):
    # -5;
    # !foobar;
    # 5 + -10;
    token: Token
    operator: str
    right: Expression | None = None

    def token_literal(self) -> str:
        return self.token.literal

    def __str__(self) -> str:
        return f"({self.operator}{self.right})"

@dataclass(slots=True)
class InfixExpression(Expression):
    # <LOWEST> 5 +<SUM> 5 <LOWEST>;
    # <LOWEST> 5 -<SUM> 5 <LOWEST>;
    # <LOWEST> 5 *<SUM> 5 <LOWEST>;
    #            |
    #          token
    token: Token
    left: Expression
    operator: str
    right: Expression | None = None

    def token_literal(self) -> str:
        return self.token.literal

    def __str__(self) -> str:
        return f"({self.left} {self.operator} {self.right})"

@dataclass(slots=True)
class Boolean(Expression):
    # true;
    # false;
    # let foobar = true;
    # let barfoo = false;
    token: Token
    value: bool

    def token_literal(self) -> str:
        return self.token.literal

    def __str__(self) -> str:
        return str(self.value)


@dataclass(slots=True)
class IfExpression(Expression):
    """
    if (x > y) {
        return x;
    } else {
        return y;
    }
    """
    token: Token # if
    condition: Expression # x > y
    consequence: BlockStatement | None = None # return x
    alternative: BlockStatement | None = None

    def token_literal(self) -> str:
        return self.token.literal

    def __str__(self) -> str:
        out: list[str] = []
        out.append("if")
        out.append(str(self.condition))
        out.append(" ")
        out.append(str(self.consequence))
        if self.alternative is not None:
            out.append("else")
            out.append(str(self.alternative))

        return ''.join(out)

@dataclass(slots=True)
class FunctionLiteral(Expression):
    token: Token # fn
    parameters: Sequence[Identifier] = field(default_factory=list)
    body: BlockStatement | None = None

    def token_literal(self) -> str:
        return self.token.literal

    def __str__(self) -> str:
        out: list[str] = []

        out.append(self.token_literal())
        out.append("(")
        out.append(', '.join([str(p) for p in self.parameters]))
        out.append(") ")
        out.append(str(self.body))
        return ''.join(out)


@dataclass(slots=True)
class CallExpression(Expression):
    token: Token
    function: Expression
    arguments: Sequence[Expression]

    def token_literal(self) -> str:
        return self.token.literal

    def __str__(self) -> str:
        out: list[str] = []

        out.append(str(self.function))
        out.append("(")
        out.append(', '.join([str(p) for p in self.arguments]))
        out.append(")")
        return ''.join(out)

        

    