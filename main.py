import os
from monkey.repl import start

def main():
    uer = os.getenv('USER', '')
    print(f'Hello {uer}! This is the Monkey programming language!')
    print(f'Feel free to type in commands')
    start()

if __name__ == '__main__':
    main()