from .exceptions import MissingRequiredValueException, InvalidArgumentsForRequiredValueException, DuplicateFlagException, InvalidTypeForKeyedValueException, DuplicateKeyedValueException, DuplicateGateException, InvalidSizeOfGateException, InvalidTypeForGateException
from .policies import CountErrorReportingPolicy, TypeErrorReportingPolicy, KeyedValueDuplicationPolicy, FlagDuplicationPolicy, GateDuplicationPolicy
from .argument_types import Type, GenericValueType
from .gate_sizes import GateSize
from typing import Callable

class KeyedValue:
    """
    Given by ${key_name} {value}
    NOTE: A KeyedValue is not meant to be required by design. If you need to make it required, just invalidate the Parser if `not Gate.is_set`
    """
    def __init__(
            self,
            type: Type,
            names: list[str] | str,
            default: any = None,
            duplicate_policy: KeyedValueDuplicationPolicy = None,
            type_error_reporting_policy: TypeErrorReportingPolicy = None,
            short_description: str = "",
            long_description: str = "",
            _warner: Callable[[str], None] = None
    ) -> None:
        """
        If any policy is set to None, the default policy (set in the Parser) is used instead
        """
        self._type = type
        self._names = (names,) if isinstance(names, str) else names
        self._default = default
        self._duplicate_policy = duplicate_policy
        self._type_error_reporting_policy = type_error_reporting_policy
        self._short_description = short_description
        self._long_description = long_description

        self._warner = _warner
    
        self.is_set = False
        self.value: GenericValueType = default

    def reset(self):
        """
        Goes back to initial state (Useful when using a preparser)
        """
        self.is_set = False

    def _resolve(self, arg: str, default_duplicate_policy: KeyedValueDuplicationPolicy, default_type_error_reporting_policy: TypeErrorReportingPolicy, default_warner):
        """
        Returns True if the argument could be successfully resolved
        NOTE: Will raise an exception based on the type_error_reporting_policy if the argument couldn't be resolved
        """
        if self.is_set:
            if (self._duplicate_policy if self._duplicate_policy is not None else default_duplicate_policy) == KeyedValueDuplicationPolicy.forbid:
                raise DuplicateKeyedValueException(self)
            if (self._duplicate_policy if self._duplicate_policy is not None else default_duplicate_policy) == KeyedValueDuplicationPolicy.ignore_and_warn or (self._duplicate_policy if self._duplicate_policy is not None else default_duplicate_policy) == KeyedValueDuplicationPolicy.overwrite_and_warn:
                (self._warner if self._warner is not None else default_warner)(f"The keyed value `{self}` was set more than once (Duplicates of it are not allowed)")
            if (self._duplicate_policy if self._duplicate_policy is not None else default_duplicate_policy) == KeyedValueDuplicationPolicy.ignore or (self._duplicate_policy if self._duplicate_policy is not None else default_duplicate_policy) == KeyedValueDuplicationPolicy.ignore_and_warn:
                return True
            
        xs = self._type(arg)
        if xs is not None:
            self.value = xs
            self.is_set = True
            return True
        
        if (self._type_error_reporting_policy if self._type_error_reporting_policy is not None else default_type_error_reporting_policy) == TypeErrorReportingPolicy.forbid:
            raise InvalidTypeForKeyedValueException(self, arg)
        elif (self._type_error_reporting_policy if self._type_error_reporting_policy is not None else default_type_error_reporting_policy) == TypeErrorReportingPolicy.ignore_and_warn:
            (self._warner if self._warner is not None else default_warner)(f"The keyed value `{self}` recieved an argument `{arg}` whose type was incorrect (expected type `{self._type}`)")

        self.is_set = False
        self.value = self._default
        return False
    
    def reset(self):
        """
        Goes back to initial state (Useful when using a preparser)
        """
        self.value = self._default
        self.is_set = False

