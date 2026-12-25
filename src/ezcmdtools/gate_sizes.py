from __future__ import annotations
from typing import Callable

class GateSize:
    def __init__(self, validator: Callable[[int], bool], description="the size i expected lmao") -> None:
        self._validator = validator
        self._description = description

    def __call__(self, count: int):
        return self._validator(count)
    
    def __and__(self, other: GateSize):
        return GateSize(lambda n: self._validator(n) and other._validator(n), description=f"({self._description} and {other._description})")
    
    def __or__(self, other: GateSize):
        return GateSize(lambda n: self._validator(n) or other._validator(n), description=f"({self._description} or {other._description})")
    
    def __repr__(self):
        return f"<GateSize `{self._description}`>"

def Atleast(min: int):
    return GateSize(lambda n: n >= min, description=f"n>={min}")

def Atmost(max: int):
    """NOTE: This is inclusive"""
    return GateSize(lambda n: n <= max, description=f"n<={max}")

def Exact(t: int):
    return GateSize(lambda n: n == t, description=f"n=={t}")

def Range(start: int, end: int):
    """NOTE: This is inclusive of start and exclusive of end"""
    return GateSize(lambda n: start <= n < end, description=f"{start}<=n<{end}")
