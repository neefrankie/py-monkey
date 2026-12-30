from monkey.object import (
    BuiltInFn,
    LenFunc,
    FirstFunc,
    LastFunc,
    RestFunc,
    PushFunc,
    PutsFunc
)


BUILTINS: dict[str, BuiltInFn] = {
    "len": LenFunc(),
    "first": FirstFunc(),
    "last": LastFunc(),
    "rest": RestFunc(),
    "push": PushFunc(),
    "puts": PutsFunc(),
}