class CompileError(Exception):
    pass

class UnknownOperatorError(CompileError):
    def __init__(self, op: str) -> None:
        self.operator = op
        super().__init__(f"unknown operator: {op}")

class UndefinedVariableError(CompileError):
    def __init__(self, name: str) -> None:
        self.name = name
        super().__init__(f"undefined variable {name}")