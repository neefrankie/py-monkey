from typing import Sequence

from monkey.ast import (
    Node,
    Statement,
    Expression,
    Program,
    ExpressionStatement,
    BlockStatement,
    IntegerLiteral,
    Boolean as AstBoolean,
    PrefixExpression,
    InfixExpression,
    IfExpression,
    ReturnStatement,
)
from monkey.object import (
    Object,
    ObjectType,
    Boolean,
    Integer,
    Null,
    ReturnValue,
    Error,
)

TRUE = Boolean(True)
FALSE = Boolean(False)
NULL = Null()

def eval(node: Node | None) -> Object:
    match node:
        case Program(statements=statements):
            return eval_program(statements)

        case ReturnStatement(return_value=return_value):
            val = eval(return_value)
            if is_error(val):
                return val
            return ReturnValue(value=val)

        case ExpressionStatement(expression=expression):
            return eval(expression)

        case BlockStatement():
            return eval_block_statement(node)

        case IntegerLiteral(value=value):
            return Integer(value)

        case AstBoolean(value=value):
            if value:
                return TRUE
            else:
                return FALSE

        case PrefixExpression(operator=operator, right=right):
            right_val = eval(right)
            if is_error(right_val):
                return right_val
            return eval_prefix_expression(operator, right_val)

        case InfixExpression(operator=operator, left=left, right=right):
            left_val = eval(left)
            if is_error(left_val):
                return left_val
            right_val = eval(right)
            if is_error(right_val):
                return right_val
            return eval_infix_expression(operator, left_val, right_val)

        case IfExpression(condition=condition, consequence=consequence, alternative=alternative):
            condition_val = eval(condition)
            if is_error(condition_val):
                return condition_val
            
            if is_truthy(condition_val):
                return eval(consequence)
            elif alternative:
                return eval(alternative)
            else:
                return Error("no alternative for if expression")

        case _:
            return Error(f"unknown node type: {node}")

def eval_program(stmts: Sequence[Statement]) -> Object:
    result: Object | None = None
    for stmt in stmts:
        result = eval(stmt)

        match result:
            case ReturnValue():
                return result.value
            case Error():
                return result
    
    if result is None:
        return NULL
    
    return result

def eval_block_statement(block: BlockStatement) -> Object:
    result: Object | None = None

    for stmt in block.statements:
        result = eval(stmt)

        if result is not None and result.type() == ObjectType.RETURN_VALUE:
            rt = result.type()
            if rt == ObjectType.RETURN_VALUE or rt == ObjectType.ERROR:
                return result # bubble to eval_program to unwrap value.

    if result is None:
        return NULL
    
    return result

def eval_prefix_expression(operator: str, right: Object) -> Object:
    match operator:
        case "!":
            match right:
                case Boolean(value=value):
                    return FALSE if value else TRUE
                case Null():
                    return TRUE
                case _:
                    return FALSE
        case "-":
            match right:
                case Integer(value=value):
                    return Integer(value=-value)
                case _:
                    return Error(f"unknown operator: -{right.type()}")
        case _:
            return Error(f"unknown operator: {operator}{right.type()}")



def eval_infix_expression(operator: str, left: Object, right: Object) -> Object:
    match (left, right):
        case (Integer(value=left_value), Integer(value=right_value)):
            match operator:
                case "+":
                    return Integer(value=left_value + right_value)
                case "-":
                    return Integer(value=left_value - right_value)
                case "*":
                    return Integer(value=left_value * right_value)
                case "/":
                    return Integer(value=int(left_value / right_value))
                case "<":
                    return TRUE if left_value < right_value else FALSE
                case ">":
                    return TRUE if left_value > right_value else FALSE
                case "==":
                    return TRUE if left_value == right_value else FALSE
                case "!=":
                    return TRUE if left_value != right_value else FALSE
                case _:
                    return Error(f"unknown operator: {left.type()} {operator} {right.type()}")

        case _:
            if left.type() != right.type():
                return Error(f"type mismatch: {left.type()} {operator} {right.type()}")
            match operator:
                case "==":
                    return TRUE if left == right else FALSE
                case "!=":
                    return TRUE if left != right else FALSE
                case _:
                    return Error(f"unknown operator: {left.type()} {operator} {right.type()}")
            return NULL


def is_truthy(obj: Object | None) -> bool:
    if obj == NULL:
        return False
    elif obj == TRUE:
        return True
    elif obj == FALSE:
        return False
    else:
        return True

def is_error(obj: Object | None) -> bool:
    if obj is not None:
        return obj.type() == ObjectType.ERROR

    return False