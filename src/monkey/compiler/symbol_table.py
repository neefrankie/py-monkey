from dataclasses import dataclass
from enum import Enum, auto


class SymbolScope(Enum):
    GLOBAL = auto()
    LOCAL = auto()
    BUILTIN = auto()
    FREE = auto()
    FUNCTION = auto()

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
        # Free symbols are converted from local variables
        # defined somewhere in parent layer.
        self.free_symbols: list[Symbol] = []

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

    def define_function_name(self, name: str) -> Symbol:
        symbol = Symbol(name, SymbolScope.FUNCTION, 0) # index does not matter.
        self.store[name] = symbol
        return symbol

    def define_free(self, original: Symbol) -> Symbol:
        # Free variable is built upon seeing an identifier
        # that is neither local nor global.
        self.free_symbols.append(original)

        symbol = Symbol(
            name=original.name,
            scope=SymbolScope.FREE,
            index=len(self.free_symbols) - 1
        )
        self.store[original.name] = symbol
        return symbol

    def resolve(self, name: str) -> Symbol | None:
        symbol = self.store.get(name)
        # If a name is found in innermost layer,
        # it is returned immediately without transformation.
        if symbol:
            return symbol

        if self.outer is None:
            return None

        obj = self.outer.resolve(name)
        if obj is None:
            return None

        # If a name is defined somewhere in parent layer,
        # and it neither globaal nor builtin,
        # it should be treated as free.
        if obj.scope == SymbolScope.GLOBAL or obj.scope == SymbolScope.BUILTIN:
            return obj

        free = self.define_free(obj)
        return free
        