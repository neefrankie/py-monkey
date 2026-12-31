class VMError(Exception):
    pass

class StackOverflowError(VMError):

    def __init__(self) -> None:
        super().__init__("stack overflow")

class StackUnderflowError(VMError):

    def __init__(self) -> None:
        super().__init__("stack underflow")

class UnsupportedBinaryTypeError(VMError):
    def __init__(self, left: str, right: str) -> None:
        super().__init__(f"unsupported types for binary operation: {left} {right}")

class UnsupportedUnaryTypeError(VMError):
    def __init__(self, operator: str) -> None:
        super().__init__(f"unsupported type for unary operation: {operator}")

class UnknownIntOperatorError(VMError):
    def __init__(self, operator: str) -> None:
        super().__init__(f"unknown integer operator: {operator}")

class UnknownOperatorError(VMError):
    def __init__(self, operator: str, left_type: str, right_type: str) -> None:
        super().__init__(f"unknown operator: {operator} ({left_type} {right_type})")

class UnusableHashKeyError(VMError):
    def __init__(self, key_type: str):
        super().__init__(f"unusable as hash key: {key_type}")

class UnsupportedIndexError(VMError):
    def __init__(self, index_type: str) -> None:
        super().__init__(f"index operator not supported: {index_type}")

class NoneFuncError(VMError):
    def __init__(self) -> None:
        super().__init__("calling non-function and non-built-in")

class NotFunction(VMError):
    def __init__(self, o: object) -> None:
        super().__init__(f"not a function {o}")

class ArgNumMismatchError(VMError):
    def __init__(self, want: int, got: int) -> None:
        super().__init__(f"wrong number of arguments: want={want}, got={got}")