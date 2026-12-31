from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Sequence

from monkey.ast import (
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
    num_locals: int = 0
    num_parameters: int = 0

    def type(self) -> ObjectType:
        return ObjectType.COMPILED_FUNCTION

    def inspect(self) -> str:
        return f"CompiledFunction[{self}]"


@dataclass(slots=True, frozen=True)
class Closure(Object):
    # Closure is created at runtime,
    # so it's not used at compile stage.
    fn: CompiledFunction
    free: list[Object] # similar to Function.env

    def type(self) -> ObjectType:
        return ObjectType.CLOSURE

    def inspect(self) -> str:
        return f"Closure[{self}]"
