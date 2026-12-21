from monkey.lexer import Lexer
from monkey.parser import Parser
from monkey.object import Environment
from monkey.evaluator import (
    eval,
    define_macros,
    expand_macros
)

PROMPT = ">> "

def start():
    env = Environment()
    macro_env = Environment()

    while True:
        line = input(PROMPT)

        if not line:
            return
        
        line = line.strip()
        if line == "exit":
            return
        
        lexer = Lexer(line)

        p = Parser(lexer)
        program = p.parse_program()
        

        errors = p.errors()
        if len(errors) != 0:
            for msg in errors:
                print(f"ERROR: {msg}")
            continue

        define_macros(program, macro_env)
        expanded = expand_macros(program, macro_env)

        evaluated = eval(expanded, env)
        if evaluated is not None:
            print(evaluated.inspect())

