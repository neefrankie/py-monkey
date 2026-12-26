import unittest

from monkey.compiler.symbol_table import (
    SymbolScope,
    SymbolTable,
    Symbol,
)

class TestSymbolTable(unittest.TestCase):
    def test_define(self):

        expected: dict[str, Symbol] = {
            "a": Symbol("a", SymbolScope.GLOBAL, 0),
            "b": Symbol("b", SymbolScope.GLOBAL, 1),
        }

        global_tbl = SymbolTable()

        a = global_tbl.define("a")
        self.assertEqual(a, expected["a"], f"expected a={expected['a']}, got={a}")

        b = global_tbl.define("b")
        self.assertEqual(b, expected["b"], f"expected b={expected['b']}, got={b}")

    def test_resolve_global(self):
        global_tbl = SymbolTable()
        global_tbl.define("a")
        global_tbl.define("b")

        expected = {
            "a": Symbol("a", SymbolScope.GLOBAL, 0),
            "b": Symbol("b", SymbolScope.GLOBAL, 1),
        }

        for sym in expected.values():
            actual = global_tbl.resolve(sym.name)
            if actual is None:
                self.fail(f"name {sym.name} not resovable")
            
            self.assertEqual(actual, sym, f"expected {sym.name} to resolve to {sym}, got {actual}")
        

if __name__ == "__main__":
    unittest.main()