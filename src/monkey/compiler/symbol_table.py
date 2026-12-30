from dataclasses import dataclass
from enum import Enum


class SymbolScope(Enum):
    GLOBAL = "GLOBAL"
    LOCAL = "LOCAL"
    BUILTIN = "BUILTIN"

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
        self.outer: SymbolTable | None = None

        self.store: dict[str, Symbol] = {}
        self.num_definitions: int = 0

    @classmethod
    def new_enclosed(cls, outer: "SymbolTable"):
        s = cls()
        s.outer = outer
        return s

    def define(self, name: str) -> Symbol:
        scope = SymbolScope.GLOBAL if self.outer is None else SymbolScope.LOCAL
        symbol = Symbol(name, scope, self.num_definitions)
        self.store[name] = symbol
        self.num_definitions += 1
        return symbol

    def define_builtin(self, index: int, name: str) -> Symbol:
        symbol = Symbol(name, SymbolScope.BUILTIN, index)
        self.store[name] = symbol
        return symbol

    def resolve(self, name: str) -> Symbol | None:
        symbol = self.store.get(name)
        if symbol:
            return symbol

        if self.outer is not None:
            return self.outer.resolve(name)
        
        return None