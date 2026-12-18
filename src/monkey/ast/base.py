from abc import ABC, abstractmethod
from dataclasses import dataclass, field

from monkey.token import Token


class Node(ABC):
    @abstractmethod
    def token_literal(self) -> str:
        pass

class Statement(Node, ABC):
    pass

class Expression(Node, ABC):
    pass

@dataclass(slots=True)
class Program(Node):
    statements: list[Statement] = field(default_factory=list)

    def token_literal(self) -> str:
        if len(self.statements) > 0:
            return self.statements[0].token_literal()
        return ''

    def __str__(self) -> str:
        return ''.join(str(s) for s in self.statements)


@dataclass(slots=True)
class BlockStatement(Statement):
    token: Token # {
    statements: list[Statement] = field(default_factory=list)

    def token_literal(self) -> str:
        return self.token.literal

    def __str__(self) -> str:
        result = ';\n'.join(str(s) for s in self.statements)
        if len(self.statements) > 0:
            result += ';'
        return result