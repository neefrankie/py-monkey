from monkey.lexer import Lexer
from monkey.parser import Parser
from monkey.evaluator import eval

PROMPT = ">> "

def start():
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

        evaluated = eval(program)
        if evaluated is not None:
            print(evaluated.inspect())

