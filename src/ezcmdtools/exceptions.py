from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .groups import Flag, Value, KeyedValue, Gate

class IdentifierCollisionException(Exception):
    """Exception raised when identifiers do not have the correct order of descriptivity or uniqueness"""
    def __init__(self) -> None:
        super().__init__("Identifiers collide! Order of descriptivity must be as follows, Gate > Value > Flag")

class InvalidExpecteeTypeException(Exception):
    """Exception raised when an invalid argument is provided to `Parser.expect`"""
    def __init__(self, expectee: any) -> None:
        super().__init__(f"Expected instance of `groups.Value`, `groups.Flag`, `groups.KeyedValue`, `groups.Gate` but got `{type(expectee)}` instead")

class CollidingFlagNamesException(Exception):
    """Exception raised when two Flags have 1 or more names in common"""
    def __init__(self, flag1: Flag, flag2: Flag) -> None:
        super().__init__(f"Cannot have Flags with duplicate names, `{flag1}` is collding with `{flag2}`")

class CollidingKeyedValueNamesException(Exception):
    """Exception raised when two KeyedValues have 1 or more names in common"""
    def __init__(self, keyed_value1: KeyedValue, keyed_value2: KeyedValue) -> None:
        super().__init__(f"Cannot have Keyed Values with duplicate names, `{keyed_value1}` is collding with `{keyed_value2}`")

class CollidingGateNamesException(Exception):
    """Exception raised when two Gates have 1 or more names in common"""
    def __init__(self, gate1: Gate, gate2: Gate) -> None:
        super().__init__(f"Cannot have Gates with duplicate names, `{gate1}` is collding with `{gate2}`")

class MissingRequiredValueException(Exception):
    """Exception raised when a `required` Value was ignored (due to lack of arguments)"""
    def __init__(self, value: Value):
        super().__init__(f"Not enough valid arguments were provided for the Value `{value}`")

class InvalidArgumentsForRequiredValueException(Exception):
    """Exception raised when a `required` Value was ignored (due to invalid argument types)"""
    def __init__(self, value: Value, arg: str) -> None:
        super().__init__(f"The value `{value}` recieved an argument `{arg}` whose type was incorrect (expected type `{value._type}`)")

class UnexpectedValuesException(Exception):
    """Exception raised when excess arguments were provided (i.e. All Values were resolved but there were still arguments remaining)"""
    def __init__(self, unexpected_values) -> None:
        super().__init__(f"The parser recieved unexpected values `{unexpected_values}`")

class DuplicateFlagException(Exception):
    """Exception raised when a flag was set twice while its duplicate_policy was `forbid`"""
    def __init__(self, flag: Flag) -> None:
        super().__init__(f"The flag `{flag}` was set more than once (Duplicates of it are not allowed)")

class DuplicateKeyedValueException(Exception):
    """Exception raised when a keyed value was set twice while its duplicate_policy was `forbid`"""
    def __init__(self, keyed_value: KeyedValue) -> None:
        super().__init__(f"The keyed value `{keyed_value}` was set more than once (Duplicates of it are not allowed)")

class InvalidTypeForKeyedValueException(Exception):
    """Exception raised when an argument of wrong type was provided to a KeyedValue"""
    def __init__(self, keyed_value: KeyedValue, arg: str) -> None:
        super().__init__(f"The keyed value `{keyed_value}` recieved an argument `{arg}` whose type was incorrect (expected type `{keyed_value._type}`)")

class NotEnoughArgumentsToReadKeyedValueException(Exception):
    """Exception raised when there are no more arguments left to read but a keyed value still expects its value to be there"""
    def __init__(self, keyed_value: KeyedValue) -> None:
        super().__init__(f"The keyed value `{keyed_value}` did not recieve any argument to parse (Just the KeyedValue identifier was provided at the end)")
    
class DuplicateGateException(Exception):
    """Exception raised when a gate was set twice while its duplicate_policy was `forbid`"""
    def __init__(self, gate: Gate) -> None:
        super().__init__(f"The gate `{gate}` was set more than once (Duplicates of it are not allowed)")

class InvalidSizeOfGateException(Exception):
    """Exception raised when a gate is of the wrong size"""
    def __init__(self, gate: Gate) -> None:
        super().__init__(f"The gate `{gate}` is of an invalid size `{gate.count}`, expected size was `{gate._size}`")

class InvalidTypeForGateException(Exception):
    """Exception raised when an argument of wrong type was provided to a Gate"""
    def __init__(self, gate: Gate, arg: str) -> None:
        super().__init__(f"The gate `{gate}` recieved an argument `{arg}` whose type was incorrect (expected type `{gate._type}`)")

class InvalidStateException(Exception):
    """Exception raised when the parsed arguments are in an invalid state"""
    def __init__(self, reason: str) -> None:
        super().__init__(reason)
