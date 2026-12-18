from dataclasses import dataclass

from monkey.object import (
    Object,
    BuiltInFn,
    Error,
    String,
    Integer,
)
from .const import (
    NULL
)

@dataclass(slots=True, frozen=True)
class LenFunc(BuiltInFn):
    def __call__(self, *args: Object) -> Object:
        if len(args) != 1:
            return Error("wrong number of arguments. got=%d, want=1" % len(args))

        match args[0]:
            case String(value=value):
                return Integer(len(value))

            case _:
                return Error("argument to `len` not supported, got %s" % args[0].type())

BUILTINS: dict[str, BuiltInFn] = {
    "len": LenFunc()
}