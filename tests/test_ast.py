from pathlib import Path
import sys

root_dir = Path(__file__).resolve().parent.parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

import unittest

from monkey.ast import (
    Node,
    IntegerLiteral,
    Program,
    LetStatement,
    Identifier,
    IntegerLiteral,
    ExpressionStatement,
    modify
)

from tests.helper import (
    new_token,
    new_let,
    new_infix,
    new_int,
    new_str,
    new_prefix,
    new_ident,
    new_bool,
    new_if,
    new_block,
    new_fn,
    new_call,
    new_return,
    new_array,
    new_index,
    new_hash,
)

def turn_one_to_two(node: Node) -> Node:
    match node:
        case IntegerLiteral(value=value):
            if value != 1:
                return node
            node.token = new_token("2")
            node.value = 2
            return node
        case _:
            return node

class TestModify(unittest.TestCase):
    def test_modify(self):
        cases = [
            # (
            #     new_int(1),
            #     new_int(2)
            # ),
            # (
            #     Program([
            #         ExpressionStatement(
            #             token=new_token("1"),
            #             expression=new_int(1)
            #         )
            #     ]),
            #     Program([
            #         ExpressionStatement(
            #             token=new_token("1"),
            #             expression=new_int(2)
            #         )
            #     ])
            # ),
            # (
            #     new_infix(
            #         op="+",
            #         left=new_int(1),
            #         right=new_int(2)
            #     ),
            #     new_infix(
            #         op="+",
            #         left=new_int(2),
            #         right=new_int(2)
            #     )
            # ),
            # (
            #     new_prefix(
            #         op="-",
            #         right=new_int(1)
            #     ),
            #     new_prefix(
            #         op="-",
            #         right=new_int(2)
            #     )
            # ),
            # (
            #     new_index(
            #         left=new_int(1),
            #         index=new_int(1),
            #     ),
            #     new_index(
            #         left=new_int(2),
            #         index=new_int(2),
            #     ),
            # ),
            (
                new_if(
                    condition=new_int(1),
                    consequence=new_block(
                        statements=[
                            ExpressionStatement(
                                token=new_token("1"),
                                expression=new_int(1),
                            )
                        ]
                    ),
                    alternative=new_block(
                        statements=[
                            ExpressionStatement(
                                token=new_token("1"),
                                expression=new_int(1),
                            )
                        ]
                    )
                ),
                new_if(
                    condition=new_int(2),
                    consequence=new_block(
                        statements=[
                            ExpressionStatement(
                                token=new_token("1"),
                                expression=new_int(2),
                            )
                        ]
                    ),
                    alternative=new_block(
                        statements=[
                            ExpressionStatement(
                                token=new_token("1"),
                                expression=new_int(2),
                            )
                        ]
                    )
                )
            ),
            (
                new_return(
                    value=new_int(1),
                ),
                new_return(
                    value=new_int(2),
                )
            ),
            (
                new_let(
                    name="x",
                    value=new_int(1),
                ),
                new_let(
                    name="x",
                    value=new_int(2),
                )
            ),
            (
                new_fn(
                    parameters=[],
                    body=new_block(
                        statements=[
                            ExpressionStatement(
                                token=new_token("1"),
                                expression=new_int(1)
                            )
                        ]
                    )
                ),
                new_fn(
                    parameters=[],
                    body=new_block(
                        statements=[
                            ExpressionStatement(
                                token=new_token("1"),
                                expression=new_int(2)
                            )
                        ]
                    )
                ),
            ),
            (
                new_array([
                    new_int(1),
                ]),
                new_array([
                    new_int(2),
                ])
            ),
            (
                new_hash(
                    pairs=[
                        (new_int(1), new_int(1))
                    ]
                ),
                new_hash(
                    pairs=[
                        (new_int(2), new_int(2))
                    ]
                )
            ),
        ]

        for source, expected in cases:
            with self.subTest(source):
                modified = modify(source, turn_one_to_two)
                self.assertEqual(modified, expected)


if __name__ == '__main__':
    unittest.main()