from typing import Sequence

from monkey.token import (
    TokenType,
    Token,
)
from monkey.ast import (
    Node,
    Statement,
    Expression,
    Program,
    ReturnStatement,
    LetStatement,
    ExpressionStatement,
    BlockStatement,
    IntegerLiteral,
    StringLiteral,
    BooleanLiteral,
    PrefixExpression,
    InfixExpression,
    IfExpression,
    Identifier,
    FunctionLiteral,
    CallExpression,
    ArrayLiteral,
    IndexExpression,
    HashLiteral,
    MacroLiteral,
    modify,
)
from monkey.object import (
    Object,
    ObjectType,
    Boolean,
    Integer,
    String,
    Null,
    ReturnValue,
    Error,
    Environment,
    Function,
    BuiltInFn,
    Array,
    Hashable,
    HashKey,
    HashPair,
    Hash,
    Quote,
    Macro,
    TRUE,
    FALSE,
    NULL,
    BUILTINS,
)

_BUILT_INS = {
    name: fn
    for name, fn in BUILTINS
}

def eval(node: Node | None, env: Environment) -> Object:
    match node:
        case Program(statements=statements):
            return eval_program(statements, env)

        case LetStatement(name=name, value=value):
            val = eval(value, env)
            if is_error(val):
                return val

            env.set(name.value, val)
            return NULL

        case ReturnStatement(return_value=return_value):
            val = eval(return_value, env)
            if is_error(val):
                return val
            return ReturnValue(value=val)

        case ExpressionStatement(expression=expression):
            return eval(expression, env)

        case BlockStatement():
            return eval_block_statement(node, env)

        case IntegerLiteral(value=value):
            return Integer(value)

        case StringLiteral(value=value):
            return String(value)

        case BooleanLiteral(value=value):
            if value:
                return TRUE
            else:
                return FALSE

        case Identifier():
            return eval_identifier(node, env)

        case PrefixExpression(operator=operator, right=right):
            right_val = eval(right, env)
            if is_error(right_val):
                return right_val
            return eval_prefix_expression(operator, right_val, env)

        case InfixExpression(operator=operator, left=left, right=right):
            left_val = eval(left, env)
            if is_error(left_val):
                return left_val
            right_val = eval(right, env)
            if is_error(right_val):
                return right_val
            return eval_infix_expression(operator, left_val, right_val, env)

        case IfExpression(condition=condition, consequence=consequence, alternative=alternative):
            condition_val = eval(condition, env)
            if is_error(condition_val):
                return condition_val
            
            if is_truthy(condition_val):
                return eval(consequence, env)
            elif alternative:
                return eval(alternative, env)
            else:
                return NULL

        case FunctionLiteral():
            params = node.parameters
            body = node.body
            return Function(
                parameters=params,
                body=body,
                env=env
            )

        case CallExpression(
            function=function,
            arguments=arguments
        ):
            # Wrap quote AST nodes without actually evaluating them
            if function.token_literal() == "quote":
                return quote(node.arguments[0], env)
            
            fn = eval(function, env)
            if is_error(fn):
                return fn
            args = eval_expressions(arguments, env)
            if len(args) == 1 and is_error(args[0]):
                return args[0]

            return apply_function(fn, args)

        case ArrayLiteral(elements=elements):
            # Evaluates array's elements
            elem_values = eval_expressions(elements, env)
            if len(elem_values) == 1 and is_error(elem_values[0]):
                return elem_values[0]

            return Array(elem_values)

        case IndexExpression(left=array_left_exp, index=idx_exp):
            left = eval(array_left_exp, env)
            if is_error(left):
                return left
            index = eval(idx_exp, env)
            if is_error(index):
                return index

            return eval_index_expression(left, index)

        case HashLiteral():
            return eval_hash_literal(node, env)
        
        case _:
            return Error(f"unknown node type: {node}")

def eval_hash_literal(node: HashLiteral, env: Environment) -> Object:
    pairs: dict[HashKey, HashPair] = {}

    for key_node, value_node in node.pairs:
        key = eval(key_node, env)
        if is_error(key):
            return key

        if not isinstance(key, Hashable):
            return Error(f"unusable as hash key: {key.type()}")

        value = eval(value_node, env)
        if is_error(value):
            return value

        hashed = key.hash_key()
        pairs[hashed] = HashPair(key=key, value=value)

    return Hash(pairs=pairs)

def eval_index_expression(left: Object, index: Object) -> Object:
    match (left, index):
        case (Array(elements=elements), Integer(value=idx)):
            max_idx = len(elements) - 1
            if idx < 0 or idx > max_idx:
                return Error(f"array index out of bounds. got={idx}")

            return elements[idx]
        
        case (Hash(pairs=pairs), Object()):
            if not isinstance(index, Hashable):
                return Error(f"ununsable as hash key: {index.type()}")

            key = index.hash_key()
            if key not in pairs:
                return NULL
            
            pair = pairs[key]
            return pair.value
            

        case _:
            return Error(f"index operator not supported: {left.type()}")


def apply_function(fn: Object, args: Sequence[Object]) -> Object:
    match fn:
        case Function():
            extended_env = extend_function_env(fn, args)
            evaluated = eval(fn.body, extended_env)
            return unwrap_return_value(evaluated)
        case BuiltInFn():
            return fn(*args)
        case _:
            return Error(f"not a function: {fn.type()}")

    

