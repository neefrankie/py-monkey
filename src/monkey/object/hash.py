from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import NamedTuple

from .object import (
    ObjectType,
    Object,
    HashKey,
)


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