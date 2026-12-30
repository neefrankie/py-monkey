from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import NamedTuple

from .object import (
    Object,
    ObjectType,
    Error,
    String,
    Integer,
    Array,
    Error,
    NULL,
)

class BuiltInFn(Object, ABC):
    @abstractmethod
    def __call__(self, *args: Object) -> Object:
        pass

    def type(self) -> ObjectType:
        return ObjectType.BUILTIN

    def inspect(self) -> str:
        return "builtin function"


@dataclass(slots=True, frozen=True)
class LenFunc(BuiltInFn):
    def __call__(self, *args: Object) -> Object:
        if len(args) != 1:
            return Error(f"wrong number of arguments. got={len(args)}, want=1")

        match args[0]:
            case Array(elements=elements):
                return Integer(len(elements))
            
            case String(value=value):
                return Integer(len(value))

            case _:
                return Error(f"argument to `len` not supported, got {args[0].type()}")

@dataclass(slots=True, frozen=True)
class PutsFunc(BuiltInFn):
    def __call__(self, *args: Object) -> Object:
        for arg in args:
            print(arg.inspect())
        return NULL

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

class NamedBuiltin(NamedTuple):
    name: str
    builtin: BuiltInFn

BUILTINS: list[NamedBuiltin] = [
    NamedBuiltin("len", LenFunc()),
    NamedBuiltin("puts", PutsFunc()),
    NamedBuiltin("first", FirstFunc()),
    NamedBuiltin("last", LastFunc()),
    NamedBuiltin("rest", RestFunc()),
    NamedBuiltin("push", PushFunc()),
]