from enum import IntEnum


class Precedence(IntEnum):
    LOWEST = 1 
    EQUALS = 2 # ==
    LESSGREATER = 3 # > or <
    SUM = 4 # +
    PRODUCT = 5 # *
    PREFIX = 6 # -X or !X
    CALL = 7 # myFunction(X)