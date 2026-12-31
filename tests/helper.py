from typing import MutableMapping, Sequence

from monkey.token import Token, TokenType, lookup_ident
from monkey.lexer import is_digit, is_letter
from monkey.ast import (
    Expression,
    Statement,
    LetStatement,
    ExpressionStatement,
    Identifier,
    IntegerLiteral,
    StringLiteral,
    ReturnStatement,
    PrefixExpression,
    InfixExpression,
    BooleanLiteral,
    IfExpression,
    BlockStatement,
    FunctionLiteral,
    CallExpression,
    ArrayLiteral,
    IndexExpression,
    HashLiteral,
    MacroLiteral,
)

token_maps: dict[str, TokenType] = {
    '=': TokenType.ASSIGN,
    '==': TokenType.EQ,
    '+': TokenType.PLUS,
    '-': TokenType.MINUS,
    '!': TokenType.BANG,
    '!=': TokenType.NOT_EQ,
    '/': TokenType.SLASH,
    '*': TokenType.ASTERISK,
    '<': TokenType.LT,
    '>': TokenType.GT,
    ';': TokenType.SEMICOLON,
    '(': TokenType.LPAREN,
    ')': TokenType.RPAREN,
    ',': TokenType.COMMA,
    '+': TokenType.PLUS,
    '{': TokenType.LBRACE,
    '}': TokenType.RBRACE,
    '[': TokenType.LBRACKET,
    ']': TokenType.RBRACKET,
    '': TokenType.EOF,
}

def new_token(s: str) -> Token:
    if s in token_maps:
        return Token(
            type=token_maps[s],
            literal=s
        )

    if s.startswith('"') and s.endswith('"'):
        return Token(
            type=TokenType.STRING,
            literal=s[1:-1]
        )

    if all(is_letter(ch) for ch in s):
        return Token(
            type=lookup_ident(s),
            literal=s
        )
    
    if all(is_digit(ch) for ch in s):
        return Token(
            type=TokenType.INT,
            literal=s,
        )
    
    return Token(
        type=TokenType.ILLEGAL,
        literal=s,
    )

def new_let(name: str, value: Expression) -> LetStatement:
    return LetStatement(
        token=new_token("let"),
        name=new_ident(name),
        value=value
    )

def new_exp_stmt(token: str, expression: Expression) -> ExpressionStatement:
    return ExpressionStatement(
        token=new_token(token),
        expression=expression
    )

def new_infix(op: str, left: Expression, right: Expression) -> InfixExpression:
    return InfixExpression(
        token=new_token(op),
        operator=op,
        left=left,
        right=right,
    )


def new_int(value: int) -> IntegerLiteral:
    return IntegerLiteral(
        token=new_token(str(value)),
        value=value,
    )

def new_str(value: str) -> StringLiteral:
    return StringLiteral(
        token=Token(TokenType.STRING, value),
        value=value,
    )

def new_prefix(op: str, right: Expression) -> PrefixExpression:
    return PrefixExpression(
        token=new_token(op),
        operator=op,
        right=right
    )

def new_ident(value: str):
    return Identifier(
        token=new_token(value),
        value=value,
    )

def new_bool(value: bool) -> BooleanLiteral:
    if value:
        return BooleanLiteral(
            token=Token(TokenType.TRUE, "true"),
            value=True
        )

    return BooleanLiteral(
        token=Token(TokenType.FALSE, "false"),
        value=False
    )

def new_if(
    condition: Expression, 
    consequence:  BlockStatement,
    alternative: BlockStatement | None = None,
) -> IfExpression:
    return IfExpression(
        token=new_token("if"),
        condition=condition,
        consequence=consequence,
        alternative=alternative,
    )

def new_block(statements: list[Statement]) -> BlockStatement:
    return BlockStatement(
        token=new_token("{"),
        statements=statements,
    )

def new_fn(
    parameters: list[Identifier],
    body: BlockStatement,
    name: str = '',
) -> FunctionLiteral:
    return FunctionLiteral(
        token=new_token("fn"),
        body=body,
        parameters=parameters,
        name=name,
    )

def new_macro(parameters: list[Identifier], body: BlockStatement) -> MacroLiteral:
    return MacroLiteral(
        token=new_token("macro"),
        parameters=parameters,
        body=body,
    )


def new_call(name: str, args: Sequence[Expression]) -> CallExpression:
    return CallExpression(
        token=new_token('('),
        function=new_ident(name),
        arguments=args,
    )

def new_return(value: Expression | None) -> ReturnStatement:
    return ReturnStatement(
        token=new_token("return"),
        return_value=value,
    )

def new_array(elements: Sequence[Expression]) -> ArrayLiteral:
    return ArrayLiteral(
        token=new_token('['),
        elements=elements,
    )

def new_index(left: Expression, index: Expression) -> IndexExpression:
    return IndexExpression(
        token=new_token('['),
        left=left,
        index=index
    )

def new_hash(pairs: list[tuple[Expression, Expression]]) -> HashLiteral:
    return HashLiteral(
        token=new_token('{'),
        pairs=tuple(pairs)
    )