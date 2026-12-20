from typing import Callable

from .base import (
    Node,
    Program,
    Statement,
    Expression,
    BlockStatement,
)
from .statement import (
    ExpressionStatement,
    ReturnStatement,
    LetStatement,
)
from .expression import (
    PrefixExpression,
    InfixExpression,
    IndexExpression,
    IfExpression,
    FunctionLiteral,
    Identifier,
    ArrayLiteral,
    HashLiteral,
)

ModifierFunc = Callable[[Node], Node]

def modify(node: Node, modifier: ModifierFunc) -> Node:
    match node:
        case Program(statements=statements):
            new_stmts: list[Statement] = []
            for stmt in statements:
                new_node = modify(stmt, modifier)
                assert isinstance(new_node, Statement)
                new_stmts.append(new_node)

            node.statements = new_stmts

        case ExpressionStatement(expression=expression):
            if expression is not None:
                new_exp = modify(expression, modifier)
                assert isinstance(new_exp, Expression)
                node.expression = new_exp

        case InfixExpression(left=left, right=right):
            left_node = modify(left, modifier)
            assert isinstance(left_node, Expression)
            right_node = modify(right, modifier)
            assert isinstance(right_node, Expression)

            node.left = left_node
            node.right = right_node

        case PrefixExpression(right=right):
            right_node = modify(right, modifier)
            assert isinstance(right_node, Expression)
            node.right = right_node

        case IndexExpression(left=left, index=index):
            left_node = modify(left, modifier)
            assert isinstance(left_node, Expression)
            index_node = modify(index, modifier)
            assert isinstance(index_node, Expression)
            node.left = left_node
            node.index = index_node

        case IfExpression(condition=condition, consequence=consequence, alternative=alternative):
            new_cond = modify(condition, modifier)
            assert isinstance(new_cond, Expression)

            new_cons = modify(consequence, modifier)
            assert isinstance(new_cons, BlockStatement)

            node.condition = new_cond
            node.consequence = new_cons

            if alternative:
                new_alt = modify(alternative, modifier)
                assert isinstance(new_alt, BlockStatement)
                node.alternative = new_alt

        case BlockStatement(statements=statements):
            new_stmts: list[Statement] = []
            for stmt in statements:
                new_node = modify(stmt, modifier)
                assert isinstance(new_node, Statement)
                new_stmts.append(new_node)

            node.statements = new_stmts

        case ReturnStatement(return_value=return_value):
            if return_value:
                new_node = modify(return_value, modifier)
                assert isinstance(new_node, Expression)
                node.return_value = new_node

        case LetStatement(value=value):
            if value:
                new_node = modify(value, modifier)
                assert isinstance(new_node, Expression)
                node.value = new_node

        case FunctionLiteral(parameters=parameters, body=body):
            params: list[Identifier] = []
            for p in parameters:
                new_param = modify(p, modifier)
                assert isinstance(new_param, Identifier)
                params.append(new_param)

            node.parameters = params
            if body:
                new_body = modify(body, modifier)
                assert isinstance(new_body, BlockStatement)
                node.body = new_body

        case ArrayLiteral(elements=elements):
            new_elements: list[Expression] = []
            for e in elements:
                new_elem = modify(e, modifier)
                assert isinstance(new_elem, Expression)
                new_elements.append(new_elem)
            node.elements = new_elements

        case HashLiteral(pairs=pairs):
            new_pairs: list[tuple[Expression, Expression]] = []
            for k, v in pairs:
                new_key = modify(k, modifier)
                assert isinstance(new_key, Expression)
                new_value = modify(v, modifier)
                assert isinstance(new_value, Expression)
                new_pairs.append((new_key, new_value))

            node.pairs = tuple(new_pairs)

    return modifier(node)