def extend_function_env(fn: Function, args: Sequence[Object]) -> Environment:
    """
    Extend a function's environment at creation time.
    """
    env = Environment(outer=fn.env)

    for i, param in enumerate(fn.parameters):
        env.set(param.value, args[i])

    return env

def unwrap_return_value(obj: Object) -> Object:
    if isinstance(obj, ReturnValue):
        return obj.value

    return obj

def eval_expressions(exps: Sequence[Expression], env: Environment) -> list[Object]:
    result: list[Object] = []

    for e in exps:
        evaluated = eval(e, env)
        if is_error(evaluated):
            return [evaluated]
        result.append(evaluated)

    return result

def eval_identifier(node: Identifier, env: Environment) -> Object:
    val = env.get(node.value)
    if val is not None:
        return val

    if node.value in BUILTINS:
        return _BUILT_INS[node.value]

    return Error(f"identifier not found: {node.value}")

def eval_program(stmts: Sequence[Statement], env: Environment) -> Object:
    result: Object | None = None
    for stmt in stmts:
        result = eval(stmt, env)

        match result:
            case ReturnValue():
                return result.value
            case Error():
                return result
    
    if result is None:
        return NULL
    
    return result

def eval_block_statement(block: BlockStatement, env: Environment) -> Object:
    result: Object | None = None

    for stmt in block.statements:
        result = eval(stmt, env)

        if result is not None and result.type() == ObjectType.RETURN_VALUE:
            rt = result.type()
            if rt == ObjectType.RETURN_VALUE or rt == ObjectType.ERROR:
                return result # bubble to eval_program to unwrap value.

    if result is None:
        return NULL
    
    return result

def eval_prefix_expression(operator: str, right: Object, env: Environment) -> Object:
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



def eval_infix_expression(operator: str, left: Object, right: Object, env: Environment) -> Object:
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
        
        case (String(value=left_value), String(value=right_value)):
            if operator != "+":
                return Error(f"unknown operator: {left.type()} {operator} {right.type()}")

            return String(left_value + right_value)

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

# === Macro ===

def quote(node: Node, env: Environment) -> Object:
    """
    Args:
        node: argument to quote.
    """
    node = eval_unquote_calls(node, env)
    return Quote(node)

def eval_unquote_calls(quoted: Node, env: Environment) -> Node:
    def modifier(node: Node) -> Node:
        match node:
            case CallExpression(function=function, arguments=arguments):
                if function.token_literal() != "unquote":
                    return node

                if len(arguments) != 1:
                    return node

                unquotted = eval(arguments[0], env)

                return convert_object_to_ast_node(unquotted)

            case _:
                return node
            
    return modify(quoted, modifier)

def convert_object_to_ast_node(obj: Object) -> Node:
    match obj:
        case Integer(value=value):
            t = Token(
                type=TokenType.INT,
                literal=str(value)
            )
            return IntegerLiteral(token=t, value=value)

        case Boolean(value=value):
            t = (
                Token(TokenType.TRUE, literal="true") 
                if value 
                else Token(TokenType.FALSE, literal="false")
            )
            return BooleanLiteral(token=t, value=value)

        case Quote(node=node):
            return node

        case _:
            raise Exception(f"{obj} is not a valid object")



# === Parse macro definitions ===

def define_macros(program: Program, env: Environment):
    definitions: list[int] = []

    for i, statement in enumerate(program.statements):
        if is_macro_definition(statement):
            add_macro(statement, env)
            definitions.append(i)

    for i in reversed(definitions):
        program.statements.pop(i)

def is_macro_definition(node: Statement) -> bool:
    if not isinstance(node, LetStatement):
        return False

    if not isinstance(node.value, MacroLiteral):
        return False

    return True

def add_macro(node: Statement, env: Environment):
    if not isinstance(node, LetStatement):
        return

    if not isinstance(node.value, MacroLiteral):
        return

    macro = Macro(
        parameters=node.value.parameters,
        body=node.value.body,
        env=env # TODO: is this correct?
    )

    env.set(node.name.value, macro)

# === Expand macro calls ===

def expand_macros(program: Program, env: Environment) -> Node:
    def modifier(node: Node) -> Node:
        if not isinstance(node, CallExpression):
            return node

        # Maco call has same form as function call.
        if not isinstance(node.function, Identifier):
            return node

        macro = env.get(node.function.value)
        if not isinstance(macro, Macro):
            return node

        # arguments to macro call.
        args = [
            Quote(a)
            for a in node.arguments
        ]
        eval_env = extend_macro_env(macro, args)
        # quote/unquote is converted here.
        evaluated = eval(macro.body, eval_env)

        if not isinstance(evaluated, Quote):
            raise Exception("we only support returning AST-nodes from macros.")

        return evaluated.node

    return modify(program, modifier)

def extend_macro_env(macro: Macro, args: list[Quote]) -> Environment:
    extended = Environment(outer=macro.env)

    # Use parameters in macro defintion to find arguments.
    # {str: Quote} pair.
    for param, arg in zip(macro.parameters, args):
        extended.set(param.value, arg)

    return extended