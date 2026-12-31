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
class StringLiteral(Expression):
    token: Token
    value: str

    def token_literal(self) -> str:
        return self.token.literal

    def __str__(self) -> str:
        return self.value

@dataclass(slots=True)
class BooleanLiteral(Expression):
    # true;
    # false;
    # let foobar = true;
    # let barfoo = false;
    token: Token
    value: bool

    def token_literal(self) -> str:
        return self.token.literal

    def __str__(self) -> str:
        return str(self.value).lower()

@dataclass(slots=True)
class PrefixExpression(Expression):
    # -5;
    # !foobar;
    # 5 + -10;
    token: Token
    operator: str
    right: Expression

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
    right: Expression

    def token_literal(self) -> str:
        return self.token.literal

    def __str__(self) -> str:
        return f"({self.left} {self.operator} {self.right})"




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
    consequence: BlockStatement # return x
    alternative: BlockStatement | None = None

    def token_literal(self) -> str:
        return self.token.literal

    def __str__(self) -> str:
        out: list[str] = []
        out.append("if")
        out.append(" ")
        out.append(f"({str(self.condition)})")
        out.append(" ")
        out.append(str(self.consequence))
        if self.alternative is not None:
            out.append("else")
            out.append(str(self.alternative))

        return ''.join(out)

@dataclass(slots=True)
class FunctionLiteral(Expression):
    """
    fn <arg list> <block statement>
    (<arg1>, <arg2>, <arg3>, ...)
    
    fn(x, y) {
        return x + y;
    }
    fn() {
        return foobar + barfoo;
    }
    let myFunction = fn(x, y) {
        x + y;
    };
    fn() {
        return fn(x, y) {
            return x > y;
        }
    }
    """
    token: Token # fn
    body: BlockStatement # function body should not be None even if it's empty since parsing block statement will never return None.
    parameters: Sequence[Identifier] = field(default_factory=list)
    name: str = ''
    

    def token_literal(self) -> str:
        return self.token.literal

    def __str__(self) -> str:
        out: list[str] = []

        out.append(self.token_literal())
        if self.name:
            out.append(f"<{self.name}>")
        out.append("(")
        out.append(', '.join([str(p) for p in self.parameters]))
        out.append(") ")
        out.append(str(self.body))
        return ''.join(out)


@dataclass(slots=True)
class CallExpression(Expression):
    """
    An infix expression representing a function call.

    add(2, 3)
    <expression>(<expression, <expression>>)
    """
    token: Token # (
    function: Expression # identifier or functiona literal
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


@dataclass(slots=True)
class ArrayLiteral(Expression):
    """
    Parses array.

    [1, 2, 3 + 3, fn(x) { x }, add(2, 2)]
    """
    token: Token # [
    elements: Sequence[Expression]

    def token_literal(self) -> str:
        return self.token.literal

    def __str__(self) -> str:
        result: list[str] = []
        result.append("[")
        result.append(', '.join(str(e) for e in self.elements))
        result.append(']')

        return ''.join(result)

@dataclass(slots=True)
class IndexExpression(Expression):
    """
    Parse array call.

    <expression>[<expression>]

    [1, 2, 3, 4][2];
    let myArray = [1, 2, 3, 4];
    myArray[2];
    myArray[2 + 1];
    returnsArray()[1];
    """
    token: Token # [
    left: Expression # indentifier, array literal, function call
    index: Expression # any expression, but should produce an int.

    def token_literal(self) -> str:
        return self.token.literal

    def __str__(self) -> str:
        result: list[str] = []
        result.append('(')
        result.append(str(self.left))
        result.append(str(self.index))
        result.append('])')

        return ''.join(result)

@dataclass(slots=True)
class HashLiteral(Expression):
    token: Token # '{'
    pairs: tuple[tuple[Expression, Expression], ...]

    def token_literal(self) -> str:
        return self.token.literal

    def __str__(self) -> str:
        out: list[str] = []
        out.append("{")
        out.append("".join([f"{k}:{v}" for k, v in self.pairs]))
        out.append("}")
        return "".join(out)

@dataclass(slots=True)
class MacroLiteral(Expression):
    # parse macro definition
    token: Token # 'macro'
    parameters: Sequence[Identifier]
    body: BlockStatement | None

    def token_literal(self) -> str:
        return self.token.literal

    def __str__(self) -> str:
        out: list[str] = []
        out.append(self.token_literal())
        out.append("(")
        out.append(', '.join(str(p) for p in self.parameters))
        out.append(") ")
        out.append(str(self.body))

        return ''.join(out)