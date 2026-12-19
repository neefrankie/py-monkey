from dataclasses import dataclass

from monkey.object import (
    Object,
    BuiltInFn,
    Error,
    String,
    Integer,
    Array,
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
            case Array(elements=elements):
                return Integer(len(elements))
            
            case String(value=value):
                return Integer(len(value))

            case _:
                return Error("argument to `len` not supported, got %s" % args[0].type())

@dataclass(slots=True, frozen=True)
class FirstFunc(BuiltInFn):
    def __call__(self, *args: Object) -> Object:
        if len(args) != 1:
            return Error("wrong number of arguments. got=%d, want=1" % len(args))

        match args[0]:
            case Array(elements=elements):
                if len(elements) > 0:
                    return elements[0]

                return NULL

            case _:
                return Error("argument to `first` must be ARRAY, got %s" % args[0].type())

@dataclass(slots=True, frozen=True)
class LastFunc(BuiltInFn):
    def __call__(self, *args: Object) -> Object:
        if len(args) != 1:
            return Error("wrong number of arguments. got=%d, want=1" % len(args))
        
        match args[0]:
            case Array(elements=elements):
                if len(elements) > 0:
                    return elements[-1]

                return NULL

            case _:
                return Error("argument to `last` must be ARRAY, got %s" % args[0].type())

@dataclass(slots=True, frozen=True)
class RestFunc(BuiltInFn):
    def __call__(self, *args: Object) -> Object:
        if len(args) != 1:
            return Error("wrong number of arguments. got=%d, want=1" % len(args))
        
        match args[0]:
            case Array(elements=elements):
                if len(elements) > 0:
                    return Array(elements=elements[1:])

                return NULL

            case _:
                return Error("argument to `rest` must be ARRAY, got %s" % args[0].type())

@dataclass(slots=True, frozen=True)
class PushFunc(BuiltInFn):
    def __call__(self, *args: Object) -> Object:
        if len(args) != 2:
            return Error("wrong number of arguments. got=%d, want=2" % len(args))
        
        match args[0]:
            case Array(elements=elements):
                return Array(elements=[*elements, args[1]])

            case _:
                return Error("argument to `push` must be ARRAY, got %s" % args[0].type())

@dataclass(slots=True, frozen=True)
class PutsFunc(BuiltInFn):
    def __call__(self, *args: Object) -> Object:
        for arg in args:
            print(arg.inspect())
        return NULL

BUILTINS: dict[str, BuiltInFn] = {
    "len": LenFunc(),
    "first": FirstFunc(),
    "last": LastFunc(),
    "rest": RestFunc(),
    "push": PushFunc(),
    "puts": PutsFunc(),
}