import os

from monkey.lexer import Lexer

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

        for tok in lexer:
            print(tok)

        

def main():
    uer = os.getenv('USER', '')
    print(f'Hello {uer}! This is the Monkey programming language!')
    print(f'Feel free to type in commands')
    start()

if __name__ == '__main__':
    main()