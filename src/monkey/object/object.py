from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import StrEnum
from typing import NamedTuple, Optional, Sequence

from monkey.ast import (
    Node,
    Identifier,
    BlockStatement,
)

class ObjectType(StrEnum):
    INTEGER = "INTEGER"
    BOOLEAN = "BOOLEAN"
    NULL = "NULL"
    RETURN_VALUE = "RETURN_VALUE"
    ERROR = "ERROR"
    FUNCTION = "FUNCTION"
    STRING = "STRING"
    BUILTIN = "BUILTIN"
    ARRAY = "ARRAY"
    HASH = "HASH"
    QUOTE = "QUOTE"
    MACRO = "MACRO"

class HashKey(NamedTuple):
    type: ObjectType
    value: int


class Hashable(ABC):
    @abstractmethod
    def hash_key(self) -> HashKey:
        pass



class Object(ABC):
    @abstractmethod
    def type(self) -> ObjectType:
        pass

    @abstractmethod
    def inspect(self) -> str:
        pass

@dataclass(slots=True)
class Environment:
    store: dict[str, Object] = field(default_factory=dict)
    outer: Optional['Environment'] = None

    def get(self, name: str) -> Object | None:
        if name in self.store:
            return self.store[name]

        if self.outer:
            return self.outer.get(name)

        return None

    def set(self, name: str, value: Object) -> Object:
        self.store[name] = value
        return value

@dataclass(slots=True, frozen=True)
class Integer(Object, Hashable):
    value: int

    def type(self) -> ObjectType:
        return ObjectType.INTEGER

    def inspect(self) -> str:
        return str(self.value)

    def hash_key(self) -> HashKey:
        return HashKey(
            type=self.type(),
            value=self.value
        )

@dataclass(slots=True, frozen=True)
class String(Object, Hashable):
    value: str

    def type(self) -> ObjectType:
        return ObjectType.STRING

    def inspect(self) -> str:
        return self.value
    
    def hash_key(self) -> HashKey:
        return HashKey(
            type=self.type(),
            value=hash(self.value)
        )
    
@dataclass(slots=True, frozen=True)
class Boolean(Object, Hashable):
    value: bool

    def type(self) -> ObjectType:
        return ObjectType.BOOLEAN

    def inspect(self) -> str:
        return str(self.value).lower()

    def hash_key(self) -> HashKey:
        value = 1 if self.value else 0

        return HashKey(
            type=self.type(),
            value=value,
        )

@dataclass(slots=True, frozen=True)
class Null(Object):
    def type(self) -> ObjectType:
        return ObjectType.NULL

    def inspect(self) -> str:
        return "null"

@dataclass(slots=True, frozen=True)
class ReturnValue(Object):
    value: Object

    def type(self) -> ObjectType:
        return ObjectType.RETURN_VALUE

    def inspect(self) -> str:
        return self.value.inspect()

@dataclass(slots=True, frozen=True)
class Error(Object):
    message: str

    def type(self) -> ObjectType:
        return ObjectType.ERROR

    def inspect(self) -> str:
        return f"ERROR: {self.message}"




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
class Array(Object):
    elements: Sequence[Object]

    def type(self) -> ObjectType:
        return ObjectType.ARRAY

    def inspect(self) -> str:
        out: list[str] = []
        out.append('[')
        out.append(', '.join([str(e) for e in self.elements]))
        out.append(']')

        return ''.join(out)

class HashPair(NamedTuple):
    key: Object
    value: Object

@dataclass(slots=True, frozen=True)
class Hash(Object):
    pairs: dict[HashKey, HashPair] = field(default_factory=dict)

    def type(self) -> ObjectType:
        return ObjectType.HASH

    def inspect(self) -> str:
        out: list[str] = []
        out.append('{')
        out.append(', '.join([f"{k.inspect()}: {v.inspect()}" for k, v in self.pairs.values()]))
        out.append('}')

        return ''.join(out)

@dataclass(slots=True, frozen=True)
class Quote(Object):
    node: Node

    def type(self) -> ObjectType:
        return ObjectType.QUOTE

    def inspect(self) -> str:
        return f'QUOTE({self.node})'