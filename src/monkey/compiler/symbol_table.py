from dataclasses import dataclass
from enum import Enum


class SymbolScope(Enum):
    GLOBAL = "GLOBAL"

@dataclass(slots=True)
class Symbol:
    name: str
    scope: SymbolScope
    index: int

class SymbolTable:
    """
    SymbolTable is a mapping from string name to int id.
    """
    def __init__(self):
        self.store: dict[str, Symbol] = {}
        self.num_definitions: int = 0

    def define(self, name: str) -> Symbol:
        symbol = Symbol(name, SymbolScope.GLOBAL, self.num_definitions)
        self.store[name] = symbol
        self.num_definitions += 1
        return symbol

    def resolve(self, name: str) -> Symbol | None:
        symbol = self.store.get(name)
        if symbol:
            return symbol
        return None