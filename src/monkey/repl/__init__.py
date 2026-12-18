from monkey.lexer import Lexer
from monkey.parser import Parser
from monkey.evaluator import eval
from monkey.object import Environment

PROMPT = ">> "

def start():
    env = Environment()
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

        evaluated = eval(program, env)
        if evaluated is not None:
            print(evaluated.inspect())