class Gate:
    """
    Given by --{gate_name} [ {value} ...]
    NOTE: A gate is not meant to be required by design. If you need to make it required, just invalidate the Parser if `not Gate.is_set`
    """
    def __init__(
            self,
            type: Type,
            size: GateSize,
            names: list[str] | str,
            duplicate_policy: GateDuplicationPolicy = None,
            type_error_reporting_policy: TypeErrorReportingPolicy = None,
            count_error_reporting_policy: CountErrorReportingPolicy = None,
            short_description: str = "",
            long_description: str = "",
            _warner: Callable[[str], None] = None
    ) -> None:
        """
        If any policy is set to None, the default policy (set in the Parser) is used instead
        NOTE: A gate is not meant to be required by design. If you need to make it required, just invalidate the Parser if `not Gate.is_set`
        """
        self._type = type
        self._size = size
        self._names = (names,) if isinstance(names, str) else names
        self._duplicate_policy  = duplicate_policy
        self._type_error_reporting_policy  = type_error_reporting_policy
        self._count_error_reporting_policy = count_error_reporting_policy
        self._short_description = short_description
        self._long_description = long_description

        self._warner = _warner

        self.is_set = False
        self.values: list[GenericValueType] = []
        self.count = 0

    def _ready(self, default_duplicate_policy: GateDuplicationPolicy, default_warner):
        """
        Readies the gate for reading
        NOTE: Returns False if the duplicate_policy is either `ignore` or `ignore_and_warn`
        """
        if self.is_set: # i.e. the gate was seen before
            if (self._duplicate_policy if self._duplicate_policy is not None else default_duplicate_policy) == GateDuplicationPolicy.ignore_and_warn or (self._duplicate_policy if self._duplicate_policy is not None else default_duplicate_policy) == GateDuplicationPolicy.append_and_warn or (self._duplicate_policy if self._duplicate_policy is not None else default_duplicate_policy) == GateDuplicationPolicy.overwrite_and_warn:
                (self._warner if self._warner is not None else default_warner)(f"The gate `{self}` was set more than once (Duplicates of it are not allowed)")

            if (self._duplicate_policy if self._duplicate_policy is not None else default_duplicate_policy) == GateDuplicationPolicy.forbid:
                raise DuplicateGateException(self)
            
            elif (self._duplicate_policy if self._duplicate_policy is not None else default_duplicate_policy) == GateDuplicationPolicy.ignore or (self._duplicate_policy if self._duplicate_policy is not None else default_duplicate_policy) == GateDuplicationPolicy.ignore_and_warn:
                return False

            elif (self._duplicate_policy if self._duplicate_policy is not None else default_duplicate_policy) == GateDuplicationPolicy.overwrite or (self._duplicate_policy if self._duplicate_policy is not None else default_duplicate_policy) == GateDuplicationPolicy.overwrite_and_warn:
                self.values = []
        
        self.is_set = True
        return True
    
    def _finish(self, default_count_error_reporting_policy: CountErrorReportingPolicy, default_warner):
        """
        Returns True if the size of the Gate is valid
        """
        self.count = len(self.values)
        successful = self._size(self.count)
        
        if not successful:
            if (self._count_error_reporting_policy if self._count_error_reporting_policy is not None else default_count_error_reporting_policy) == CountErrorReportingPolicy.forbid:
                raise InvalidSizeOfGateException(self)
            elif (self._count_error_reporting_policy if self._count_error_reporting_policy is not None else default_count_error_reporting_policy) == CountErrorReportingPolicy.ignore_and_warn:
                (self._warner if self._warner is not None else default_warner)(f"The gate `{self}` is of an invalid size `{self.count}`, expected size was `{self._size}`")

            self.is_set = False
            self.values = []
            self.count = 0

        return successful

    def _resolve(self, arg: str, default_type_error_reporting_policy: TypeErrorReportingPolicy, default_warner):
        """
        Returns True if the arg can be resolved
        NOTE: Will raise an exception based on the type_error_reporting_policy if the argument couldn't be resolved
        """            
        xs = self._type(arg)
        if xs is not None:
            self.values.append(xs)
            return True
        
        if (self._type_error_reporting_policy if self._type_error_reporting_policy is not None else default_type_error_reporting_policy) == TypeErrorReportingPolicy.forbid:
            raise InvalidTypeForGateException(self, arg)
        elif (self._type_error_reporting_policy if self._type_error_reporting_policy is not None else default_type_error_reporting_policy) == TypeErrorReportingPolicy.ignore_and_warn:
            (self._warner if self._warner is not None else default_warner)(f"The gate `{self}` recieved an argument `{arg}` whose type was incorrect (expected type `{self._type}`)")

        self.is_set = False
        self.values = []
        return False
    
    def reset(self):
        """
        Goes back to initial state (Useful when using a preparser)
        """
        self.values = []
        self.is_set = False
        self.count = 0

