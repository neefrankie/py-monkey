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
            "c": Symbol("c", SymbolScope.LOCAL, 0),
            "d": Symbol("d", SymbolScope.LOCAL, 1),
            "e": Symbol("e", SymbolScope.LOCAL, 0),
            "f": Symbol("f", SymbolScope.LOCAL, 1),
        }

        global_tbl = SymbolTable()

        a = global_tbl.define("a")
        self.assertEqual(
            a,
            expected["a"],
            f"expected a={expected['a']}, got={a}"
        )

        b = global_tbl.define("b")
        self.assertEqual(
            b,
            expected["b"],
            f"expected b={expected['b']}, got={b}"
        )

        first_local = SymbolTable.new_enclosed(global_tbl)

        c = first_local.define("c")
        self.assertEqual(
            c,
            expected["c"],
            f"expected c={expected['c']}, got={c}"
        )

        d = first_local.define("d")
        self.assertEqual(
            d,
            expected["d"],
            f"expected d={expected['d']}, got={d}"
        )

        second_local = SymbolTable.new_enclosed(first_local)
        e = second_local.define("e")
        self.assertEqual(
            e,
            expected["e"],
            f"expected e={expected['e']}, got={e}"
        )

        f = second_local.define("f")
        self.assertEqual(
            f,
            expected["f"],
            f"expected f={expected['f']}, got={f}"
        )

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

    def test_resolve_local(self):
        global_tbl = SymbolTable()
        global_tbl.define("a")
        global_tbl.define("b")

        local = SymbolTable.new_enclosed(global_tbl)
        local.define("c")
        local.define("d")

        expected = [
            Symbol("a", SymbolScope.GLOBAL, 0),
            Symbol("b", SymbolScope.GLOBAL, 1),
            Symbol("c", SymbolScope.LOCAL, 0),
            Symbol("d", SymbolScope.LOCAL, 1),
        ]

        for sym in expected:
            result = local.resolve(sym.name)
            if result is None:
                self.fail(f"name {sym.name} not resovable")
            self.assertEqual(
                result,
                sym,
                f"expected {sym.name} to resolve to {sym}, got {result}",
            )

    def test_resolve_nested_local(self):
        global_tbl = SymbolTable()
        global_tbl.define("a")
        global_tbl.define("b")

        first_local = SymbolTable.new_enclosed(global_tbl)
        first_local.define("c")
        first_local.define("d")

        second_local = SymbolTable.new_enclosed(first_local)
        second_local.define("e")
        second_local.define("f")

        cases = [
            (
                first_local,
                [
                    Symbol("a", SymbolScope.GLOBAL, 0),
                    Symbol("b", SymbolScope.GLOBAL, 1),
                    Symbol("c", SymbolScope.LOCAL, 0),
                    Symbol("d", SymbolScope.LOCAL, 1),
                ],
            ),
            (
                second_local,
                [
                    Symbol("a", SymbolScope.GLOBAL, 0),
                    Symbol("b", SymbolScope.GLOBAL, 1),
                    Symbol("e", SymbolScope.LOCAL, 0),
                    Symbol("f", SymbolScope.LOCAL, 1),
                ]
            )
        ]

        for tbl, symbols in cases:
            for sym in symbols:
                result = tbl.resolve(sym.name)
                if result is None:
                    self.fail(f"name {sym.name} not resovable")
                self.assertEqual(
                    result,
                    sym,
                    f"expected {sym.name} to resolve to {sym}, got {result}",
                )

    def test_resolve_builtins(self):
        global_tbl = SymbolTable()
        first_local = SymbolTable.new_enclosed(global_tbl)
        second_local = SymbolTable.new_enclosed(first_local)

        expected = [
            Symbol("a", SymbolScope.BUILTIN, 0),
            Symbol("c", SymbolScope.BUILTIN, 1),
            Symbol("e", SymbolScope.BUILTIN, 2),
            Symbol("f", SymbolScope.BUILTIN, 3),
        ]

        for i, v in enumerate(expected):
            global_tbl.define_builtin(i, v.name)

        for tbl in [global_tbl, first_local, second_local]:
            for sym in expected:
                result = tbl.resolve(sym.name)
                if result is None:
                    self.fail(f"name {sym.name} not resovable")

                self.assertEqual(
                    result,
                    sym,
                    f"expected {sym.name} to resolve to {sym}, got={result}"
                )

        

if __name__ == "__main__":
    unittest.main()