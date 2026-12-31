from monkey.token import (
    TokenType,
)
from monkey.lexer import Lexer
from monkey.ast import (
    Program,
    Statement,
    Expression,
    LetStatement,
    ReturnStatement,
    ExpressionStatement,
    Identifier,
    IntegerLiteral,
    StringLiteral,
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

from .precedence import (
    get_precedence,
    Precedence,
)

class Parser:
    def __init__(self, lexer: Lexer):
        self.lexer = lexer
        self.current_token = self.lexer.next_token()
        self.peek_token = self.lexer.next_token()
        self._errors: list[str] = []

    def errors(self) -> list[str]:
        return self._errors

    def advance(self):
        self.current_token = self.peek_token
        self.peek_token = self.lexer.next_token()

    def current_token_is(self, t: TokenType) -> bool:
        return self.current_token.type == t

    def peek_token_is(self, t: TokenType) -> bool:
        return self.peek_token.type == t

    def expect_peek(self, t: TokenType) -> bool:
        if self.peek_token_is(t):
            self.advance()
            return True
        else:
            self._errors.append(
                f"Expected next token to be {t}, got {self.peek_token} instead. Current token: {self.current_token}"
            )
            return False

    def peek_precedence(self) -> Precedence:
        return get_precedence(self.peek_token.type)

    def current_precedence(self) -> Precedence:
        return get_precedence(self.current_token.type)

    def parse_program(self) -> Program:
        program = Program()

        while self.current_token.type != TokenType.EOF:
            stmt = self.parse_statement()
            if stmt is not None:
                program.statements.append(stmt)

            self.advance()

        return program

    def parse_statement(self) -> Statement | None:
        match self.current_token.type:
            case TokenType.LET:
                return self.parse_let_statement()
            case TokenType.RETURN:
                return self.parse_return_statement()
            case _:
                return self.parse_expression_statement()

    def parse_let_statement(self) -> LetStatement | None:
        let_token = self.current_token # let

        if not self.expect_peek(TokenType.IDENT): # x
            return None

        ident_token = self.current_token
        name = Identifier(
            token=ident_token, 
            value=ident_token.literal
        )

        if not self.expect_peek(TokenType.ASSIGN): # =
            return None
        # current token is =

        self.advance() # skip =

        value = self.parse_expression(Precedence.LOWEST)

        if isinstance(value, FunctionLiteral):
            value.name = name.value

        if self.peek_token_is(TokenType.SEMICOLON):
            self.advance()

        # let x = 5;
        return LetStatement(
            token=let_token, # let
            name=name, # x
            value=value, # 5
        )

    def parse_return_statement(self) -> ReturnStatement | None:
        return_token = self.current_token # return
        self.advance() # skip return

        return_value = self.parse_expression(Precedence.LOWEST)

        # if not self.expect_peek(TokenType.SEMICOLON):
        #     return None

        return ReturnStatement(
            token=return_token,
            return_value=return_value,
        )

    def parse_expression_statement(self) -> ExpressionStatement | None:
        token = self.current_token
        expr = self.parse_expression(Precedence.LOWEST)

        if self.peek_token_is(TokenType.SEMICOLON):
            self.advance()

        return ExpressionStatement(
            token=token,
            expression=expr,
        )

    def parse_expression(self, precedence: Precedence) -> Expression | None:
        # fn_name, 5, -5, !true
        # function call name belongs here.
        left_exp = self.parse_prefix_expression()
        if left_exp is None:
            return None

        # 5 + 5:
        # start precedence: LOWEST
        # 5 -> curren token
        # + -> peek token, peek precedence: SUM
        while (
            not self.peek_token_is(TokenType.SEMICOLON)
            and precedence < self.peek_precedence()
        ):
            # Current left_exp will be combined with next expression.
            infix_exp = self.parse_infix_expression(left_exp)
            if infix_exp is None:
                self._errors.append("expected infix_exp. got none.")
                return None
            # The whole expression becomes left expression
            # so that it goes deeper in the tree if it could
            # be combined with next expression.
            left_exp = infix_exp

        return left_exp

    def parse_prefix_expression(self) -> Expression | None:
        current_token = self.current_token
        
        match current_token.type:
            case TokenType.IDENT:
                return Identifier(
                    token=current_token,
                    value=current_token.literal,
                )
            case TokenType.INT:
                val = int(current_token.literal)
                return IntegerLiteral(
                    token=current_token,
                    value=val,
                )
            case TokenType.STRING:
                return StringLiteral(
                    token=current_token,
                    value=current_token.literal,
                )
            case TokenType.TRUE | TokenType.FALSE:
                return BooleanLiteral(
                    token=current_token,
                    value=self.current_token_is(TokenType.TRUE),
                )
            case TokenType.BANG | TokenType.MINUS:
                self.advance() # after prefix ! or -
                right = self.parse_expression(Precedence.PREFIX)
                if right is None:
                    self._errors.append(f'Expected expression after ! or -. got none')
                    return None
                
                return PrefixExpression(
                    token=current_token, # !, -
                    operator=current_token.literal,
                    right=right,
                )
            case TokenType.LPAREN:
                exp = self.parse_grouped_expression()
                return exp
            
            case TokenType.LBRACKET:
                left_bracket = self.current_token
                elements = self.parse_expression_list(TokenType.RBRACKET)
                return ArrayLiteral(
                    token=left_bracket,
                    elements=elements,
                )
            case TokenType.LBRACE:
                return self.parse_hash_literal()
            
            case TokenType.IF:
                return self.parse_if_expression()
            
            case TokenType.FUNCTION:
                return self.parse_function_literal()

            case TokenType.MACRO:
                return self.parse_macro_literal()
            
            case _:
                msg = f"no prefix parse function for {current_token} found"
                self._errors.append(msg)

    def parse_hash_literal(self) -> Expression | None:
        left_brace_token = self.current_token
        pairs: list[tuple[Expression, Expression]] = []

        while not self.peek_token_is(TokenType.RBRACE):
            self.advance()
            key = self.parse_expression(Precedence.LOWEST)

            if key is None:
                return None

            if not self.expect_peek(TokenType.COLON): # :
                return None

            self.advance() # skip :

            value = self.parse_expression(Precedence.LOWEST)
            if value is None:
                return None
            
            pairs.append((key, value))

            if not self.peek_token_is(TokenType.RBRACE) and not self.expect_peek(TokenType.COMMA):
                return None

        if not self.expect_peek(TokenType.RBRACE):
            return None

        return HashLiteral(
            token=left_brace_token,
            pairs=tuple(pairs),
        )
            


    def parse_infix_expression(self, left: Expression) -> Expression | None:
        match self.peek_token.type:
            # Whether next token is one of +, -, *, /, ==, !=, <, >
            case (
                TokenType.PLUS
                | TokenType.MINUS
                | TokenType.SLASH
                | TokenType.ASTERISK
                | TokenType.EQ
                | TokenType.NOT_EQ
                | TokenType.LT
                | TokenType.GT
            ):
                self.advance() # move to the infix operator.
                infix_token = self.current_token
                precedence = self.current_precedence()
                self.advance() # after infix operator.
                # 5      +      5       -           4
                #    precedence <  peek_precedence
                right = self.parse_expression(precedence)

                if right is None:
                    self._errors.append('infix expression should have right operand. got none')
                    return None
                
                return InfixExpression(
                    token=infix_token,
                    left=left,
                    operator=infix_token.literal,
                    right=right,
                )

            case TokenType.LPAREN: # if next token is '('
                # add(1 + 1)
                self.advance() # move to '('
                return self.parse_call_expression(left)

            case TokenType.LBRACKET:
                # myArray[1]
                self.advance() # move to '['
                return self.parse_index_expression(left)

            case _:
                self._errors.append(f'no infix defined for {self.current_token}')
                return None

    def parse_expression_list(self, end: TokenType) -> list[Expression]:
        """
        Parse comma-separated arguments list or array elements
        starting from ( or [ token until a end token is found.
        """
        # current token is [
        if self.peek_token_is(end):
            self.advance() # skip ]
            return []
        
        self.advance() # after [ or (
        array: list[Expression] = []
        element = self.parse_expression(Precedence.LOWEST)
        if element is None:
            self._errors.append("failed to parse 1st element of array")
            return []
        array.append(element)

        while self.peek_token_is(TokenType.COMMA):
            self.advance() # move to ,
            self.advance() # skip ,
            e = self.parse_expression(Precedence.LOWEST)
            if e is None:
                continue
            array.append(e)

        if not self.expect_peek(end): # check closing ) or ]
            return []

        return array

    def parse_call_expression(self, function: Expression) -> Expression:
        left_paren = self.current_token
        args = self.parse_expression_list(TokenType.RPAREN)
        return CallExpression(
            token=left_paren,
            function=function, # function name
            arguments=args,
        )

    def parse_index_expression(self, left: Expression) -> Expression | None:
        left_bracket = self.current_token
        self.advance() # skip [
        index = self.parse_expression(Precedence.LOWEST)
        if index is None:
            self._errors.append(f"failed to parse array index {self.current_token}")
            return None

        if not self.expect_peek(TokenType.RBRACKET):
            return None

        return IndexExpression(
            token=left_bracket,
            left=left,
            index=index,
        )

    def parse_grouped_expression(self) -> Expression | None:
        self.advance() # after (

        expr = self.parse_expression(Precedence.LOWEST) # consume until )

        if not self.expect_peek(TokenType.RPAREN):
            return None

        # if reaching ), expect_peek() will consume it, so current token stops at )
        return expr


    def parse_block_statement(self) -> BlockStatement:
        lbrace_token = self.current_token # {
        statements: list[Statement] = []

        self.advance() # skip {

        while (
            not self.current_token_is(TokenType.RBRACE) 
            and not self.current_token_is(TokenType.EOF)
        ):
            stmt = self.parse_statement()
            if stmt is not None:
                statements.append(stmt)
            self.advance()

        # current token stops at } or EOF.

        return BlockStatement(
            token=lbrace_token,
            statements=statements,
        )

    def parse_if_expression(self) -> Expression | None:
        if_token = self.current_token
        if not self.expect_peek(TokenType.LPAREN): # (
            return None

        self.advance() # after (
        condition = self.parse_expression(Precedence.LOWEST)
        if condition is None:
            return None

        if not self.expect_peek(TokenType.RPAREN):
            return None

        if not self.expect_peek(TokenType.LBRACE): # to {
            return None

        consequence = self.parse_block_statement()
        if consequence is None:
            self._errors.append('if block should have a consequence. got none')
            return None

        alternative: BlockStatement | None = None
        if self.peek_token_is(TokenType.ELSE):
            self.advance()

            if not self.expect_peek(TokenType.LBRACE):
                return None

            alternative = self.parse_block_statement()

        return IfExpression(
            token=if_token,
            condition=condition,
            consequence=consequence,
            alternative=alternative,
        )

    def parse_function_literal(self) -> Expression | None:
        fn_token = self.current_token # fn

        if not self.expect_peek(TokenType.LPAREN): # move to (
            return None

        parameters = self.parse_function_parameters() # parse after (

        if not self.expect_peek(TokenType.LBRACE): # move to {
            return None

        body = self.parse_block_statement()

        return FunctionLiteral(
            token=fn_token,
            parameters=parameters,
            body=body,
        )

    def parse_macro_literal(self) -> MacroLiteral | None:
        macro_token = self.current_token

        if not self.expect_peek(TokenType.LPAREN):
            return None

        paramters = self.parse_function_parameters()

        if not self.expect_peek(TokenType.LBRACE):
            return None

        body = self.parse_block_statement()

        return MacroLiteral(
            token=macro_token,
            parameters=paramters,
            body=body,
        )

    def parse_function_parameters(self) -> list[Identifier]:
        if self.peek_token_is(TokenType.RPAREN): # no parameters
            self.advance()
            return []

        identifiers: list[Identifier] = []

        self.advance() # skip (
        ident = Identifier(
            token=self.current_token,
            value=self.current_token.literal,
        )
        identifiers.append(ident)

        while self.peek_token_is(TokenType.COMMA):
            self.advance() # to ,
            self.advance() # skip ,

            ident = Identifier(
                token=self.current_token,
                value=self.current_token.literal,
            )
            identifiers.append(ident)

        if not self.expect_peek(TokenType.RPAREN):
            return []

        return identifiers

    def parse_call_arguments(self) -> list[Expression]:
        args: list[Expression] = []

        # Empty arguments.
        if self.peek_token_is(TokenType.RPAREN): # next token is)
            self.advance() # move to )
            return args

        self.advance() # first arg
        arg = self.parse_expression(Precedence.LOWEST)
        assert arg is not None
        args.append(arg)

        while self.peek_token_is(TokenType.COMMA):
            self.advance() # move to ,
            self.advance() # skip ,
            arg = self.parse_expression(Precedence.LOWEST)
            assert arg is not None
            args.append(arg)

        if not self.expect_peek(TokenType.RPAREN):
            return []

        return args


def parse(source: str) -> Program:
    lexer = Lexer(source)
    parser = Parser(lexer)
    return parser.parse_program()