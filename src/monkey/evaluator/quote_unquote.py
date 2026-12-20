from monkey.ast import Node
from monkey.object import (
    Object,
    Quote,
)

def quote(node: Node) -> Object:
    return Quote(node)