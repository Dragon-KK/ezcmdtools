from enum import Enum, auto

class FlagDuplicationPolicy(Enum):
    ignore = auto()
    ignore_and_warn = auto()
    forbid = auto()

class KeyedValueDuplicationPolicy(Enum):
    ignore = auto()
    overwrite = auto()
    forbid = auto()


    ignore_and_warn = auto()
    overwrite_and_warn = auto()

class GateDuplicationPolicy(Enum):
    ignore = auto()
    append = auto()
    overwrite = auto()
    forbid = auto()

    ignore_and_warn = auto()
    append_and_warn = auto()
    overwrite_and_warn = auto()

class TypeErrorReportingPolicy(Enum):
    """Policy followed when an argument, keyed value or gate value is of the wrong type"""
    ignore = auto()
    ignore_and_warn = auto()
    forbid = auto()

class CountErrorReportingPolicy(Enum):
    """Wrong size of gate is given"""
    ignore = auto() # This will just use default values
    ignore_and_warn = auto()
    forbid = auto()
