from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Sequence

from monkey.ast import (
    Node,
    Identifier,
    BlockStatement,
)
from monkey.code import (
    Instructions,
)
from .object import (
    Object,
    ObjectType,
    Environment,
)



@dataclass(slots=True, frozen=True)
class Function(Object):
    parameters: Sequence[Identifier]
    body: BlockStatement | None
    env: Environment

    def type(self) -> ObjectType:
        return ObjectType.FUNCTION

    def inspect(self) -> str:
        out: list[str] = []

        out.append('fn')
        out.append('(')
        out.append(', '.join(str(p) for p in self.parameters))
        out.append(') ')
        out.append("{\n")
        if self.body is not None:
            out.append(str(self.body))
        out.append("\n}")

        return ''.join(out)

@dataclass(slots=True, frozen=True)
class CompiledFunction(Object):
    instructions: Instructions
    num_locals: int
    num_parameters: int = 0

    def type(self) -> ObjectType:
        return ObjectType.COMPILED_FUNCTION

    def inspect(self) -> str:
        return f"CompiledFunction[{self}]"

@dataclass(slots=True, frozen=True)
class Macro(Object):
    parameters: Sequence[Identifier]
    body: BlockStatement | None
    env: Environment

    def type(self) -> ObjectType:
        return ObjectType.MACRO

    def inspect(self) -> str:
        out: list[str] = []

        out.append('macro')
        out.append('(')
        out.append(', '.join(str(p) for p in self.parameters))
        out.append(') ')
        out.append("{\n")
        if self.body is not None:
            out.append(str(self.body))
        out.append("\n}")

        return ''.join(out)

class BuiltInFn(Object, ABC):
    @abstractmethod
    def __call__(self, *args: Object) -> Object:
        pass

    def type(self) -> ObjectType:
        return ObjectType.BUILTIN

    def inspect(self) -> str:
        return "builtin function"

@dataclass(slots=True, frozen=True)
class Quote(Object):
    node: Node

    def type(self) -> ObjectType:
        return ObjectType.QUOTE

    def inspect(self) -> str:
        return f'QUOTE({self.node})'