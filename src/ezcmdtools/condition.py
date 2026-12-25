from __future__ import annotations
from typing import Callable, TYPE_CHECKING

if TYPE_CHECKING:
    from .parser import Parser

class Condition:
    def __init__(self, validator: Callable[[Parser], bool]):
        self._validator = validator

    def __call__(self, parser: Parser):
        return self._validator(parser)

    def __and__(self, other: Condition):
        return Condition(lambda p: self._validator(p) and other._validator(p))
    
    def __or__(self, other: Condition):
        return Condition(lambda p: self._validator(p) or other._validator(p))