class Flag:
    """Given by -{flag_name}"""    
    def __init__(
            self,
            names: list[str] | str,
            duplicate_policy: FlagDuplicationPolicy = None,
            short_description: str = "",
            long_description: str = "",
            _warner: Callable[[str], None] = None
    ) -> None:
        self._names = (names,) if isinstance(names, str) else names
        self._duplicate_policy = duplicate_policy
        self._short_description = short_description
        self._long_description = long_description
        
        self._warner = _warner

        self.is_set = False

    def _resolve(self, default_duplicate_policy: FlagDuplicationPolicy, default_warner):
        if self.is_set:
            if (self._duplicate_policy if self._duplicate_policy is not None else default_duplicate_policy) == FlagDuplicationPolicy.forbid:
                raise DuplicateFlagException(self)
            elif (self._duplicate_policy if self._duplicate_policy is not None else default_duplicate_policy) == FlagDuplicationPolicy.ignore_and_warn:
                (self._warner if self._warner is not None else default_warner)(f"The flag `{self}` was set more than once (Duplicates of it are not allowed)")

        self.is_set = True
        return True
    
    def reset(self):
        """
        Goes back to initial state (Useful when using a preparser)
        """
        self.is_set = False


class Value:
    """Given by ./prog [ {value} ...]"""
    def __init__(
            self,
            type: Type,
            count: int = 1,
            required: bool = True,
            default: any = None,
            type_error_reporting_policy: TypeErrorReportingPolicy = None,
            short_description: str = "",
            long_description: str = "",
            _warner: Callable[[str], None] = None
    ) -> None:
        self._type = type
        self.count = count
        self._required = required
        self._default = default
        self._type_error_reporting_policy = type_error_reporting_policy
        self._short_description = short_description
        self._long_description = long_description

        self._warner = _warner

        self.is_set = False
        self.values: list[GenericValueType] = []

    def _resolve(self, args: list[str], default_type_error_reporting_policy: TypeErrorReportingPolicy, default_warner):
        """
        Returns True if the arguments could be successfully resolved
        NOTE: Raises an exception if the Value was `required` but the arguments provided couldn't be resolved (even if type_error_reporting_policy is not forbid)
        """
        for arg in args:
            xs = self._type(arg)
            if xs is not None:
                self.values.append(xs)
            else:
                if (self._type_error_reporting_policy if self._type_error_reporting_policy is not None else default_type_error_reporting_policy) == TypeErrorReportingPolicy.forbid or self._required:
                    raise InvalidArgumentsForRequiredValueException(self, arg)
                elif (self._type_error_reporting_policy if self._type_error_reporting_policy is not None else default_type_error_reporting_policy) == TypeErrorReportingPolicy.ignore_and_warn:
                    (self._warner if self._warner is not None else default_warner)(f"The value `{self}` recieved an argument `{arg}` whose type was incorrect (expected type `{self._type}`)")

                break
        else:
            self.is_set = True
            return True
        
        return False

    def _ignore(self):
        """Sets the args read to the default provided and raises an Exception if we were `required`"""
        if self._required:
            raise MissingRequiredValueException(self)
        
        self.values = [self._default for _ in range(self.count)]
        self.is_set = False

    def reset(self):
        """
        Goes back to initial state (Useful when using a preparser)
        """
        self.values = []
        self.is_set = False
